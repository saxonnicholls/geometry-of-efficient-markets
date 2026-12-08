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

Diagnostics on the trained network (and at initialisation)
  step[l]      mean geodesic angle a token moves on the sphere in block l
  straight     (sum of block angles) / (angle from input to output); 1 = great circle
  beta2[l,h]   variance of the attention logits over keys = the Poisson mean of
               the head's degree spectrum (Section 4 of the paper)
  pr[l]        participation-ratio dimension of the residual stream
  asym[l,h]    antisymmetric share of the head's kernel Q^T K (0 = reversible)

Usage: python exp_transformer.py MODE SEED [STEPS]
Dependencies: numpy, torch.
"""
import glob, json, math, sys, time
import numpy as np
import torch
import torch.nn.functional as F

T, L, H, D = 64, 4, 4, 128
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
    def __init__(self, V, d, gen):
        super().__init__()
        self.V, self.d = V, d
        r = lambda *s, sc: torch.nn.Parameter(torch.randn(*s, generator=gen) * sc)
        self.emb = r(V, d, sc=1.0)
        self.pos = r(T, d, sc=0.5)
        self.Q = torch.nn.ParameterList([r(d, d, sc=d ** -0.5) for _ in range(L)])   # [out, in]; heads slice `out`
        self.K = torch.nn.ParameterList([r(d, d, sc=d ** -0.5) for _ in range(L)])
        self.Vv = torch.nn.ParameterList([r(d, d, sc=d ** -0.5) for _ in range(L)])
        self.O = torch.nn.ParameterList([r(d, d, sc=0.2 * d ** -0.5) for _ in range(L)])
        self.W1 = torch.nn.ParameterList([r(4 * d, d, sc=d ** -0.5) for _ in range(L)])
        self.W2 = torch.nn.ParameterList([r(d, 4 * d, sc=0.2 * (4 * d) ** -0.5) for _ in range(L)])
        self.U = r(V, d, sc=d ** -0.5)
        self.register_buffer("mask", torch.tril(torch.ones(T, T)).bool())

    def forward(self, idx, diag=False):
        B, n = idx.shape; d, dh = self.d, self.d // H
        x = self.emb[idx] + self.pos[:n]
        states, logit_var = [sphere(x)], []
        for l in range(L):
            s = sphere(x)
            q = (s @ self.Q[l].T).view(B, n, H, dh).transpose(1, 2)
            k = (s @ self.K[l].T).view(B, n, H, dh).transpose(1, 2)
            v = (s @ self.Vv[l].T).view(B, n, H, dh).transpose(1, 2)
            att = q @ k.transpose(-1, -2) / math.sqrt(dh)
            if diag:                                   # variance of the logits over the visible keys, per head
                m = self.mask[:n, :n]
                cntk = m.sum(-1).clamp_min(2)
                mu = (att * m).sum(-1) / cntk
                var = (((att - mu[..., None]) ** 2) * m).sum(-1) / (cntk - 1)
                logit_var.append(var[:, :, n // 2:].mean(dim=(0, 2)))
            att = att.masked_fill(~self.mask[:n, :n], float("-inf")).softmax(-1)
            x = x + (att @ v).transpose(1, 2).reshape(B, n, d) @ self.O[l].T
            x = x + F.gelu(sphere(x) @ self.W1[l].T) @ self.W2[l].T
            states.append(sphere(x))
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
            for name, scale, zero_new_rows in (("Q", r ** -0.5, True), ("K", r ** -0.5, False), ("Vv", 1 / r, False)):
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

@torch.no_grad()
def evaluate(net, val, table):
    g = torch.Generator().manual_seed(1234); tot = 0.0
    it = batches(val, g)
    for _ in range(20):
        x, y = next(it)
        lo = net(x) + (table[x] if table is not None else 0)
        tot += F.cross_entropy(lo.view(-1, net.V), y.view(-1)).item()
    return tot / 20

@torch.no_grad()
def diagnostics(net, val):
    g = torch.Generator().manual_seed(99)
    x, _ = next(batches(val, g))
    _, st, lv = net(x, diag=True)
    cos = lambda a, b: (a * b).sum(-1) / net.d
    ang = lambda a, b: torch.acos(cos(a, b).clamp(-1, 1))
    step = [ang(st[l], st[l + 1]).mean().item() for l in range(L)]
    total = ang(st[0], st[-1])
    straight = (sum(ang(st[l], st[l + 1]) for l in range(L)) / total.clamp_min(1e-6)).mean().item()
    pr = []
    for s in st:
        z = s.reshape(-1, net.d); z = z - z.mean(0)
        ev = torch.linalg.eigvalsh(z.T @ z / len(z)).clamp_min(0)
        pr.append((ev.sum() ** 2 / (ev ** 2).sum()).item())
    # reversibility of each head: B = Q_h^T K_h; a = |antisymmetric part|^2 / |B|^2
    # (0 = symmetric kernel = reversible attention chain, 1/2 = random, 1 = pure rotation)
    dh = net.d // H; asym = []
    for l in range(L):
        row = []
        for hh in range(H):
            sl = slice(hh * dh, (hh + 1) * dh)
            Bm = net.Q[l][sl].T @ net.K[l][sl]
            row.append((((Bm - Bm.T) / 2).norm() ** 2 / Bm.norm() ** 2).item())
        asym.append(row)
    return {"asym": asym, "step": step, "straight": straight, "end_to_end": total.mean().item(),
            "beta2": [v.tolist() for v in lv], "pr": pr}

def main():
    mode, seed = sys.argv[1], int(sys.argv[2])
    steps = int(sys.argv[3]) if len(sys.argv) > 3 else 4000
    torch.manual_seed(seed); torch.set_num_threads(3)
    gen = torch.Generator().manual_seed(seed)
    train, val, V = load()
    table = None
    if mode == "bigram":                                # the degree-one statistics, by counting
        C = torch.zeros(V, V); C.index_put_((train[:-1], train[1:]), torch.ones(len(train) - 1), accumulate=True)
        table = torch.log((C + 0.1) / (C.sum(1, keepdim=True) + 0.1 * V))
    wd = 0.0 if mode == "wd0" else 0.1
    budget = steps * cost(D, V)                         # FLOP budget, identical for every mode
    stages = [(D, 1.0)] if mode != "grown" else [(D // 4, 0.10), (D // 2, 0.20), (D, 0.70)]
    net, log, spent, it, t0 = None, [], 0.0, batches(train, gen), time.time()
    out = {"mode": mode, "seed": seed, "steps": steps, "V": V, "budget": budget}
    for d, frac in stages:
        net = Net(V, d, gen) if net is None else grow(net, d, gen)
        if "init" not in out:
            out["init"] = diagnostics(net, val)
        opt = torch.optim.AdamW(net.parameters(), lr=LR, weight_decay=wd, betas=(0.9, 0.98))
        n_stage = int(round(frac * budget / cost(d, V)))
        log.append({"flops": spent / budget, "val": evaluate(net, val, table), "d": d})
        for i in range(n_stage):
            for gp in opt.param_groups: gp["lr"] = LR * min(1.0, (i + 1) / WARM)
            x, y = next(it)
            lo = net(x) + (table[x] if table is not None else 0)
            loss = F.cross_entropy(lo.view(-1, V), y.view(-1))
            opt.zero_grad(set_to_none=True); loss.backward(); opt.step()
            spent += cost(d, V)
            if (i + 1) % max(1, n_stage // 20) == 0:
                log.append({"flops": spent / budget, "val": evaluate(net, val, table), "d": d})
        print(f"{mode} seed {seed} d={d}: {n_stage} steps, val {log[-1]['val']:.4f}, {time.time()-t0:.0f}s", flush=True)
    out["log"] = log; out["final"] = log[-1]["val"]; out["trained"] = diagnostics(net, val)
    out["seconds"] = time.time() - t0
    json.dump(out, open(f"run_{mode}_{seed}.json", "w"))

if __name__ == "__main__":
    main()
