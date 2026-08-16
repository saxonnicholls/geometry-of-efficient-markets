"""make_figures.py — figures for "There Are Only Three Efficient Markets".

Produces (in figures/):
  fig1_three_types.png   hero: ambient octant + the three canonical types
  fig2_drift.pdf         efficiency = minimality: predictable drift of non-minimal markets
  fig4_gauss_gap.pdf     the Gauss line K = 1 - |A|^2/2 and Simons' forbidden gap
  fig5_jacobi.pdf        Jacobi spectra: index 1 vs index 5 (vs >= 6)
  fig6_dynamics.pdf      geodesic deviation: sin t / t / sinh t
  fig7_area.pdf          the area hierarchy 4*pi < 2*pi^2 < everything else

Run inside the uniswap-v3 conda env (numpy + matplotlib).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
from matplotlib.colors import LightSource, LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch
from mpl_toolkits.mplot3d import proj3d

rng = np.random.default_rng(7)

COL = dict(I="#2456d6", II="#0e9488", III="#c9283d",
           gray="#6b7280", light="#9aa2ae", ink="#111827", gold="#b48a1f")

rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 11,
    "axes.linewidth": 0.8,
    "axes.edgecolor": "#444444",
    "figure.dpi": 120,
})

FIGDIR = "figures"


class Arrow3D(FancyArrowPatch):
    def __init__(self, xs, ys, zs, *args, **kwargs):
        super().__init__((0, 0), (0, 0), *args, **kwargs)
        self._verts3d = xs, ys, zs

    def do_3d_projection(self, renderer=None):
        xs3d, ys3d, zs3d = self._verts3d
        xs, ys, zs = proj3d.proj_transform(xs3d, ys3d, zs3d, self.axes.M)
        self.set_positions((xs[0], ys[0]), (xs[1], ys[1]))
        return np.min(zs)


def style3d(ax, lim=1.05):
    ax.set_axis_off()
    ax.set_box_aspect((1, 1, 1))
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(-lim, lim)


def sphere_mesh(n=120):
    th = np.linspace(0, np.pi, n)
    ph = np.linspace(0, 2 * np.pi, 2 * n)
    TH, PH = np.meshgrid(th, ph)
    return np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)


# ==================================================================== fig 1
def fig1():
    fig = plt.figure(figsize=(11.4, 10.2))

    # ---------------- (a) ambient octant with simplex grid --------------
    ax = fig.add_subplot(2, 2, 1, projection="3d")
    n = 100
    th = np.linspace(0, np.pi / 2, n); ph = np.linspace(0, np.pi / 2, n)
    TH, PH = np.meshgrid(th, ph)
    Xo, Yo, Zo = np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)
    ls = LightSource(azdeg=225, altdeg=40)
    ax.plot_surface(Xo, Yo, Zo, color="#dfe5ee", alpha=0.55, linewidth=0,
                    antialiased=True, rcount=60, ccount=60, shade=True,
                    lightsource=ls, zorder=1)
    # images of the barycentric grid under b -> sqrt(b)
    for c in np.arange(0.15, 0.9, 0.15):
        s = np.linspace(0, 1, 140)
        for perm in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            b = np.zeros((140, 3))
            b[:, perm[0]] = c
            b[:, perm[1]] = s * (1 - c)
            b[:, perm[2]] = (1 - s) * (1 - c)
            q = np.sqrt(b)
            ax.plot(q[:, 0], q[:, 1], q[:, 2], color="#a9b4c4", lw=0.6,
                    alpha=0.9, zorder=3)
    # boundary arcs
    t = np.linspace(0, np.pi / 2, 100)
    for arc in ((np.cos(t), np.sin(t), 0 * t), (0 * t, np.cos(t), np.sin(t)),
                (np.sin(t), 0 * t, np.cos(t))):
        ax.plot(*arc, color="#5c6470", lw=1.6, zorder=4)
    bstar = np.ones(3) / np.sqrt(3)
    ax.scatter(*bstar, color=COL["ink"], s=28, zorder=6)
    ax.text(bstar[0] + 0.04, bstar[1] + 0.02, bstar[2] + 0.10,
            r"$\sqrt{b^{*}}$", fontsize=12, zorder=6)
    for v, lab in ((np.array([1, 0, 0]), "$e_1$"), (np.array([0, 1, 0]), "$e_2$"),
                   (np.array([0, 0, 1]), "$e_3$")):
        ax.text(*(v * 1.13), lab, fontsize=12, ha="center")
    style3d(ax, 1.02)
    ax.view_init(elev=24, azim=38)
    ax.set_title("The arena: portfolios on the sphere\n"
                 r"$b \mapsto \sqrt{b}\,$: the simplex becomes the octant $S^{d-1}_{+}$",
                 fontsize=11.5, pad=2)

    # ---------------- (b) Type I: great circle + Jacobi diffusion --------
    ax = fig.add_subplot(2, 2, 2, projection="3d")
    XS, YS, ZS = sphere_mesh()
    ax.plot_surface(XS, YS, ZS, color="#e8ecf3", alpha=0.35, linewidth=0,
                    antialiased=True, rcount=60, ccount=60, zorder=1)
    # tilted great circle
    A = np.array([1.0, 0.0, 0.0])
    Bv = np.array([0.0, np.cos(np.deg2rad(28)), np.sin(np.deg2rad(28))])
    tt = np.linspace(0, 2 * np.pi, 300)
    C = np.outer(np.cos(tt), A) + np.outer(np.sin(tt), Bv)
    ax.plot(C[:, 0], C[:, 1], C[:, 2], color=COL["I"], lw=2.6, zorder=5)
    # mean-reverting (Jacobi/WF-like) diffusion along the circle, drawn as a
    # visible ribbon slightly off the surface so it reads against the circle
    T, dt, kappa, sig = 3000, 4e-4, 2.6, 0.9
    thp = np.zeros(T); thp[0] = 0.8
    for i in range(1, T):
        thp[i] = thp[i - 1] - kappa * thp[i - 1] * dt * 4 + \
            sig * np.sqrt(dt * 4) * rng.standard_normal()
    wob = 1.03 + 0.035 * np.sin(np.linspace(0, 40 * np.pi, T))
    P = (np.outer(np.cos(thp), A) + np.outer(np.sin(thp), Bv)) * wob[:, None]
    ax.plot(P[:, 0], P[:, 1], P[:, 2], color="#d97706", lw=1.0, alpha=0.95,
            zorder=6)
    bpt = np.cos(0.0) * A + np.sin(0.0) * Bv
    ax.scatter(*bpt, color=COL["ink"], s=30, zorder=7)
    ax.text(bpt[0] * 1.16, bpt[1] * 1.16 - 0.05, bpt[2] * 1.16 + 0.03,
            r"$b^{*}$", fontsize=12)
    style3d(ax)
    ax.view_init(elev=20, azim=-62)
    ax.set_title("Type I — spherical (CAPM)\n"
                 r"$K\equiv +1$, $\chi=2$ · one factor · recurrent Jacobi diffusion",
                 fontsize=11.5, pad=2, color=COL["I"])

    # ---------------- (c) Type II: Clifford torus (stereographic) --------
    ax = fig.add_subplot(2, 2, 3, projection="3d")
    u = np.linspace(0, 2 * np.pi, 240)
    v = np.linspace(0, 2 * np.pi, 240)
    U, V = np.meshgrid(u, v)
    X4 = np.stack([np.cos(U), np.sin(U), np.cos(V), np.sin(V)]) / np.sqrt(2)
    denom = 1 - X4[3]
    Xt, Yt, Zt = X4[0] / denom, X4[1] / denom, X4[2] / denom
    ls = LightSource(azdeg=210, altdeg=55)
    rgb = ls.shade(Zt, cmap=plt.get_cmap("bone_r"), vert_exag=0.6,
                   blend_mode="soft", vmin=Zt.min() * 2.2, vmax=Zt.max() * 1.6)
    ax.plot_surface(Xt, Yt, Zt, facecolors=rgb, alpha=0.42, linewidth=0,
                    antialiased=True, rcount=100, ccount=100, zorder=1)
    # the two generating circles
    for const, colr in ((0.0, COL["II"]), (np.pi / 2, "#0b6e66")):
        cu = np.stack([np.cos(u), np.sin(u), np.full_like(u, np.cos(const)),
                       np.full_like(u, np.sin(const))]) / np.sqrt(2)
        d1 = 1 - cu[3]
        ax.plot(cu[0] / d1, cu[1] / d1, cu[2] / d1, color=colr, lw=2.4, zorder=5)
        cv = np.stack([np.full_like(u, np.cos(const)),
                       np.full_like(u, np.sin(const)),
                       np.cos(u), np.sin(u)]) / np.sqrt(2)
        d2 = 1 - cv[3]
        ax.plot(cv[0] / d2, cv[1] / d2, cv[2] / d2, color=colr, lw=2.4,
                ls="--", zorder=5)
        break
    # quasi-periodic geodesic winding (golden slope)
    tg = np.linspace(0, 24 * np.pi, 9000)
    gu, gv = tg, tg * (np.sqrt(5) - 1) / 2
    G4 = np.stack([np.cos(gu), np.sin(gu), np.cos(gv), np.sin(gv)]) / np.sqrt(2)
    dg = 1 - G4[3]
    ax.plot(G4[0] / dg, G4[1] / dg, G4[2] / dg, color=COL["gold"], lw=0.45,
            alpha=0.75, zorder=4)
    style3d(ax, 2.35)
    ax.view_init(elev=32, azim=-55)
    ax.set_title("Type II — flat (two-sector rotation)\n"
                 r"$K\equiv 0$, $\chi=0$ · Clifford torus · quasi-periodic winding",
                 fontsize=11.5, pad=2, color=COL["II"])

    # ---------------- (d) Type III: hyperbolic patch + diverging geodesics
    ax = fig.add_subplot(2, 2, 4, projection="3d")
    a = 0.85
    r = np.linspace(0, 1.25, 90); tha = np.linspace(0, 2 * np.pi, 180)
    R, THa = np.meshgrid(r, tha)
    Xs, Ys = R * np.cos(THa), R * np.sin(THa)
    Zs = a * (Xs**2 - Ys**2)
    Kfield = -4 * a * a / (1 + (2 * a * Xs)**2 + (2 * a * Ys)**2)**2
    cmap3 = LinearSegmentedColormap.from_list(
        "hyp", ["#f6d7db", "#e9a9b1", "#c9283d"])
    Kn = (Kfield - Kfield.min()) / (Kfield.max() - Kfield.min())
    ax.plot_surface(Xs, Ys, Zs, facecolors=cmap3(1 - Kn), alpha=0.5,
                    linewidth=0, antialiased=True, rcount=80, ccount=80,
                    zorder=1)

    def geodesic(theta0, tmax=2.2, h=2e-3):
        x = np.zeros(2); vdir = np.array([np.cos(theta0), np.sin(theta0)]) * 1.0
        pts = [x.copy()]
        def acc(x_, v_):
            fx, fy = 2 * a * x_[0], -2 * a * x_[1]
            fxx, fyy, fxy = 2 * a, -2 * a, 0.0
            w = 1 + fx * fx + fy * fy
            q = (fxx * v_[0]**2 + 2 * fxy * v_[0] * v_[1] + fyy * v_[1]**2) / w
            return -np.array([fx, fy]) * q
        v = vdir.copy()
        t = 0.0
        while t < tmax and np.hypot(*x) < 1.22:
            k1x, k1v = v, acc(x, v)
            k2x, k2v = v + h / 2 * k1v, acc(x + h / 2 * k1x, v + h / 2 * k1v)
            k3x, k3v = v + h / 2 * k2v, acc(x + h / 2 * k2x, v + h / 2 * k2v)
            k4x, k4v = v + h * k3v, acc(x + h * k3x, v + h * k3v)
            x = x + h / 6 * (k1x + 2 * k2x + 2 * k3x + k4x)
            v = v + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
            pts.append(x.copy()); t += h
        return np.array(pts)

    for base in (np.deg2rad(28.0), np.deg2rad(28.0) + np.pi):
        for dth in np.linspace(-0.26, 0.26, 7):
            g = geodesic(base + dth)
            zg = a * (g[:, 0]**2 - g[:, 1]**2) + 0.012
            ax.plot(g[:, 0], g[:, 1], zg, color="#7a1020", lw=1.15, alpha=0.95,
                    zorder=6)
    ax.scatter([0], [0], [0.012], color=COL["ink"], s=25, zorder=7)
    style3d(ax, 1.15)
    ax.view_init(elev=28, azim=-50)
    ax.set_title("Type III — hyperbolic (chaotic)\n"
                 r"$K<0$ on average, $\chi\leq -2$ · nearby paths diverge exponentially",
                 fontsize=11.5, pad=2, color=COL["III"])

    fig.suptitle("The three efficient markets", fontsize=17, y=0.995)
    fig.text(0.5, 0.962,
             r"Every closed efficient market surface is spherical, flat, or hyperbolic"
             r" — there is no fourth type.",
             ha="center", fontsize=11.5, color="#374151")
    fig.subplots_adjust(left=0.0, right=1.0, bottom=0.0, top=0.88,
                        wspace=0.0, hspace=0.06)
    fig.savefig(f"{FIGDIR}/fig1_three_types.png", dpi=300,
                bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ==================================================================== fig 2
def fig2():
    fig = plt.figure(figsize=(11.0, 4.5))

    # left: sphere with latitude (drift arrows) and equator (no drift)
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    XS, YS, ZS = sphere_mesh()
    ax.plot_surface(XS, YS, ZS, color="#e8ecf3", alpha=0.35, linewidth=0,
                    antialiased=True, rcount=60, ccount=60, zorder=1)
    t0 = np.deg2rad(52)
    tt = np.linspace(0, 2 * np.pi, 200)
    lat = np.stack([np.sin(t0) * np.cos(tt), np.sin(t0) * np.sin(tt),
                    np.full_like(tt, np.cos(t0))])
    ax.plot(*lat, color=COL["III"], lw=2.4, zorder=5)
    eq = np.stack([np.cos(tt), np.sin(tt), np.zeros_like(tt)])
    ax.plot(*eq, color=COL["I"], lw=2.4, zorder=5)
    # poleward drift arrows on the latitude
    for phi in np.linspace(0, 2 * np.pi, 9)[:-1]:
        p0 = np.array([np.sin(t0) * np.cos(phi), np.sin(t0) * np.sin(phi),
                       np.cos(t0)])
        pole = np.array([-np.cos(t0) * np.cos(phi), -np.cos(t0) * np.sin(phi),
                         np.sin(t0)])
        p1 = p0 + 0.22 * pole
        p1 /= np.linalg.norm(p1)
        arr = Arrow3D([p0[0], p1[0]], [p0[1], p1[1]], [p0[2], p1[2]],
                      mutation_scale=11, lw=1.4, arrowstyle="-|>",
                      color=COL["III"], zorder=8)
        ax.add_artist(arr)
    ax.text(0, 0, 1.24, "predictable drift\n" +
            r"$\frac{1}{2}\cot\theta_0$ toward the pole", ha="center",
            fontsize=10.5, color=COL["III"])
    ax.text(1.28, 0.4, -0.24, "great circle:\nzero drift\n(minimal = efficient)",
            fontsize=10.5, color=COL["I"])
    style3d(ax, 1.12)
    ax.view_init(elev=18, azim=-55)
    ax.set_title("A curved market leaks its future direction",
                 fontsize=12, pad=0)

    # right: MC drift magnitude vs theory
    ax2 = fig.add_subplot(1, 2, 2)
    thetas = np.deg2rad(np.array([35, 45, 55, 65, 75, 85, 90]))
    dt, N = 1e-4, 400_000
    mc = []
    for t0_ in thetas:
        phi = rng.uniform(0, 2 * np.pi, N)
        dphi = rng.standard_normal(N) * np.sqrt(dt) / np.sin(t0_)
        phi1 = phi + dphi
        P0 = np.stack([np.sin(t0_) * np.cos(phi), np.sin(t0_) * np.sin(phi),
                       np.full(N, np.cos(t0_))], axis=1)
        P1 = np.stack([np.sin(t0_) * np.cos(phi1), np.sin(t0_) * np.sin(phi1),
                       np.full(N, np.cos(t0_))], axis=1)
        pole = np.stack([-np.cos(t0_) * np.cos(phi), -np.cos(t0_) * np.sin(phi),
                         np.full(N, np.sin(t0_))], axis=1)
        mc.append(np.mean(np.sum((P1 - P0) * pole, axis=1)) / dt)
    grid = np.deg2rad(np.linspace(32, 90, 300))
    ax2.plot(np.rad2deg(grid), 0.5 / np.tan(grid), color=COL["ink"], lw=1.8,
             label=r"theory: $\ \frac{1}{2}\,\kappa_g = \frac{1}{2}\cot\theta_0$")
    ax2.plot(np.rad2deg(thetas), mc, "o", ms=7, color=COL["III"],
             mec="white", mew=0.8, label="simulated Brownian portfolio drift")
    ax2.axvline(90, color=COL["I"], lw=1.4, ls=":")
    ax2.annotate("minimal market:\ndrift $=0$, nothing to front-run",
                 xy=(90, 0.02), xytext=(64, 0.26), fontsize=10.5,
                 color=COL["I"],
                 arrowprops=dict(arrowstyle="->", color=COL["I"], lw=1.2))
    ax2.set_xlabel(r"latitude polar angle $\theta_0$ (degrees)")
    ax2.set_ylabel("predictable drift (per unit time)")
    ax2.set_title("The drift is exactly half the curvature", fontsize=12)
    ax2.legend(frameon=False, fontsize=10)
    ax2.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(f"{FIGDIR}/fig2_drift.pdf", bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


# ==================================================================== fig 4
def fig4():
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    A2 = np.linspace(0, 4.2, 400)
    K = 1 - A2 / 2
    ax.plot(A2, K, color=COL["ink"], lw=2.0, zorder=3)
    # Simons' gap (0,2) forbidden for closed minimal surfaces in S^3
    ax.axvspan(0.0, 2.0, color="#f3f4f6", zorder=0)
    ax.fill_between(A2, K, -1.4, where=(A2 > 2), color="#fdecee", zorder=0)
    ax.axhline(0, color="#9aa2ae", lw=0.8)
    ax.plot([0], [1], "o", ms=13, color=COL["I"], mec="white", mew=1.4, zorder=5)
    ax.plot([2], [0], "o", ms=13, color=COL["II"], mec="white", mew=1.4, zorder=5)
    ax.plot([4 / 3], [1 / 3], "o", ms=9, mfc="white", mec=COL["I"], mew=1.6,
            zorder=5)
    ax.annotate("Type I — equator\n$|A|^2\\equiv 0$, $K\\equiv +1$",
                xy=(0, 1), xytext=(0.28, 1.22), fontsize=11, color=COL["I"])
    ax.annotate("Veronese ($d\\geq 5$)\n$|A|^2\\equiv \\frac{4}{3}$, $K\\equiv\\frac{1}{3}$",
                xy=(4 / 3, 1 / 3), xytext=(0.68, 0.06), fontsize=9.5,
                color="#4c5566",
                arrowprops=dict(arrowstyle="->", lw=0.9, color="#6b7280"))
    ax.annotate("Type II — Clifford torus\n$|A|^2\\equiv 2$, $K\\equiv 0$",
                xy=(2, 0), xytext=(2.12, 0.42), fontsize=11, color=COL["II"])
    ax.annotate("Type III — every other closed efficient market\n"
                "$|A|^2>2$ somewhere $\\Rightarrow$ $K<0$ there",
                xy=(3.1, 1 - 3.1 / 2), xytext=(2.35, -1.12), fontsize=11,
                color=COL["III"],
                arrowprops=dict(arrowstyle="->", lw=1.0, color=COL["III"]))
    ax.text(1.0, -0.62, "Simons' gap:\nno closed efficient market\n"
            "lives strictly between\nType I and Type II",
            ha="center", fontsize=10.5, color="#374151",
            bbox=dict(boxstyle="round,pad=0.45", fc="white", ec="#d1d5db"))
    ax.set_xlabel(r"$|A|^2$ — squared second fundamental form (how bent the market is)")
    ax.set_ylabel(r"intrinsic curvature $K$")
    ax.set_title(r"The Gauss line $K = 1 - \frac{1}{2}|A|^2$ "
                 "and the three types", fontsize=13)
    ax.set_xlim(-0.15, 4.2); ax.set_ylim(-1.4, 1.55)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(f"{FIGDIR}/fig4_gauss_gap.pdf", bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


# ==================================================================== fig 5
def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.0), sharey=True)

    # equator spectrum: 2 - k(k+1), multiplicity 2k+1
    ax = axes[0]
    xpos = 0
    for k in range(0, 4):
        lam = 2 - k * (k + 1)
        for _ in range(2 * k + 1):
            colr = COL["III"] if lam > 0 else (COL["gray"] if lam < 0 else COL["gold"])
            ax.vlines(xpos, 0, lam, color=colr, lw=2.4)
            ax.plot(xpos, lam, "o", ms=5, color=colr)
            xpos += 1
        if xpos > 16: break
    ax.axhline(0, color="#9aa2ae", lw=0.8)
    ax.set_title("Type I (equator): index $=1$", fontsize=12, color=COL["I"])
    ax.set_xlabel("Jacobi modes (with multiplicity)")
    ax.set_ylabel(r"eigenvalue of $L=\Delta + |A|^2 + \mathrm{Ric}(\nu,\nu)$")
    ax.annotate("one unstable mode:\nuniform re-rating of the whole market",
                xy=(0, 2), xytext=(2.4, 2.6), fontsize=10,
                arrowprops=dict(arrowstyle="->", lw=1.0, color=COL["III"]),
                color=COL["III"])
    ax.annotate("3 zero modes = rotations\n(no economic content)",
                xy=(2, 0), xytext=(5.6, -3.6), fontsize=10, color=COL["gold"],
                arrowprops=dict(arrowstyle="->", lw=1.0, color=COL["gold"]))
    ax.set_ylim(-11, 5.4)
    ax.spines[["top", "right"]].set_visible(False)

    # Clifford spectrum: 4 - 2(m^2+n^2)
    ax = axes[1]
    modes = sorted(((m, n) for m in range(-2, 3) for n in range(-2, 3)),
                   key=lambda mn: (mn[0]**2 + mn[1]**2))
    xpos = 0
    labelled = set()
    for (m, n) in modes:
        lam = 4 - 2 * (m * m + n * n)
        if xpos > 16: break
        colr = COL["III"] if lam > 0 else (COL["gray"] if lam < 0 else COL["gold"])
        ax.vlines(xpos, 0, lam, color=colr, lw=2.4)
        ax.plot(xpos, lam, "o", ms=5, color=colr)
        xpos += 1
    ax.axhline(0, color="#9aa2ae", lw=0.8)
    ax.set_title("Type II (Clifford torus): index $=5$", fontsize=12,
                 color=COL["II"])
    ax.set_xlabel("Jacobi modes (with multiplicity)")
    ax.annotate("five unstable modes:\n$(0,0)$ group imbalance\n"
                "$(\\pm1,0),(0,\\pm1)$ within-sector tilts",
                xy=(1.5, 2.6), xytext=(6.0, 2.4), fontsize=10,
                color=COL["III"],
                arrowprops=dict(arrowstyle="->", lw=1.0, color=COL["III"]))
    ax.text(11.2, -8.6, "Type III: index $\\geq 6$\n(Urbano 1990)\n"
            "and grows with genus", fontsize=10.5, color=COL["III"],
            bbox=dict(boxstyle="round,pad=0.4", fc="#fdecee", ec="#e8a9b1"))
    ax.set_ylim(-11, 5.4)
    ax.spines[["top", "right"]].set_visible(False)

    fig.suptitle("How many ways can arbitrage destabilise an efficient market? "
                 "— the Morse index", fontsize=13, y=1.02)
    fig.tight_layout()
    fig.savefig(f"{FIGDIR}/fig5_jacobi.pdf", bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


# ==================================================================== fig 6
def fig6():
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    t = np.linspace(0, 3.2, 500)
    ax.plot(t, np.abs(np.sin(t)), color=COL["I"], lw=2.2,
            label=r"Type I  $K=+1$:  $|J(t)|=|\sin t|$ — bounded, recurrent")
    ax.plot(t, t, color=COL["II"], lw=2.2,
            label=r"Type II  $K=0$:  $J(t)=t$ — neutral, linear")
    ax.plot(t, np.sinh(t), color=COL["III"], lw=2.2,
            label=r"Type III  $K=-1$:  $J(t)=\sinh t$ — exponential, chaotic")
    ax.set_yscale("symlog", linthresh=1.0)
    ax.set_xlabel(r"time $t$ along the market path")
    ax.set_ylabel(r"separation $J(t)$ of two nearby portfolios")
    ax.set_title("Geodesic deviation $J'' + KJ = 0$: "
                 "the same shock, three fates", fontsize=13)
    ax.legend(frameon=False, fontsize=10.5, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(f"{FIGDIR}/fig6_dynamics.pdf", bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


# ==================================================================== fig 7
def fig7():
    """Only proven values are printed: 4*pi, 2*pi^2 (Marques-Neves), and the
    qualitative facts area(Type III) > 2*pi^2 with xi_{g,1} -> 8*pi."""
    from matplotlib.patches import Rectangle
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    ax.bar([0], [4 * np.pi], color=COL["I"], width=0.6, zorder=3)
    ax.bar([1], [2 * np.pi**2], color=COL["II"], width=0.6, zorder=3)
    # Type III: a proven band (2*pi^2, 8*pi), not a fake precise bar
    band = Rectangle((1.8, 2 * np.pi**2), 1.7, 8 * np.pi - 2 * np.pi**2,
                     facecolor="#fdecee", edgecolor=COL["III"], lw=1.2,
                     hatch="//", zorder=2)
    ax.add_patch(band)
    ax.axhline(4 * np.pi, color=COL["I"], lw=0.9, ls=":", zorder=1)
    ax.axhline(2 * np.pi**2, color=COL["II"], lw=0.9, ls=":", zorder=1)
    ax.axhline(8 * np.pi, color="#9aa2ae", lw=0.9, ls="--", zorder=1)
    ax.text(3.52, 8 * np.pi + 0.35, r"$8\pi$ = two equators glued", fontsize=10,
            color="#6b7280", ha="right")
    ax.text(0, 4 * np.pi + 0.5, r"$4\pi \approx 12.57$", fontsize=11,
            color=COL["I"], ha="center")
    ax.text(1, 2 * np.pi**2 + 0.5, r"$2\pi^{2} \approx 19.74$", fontsize=11,
            color=COL["II"], ha="center")
    ax.text(2.65, (2 * np.pi**2 + 8 * np.pi) / 2,
            "every Type III lives here:\narea $> 2\\pi^{2}$ (Marques–Neves)\n"
            "Lawson $\\xi_{g,1} \\to 8\\pi$ as $g \\to \\infty$",
            fontsize=10.5, color=COL["III"], ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="#e8a9b1"))
    ax.set_xticks([0, 1, 2.65])
    ax.set_xticklabels(["Type I\nequator", "Type II\nClifford torus",
                        "Type III\ngenus $\\geq 2$"])
    ax.set_ylabel(r"area in $S^{3}$  (Fisher information)")
    ax.set_title("Efficient markets, ranked by information area:\n"
                 r"$4\pi \;<\; 2\pi^{2} \;<\;$ every Type III",
                 fontsize=12.5)
    ax.set_xlim(-0.55, 3.6)
    ax.set_ylim(0, 27.5)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(f"{FIGDIR}/fig7_area.pdf", bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    import os
    os.makedirs(FIGDIR, exist_ok=True)
    fig1(); print("fig1 done")
    fig2(); print("fig2 done")
    fig4(); print("fig4 done")
    fig5(); print("fig5 done")
    fig6(); print("fig6 done")
    fig7(); print("fig7 done")
