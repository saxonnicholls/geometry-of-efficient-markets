"""exp_transformer.py -- a small, honest test of the paper's proposals on a real
transformer: a character-level language model trained on the text of the
companion monograph (../papers/*.md, 2.9 MB).

Every token is projected onto S^{d-1}(sqrt d) before each block (pre-norm with
no gain), so the residual stream lives where the paper's formulas apply.

Modes
  base     width d from step 0.
  bigram   the same network added to a fixed table of bigram log-probabilities
           (the degree-one statistics, obtained by counting -- no descent).
  grown    coarse-to-fine: width d/4, then d/2, then d, with function-preserving
           growth, at the SAME total FLOP budget as `base`.
  wd0      `base` without weight decay (for the equal-work diagnostic).
  long     `base` trained four times longer with a cosine learning-rate decay;
           logs the norm of the full (averaged) gradient and every diagnostic
           along the way.  Question: do the diagnostics move as the gradient
           goes to zero?
  kinLAM   `base` plus LAM times the transport cost  (L/2) sum_l |s_{l+1}-s_l|^2/d
           (the kinetic energy of the minimal-action theorem).  kin0 = base.
  tied     ONE block applied L times (a renormalisation step iterated towards
           its fixed point); the same FLOPs per step as `base`, a quarter of
           the block parameters.
  tiedjfb  `tied`, with the backward pass sent through the last application
           only (earlier applications are treated as constants apart from the
           skip connection).  Valid exactly at a fixed point; the backward
           pass then costs one block instead of L.
  A+B+...  the renormalisation step proper.  Flags joined by `+`:
             rg      s -> sphere(block(s + u)): one tied block, the stream
                     renormalised after every application and the embedding u
                     injected each time (without the renormalisation the norm
                     of the stream grows and the angle steps shrink for that
                     reason alone)
             K<n>    number of applications (default 8)
             masked  the symmetric task instead of next-character prediction
             jfb     backward through the last application only
             jr<w>   plus w times a Hutchinson estimate of |J^T v|^2/|v|^2,
                     J the Jacobian of the step: the contraction as a target
           e.g.  masked+rg+K8+jfb+jr1
  masked   the same network without the causal mask, trained to restore 15% of
           the characters (a symmetric task).  Question: does attention become
           reversible when the task has no direction?

Diagnostics on the trained network (and at initialisation)
  step[l]      mean geodesic angle a token moves on the sphere in block l
  straight     (sum of block angles) / (angle from input to output); 1 = great circle
  beta2[l,h]   variance of the attention logits over keys = the Poisson mean of
               the head's degree spectrum (Section 4 of the paper)
  pr[l]        participation-ratio dimension of the residual stream
  asym[l,h]    antisymmetric share of the head's kernel Q^T K (0 = reversible)
  turn[l]      cosine between the displacements of consecutive blocks
               (1 = straight on, 0 = each block moves in a fresh direction)
  drop[l]      validation loss with block l removed
  beyond[k]    (tied only) angle moved by applications L+1..2L of the block, and
               `beyond_loss`, the loss read out after 2L applications: at a
               fixed point the first is zero and the second equals the loss
  norm[l]      |x|/sqrt(d) of the un-normalised stream at each depth
  gain, sigma  (rg only) typical and largest singular value of the Jacobian of
               the step at the last state: the contraction rate itself
  flux[l]      (masked only) antisymmetric share of the stationary probability
               flux pi_i A_ij of the attention chain itself (0 = detailed balance)

Usage: python exp_transformer.py MODE SEED [STEPS]
Dependencies: numpy, torch.
"""
import glob, json, math, os, sys, time
import numpy as np
import torch
import torch.nn.functional as F

T, L, H, D = 64, 4, 4, int(os.environ.get("WIDTH", "128"))   # WIDTH=256: the equal-parameter fixed-point runs
BATCH, LR, WARM = 32, 1e-3, 100

def load():
    text = "".join(open(f, encoding="utf-8").read() for f in sorted(glob.glob("../papers/*.md")))
    from collections import Counter
    cnt = Counter(text)
    vocab = sorted(c for c, n in cnt.items() if n >= 200)
    stoi = {c: i + 1 for i, c in enumerate(vocab)}                 # 0 = everything rare
    ids = torch.tensor([stoi.get(c, 0) for c in text], dtype=torch.long)
    n = int(0.95 * len(ids))
    return ids[:n], ids[n:], len(vocab) + 1

def cost(d, V):
    """Forward multiply-adds per token (backward is ~2x more; the ratio between widths is what matters)."""
    return L * (12 * d * d + 2 * T * d) + 2 * V * d

def sphere(x):
    return x * (math.sqrt(x.shape[-1]) / x.norm(dim=-1, keepdim=True).clamp_min(1e-6))

class Net(torch.nn.Module):
    def __init__(self, V, d, gen, causal=True, tie=False, jfb=False, rg=False, K=None):
        super().__init__()
        self.tie, self.jfb, self.rg, self.K = tie or rg, jfb, rg, K or L
        tie = self.tie
        nb = 1 if tie else L
        self.V, self.d = V, d
        r = lambda *s, sc: torch.nn.Parameter(torch.randn(*s, generator=gen) * sc)
        self.emb = r(V, d, sc=1.0)
        self.pos = r(T, d, sc=0.5)
        self.Q = torch.nn.ParameterList([r(d, d, sc=d ** -0.5) for _ in range(nb)])   # [out, in]; heads slice `out`
        self.K_ = torch.nn.ParameterList([r(d, d, sc=d ** -0.5) for _ in range(nb)])
        self.Vv = torch.nn.ParameterList([r(d, d, sc=d ** -0.5) for _ in range(nb)])
        self.O = torch.nn.ParameterList([r(d, d, sc=0.2 * d ** -0.5) for _ in range(nb)])
        self.W1 = torch.nn.ParameterList([r(4 * d, d, sc=d ** -0.5) for _ in range(nb)])
        self.W2 = torch.nn.ParameterList([r(d, 4 * d, sc=0.2 * (4 * d) ** -0.5) for _ in range(nb)])
        self.U = r(V, d, sc=d ** -0.5)
        self.causal = causal
        self.register_buffer("mask", (torch.tril(torch.ones(T, T)) if causal else torch.ones(T, T)).bool())

    def block(self, x, l, diag, logit_var):
        B, n, d = x.shape; dh = d // H
        s = sphere(x)
        q = (s @ self.Q[l].T).view(B, n, H, dh).transpose(1, 2)
        k = (s @ self.K_[l].T).view(B, n, H, dh).transpose(1, 2)
        v = (s @ self.Vv[l].T).view(B, n, H, dh).transpose(1, 2)
        att = q @ k.transpose(-1, -2) / math.sqrt(dh)
        if diag:                                       # variance of the logits over the visible keys, per head
            m = self.mask[:n, :n]
            cntk = m.sum(-1).clamp_min(2)
            mu = (att * m).sum(-1) / cntk
            var = (((att - mu[..., None]) ** 2) * m).sum(-1) / (cntk - 1)
            logit_var.append(var[:, :, n // 2:].mean(dim=(0, 2)))
        att = att.masked_fill(~self.mask[:n, :n], float("-inf")).softmax(-1)
        if diag and not self.causal:                   # detailed balance of the chain: is pi_i A_ij symmetric?
            with torch.no_grad():
                pi = torch.full(att.shape[:-1], 1.0 / n)
                for _ in range(200):
                    pi = (pi[..., None, :] @ att).squeeze(-2)
                Fx = pi[..., None] * att
                self.flux.append((((Fx - Fx.transpose(-1, -2)) / 2).pow(2).sum((-1, -2))
                                  / Fx.pow(2).sum((-1, -2))).mean().item())
        x = x + (att @ v).transpose(1, 2).reshape(B, n, d) @ self.O[l].T
        return x + F.gelu(sphere(x) @ self.W1[l].T) @ self.W2[l].T

    def phi(self, s, u):
        """One renormalisation step: inject the input, apply the block, rescale to the sphere."""
        return sphere(self.block(s + u, 0, False, []))

    def forward_rg(self, idx, diag, iters):
        u = self.emb[idx] + self.pos[:idx.shape[1]]
        s = torch.zeros_like(u)
        states, logit_var, self.flux, self.norms = [sphere(u)], [], [], []
        n_it = iters or self.K
        for k in range(n_it):
            last = k == n_it - 1
            if self.jfb and not last and not diag:
                with torch.no_grad():
                    s = sphere(self.block(s + u, 0, False, logit_var))
            else:
                if last: self.s_prev, self.u = s.detach(), u
                s = sphere(self.block(s + u, 0, diag, logit_var))
            states.append(s)
        out = s @ self.U.T
        return (out, states, logit_var) if diag else out

    def forward(self, idx, diag=False, skip=None, iters=None):
        if self.rg:
            return self.forward_rg(idx, diag, iters)
        B, n = idx.shape; d = self.d
        x = self.emb[idx] + self.pos[:n]
        states, logit_var, self.flux = [sphere(x)], [], []
        self.norms = [(x.norm(dim=-1).mean() / math.sqrt(d)).item()] if diag else []
        n_it = iters or L
        for it_ in range(n_it):
            l = 0 if self.tie else it_
            if it_ == skip:
                states.append(sphere(x)); continue
            x_in, last = x, it_ == n_it - 1
            x = self.block(x, l, diag, logit_var)
            if self.jfb and self.training and not last:
                x = x_in + (x - x_in).detach()         # keep the skip path, drop this application's Jacobian
            states.append(sphere(x))
            if diag: self.norms.append((x.norm(dim=-1).mean() / math.sqrt(d)).item())
        out = sphere(x) @ self.U.T
        return (out, states, logit_var) if diag else out

def grow(net, d1, gen):
    """Function-preserving growth d0 -> d1. New residual coordinates start at zero
    and nothing writes to them (zero rows), but everything reads from them
    (random columns), so the gradient into the new write-weights is non-zero.
    The sphere projection rescales old coordinates by r = sqrt(d1/d0); every
    read of the stream is divided by r (queries and keys by sqrt r, since the
    logit is also divided by sqrt(d_head))."""
    d0, V = net.d, net.V; r = math.sqrt(d1 / d0); h0, h1 = d0 // H, d1 // H
    new = Net(V, d1, gen)
    rnd = lambda *s, sc: torch.randn(*s, generator=gen) * sc
    old_out = torch.cat([torch.arange(h * h1, h * h1 + h0) for h in range(H)])       # where old head dims land
    with torch.no_grad():
        new.emb.zero_(); new.emb[:, :d0] = net.emb
        new.pos.zero_(); new.pos[:, :d0] = net.pos
        new.U.copy_(rnd(V, d1, sc=d1 ** -0.5)); new.U[:, :d0] = net.U / r
        for l in range(L):
            for name, scale, zero_new_rows in (("Q", r ** -0.5, True), ("K_", r ** -0.5, False), ("Vv", 1 / r, False)):
                W = getattr(new, name)[l]
                W.copy_(rnd(d1, d1, sc=d1 ** -0.5))
                if zero_new_rows:
                    W.zero_(); W[:, d0:] = 0
                blk = torch.zeros(d0, d1) if zero_new_rows else rnd(d0, d1, sc=d1 ** -0.5)
                blk[:, :d0] = getattr(net, name)[l] * scale
                W[old_out] = blk
            new.O[l].zero_(); new.O[l][:d0][:, old_out] = net.O[l]                   # new value dims: no output yet
            new.W1[l].copy_(rnd(4 * d1, d1, sc=d1 ** -0.5))
            new.W1[l][:4 * d0, :d0] = net.W1[l] / r
            new.W2[l].zero_(); new.W2[l][:d0, :4 * d0] = net.W2[l]
    return new

def batches(data, gen):
    while True:
        ix = torch.randint(0, len(data) - T - 1, (BATCH,), generator=gen)
        yield torch.stack([data[i:i + T] for i in ix]), torch.stack([data[i + 1:i + T + 1] for i in ix])

def masked_loss(net, x, g, skip=None):
    """Restore 15% of the characters; the last vocabulary slot is the blank."""
    m = torch.rand(x.shape, generator=g) < 0.15
    lo = net(x.masked_fill(m, net.V - 1), skip=skip)
    return F.cross_entropy(lo[m], x[m])

@torch.no_grad()
def evaluate(net, val, table, skip=None):
    g = torch.Generator().manual_seed(1234); tot = 0.0
    it = batches(val, g)
    for _ in range(20):
        x, y = next(it)
        if not net.causal:
            tot += masked_loss(net, x, g, skip).item(); continue
        lo = net(x, skip=skip) + (table[x] if table is not None else 0)
        tot += F.cross_entropy(lo.view(-1, net.V), y.view(-1)).item()
    return tot / 20

def jac_penalty(net):
    """Hutchinson estimate of |J^T v|^2/|v|^2 for the last renormalisation step."""
    s = net.s_prev.clone().requires_grad_(True)
    out = net.phi(s, net.u.detach()); v = torch.randn_like(out)
    (gr,) = torch.autograd.grad((out * v).sum(), s, create_graph=True)
    return gr.pow(2).sum() / v.pow(2).sum()

def kinetic(states):
    """(L/2) sum_l |s_{l+1}-s_l|^2 / d : the discrete  (1/2) int |v|^2 dt  with dt = 1/L."""
    return 0.5 * L * sum(((states[l + 1] - states[l]) ** 2).sum(-1).mean() / states[0].shape[-1] for l in range(L))

def full_gradient(net, data, table):
    """Norm of the gradient averaged over 16 fixed batches, and the weight norm."""
    g = torch.Generator().manual_seed(4321); it = batches(data, g)
    acc = [torch.zeros_like(p) for p in net.parameters()]
    for _ in range(16):
        x, y = next(it)
        loss = masked_loss(net, x, g) if not net.causal else F.cross_entropy(
            (net(x) + (table[x] if table is not None else 0)).view(-1, net.V), y.view(-1))
        for a, gr in zip(acc, torch.autograd.grad(loss, list(net.parameters()))):
            a += gr / 16
    gn = math.sqrt(sum((a ** 2).sum().item() for a in acc))
    wn = math.sqrt(sum((p ** 2).sum().item() for p in net.parameters()))
    return gn, wn

@torch.no_grad()
def diagnostics(net, val, table=None, drop=False):
    g = torch.Generator().manual_seed(99)
    x, _ = next(batches(val, g))
    if not net.causal:
        x = x.masked_fill(torch.rand(x.shape, generator=g) < 0.15, net.V - 1)
    _, st, lv = net(x, diag=True)
    flux = list(net.flux)
    bl = (lambda l: 0) if net.tie else (lambda l: l)
    cos = lambda a, b: (a * b).sum(-1) / net.d
    ang = lambda a, b: torch.acos(cos(a, b).clamp(-1, 1))
    nS = len(st) - 1
    step = [ang(st[l], st[l + 1]).mean().item() for l in range(nS)]
    total = ang(st[0], st[-1])
    straight = (sum(ang(st[l], st[l + 1]) for l in range(nS)) / total.clamp_min(1e-6)).mean().item()
    pr = []
    for s in st:
        z = s.reshape(-1, net.d); z = z - z.mean(0)
        ev = torch.linalg.eigvalsh(z.T @ z / len(z)).clamp_min(0)
        pr.append((ev.sum() ** 2 / (ev ** 2).sum()).item())
    # reversibility of each head: B = Q_h^T K_h; a = |antisymmetric part|^2 / |B|^2
    # (0 = symmetric kernel = reversible attention chain, 1/2 = random, 1 = pure rotation)
    dh = net.d // H; asym = []
    for l in range(len(net.Q) if net.rg else L):
        row = []
        for hh in range(H):
            sl = slice(hh * dh, (hh + 1) * dh)
            Bm = net.Q[bl(l)][sl].T @ net.K_[bl(l)][sl]
            row.append((((Bm - Bm.T) / 2).norm() ** 2 / Bm.norm() ** 2).item())
        asym.append(row)
    dl = [st[l + 1] - st[l] for l in range(nS)]
    turn = [F.cosine_similarity(dl[l], dl[l + 1], dim=-1).mean().item() for l in range(nS - 1)]
    extra = {"turn": turn, "flux": flux, "norm": list(net.norms)}
    if net.rg:
        K0 = net.K; _, st2, _ = net(x, diag=True, iters=2 * K0)
        extra["beyond"] = [ang(st2[k], st2[k + 1]).mean().item() for k in range(K0, 2 * K0)]
        net.K = 2 * K0; extra["beyond_loss"] = evaluate(net, val, table); net.K = K0
        with torch.enable_grad():                       # the contraction rate itself
            net(x); u0 = net.u.detach(); s0 = st[-1].detach(); f = lambda z: net.phi(z, u0)
            jvp, vjp = torch.autograd.functional.jvp, torch.autograd.functional.vjp
            gains = []
            for _ in range(4):
                v = torch.randn(s0.shape, generator=g)
                gains.append((jvp(f, s0, v)[1].norm() / v.norm()).item())
            v = torch.randn(s0.shape, generator=g)
            for _ in range(15):
                v = vjp(f, s0, jvp(f, s0, v)[1])[1]; v = v / v.norm()
            extra["gain"] = float(np.mean(gains)); extra["sigma"] = (jvp(f, s0, v)[1].norm() / v.norm()).item()
    elif net.tie:
        lo2, st2, _ = net(x, diag=True, iters=2 * L)
        extra["beyond"] = [ang(st2[k], st2[k + 1]).mean().item() for k in range(L, 2 * L)]
        g2 = torch.Generator().manual_seed(1234); tot = 0.0; it2 = batches(val, g2)
        for _ in range(20):
            xx, yy = next(it2)
            tot += F.cross_entropy(net(xx, iters=2 * L).view(-1, net.V), yy.view(-1)).item()
        extra["beyond_loss"] = tot / 20
    if drop and not net.rg:
        extra["drop"] = [evaluate(net, val, table, skip=l) for l in range(L)]
    return {**extra, "asym": asym, "step": step, "straight": straight, "end_to_end": total.mean().item(),
            "beta2": [v.tolist() for v in lv], "pr": pr}

def main():
    mode, seed = sys.argv[1], int(sys.argv[2])
    steps = int(sys.argv[3]) if len(sys.argv) > 3 else 4000
    import os
    torch.manual_seed(seed); torch.set_num_threads(int(os.environ.get("THREADS", "3")))
    gen = torch.Generator().manual_seed(seed)
    train, val, V = load()
    table = None
    flags = mode.split("+")                             # e.g. grown+bigram+kin0.01 stacks three of the above
    if "bigram" in flags:                                # the degree-one statistics, by counting
        C = torch.zeros(V, V); C.index_put_((train[:-1], train[1:]), torch.ones(len(train) - 1), accumulate=True)
        table = torch.log((C + 0.1) / (C.sum(1, keepdim=True) + 0.1 * V))
    wd = 0.0 if mode == "wd0" else 0.1
    lam = next((float(f[3:]) for f in flags if f[:3] == "kin"), 0.0)
    causal = "masked" not in flags
    rg = "rg" in flags
    Kapp = next((int(f[1:]) for f in flags if f[:1] == "K" and f[1:].isdigit()), 8)
    jr = next((float(f[2:]) for f in flags if f[:2] == "jr"), 0.0)
    Vn = V if causal else V + 1                         # one extra symbol: the blank
    track = []                                          # long: (flops, full-gradient norm, weight norm, diagnostics)
    budget = steps * cost(D, V)                         # FLOP budget, identical for every mode
    stages = [(D, 1.0)] if "grown" not in flags else [(D // 4, 0.10), (D // 2, 0.20), (D, 0.70)]
    net, log, spent, it, t0 = None, [], 0.0, batches(train, gen), time.time()
    out = {"mode": mode, "seed": seed, "steps": steps, "V": V, "budget": budget}
    for d, frac in stages:
        net = Net(Vn, d, gen, causal, tie=mode.startswith("tied"), jfb=mode == "tiedjfb" or "jfb" in flags,
                  rg=rg, K=Kapp) if net is None else grow(net, d, gen)
        if "init" not in out:
            out["init"] = diagnostics(net, val)
        opt = torch.optim.AdamW(net.parameters(), lr=LR, weight_decay=wd, betas=(0.9, 0.98))
        n_stage = int(round(frac * budget / cost(d, V)))
        log.append({"flops": spent / budget, "val": evaluate(net, val, table), "d": d})
        for i in range(n_stage):
            decay = 0.5 * (1 + math.cos(math.pi * i / n_stage)) if mode == "long" else 1.0
            for gp in opt.param_groups: gp["lr"] = LR * min(1.0, (i + 1) / WARM) * decay
            x, y = next(it)
            if not causal:
                loss = masked_loss(net, x, gen)
            elif lam > 0:
                lo, st, _ = net(x, diag=True)
                lo = lo + (table[x] if table is not None else 0)
                loss = F.cross_entropy(lo.view(-1, V), y.view(-1)) + lam * kinetic(st)
            else:
                lo = net(x) + (table[x] if table is not None else 0)
                loss = F.cross_entropy(lo.view(-1, V), y.view(-1))
            if jr > 0:
                loss = loss + jr * jac_penalty(net)
            opt.zero_grad(set_to_none=True); loss.backward(); opt.step()
            spent += cost(d, V)
            if (i + 1) % max(1, n_stage // 20) == 0:
                log.append({"flops": spent / budget, "val": evaluate(net, val, table), "d": d})
                if mode == "long":
                    gn, wn = full_gradient(net, train, table)
                    track.append({**diagnostics(net, val), "at": i + 1, "val": log[-1]["val"],
                                  "train": evaluate(net, train, table), "grad": gn, "weight": wn})
                    print(f"long {i+1}: val {log[-1]['val']:.4f} grad {gn:.4f} straight {track[-1]['straight']:.3f}", flush=True)
        print(f"{mode} seed {seed} d={d}: {n_stage} steps, val {log[-1]['val']:.4f}, {time.time()-t0:.0f}s", flush=True)
    out["log"] = log; out["final"] = log[-1]["val"]; out["trained"] = diagnostics(net, val, table, drop=True)
    out["track"] = track
    out["seconds"] = time.time() - t0
    json.dump(out, open(f"run_{mode}_{seed}.json", "w"))

if __name__ == "__main__":
    main()
