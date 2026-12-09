"""make_figures.py -- the six figures of "Intelligence as a Forest of Minimal
Surfaces". Reads results_search.json and run_*.json; everything else is
computed here. Dependencies: numpy, scipy, matplotlib."""
import glob, json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import special

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "legend.frameon": False, "figure.dpi": 150})
INK, C1, C2, C3 = "#374151", "#2563eb", "#dc2626", "#059669"
phi = lambda t: np.exp(-t * t / 2) / np.sqrt(2 * np.pi)
def p(d, t):
    lc = special.gammaln(d / 2) - special.gammaln((d - 1) / 2) - 0.5 * np.log(np.pi * d)
    out = np.zeros_like(t); m = np.abs(t) < np.sqrt(d)
    out[m] = np.exp(lc + 0.5 * (d - 3) * np.log1p(-t[m] ** 2 / d)); return out

# ------------------------------------------------------------------ figure 1
fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.0))
t = np.linspace(-3.5, 3.5, 701)
for d, c in ((5, C2), (20, C3), (784, C1)):
    ax[0].plot(t, p(d, t), color=c, lw=1.2, label=f"$d={d}$")
ax[0].plot(t, phi(t), color=INK, lw=0.8, ls="--", label="Gaussian")
ax[0].set_xlabel("height $t$"); ax[0].set_title("Height density on $S^{d-1}(\\sqrt{d})$"); ax[0].legend()
he4 = t ** 4 - 6 * t ** 2 + 3
for d, c in ((50, C2), (200, C3), (784, C1)):
    ax[1].plot(t, d * (p(d, t) - phi(t)), color=c, lw=1.2, label=f"$d={d}$")
ax[1].plot(t, -he4 * phi(t) / 4, color=INK, lw=0.8, ls="--", label="$-\\mathrm{He}_4\\varphi/4$")
ax[1].set_xlabel("height $t$"); ax[1].set_title("$d\\,(p_d-\\varphi)$: the one correction"); ax[1].legend()
ks = np.arange(0, 22)
for b, c in ((1.0, C1), (2.0, C3), (3.0, C2)):
    pois = np.exp(-b * b + 2 * ks * np.log(b) - special.gammaln(ks + 1))
    ax[2].plot(ks, pois, "o-", color=c, ms=3, lw=1, label=f"$\\beta={b:g}$")
ax[2].set_xlabel("polynomial degree $k$"); ax[2].set_title("Degree spectrum of $e^{\\beta u}$: Poisson($\\beta^2$)")
ax[2].legend()
fig.tight_layout(); fig.savefig("figures/fig1_toolkit.pdf"); fig.savefig("figures/fig1_toolkit.png", dpi=200); plt.close(fig)

# ------------------------------------------------------------------ figure 2
def attn_shift(pts, x, beta):
    lw = beta * (pts @ x); w = np.exp(lw - lw.max())
    dlt = (w[:, None] * pts).sum(0) / w.sum() - x
    return np.linalg.norm(dlt - (dlt @ x) * x)
beta = 600.0
uu, vv = np.meshgrid(np.linspace(0, 2 * np.pi, 500, endpoint=False), np.linspace(0, 2 * np.pi, 500, endpoint=False))
H, mv = [], []
for a in np.linspace(0.35, 0.93, 16):
    b = np.sqrt(1 - a * a)
    pts = np.stack([a * np.cos(uu), a * np.sin(uu), b * np.cos(vv), b * np.sin(vv)], -1).reshape(-1, 4)
    H.append(b / a - a / b); mv.append(2 * beta * attn_shift(pts, pts[0], beta))
th = np.linspace(0, 2 * np.pi, 20000, endpoint=False)
Hc, mc = [], []
for h in np.linspace(0, 0.85, 12):
    r = np.sqrt(1 - h * h)
    pts = np.stack([r * np.cos(th), r * np.sin(th), np.full_like(th, h)], 1)
    Hc.append(h / r); mc.append(2 * beta * attn_shift(pts, pts[0], beta))
fig, ax = plt.subplots(1, 2, figsize=(7.4, 3.1))
ax[0].plot([0, 2.6], [0, 2.6], color=INK, lw=0.8, ls="--")
ax[0].plot(np.abs(H), mv, "o", color=C1, ms=4, label="tori in $S^3$")
ax[0].plot(Hc, mc, "s", color=C2, ms=4, label="latitude circles in $S^2$")
ax[0].set_xlabel("mean curvature $|H|$ of the surface in the sphere")
ax[0].set_ylabel("$2\\beta\\times$ normal displacement")
ax[0].set_title("Self-attention is mean curvature flow"); ax[0].legend()
aa = np.linspace(0.35, 0.93, 16)
ax[1].plot(aa, mv, "o-", color=C1, ms=3, lw=1)
ax[1].axvline(2 ** -0.5, color=INK, lw=0.8, ls="--"); ax[1].text(0.715, 1.6, "Clifford torus\n(minimal: fixed)", fontsize=8)
ax[1].set_xlabel("torus radius $a$  ($b=\\sqrt{1-a^2}$)"); ax[1].set_ylabel("$2\\beta\\times$ displacement")
ax[1].set_title("The only torus attention leaves alone")
fig.tight_layout(); fig.savefig("figures/fig2_mcf.pdf"); fig.savefig("figures/fig2_mcf.png", dpi=200); plt.close(fig)

# ------------------------------------------------------------------ figure 3
R = json.load(open("results_search.json"))
dims = np.array(R["dims"], float)
fig, ax = plt.subplots(1, 2, figsize=(7.4, 3.1))
for key, c, lab, ex in (("medA", C2, "SGD from the equator", R["expA"]), ("medB", C1, "one Stokes integral, then SGD", R["expB"])):
    y = np.array(R[key]); ax[0].loglog(dims, y, "o", color=c, ms=4, label=f"{lab}: $d^{{{ex:.2f}}}$")
    co = np.polyfit(np.log(dims), np.log(y), 1); ax[0].loglog(dims, np.exp(np.polyval(co, np.log(dims))), color=c, lw=0.9)
for d in R["dims"]:
    s = [v for v in R["A"][str(d)]["steps"] if v > 0]
    ax[0].loglog([d] * len(s), s, ".", color=C2, ms=2, alpha=0.4)
ax[0].set_xlabel("dimension $d$"); ax[0].set_ylabel("samples to reach overlap 0.8"); ax[0].legend(fontsize=8)
ax[0].set_title("The search tax")
ax[1].semilogx(dims, np.array(R["medA"]) / np.array(R["medB"]), "o-", color=INK, ms=4, lw=1)
ax[1].set_xlabel("dimension $d$"); ax[1].set_ylabel("samples saved (ratio)"); ax[1].set_title("What integration saves")
fig.tight_layout(); fig.savefig("figures/fig3_search.pdf"); fig.savefig("figures/fig3_search.png", dpi=200); plt.close(fig)

# ------------------------------------------------------------------ figure 4
runs = [json.load(open(f)) for f in sorted(glob.glob("run_*.json"))]
by = lambda m: [r for r in runs if r["mode"] == m]
fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.1))
grid = np.linspace(0.02, 1.0, 50)
for m, c, lab in (("base", INK, "full width from step 0"), ("grown", C1, "coarse-to-fine width"), ("bigram", C3, "bigram table added")):
    cur = []
    for r in by(m):
        f = np.array([e["flops"] for e in r["log"]]); v = np.array([e["val"] for e in r["log"]])
        cur.append(np.interp(grid, f, v))
    if cur:
        cur = np.array(cur); ax[0].plot(grid, cur.mean(0), color=c, lw=1.2, label=lab)
        ax[0].fill_between(grid, cur.min(0), cur.max(0), color=c, alpha=0.15, lw=0)
ax[0].set_ylim(1.2, 2.6); ax[0].set_xlabel("fraction of the FLOP budget"); ax[0].set_ylabel("validation loss (nats/char)")
ax[0].set_title("Same budget, three schedules"); ax[0].legend(fontsize=8)
Lr = np.arange(1, 5)
b0 = by("base")
if b0:
    ini = np.mean([r["init"]["step"] for r in b0], 0); trn = np.mean([r["trained"]["step"] for r in b0], 0)
    ax[1].plot(Lr, ini, "o--", color=INK, ms=4, lw=1, label="initialisation")
    ax[1].plot(Lr, trn, "o-", color=C1, ms=4, lw=1.2, label="trained, weight decay 0.1")
    w0 = by("wd0")
    if w0: ax[1].plot(Lr, w0[0]["trained"]["step"], "s-", color=C2, ms=4, lw=1, label="trained, no weight decay")
    ax[1].set_xticks(Lr); ax[1].set_xlabel("block"); ax[1].set_ylabel("geodesic step (radians)")
    ax[1].set_title("Work per block"); ax[1].legend(fontsize=8)
    bi = np.concatenate([np.ravel(r["init"]["beta2"]) for r in b0]); bt = np.concatenate([np.ravel(r["trained"]["beta2"]) for r in b0])
    ai = np.concatenate([np.ravel(r["init"]["asym"]) for r in b0]); at = np.concatenate([np.ravel(r["trained"]["asym"]) for r in b0])
    ax[2].scatter(bi, ai, s=12, color=INK, alpha=0.5, label="initialisation")
    ax[2].scatter(bt, at, s=12, color=C1, alpha=0.8, label="trained")
    ax[2].set_xscale("log"); ax[2].set_xlabel("$\\beta^2$ = logit variance = mean degree")
    ax[2].set_ylabel("antisymmetric share of $Q^{\\top}K$"); ax[2].set_title("Each head: degree and arrow of time")
    ax[2].axhline(0.5, color=INK, lw=0.6, ls=":"); ax[2].legend(fontsize=8)
fig.tight_layout(); fig.savefig("figures/fig4_transformer.pdf"); fig.savefig("figures/fig4_transformer.png", dpi=200); plt.close(fig)
# ------------------------------------------------------------------ figure 5
mean = lambda m, key, where="trained": np.mean([r[where][key] for r in by(m)], 0)
fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.1))
if by("tied") and by("masked") and by("kin0"):
    ax[0].plot(Lr, mean("kin0", "step"), "o-", color=INK, ms=4, lw=1.2, label="four separate blocks (causal)")
    ax[0].plot(Lr, mean("tied", "step"), "o-", color=C1, ms=4, lw=1.2, label="one block, iterated")
    ax[0].plot(np.arange(4, 9), np.r_[mean("tied", "step")[-1], mean("tied", "beyond")], "o--", color=C1, ms=3, lw=0.9)
    ax[0].plot(Lr, mean("masked", "step"), "s-", color=C3, ms=4, lw=1.2, label="no direction (separate blocks)")
    ax[0].set_yscale("log"); ax[0].set_xticks(range(1, 9)); ax[0].set_xlabel("application of a block")
    ax[0].set_ylabel("geodesic step (radians)"); ax[0].set_title("Approach to a fixed point"); ax[0].legend(fontsize=7.5)
    for lam, off in (("0", (-4, 8)), ("0.01", (-22, 8)), ("0.1", (6, 2)), ("1", (8, -3))):
        rr = by("kin" + lam)
        xs = np.mean([r["trained"]["straight"] for r in rr]); ys = np.mean([r["final"] for r in rr])
        ax[1].plot(xs, ys, "o", color=C2, ms=5)
        ax[1].annotate("$\\lambda=%s$" % lam, (xs, ys), textcoords="offset points", xytext=off, fontsize=8)
    ax[1].set_xlim(1.0, 2.2); ax[1].set_ylim(1.48, 1.72); ax[1].axvline(1.0, color=INK, lw=0.6, ls=":")
    ax[1].set_xlabel("path length / end-to-end distance  (1 = great circle)")
    ax[1].set_ylabel("validation loss (nats/char)"); ax[1].set_title("The price of a straighter path")
    f0 = np.array([r["init"]["flux"] for r in by("masked")]); f1 = np.array([r["trained"]["flux"] for r in by("masked")])
    for k in range(len(f0)):
        ax[2].plot(Lr, f0[k], "o--", color=INK, ms=4, lw=1, label="initialisation" if k == 0 else None)
        ax[2].plot(Lr, f1[k], "s-", color=C3, ms=4, lw=1.2, label="trained" if k == 0 else None)
    ax[2].set_ylim(0, 0.3); ax[2].set_xticks(Lr); ax[2].set_xlabel("block")
    ax[2].set_ylabel("antisymmetric share of the flux $\\pi_iA_{ij}$")
    ax[2].set_title("Detailed balance, no direction"); ax[2].legend(fontsize=8)
fig.tight_layout(); fig.savefig("figures/fig5_fixed_point.pdf"); fig.savefig("figures/fig5_fixed_point.png", dpi=200); plt.close(fig)
# ------------------------------------------------------------------ figure 6
ld = lambda pat: [json.load(open(f)) for f in sorted(glob.glob(pat))]
full, j20, j48 = ld("run_rg+K8_?.json"), ld("run_rg+K8+jfb_?.json"), ld("run_rg+K8+jfb@4800_?.json")
fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.1))
if full and j48:
    for rs, c, lab in ((full, INK, "full backward"), (j48, C1, "one-application backward")):
        st = np.mean([r["trained"]["step"] for r in rs], 0); bd = np.mean([r["trained"]["beyond"] for r in rs], 0)
        ax[0].plot(range(1, 9), st, "o-", color=c, ms=4, lw=1.2, label=lab)
        ax[0].plot(range(8, 17), np.r_[st[-1], bd], "o--", color=c, ms=3, lw=0.9)
    ax[0].set_yscale("log"); ax[0].set_xticks(range(2, 17, 2)); ax[0].set_xlabel("application of the step"); ax[0].set_ylabel("geodesic step (radians)")
    ax[0].set_title("With the rescaling: a fixed point"); ax[0].legend(fontsize=8)
    def arith(rs, units):
        g = np.linspace(0.05, 1, 60) * units
        return g, np.mean([np.interp(g, [e["flops"] * units for e in r["log"]], [e["val"] for e in r["log"]]) for r in rs], 0)
    for rs, units, c, lab in ((b0, 24000, C3, "four separate blocks"), (full, 48000, INK, "$K=8$, full backward"),
                              (j48, 48000, C1, "$K=8$, one-application backward")):
        g, v = arith(rs, units); ax[1].plot(g / 1000, v, color=c, lw=1.3, label=lab)
    ax[1].set_ylim(1.45, 2.6); ax[1].set_xlabel("arithmetic (thousands of block-forward units)")
    ax[1].set_ylabel("validation loss (nats/char)"); ax[1].set_title("Causal task: loss against arithmetic"); ax[1].legend(fontsize=7.5, loc="upper right")
    Ks, ls = [], []
    for K, stp in ((2, 6000), (3, 4800), (4, 4000), (6, 3000)):
        rs = ld(f"run_rg+K{K}+jfb@{stp}_?.json")
        if rs: Ks.append(K); ls.append(np.mean([r["final"] for r in rs]))
    Ks.append(8); ls.append(np.mean([np.interp(0.5, [e["flops"] for e in r["log"]], [e["val"] for e in r["log"]]) for r in j48]))
    ax[2].plot(Ks, ls, "o-", color=C1, ms=5, lw=1.2, label="one block, one-application backward")
    ax[2].axhline(np.mean([r["final"] for r in b0]), color=C3, lw=1.2, label="four separate blocks")
    ax[2].set_ylim(1.45, 1.85); ax[2].set_xticks(Ks); ax[2].set_xlabel("applications $K$")
    ax[2].set_ylabel("validation loss (nats/char)"); ax[2].set_title("Same arithmetic (24,000 units)"); ax[2].legend(fontsize=8)
fig.tight_layout(); fig.savefig("figures/fig6_rg_step.pdf"); fig.savefig("figures/fig6_rg_step.png", dpi=200); plt.close(fig)
print("figures written")
