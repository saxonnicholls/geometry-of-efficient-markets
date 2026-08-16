"""make_figures.py — figures for "The Covariance Matrix Is a Chart".

  fig1_counterexample.pdf  identical covariance, different drift (E4)
  fig2_levy.pdf            the calibrated double null (E1 + power benchmark)
  fig3_dimension.pdf       the dimension flow and the century series (E2, E3)
  fig4_swelling.pdf        linear vs geodesic averaging of covariance matrices

Run inside the uniswap-v3 conda env after empirics.py / empirics2.py.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
from matplotlib.patches import FancyArrowPatch
from mpl_toolkits.mplot3d import proj3d

rng = np.random.default_rng(5)
COL = dict(I="#2456d6", III="#c9283d", II="#0e9488", ink="#111827",
           gray="#6b7280", gold="#b48a1f")
rcParams.update({"font.family": "serif", "mathtext.fontset": "cm",
                 "font.size": 11, "axes.linewidth": 0.8,
                 "axes.edgecolor": "#444444", "figure.dpi": 120})

FIG = "figures"
arr1 = np.load("results_arrays.npz", allow_pickle=True)
arr2 = np.load("results_arrays2.npz", allow_pickle=True)


class Arrow3D(FancyArrowPatch):
    def __init__(self, xs, ys, zs, *a, **k):
        super().__init__((0, 0), (0, 0), *a, **k)
        self._v = xs, ys, zs

    def do_3d_projection(self, renderer=None):
        xs, ys, zs = proj3d.proj_transform(*self._v, self.axes.M)
        self.set_positions((xs[0], ys[0]), (xs[1], ys[1]))
        return np.min(zs)


# ================================================================ fig 1
def fig1():
    fig = plt.figure(figsize=(11.0, 4.4))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    th = np.linspace(0, np.pi, 120); ph = np.linspace(0, 2 * np.pi, 240)
    TH, PH = np.meshgrid(th, ph)
    ax.plot_surface(np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH),
                    np.cos(TH), color="#e8ecf3", alpha=0.35, linewidth=0,
                    antialiased=True, rcount=60, ccount=60, zorder=1)
    t0 = np.deg2rad(60)
    tt = np.linspace(0, 2 * np.pi, 200)
    ax.plot(np.sin(t0) * np.cos(tt), np.sin(t0) * np.sin(tt),
            np.full_like(tt, np.cos(t0)), color=COL["III"], lw=2.4, zorder=5)
    ax.plot(np.cos(tt), np.sin(tt), np.zeros_like(tt), color=COL["I"],
            lw=2.4, zorder=5)
    for phi in np.linspace(0, 2 * np.pi, 9)[:-1]:
        p0 = np.array([np.sin(t0) * np.cos(phi), np.sin(t0) * np.sin(phi),
                       np.cos(t0)])
        pole = np.array([-np.cos(t0) * np.cos(phi), -np.cos(t0) * np.sin(phi),
                         np.sin(t0)])
        p1 = p0 + 0.2 * pole; p1 /= np.linalg.norm(p1)
        ax.add_artist(Arrow3D([p0[0], p1[0]], [p0[1], p1[1]], [p0[2], p1[2]],
                              mutation_scale=10, lw=1.3, arrowstyle="-|>",
                              color=COL["III"], zorder=8))
    ax.text(0, 0, 1.28, "market A: latitude", ha="center", fontsize=11,
            color=COL["III"])
    ax.text(1.5, 0.2, -0.4, "market B:\ngreat circle", fontsize=11,
            color=COL["I"])
    ax.set_axis_off(); ax.set_box_aspect((1, 1, 1))
    ax.set_xlim(-1.05, 1.05); ax.set_ylim(-1.05, 1.05); ax.set_zlim(-1.05, 1.05)
    ax.view_init(elev=18, azim=-55)
    ax.set_title("Two markets, one covariance", fontsize=12.5, pad=0)

    ax2 = fig.add_subplot(1, 2, 2)
    drift = [0.2886, 0.0000]
    bars = ax2.bar(["market A\n(latitude)", "market B\n(great circle)"],
                   drift, color=[COL["III"], COL["I"]], width=0.5, zorder=3)
    ax2.axhline(0.5 / np.tan(np.deg2rad(60)), color=COL["ink"], lw=1.4,
                ls="--", zorder=2)
    ax2.text(1.02, 0.5 / np.tan(np.deg2rad(60)) + 0.004,
             r"theory: $\frac{1}{2}\cot 60^\circ = 0.2887$", fontsize=10.5)
    ax2.text(0, 0.2886 + 0.008, "0.2886", ha="center", fontsize=11,
             color=COL["III"])
    ax2.text(1, 0.008, "0.0000", ha="center", fontsize=11, color=COL["I"])
    ax2.text(0.5, 0.150,
             "ambient increment covariance matrices:\n"
             r"max entrywise difference $5.5\times10^{-4}$" "\n"
             "— statistically identical —\n"
             "no covariance estimator can tell A from B",
             ha="center", fontsize=10.5, color="#374151",
             bbox=dict(boxstyle="round,pad=0.5", fc="#f9fafb", ec="#d1d5db"))
    ax2.set_ylabel("predictable drift (per unit time)")
    ax2.set_ylim(0, 0.34)
    ax2.set_title("…and a 29%-of-volatility predictable drift", fontsize=12.5)
    ax2.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(f"{FIG}/fig1_counterexample.pdf", bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


# ================================================================ fig 2
def fig2():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.3),
                                  gridspec_kw={"width_ratios": [1.15, 1]})
    Z = arr1["Zc"]; names = list(arr1["names"])
    v = 3.0
    im = ax.imshow(Z, cmap="RdBu_r", vmin=-v, vmax=v)
    ax.set_xticks(range(len(names))); ax.set_yticks(range(len(names)))
    ax.set_xticklabels(names, rotation=45, ha="right", fontsize=9)
    ax.set_yticklabels(names, fontsize=9)
    cb = fig.colorbar(im, ax=ax, shrink=0.85)
    cb.set_label("lead–lag $Z$-score (Lévy area vs shuffle null)", fontsize=9)
    for s in (-2, 2):
        cb.ax.axhline(s, color=COL["ink"], lw=1.0)
    ax.set_title("US sectors, 24 years daily:\nno pair reaches $2\\sigma$ "
                 "(max $|Z| = 1.89$)", fontsize=11.5)

    labels = ["FX minute\n(91 pairs)", "FX daily\n(91 pairs)",
              "Sectors daily\n(36 pairs)", "rotational OU\n(synthetic truth)"]
    vals = [0.96, 1.94, 1.89, 6.3]
    cols = [COL["gray"], COL["gray"], COL["gray"], COL["II"]]
    bars = ax2.barh(labels, vals, color=cols, height=0.55, zorder=3)
    ax2.axvline(2, color=COL["III"], lw=1.4, ls="--", zorder=2)
    ax2.text(2.05, 3.35, "$2\\sigma$", color=COL["III"], fontsize=11)
    for b, v_ in zip(bars, vals):
        ax2.text(v_ + 0.12, b.get_y() + b.get_height() / 2, f"{v_:.2f}",
                 va="center", fontsize=10)
    ax2.set_xlabel("maximum $|Z|$ across all pairs")
    ax2.set_xlim(0, 7.4)
    ax2.set_title("The instrument fires on real rotation —\n"
                  "and reads zero on real markets", fontsize=11.5)
    ax2.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(f"{FIG}/fig2_levy.pdf", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ================================================================ fig 3
def fig3():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.2),
                                  gridspec_kw={"width_ratios": [1, 1.5]})
    h = arr1["horizons"]; d = arr1["d_flow"]
    ax.plot(h, d, "o-", color=COL["I"], lw=2.0, ms=7, mec="white", zorder=3)
    ax.set_xscale("log")
    ax.set_xticks([1, 5, 21, 63, 126])
    ax.set_xticklabels(["1d", "1w", "1m", "3m", "6m"])
    ax.set_xlabel("aggregation horizon")
    ax.set_ylabel(r"effective dimension $(\mathrm{tr}\,C)^2/\mathrm{tr}\,C^2$")
    ax.set_title("The dimension is a flow, not a number\n"
                 "(FF25 daily, 1926–2026)", fontsize=11.5)
    for hi, di in zip(h, d):
        ax.annotate(f"{di:.2f}", (hi, di), textcoords="offset points",
                    xytext=(0, 9), ha="center", fontsize=9)
    ax.set_ylim(1.25, 1.9)
    ax.spines[["top", "right"]].set_visible(False)

    dates = [np.datetime64(s) for s in arr1["dates3"]]
    deff = arr1["deff3"]
    ax2.plot(dates, deff, color=COL["I"], lw=0.8, zorder=3)
    ax2.axhline(np.median(deff), color=COL["gray"], lw=1.0, ls=":")
    for a, b in (("1929-09", "1932-12"), ("1987-08", "1988-02"),
                 ("2008-06", "2009-06"), ("2011-06", "2012-06"),
                 ("2020-02", "2020-08")):
        ax2.axvspan(np.datetime64(a), np.datetime64(b), color="#fdecee",
                    zorder=1)
    imin = int(np.argmin(deff))
    ax2.plot(dates[imin], deff[imin], "o", color=COL["III"], ms=7,
             mec="white", zorder=5)
    ax2.annotate("century minimum 1.10\nFeb 2012 (risk-on/risk-off era)",
                 xy=(dates[imin], deff[imin]),
                 xytext=(np.datetime64("1978-01"), 1.13), fontsize=10,
                 color=COL["III"],
                 arrowprops=dict(arrowstyle="->", lw=1.0, color=COL["III"]))
    ax2.text(np.datetime64("1930-01"), 2.42, "median 1.53",
             color=COL["gray"], fontsize=9.5)
    ax2.set_ylabel("rolling 1-year effective dimension")
    ax2.set_title("A century of crisis geometry: shocks compress the market "
                  "toward one dimension", fontsize=11.5)
    ax2.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(f"{FIG}/fig3_dimension.pdf", bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


# ================================================================ fig 4
def fig4():
    A = rng.standard_normal((4, 4)); A = A @ A.T + 0.5 * np.eye(4)
    B = rng.standard_normal((4, 4)); B = B @ B.T + 0.5 * np.eye(4)
    w, V = np.linalg.eigh(A)
    Ah = V @ np.diag(np.sqrt(w)) @ V.T
    Ahi = V @ np.diag(1 / np.sqrt(w)) @ V.T
    M = Ahi @ B @ Ahi
    wm, Vm = np.linalg.eigh(M)
    ts = np.linspace(0, 1, 60)
    det_lin, det_geo = [], []
    for t in ts:
        det_lin.append(np.linalg.det((1 - t) * A + t * B))
        G = Ah @ (Vm @ np.diag(wm**t) @ Vm.T) @ Ah
        det_geo.append(np.linalg.det(G))
    fig, ax = plt.subplots(figsize=(8.2, 4.0))
    ax.plot(ts, det_lin, color=COL["III"], lw=2.2,
            label="linear interpolation $(1-t)\\Sigma_0 + t\\Sigma_1$ — swells")
    ax.plot(ts, det_geo, color=COL["I"], lw=2.2,
            label="geodesic interpolation $\\Sigma_0\\,\\#_t\\,\\Sigma_1$ — "
                  "$\\det = \\det\\Sigma_0^{1-t}\\det\\Sigma_1^{t}$")
    ax.set_xlabel("interpolation parameter $t$")
    ax.set_ylabel("determinant (generalised variance)")
    ax.set_title("Even averaging covariance matrices needs geometry:\n"
                 "straight-line shrinkage manufactures variance", fontsize=12)
    ax.legend(frameon=False, fontsize=10, loc="upper center")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(f"{FIG}/fig4_swelling.pdf", bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    import os
    os.makedirs(FIG, exist_ok=True)
    fig1(); print("fig1 done")
    fig2(); print("fig2 done")
    fig3(); print("fig3 done")
    fig4(); print("fig4 done")
