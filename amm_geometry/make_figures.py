"""make_figures.py — figures for "The Geometry of Automated Market Making".

fig1_anatomy   LP value vs HODL (IL shaded) + the sold option strip density
fig2_identity  the headline: V_LP * e^{gamma* t} tracks V_CRP path by path
fig3_inverse   ordinary pool wanders; perfect-inverse pool value is pinned
fig4_budget    LVR/yr = sigma^2/8 with real assets marked (2020-2024 vols)

House style: Computer Modern mathtext, palette I=#2456d6 II=#0e9488 III=#c9283d.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "mathtext.fontset": "cm", "font.family": "serif", "font.size": 10,
    "axes.titlesize": 10.5, "axes.labelsize": 10, "figure.dpi": 150,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.5,
})
BLUE, TEAL, RED = "#2456d6", "#0e9488", "#c9283d"
INK, GOLD = "#22262e", "#b8860b"
OUT = "/Users/Shared/Development/geometry-of-efficient-markets/amm_geometry/figures"
import os; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

# ------------------------------------------------------------- fig1: anatomy
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(8.6, 3.3))
S = np.linspace(0.05, 3.2, 400)
V_lp = 2 * np.sqrt(S)                       # k = 1, S0 = 1
V_hodl = 1 + S
ax.plot(S, V_hodl, color=INK, lw=1.6, label=r"HODL: $1+S$")
ax.plot(S, V_lp, color=BLUE, lw=2.0, label=r"LP: $V(S)=2\sqrt{S}$")
ax.fill_between(S, V_lp, V_hodl, color=RED, alpha=0.13)
ax.annotate("impermanent loss\n(the strip you sold)", xy=(2.45, 3.25),
            ha="center", fontsize=8, color=RED)
ax.axvline(1.0, color="0.75", lw=0.7, ls=":")
ax.set_xlabel(r"price $S$ (entry $S_0=1$)"); ax.set_ylabel("value")
ax.set_title("(a)  the LP position is concave in $S$")
ax.legend(frameon=False, fontsize=8.5, loc="upper left")

K = np.geomspace(0.08, 12, 400)
dens = 1 / (2 * K**1.5)
ax2.plot(K, dens, color=TEAL, lw=2.0)
ax2.fill_between(K[K <= 1], dens[K <= 1], color=BLUE, alpha=0.18)
ax2.fill_between(K[K >= 1], dens[K >= 1], color=TEAL, alpha=0.18)
ax2.set_xscale("log")
ax2.axvline(1.0, color="0.75", lw=0.7, ls=":")
ax2.text(0.32, 1.1, "puts", color=BLUE, fontsize=9, ha="center")
ax2.text(3.2, 0.16, "calls", color=TEAL, fontsize=9, ha="center")
ax2.set_xlabel(r"strike $K$")
ax2.set_ylabel(r"$|V''(K)| = \frac{\sqrt{k}}{2K^{3/2}}$")
ax2.set_title("(b)  what was sold: an option strip at every strike")
fig.tight_layout(); fig.savefig(f"{OUT}/fig1_anatomy.pdf"); plt.close(fig)

# ------------------------------------------------------ fig2: the identity
sigma, w, T, steps = 0.8, 0.5, 3.0, 3 * 365
dt = T / steps
gamma = 0.5 * w * (1 - w) * sigma**2
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(8.6, 3.3))
t = np.linspace(0, T, steps + 1)
# one path, three curves
z = rng.standard_normal(steps)
S_path = np.concatenate([[1.0], np.exp(np.cumsum(-0.5 * sigma**2 * dt + sigma * np.sqrt(dt) * z))])
V_lp = S_path**w                                     # normalized V0 = 1
V_crp = np.empty_like(V_lp); V_crp[0] = 1.0
for i in range(steps):
    V_crp[i + 1] = V_crp[i] * (w * S_path[i + 1] / S_path[i] + (1 - w))
ax.plot(t, V_crp, color=TEAL, lw=1.5, label=r"constant-mix $V_{\rm CRP}$")
ax.plot(t, V_lp, color=BLUE, lw=1.5, label=r"pool $V_{\rm LP}$")
ax.plot(t, V_lp * np.exp(gamma * t), color=RED, lw=1.1, ls="--",
        label=r"$V_{\rm LP}\,e^{\gamma^* t}$")
ax.set_xlabel(r"years"); ax.set_ylabel("value")
ax.set_title(r"(a)  one path, $\sigma=80\%$: the dashed curve is invisible")
ax.legend(frameon=False, fontsize=8.5, loc="upper left")
# fan of gaps
gaps = []
for _ in range(40):
    z = rng.standard_normal(steps)
    Sp = np.concatenate([[1.0], np.exp(np.cumsum(-0.5 * sigma**2 * dt + sigma * np.sqrt(dt) * z))])
    Vl = Sp**w
    Vc = np.empty_like(Vl); Vc[0] = 1.0
    for i in range(steps):
        Vc[i + 1] = Vc[i] * (w * Sp[i + 1] / Sp[i] + (1 - w))
    gaps.append(np.log(Vc) - np.log(Vl))
for g in gaps:
    ax2.plot(t, g, color=BLUE, alpha=0.18, lw=0.7)
ax2.plot(t, gamma * t, color=RED, lw=2.0, label=r"$\gamma^* t=\frac{1}{8}\sigma^2 t$")
ax2.set_xlabel(r"years"); ax2.set_ylabel(r"$\log V_{\rm CRP}-\log V_{\rm LP}$")
ax2.set_title(r"(b)  40 paths: the gap is the deterministic line")
ax2.legend(frameon=False, fontsize=9, loc="upper left")
fig.tight_layout(); fig.savefig(f"{OUT}/fig2_identity.pdf"); plt.close(fig)

# ------------------------------------------------------ fig3: inverse pool
T3, steps3 = 2.0, 2 * 365
dt3 = T3 / steps3
t3 = np.linspace(0, T3, steps3 + 1)
z = rng.standard_normal(steps3)
p = np.concatenate([[1.0], np.exp(np.cumsum(-0.5 * 0.8**2 * dt3 + 0.8 * np.sqrt(dt3) * z))])
c, kp = 1.0, 1.0
V_norm = 2 * np.sqrt(p)                              # token/cash CPMM
V_hodl3 = 1 + p
# perfect inverse pair: pinned
V_inv = np.full_like(p, 2 * np.sqrt(kp * c))
# imperfect inverse: p* = c/p^(1+eps)
eps = 0.06
pstar = c / p**(1 + eps)
V_imp = np.sqrt(kp * pstar / p) * p + np.sqrt(kp * p / pstar) * pstar
fig, ax = plt.subplots(figsize=(7.4, 3.4))
ax.plot(t3, V_hodl3 / 2, color="0.6", lw=1.0, label=r"HODL (token/cash), rescaled")
ax.plot(t3, V_norm / 2, color=BLUE, lw=1.5, label=r"ordinary pool $2\sqrt{kS}$, rescaled")
ax.plot(t3, V_imp / 2, color=GOLD, lw=1.2, ls="--",
        label=r"inverse pair, $6\%$ basis")
ax.plot(t3, V_inv / 2, color=TEAL, lw=2.4,
        label=r"perfect inverse pair: $V\equiv 2\sqrt{kc}$")
ax.set_xlabel("years"); ax.set_ylabel("value (per unit initial)")
ax.set_title(r"the zero-IL pool: pair a token with its exact inverse and the value is pinned")
ax.legend(frameon=False, fontsize=8.5, loc="best")
fig.tight_layout(); fig.savefig(f"{OUT}/fig3_inverse.pdf"); plt.close(fig)

# ------------------------------------------------------ fig4: LVR budgets
import json
with open("/Users/Shared/Development/geometry-of-efficient-markets/amm_geometry/results_amm.json") as f:
    res = json.load(f)
marks = {k.split(" [")[0]: v for k, v in res.items() if "2020-2024" in k}
fig, ax = plt.subplots(figsize=(7.4, 3.6))
sig = np.linspace(0, 1.5, 300)
ax.plot(100 * sig, 100 * sig**2 / 8, color=INK, lw=1.8,
        label=r"LVR budget $=\sigma^2/8$ per year")
colors = {"EUR/USD": TEAL, "ETH/BTC": TEAL, "BTC/USD": BLUE,
          "ETH/USD": BLUE, "SOL/USD": RED, "DOGE/USD": RED}
for name, row in marks.items():
    s, l = row["sigma_ann"], row["lvr_per_year"]
    ax.scatter(100 * s, 100 * l, color=colors.get(name, INK), zorder=5, s=26)
    dy = 1.2 if name not in ("SOL/USD",) else -4.6
    lab = f"{100*l:.2f}%/yr" if l < 0.01 else f"{100*l:.1f}%/yr"
    ax.annotate(f"{name}\n{lab}", (100 * s, 100 * l),
                xytext=(100 * s - 6, 100 * l + dy), fontsize=7.8,
                ha="right" if name != "EUR/USD" else "left",
                color=colors.get(name, INK))
ax.set_xlabel(r"annualized volatility of the pool's relative price  $\sigma$  (%)")
ax.set_ylabel("LVR, % of pool value per year")
ax.set_title("what the curvature costs: realized 2020–2024 volatilities on the LVR parabola")
ax.legend(frameon=False, fontsize=9, loc="upper left")
fig.tight_layout(); fig.savefig(f"{OUT}/fig4_budget.pdf"); plt.close(fig)

print("figures written to", OUT)
