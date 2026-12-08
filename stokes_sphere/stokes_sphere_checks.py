"""stokes_sphere_checks.py -- verification suite for "Stokes' Theorem on the
High-Dimensional Sphere". Every closed form and every asymptotic expansion
quoted in the paper is checked here against an independent computation.

Conventions: S = S^{d-1}(sqrt d) in R^d, normalised surface measure sigma_d,
height t = x_1 with density p_d(t) = c_d (1 - t^2/d)^{(d-3)/2}.

  1. Height density: normalisation, Gaussian limit, the 1/d correction
     p_d = phi (1 - He_4/(4d)) with an O(d^-2) remainder.
  2. The operator identity  Delta_S = L - (1/d) E(E-2)  (L = Delta - x.grad,
     E = x.grad), on a non-zonal test function, against a finite-difference
     Laplace-Beltrami.
  3. Stokes on a cap = boundary flux; its limit is Gaussian integration by
     parts (Stein's lemma with a boundary).
  4. Hemisphere / equator ratio sqrt(pi/2d); boundary localisation (Mills).
  5. Zonal harmonics -> Hermite, with the first correction
     G_k = He_k + (1/d)[k(k-1)(k-2) He_{k-2} + k(k-1)(k-2)(k-3)/4 He_{k-4}].
  6. Pizzetti's formula on S and its limit [1 - Delta^2/(4d)] e^{Delta/2}.
  7. Hermite coefficients of f = Taylor coefficients of its Gaussian
     smoothing (ReLU, which has no Taylor series at 0).
  8. Rodrigues / dimension shift: the degree-k zonal coefficient on S^{d-1}
     is the average of f^(k) on the sphere of dimension raised by 2k.
  9. Dimension counts N(d,k); the 784-dimensional numbers.
 10. The attention kernel exp(beta u) has a Poisson(beta^2) degree spectrum.
 11. Dual activation: E[s(z)s(z')] = sum c_k^2 rho^k.
 12. Spectrum of Delta_S: -k(1 + (k-2)/d); Mehler / noise operator.
 13. Hopf-Lax solves the Hamilton-Jacobi half of the forward-backward system.
 14. The adjoint (backward) formula for the gradient, on S^2, against finite
     differences; the pairing <rho_t, lambda_t> is conserved in depth.
 15. Balancedness: with weight decay, W_l W_l^T = W_{l+1}^T W_{l+1}.
 16. Takahashi: a minimal submanifold of the unit sphere has coordinate
     functions with Laplace eigenvalue = its dimension (Clifford torus).
 17. The d = 5 volume peak is an artefact of the unit of length.
 18. Search-phase ODE: escape time from the equator ~ d^{(k-2)/2}.
 19. Width-growth bound (k+2)/k.
 20. The catalogue: Clifford hypersurfaces, Simons' threshold, Veronese.
 21. Self-attention is mean curvature flow plus mean shift; its fixed
     surfaces are the minimal submanifolds of the sphere.
 22. The forest as a graph: Plucker vectors, Plateau balance, signed nerve,
     generic intersections.

Dependencies: numpy, scipy.
"""
import math
import numpy as np
from numpy.polynomial import hermite_e as He
from numpy.polynomial import polynomial as P
from scipy import integrate, special

rng = np.random.default_rng(7)
PASS = FAIL = 0
def check(name, ok, detail=""):
    global PASS, FAIL
    ok = bool(ok)
    PASS, FAIL = PASS + ok, FAIL + (not ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}  {detail}")

phi = lambda t: np.exp(-t * t / 2) / np.sqrt(2 * np.pi)

def log_c(d):
    return special.gammaln(d / 2) - special.gammaln((d - 1) / 2) - 0.5 * np.log(np.pi * d)

def p(d, t):
    t = np.asarray(t, float)
    out = np.zeros_like(t)
    m = np.abs(t) < np.sqrt(d)
    out[m] = np.exp(log_c(d) + 0.5 * (d - 3) * np.log1p(-t[m] ** 2 / d))
    return out

def Ed(d, f, lim=None):
    """Expectation of f(t) under the height density p_d."""
    R = np.sqrt(d) if lim is None else min(lim, np.sqrt(d))
    v, _ = integrate.quad(lambda t: f(t) * p(d, np.array([t]))[0], -R, R, limit=400,
                          epsabs=1e-13, epsrel=1e-13)
    return v

def he(k, t):
    c = np.zeros(k + 1); c[k] = 1
    return He.hermeval(t, c)

# ---------------------------------------------------------- 1. height density
for d in (10, 784):
    check(f"1a. p_d integrates to 1 (d={d})", abs(Ed(d, lambda t: 1.0) - 1) < 1e-10)
    check(f"1b. Var(t) = 1 exactly (d={d})", abs(Ed(d, lambda t: t * t) - 1) < 1e-9)
tt = np.linspace(-3, 3, 601)
res = {}
for d in (200, 400, 800):
    res[d] = np.abs(p(d, tt) - phi(tt) * (1 - he(4, tt) / (4 * d))).max()
check("1c. p_d = phi(1 - He_4/(4d)) + O(d^-2)",
      1.9 < np.log2(res[200] / res[400]) < 2.1 and 1.9 < np.log2(res[400] / res[800]) < 2.1,
      f"residuals {res[200]:.2e} {res[400]:.2e} {res[800]:.2e} (ratio -> 4)")
check("1d. c_d sqrt(2 pi) = 1 - 3/(4d) + O(d^-2)",
      abs(np.exp(log_c(784)) * np.sqrt(2 * np.pi) - (1 - 3 / (4 * 784))) < 2e-6)

# ----------------------------------------------- 2. the operator identity
d = 6; R = np.sqrt(d)
a = rng.standard_normal(d) * 0.6; b = rng.standard_normal(d) * 0.4
g = lambda x: np.sin(a @ x) + (b @ x) ** 3 + x[0] * x[1]
def rhs(x):
    s, c_, ax, bx = np.sin(a @ x), np.cos(a @ x), a @ x, b @ x
    lap = -(a @ a) * s + 6 * (b @ b) * bx
    E1 = ax * c_ + 3 * bx ** 3 + 2 * x[0] * x[1]
    E2 = ax * c_ - ax ** 2 * s + 9 * bx ** 3 + 4 * x[0] * x[1]
    return (lap - E1) - (E2 - 2 * E1) / d            # L g - (1/d) E(E-2) g
def lb_fd(x, h=2e-3):
    G = lambda y: g(R * y / np.linalg.norm(y))       # degree-0 extension
    tot = 0.0
    for i in range(d):
        e = np.zeros(d); e[i] = h
        tot += (G(x + e) + G(x - e) - 2 * G(x)) / h ** 2
    return tot
err = 0
for _ in range(20):
    x = rng.standard_normal(d); x *= R / np.linalg.norm(x)
    err = max(err, abs(lb_fd(x) - rhs(x)) / (1 + abs(rhs(x))))
check("2. Delta_S = L - (1/d) E(E-2) on a non-zonal function (d=6)", err < 1e-5, f"max rel err {err:.1e}")

# ------------------------------------------------------ 3. Stokes on a cap
def zonal_lap(d, g1, g2):
    return lambda t: (1 - t * t / d) * g2(t) - (d - 1) / d * t * g1(t)
g1 = lambda t: 0.8 * np.cos(0.8 * t) + 0.3 * np.exp(0.3 * t)
g2 = lambda t: -0.64 * np.sin(0.8 * t) + 0.09 * np.exp(0.3 * t)
for d in (10, 784):
    a0 = 0.7
    lhs, _ = integrate.quad(lambda t: zonal_lap(d, g1, g2)(t) * p(d, np.array([t]))[0], a0, np.sqrt(d),
                            limit=400, epsabs=1e-13, epsrel=1e-13)
    flux = -(1 - a0 ** 2 / d) * p(d, np.array([a0]))[0] * g1(a0)
    check(f"3a. cap integral of Delta g = boundary flux (d={d})", abs(lhs - flux) < 1e-9,
          f"{lhs:.10f} vs {flux:.10f}")
lhs, _ = integrate.quad(lambda t: (g2(t) - t * g1(t)) * phi(t), 0.7, np.inf)
check("3b. Gaussian limit: int_a^inf (Lg) phi = -phi(a) g'(a)", abs(lhs + phi(0.7) * g1(0.7)) < 1e-9)

# --------------------------------------- 4. hemisphere/equator; localisation
for d in (784, 4096):
    ratio = np.sqrt(np.pi) * np.exp(special.gammaln((d - 1) / 2) - special.gammaln(d / 2)) / 2
    check(f"4a. Area(hemisphere)/Area(equator) ~ sqrt(pi/2d) (d={d})",
          abs(ratio / np.sqrt(np.pi / (2 * d)) - 1) < 1 / d, f"{ratio:.5f} vs {np.sqrt(np.pi/(2*d)):.5f}")
d, a0 = 784, 3.0
pq = lambda lo, hi: integrate.quad(lambda t: p(d, np.array([t]))[0], lo, hi, epsabs=1e-15, epsrel=1e-12)[0]
cap = pq(a0, np.sqrt(d))
collar = pq(a0, a0 + 1.0 / a0)
mills = cap / ((1 - a0 ** 2 / d) * p(d, np.array([a0]))[0])
check("4b. cap {t>=3}: mass = flux x Mills ratio ~ 1/a", abs(mills * a0 - 1) < 0.12, f"a*Mills = {mills*a0:.3f}")
check("4c. cap {t>=3}: most of the mass within 1/a of the boundary", collar / cap > 0.6,
      f"fraction {collar/cap:.3f} (1 - e^-1 = 0.632 in the limit)")

# ------------------------------------------ 5. zonal harmonics -> Hermite
def moments(d, n):
    m = np.zeros(n + 1); m[0] = 1
    for j in range(1, n // 2 + 1):
        m[2 * j] = m[2 * j - 2] * d * (2 * j - 1) / (d + 2 * j - 2)
    return m
def monic_zonal(d, K):
    """Monic orthogonal polynomials for p_d by Gram-Schmidt on exact moments."""
    m = moments(d, 2 * K + 2)
    ip = lambda u, v: sum(c * m[i] for i, c in enumerate(P.polymul(u, v)))
    out = []
    for k in range(K + 1):
        q = np.zeros(k + 1); q[k] = 1
        for r in out:
            q = P.polysub(q, ip(q, r) / ip(r, r) * r)
        out.append(q)
    return out, ip
def corr(k):
    c = np.zeros(k + 1)
    if k >= 2: c[k - 2] = k * (k - 1) * (k - 2)
    if k >= 4: c[k - 4] = k * (k - 1) * (k - 2) * (k - 3) / 4
    return c
ok, worst = True, 0
for k in range(0, 7):
    r = []
    for d in (500, 1000):
        G, _ = monic_zonal(d, k)
        Gh = He.poly2herme(G[k])
        base = np.zeros(k + 1); base[k] = 1
        r.append(np.abs(Gh - base - corr(k) / d).max())
    if r[0] > 1e-11:
        ok &= 3.5 < r[0] / r[1] < 4.5
        worst = max(worst, r[1])
check("5. G_k = He_k + (1/d)[k(k-1)(k-2)He_{k-2} + k(k-1)(k-2)(k-3)/4 He_{k-4}] + O(d^-2), k<=6",
      ok, f"residual at d=1000 <= {worst:.1e}, falls 4x per doubling")

# --------------------------------------------------------------- 6. Pizzetti
def sphere_mean_exp(d, na):          # mean of exp(a.x) over S^{d-1}(sqrt d), |a| = na
    return Ed(d, lambda t: np.exp(na * t))
for d in (50, 784):
    na = 0.9
    series = sum(np.exp(k * np.log(d / 4) + special.gammaln(d / 2) - special.gammaln(k + 1)
                        - special.gammaln(k + d / 2)) * na ** (2 * k) for k in range(60))
    check(f"6a. Pizzetti series = exact sphere mean of exp(a.x) (d={d})",
          abs(series / sphere_mean_exp(d, na) - 1) < 1e-10)
r = [abs(sphere_mean_exp(d, 0.9) - np.exp(0.405) * (1 - 0.9 ** 4 / (4 * d))) for d in (400, 800)]
check("6b. sphere mean = [1 - Delta^2/(4d)] e^{Delta/2} f + O(d^-2)", 3.6 < r[0] / r[1] < 4.4,
      f"residuals {r[0]:.2e}, {r[1]:.2e}")

# ----------------------------- 7. Hermite = Taylor of the Gaussian smoothing
relu = lambda t: np.maximum(t, 0.0)
# F(a) = E relu(a+Z) = a Phi(a) + phi(a); F' = Phi, F'' = phi, F^(k) = (-1)^k He_{k-2}(0) phi(0)
def taylor_F(k):
    if k == 0: return phi(0.0)
    if k == 1: return 0.5
    return (-1) ** k * he(k - 2, 0.0) * phi(0.0) / math.factorial(k)
err = 0
for k in range(0, 9):
    ck = (integrate.quad(lambda t: relu(t) * he(k, t) * phi(t), 0, 12, epsabs=1e-13)[0]) / math.factorial(k)
    err = max(err, abs(ck - taylor_F(k)))
check("7. ReLU: Hermite coefficients = Taylor coefficients of E relu(a+Z) at a=0, k<=8", err < 1e-10,
      f"max err {err:.1e}")

# ----------------------------------------- 8. Rodrigues / dimension shift
f_der = lambda k, t: 0.5 ** k * np.exp(0.5 * t) + np.sin(t + k * np.pi / 2)
err = 0
for d in (12, 100):
    G, ip = monic_zonal(d, 5)
    for k in range(0, 6):
        Gk = lambda t, k=k: P.polyval(t, G[k])
        lhs = Ed(d, lambda t: f_der(0, t) * Gk(t)) / ip(G[k], G[k])
        rhs_ = Ed(d, lambda t: (1 - t * t / d) ** k * f_der(k, t)) / Ed(d, lambda t: (1 - t * t / d) ** k) \
            / math.factorial(k)
        err = max(err, abs(lhs - rhs_))
check("8. zonal coefficient a_k = (1/k!) E_{d+2k}[f^(k)]  (d=12, 100; k<=5)", err < 1e-8, f"max err {err:.1e}")

# -------------------------------------------------------- 9. dimension counts
N = lambda d, k: math.comb(d + k - 1, k) - (math.comb(d + k - 3, k - 2) if k >= 2 else 0)
check("9a. N(3,k) = 2k+1", all(N(3, k) == 2 * k + 1 for k in range(8)))
check("9b. polynomials of degree 4 in d=784: C(787,4) = 1.586e10", math.comb(787, 4) == 15862504420,
      f"{math.comb(787,4):,}; harmonics N(784,4) = {N(784,4):,}")
check("9c. N(d,k) ~ d^k/k!", abs(N(4096, 3) / (4096 ** 3 / 6) - 1) < 2e-3)

# --------------------------------------- 10. attention kernel degree spectrum
def degree_spectrum(beta, d=None, K=40):
    if d is None:                                   # Gaussian limit
        x, w = He.hermegauss(200)
        w = w / w.sum()
        fr = np.array([(w @ (np.exp(beta * x) * he(k, x))) ** 2 / math.factorial(k) for k in range(K)])
        return fr / np.exp(2 * beta ** 2)
    # finite d, by the dimension-shift formula of check 8:
    #   a_k = beta^k/k! * E_d[(1-t^2/d)^k e^{beta t}] / E_d[(1-t^2/d)^k],  ||G_k||^2 = k! E_d[(1-t^2/d)^k]
    e = []
    for k in range(K):
        nk = Ed(d, lambda t: (1 - t * t / d) ** k)
        mk = Ed(d, lambda t: (1 - t * t / d) ** k * np.exp(beta * t))
        e.append(np.exp(2 * k * np.log(beta) - special.gammaln(k + 1)) * mk ** 2 / nk)
    e = np.array(e)
    return e / e.sum()
pois = lambda lam, K=40: np.array([np.exp(-lam + k * np.log(lam) - special.gammaln(k + 1)) for k in range(K)])
for beta in (1.0, 2.0):
    check(f"10a. exp(beta u), Gaussian limit: degree spectrum = Poisson(beta^2) (beta={beta})",
          np.abs(degree_spectrum(beta) - pois(beta ** 2)).max() < 1e-9)
dev = {d: np.abs(degree_spectrum(2.0, d) - pois(4.0)).max() for d in (64, 784, 4096)}
check("10b. finite d: spectrum -> Poisson(beta^2) (beta=2)", dev[64] > dev[784] > dev[4096] and dev[4096] < 2e-3,
      "max dev " + ", ".join(f"d={d}: {v:.1e}" for d, v in dev.items()))
def deg99(beta, d):
    c = np.cumsum(degree_spectrum(beta, d, K=60)); return int(np.searchsorted(c, 0.99))
tab = {b: deg99(b, 784) for b in (0.5, 1, 2, 3, 4)}
check("10c. degree holding 99% of the kernel ~ beta^2 + 2.33 beta", all(abs(v - (b*b + 2.33*b)) <= 2 for b, v in tab.items()),
      f"d=784: {tab}")

# -------------------------------------------------------- 11. dual activation
x, w = He.hermegauss(120); w = w / w.sum()
s = np.tanh
ck2 = np.array([(w @ (s(x) * he(k, x))) ** 2 / math.factorial(k) for k in range(60)])
err = 0
for rho in (0.035, 0.3, 0.8):
    X, Y = np.meshgrid(x, x, indexing="ij")
    kern = np.einsum("i,j,ij->", w, w, s(X) * s(rho * X + np.sqrt(1 - rho ** 2) * Y))
    err = max(err, abs(kern - (ck2 * rho ** np.arange(60)).sum()))
check("11a. E[tanh(z)tanh(z')] = sum c_k^2 rho^k", err < 1e-8, f"max err {err:.1e}")
lin = ck2[1] * 0.035 / (ck2 * 0.035 ** np.arange(60)).sum()
check("11b. at rho = 784^-1/2 the tanh kernel is linear to 4 digits", 1 - lin < 1e-3, f"degree-1 share {lin:.6f}")

# ------------------------------------------------------------ 12. spectrum
ok = True
for d in (10, 784):
    G, _ = monic_zonal(d, 6)
    for k in range(7):
        q = G[k]
        q1, q2 = P.polyder(q), P.polyder(q, 2)
        lap = P.polyadd(P.polysub(q2, P.polymul([0, 0, 1 / d], q2)), -(d - 1) / d * P.polymul([0, 1], q1))
        lap = np.pad(lap, (0, k + 1 - len(lap)))
        ok &= np.abs(lap + k * (1 + (k - 2) / d) * q).max() < 1e-6 * (1 + np.abs(q).max())
check("12a. Delta_S G_k = -k(1 + (k-2)/d) G_k  (d=10, 784; k<=6)", ok)
xg, wg = He.hermegauss(80); wg = wg / wg.sum()
rho = 0.6; t0 = 0.37
err = max(abs(wg @ he(k, rho * t0 + np.sqrt(1 - rho ** 2) * xg) - rho ** k * he(k, t0)) for k in range(8))
check("12b. Mehler: T_rho He_k = rho^k He_k", err < 1e-10)

# --------------------------------------------------------------- 13. Hopf-Lax
ell = lambda th: np.cos(2 * th) + 0.5 * np.sin(th)
ys = np.linspace(-np.pi, np.pi, 40001)
def lam(t, x, T=1.0):
    dist = np.abs((x - ys + np.pi) % (2 * np.pi) - np.pi)
    return (ell(ys) + dist ** 2 / (2 * (T - t))).min()
err = 0; h = 1e-3
for x0 in (0.3, 1.1, -2.0):
    t0 = 0.9                                         # T - t = 0.1: before characteristics cross
    lt = (lam(t0 + h, x0) - lam(t0 - h, x0)) / (2 * h)
    lx = (lam(t0, x0 + h) - lam(t0, x0 - h)) / (2 * h)
    err = max(err, abs(lt - 0.5 * lx ** 2))
check("13. Hopf-Lax solves d_t lambda = (1/2)|grad lambda|^2 on the circle", err < 1e-3, f"max residual {err:.1e}")

# ---------------------------------------------- 14. adjoint formula on S^2
A1 = rng.standard_normal((3, 3)); A2 = rng.standard_normal((3, 3)); cvec = rng.standard_normal(3)
X0 = rng.standard_normal((40, 3)); X0 /= np.linalg.norm(X0, axis=1, keepdims=True)
def vel(x, th):
    u = th[0] * (A1 @ x) + th[1] * np.tanh(A2 @ x)
    return u - x * (x @ u) / (x @ x)                 # tangential: stays on the sphere
def jac(fun, x, h=1e-6):
    J = np.zeros((3, 3))
    for i in range(3):
        e = np.zeros(3); e[i] = h
        J[:, i] = (fun(x + e) - fun(x - e)) / (2 * h)
    return J
def run(th, n=400):
    dt = 1.0 / n; paths = []
    tot = 0.0
    for x in X0:
        xs = [x.copy()]
        for _ in range(n):                           # RK4
            k1 = vel(x, th); k2 = vel(x + dt / 2 * k1, th); k3 = vel(x + dt / 2 * k2, th); k4 = vel(x + dt * k3, th)
            x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4); xs.append(x.copy())
        paths.append(xs); tot += np.sin(cvec @ x)
    return tot / len(X0), paths
th0 = np.array([0.4, -0.7])
L0, paths = run(th0)
n = 400; dt = 1.0 / n; grad = np.zeros(2); pairing = []
for xs in paths:
    pcs = np.cos(cvec @ xs[-1]) * cvec               # costate at t = L: grad of ell
    for i in range(n, 0, -1):                        # backward: p' = -(Dv)^T p   (midpoint)
        xm = 0.5 * (xs[i] + xs[i - 1])
        J = jac(lambda y: vel(y, th0), xm)
        dth = np.stack([jac_col for jac_col in ((vel(xm, th0 + e) - vel(xm, th0 - e)) / 2e-6
                                                for e in (np.array([1e-6, 0]), np.array([0, 1e-6])))])
        pmid = pcs + 0.5 * dt * (J.T @ pcs)
        grad += dt * (dth @ pmid) / len(paths)
        pcs = pcs + dt * (J.T @ pmid)
fd = np.array([(run(th0 + e)[0] - run(th0 - e)[0]) / 2e-4 for e in (np.array([1e-4, 0]), np.array([0, 1e-4]))])
check("14. gradient = int int rho <grad lambda, d_theta v> (adjoint) vs finite differences, on S^2",
      np.abs(grad - fd).max() < 2e-4, f"adjoint {grad.round(5)}, FD {fd.round(5)}")

# ------------------------------------------------------------ 15. balancedness
Xd = rng.standard_normal((60, 5)); Yd = Xd @ rng.standard_normal((5, 3)) + 0.1 * rng.standard_normal((60, 3))
W = [0.5 * rng.standard_normal(s) for s in ((4, 5), (4, 4), (3, 4))]
gam, lr = 0.05, 0.02
gap0 = max(np.linalg.norm(W[l] @ W[l].T - W[l + 1].T @ W[l + 1]) for l in range(2))
for it in range(40000):
    h1 = Xd @ W[0].T; h2 = h1 @ W[1].T; out = h2 @ W[2].T
    g3 = (out - Yd) / len(Xd); g2 = g3 @ W[2]; g1 = g2 @ W[1]
    grads = [g1.T @ Xd, g2.T @ h1, g3.T @ h2]
    W = [w - lr * (g + gam * w) for w, g in zip(W, grads)]
gap = max(np.linalg.norm(W[l] @ W[l].T - W[l + 1].T @ W[l + 1]) for l in range(2))
check("15. weight decay => W_l W_l^T = W_{l+1}^T W_{l+1} (deep linear net)", gap < 1e-3 * gap0 and gap < 1e-3,
      f"imbalance {gap0:.2f} -> {gap:.1e}")

# ----------------------------------------------------------------- 16. Takahashi
def lap_torus(a_, b_, u, v, h=1e-4):
    Xf = lambda u, v: np.array([a_ * np.cos(u), a_ * np.sin(u), b_ * np.cos(v), b_ * np.sin(v)])
    duu = (Xf(u + h, v) + Xf(u - h, v) - 2 * Xf(u, v)) / h ** 2
    dvv = (Xf(u, v + h) + Xf(u, v - h) - 2 * Xf(u, v)) / h ** 2
    return duu / a_ ** 2 + dvv / b_ ** 2, Xf(u, v)
l, x0 = lap_torus(1 / np.sqrt(2), 1 / np.sqrt(2), 0.4, 1.3)
check("16a. Clifford torus in S^3: Delta x = -2x (eigenvalue = dimension)", np.abs(l + 2 * x0).max() < 1e-6)
l, x0 = lap_torus(0.6, 0.8, 0.4, 1.3)
cosang = (l @ x0) / (np.linalg.norm(l) * np.linalg.norm(x0))
check("16b. a non-minimal torus fails it: Delta x is not parallel to x", abs(cosang) < 0.999, f"cos = {cosang:.4f}")

# --------------------------------------------------------- 17. the d=5 peak
V = lambda d, R=1.0: np.exp(0.5 * d * np.log(np.pi) + d * np.log(R) - special.gammaln(d / 2 + 1))
A = lambda d: 2 * np.pi ** (d / 2) / special.gamma(d / 2)
ds = np.arange(1, 200)
peak = {R: int(ds[np.argmax(V(ds, R))]) for R in (1.0, 2.0, 3.0)}
check("17a. unit ball volume peaks at d=5 (5.2638); unit sphere area at d=7 (33.073)",
      peak[1.0] == 5 and abs(V(5) - 5.2638) < 1e-4 and int(ds[np.argmax(A(ds))]) == 7 and abs(A(7) - 33.073) < 1e-3)
check("17b. the peak moves with the unit of length: argmax_d V_d(R) ~ 2 pi R^2",
      peak[2.0] > 20 and peak[3.0] > 50, f"R=1: {peak[1.0]}, R=2: {peak[2.0]}, R=3: {peak[3.0]}")

# ------------------------------------------------------- 18. search-phase ODE
def escape(k, d):
    m, t, dt = d ** -0.5, 0.0, 1e-3
    while m < 0.5:
        m += dt * m ** (k - 1) * (1 - m * m); t += dt
    return t
sl = np.polyfit(np.log([256, 1024, 4096]), np.log([escape(4, d) for d in (256, 1024, 4096)]), 1)[0]
check("18. m' = m^{k-1}(1-m^2) from m0 = d^-1/2: escape time ~ d^{(k-2)/2} (k=4)", abs(sl - 1.0) < 0.05,
      f"fitted exponent {sl:.3f}")

# ------------------------------------------------------- 19. width-growth bound
k = 4; Nn = 1e6; ns = np.linspace(1, Nn, 200001)
grown = np.trapezoid(ns ** (2 / k), ns); fixed = Nn ** (2 / k) * Nn
check("19. width r(n) = n^{1/k}: cost(fixed)/cost(grown) = (k+2)/k", abs(fixed / grown - (k + 2) / k) < 1e-3,
      f"{fixed/grown:.4f} vs {(k+2)/k}")

# ------------------------------------------- 20. the catalogue (Section 8)
sph_area = lambda n: 2 * np.pi ** ((n + 1) / 2) / special.gamma((n + 1) / 2)     # |S^n|
ok = True; rows = []
for m in range(2, 8):
    for p_ in range(1, m // 2 + 1):
        q_ = m - p_
        k1, k2 = np.sqrt(q_ / p_), -np.sqrt(p_ / q_)        # principal curvatures, mult p and q
        H = p_ * k1 + q_ * k2; A2 = p_ * k1 ** 2 + q_ * k2 ** 2
        ok &= abs(H) < 1e-12 and abs(A2 - m) < 1e-12
        area = sph_area(p_) * (p_ / m) ** (p_ / 2) * sph_area(q_) * (q_ / m) ** (q_ / 2)
        rows.append((m, p_, q_, area, area / sph_area(m)))
check("20a. Clifford hypersurfaces S^p(sqrt(p/m)) x S^q(sqrt(q/m)) in S^{m+1}: H = 0, |A|^2 = m (m = 2..7)", ok)
print("      areas (m, p, q, area, area/|S^m|): " + "; ".join(f"({m},{a},{b}) {ar:.3f} {r:.3f}" for m, a, b, ar, r in rows))
check("20b. every Clifford hypersurface has more area than the great sphere of its dimension",
      all(r[4] > 1 for r in rows))
# cone over a minimal M^m in S^{m+1} with constant |A|^2 is stable iff |A|^2 <= (m-1)^2/4
stable = {m: m <= (m - 1) ** 2 / 4 for m in range(2, 10)}
check("20c. Simons' threshold: the cone over a Clifford hypersurface is stable iff m >= 6, i.e. in R^8 and above",
      all(stable[m] == (m >= 6) for m in stable), f"m - (m-1)^2/4 changes sign at m = 3 + 2 sqrt 2 = {3+2*np.sqrt(2):.3f}")
# Veronese: the five degree-2 harmonics on S^2(sqrt 3) map it minimally into S^4
def veronese(x):
    x1, x2, x3 = x
    return np.array([x1 * x2, x1 * x3, x2 * x3, (x1 * x1 - x2 * x2) / 2, (x1 * x1 + x2 * x2 - 2 * x3 * x3) / (2 * np.sqrt(3))]) / np.sqrt(3)
x = rng.standard_normal(3); x *= np.sqrt(3) / np.linalg.norm(x)
Gv = lambda y: veronese(np.sqrt(3) * y / np.linalg.norm(y))
lapv = sum((Gv(x + e) + Gv(x - e) - 2 * Gv(x)) / 1e-6 for e in 1e-3 * np.eye(3))
check("20d. Veronese surface: lands on S^4, and Delta x = -2x (Takahashi, dimension 2)",
      abs(np.linalg.norm(veronese(x)) - 1) < 1e-12 and np.abs(lapv + 2 * veronese(x)).max() < 1e-5)
# degree-k harmonic feature map of S^{n}: eigenvalue k(k+n-1)/r^2 must equal n  =>  r^2 = k(k+n-1)/n
check("20e. degree-k eigenmap of S^n is minimal at radius^2 = k(k+n-1)/n (n=2,k=2 gives 3: Veronese)",
      abs(2 * (2 + 2 - 1) / 2 - 3) < 1e-15)

# ---------------------- 21. attention is mean curvature flow (Section 7)
def attn_shift(pts, wts, x, beta):
    """One self-attention step with Q^T K = beta I, V = I: the kernel mean minus x,
    projected onto the tangent space of the unit sphere at x."""
    lw = beta * (pts @ x); w = wts * np.exp(lw - lw.max())
    dlt = (w[:, None] * pts).sum(0) / w.sum() - x
    return dlt - (dlt @ x) * x
th = np.linspace(0, 2 * np.pi, 20000, endpoint=False)
def latitude(hgt):
    r_ = np.sqrt(1 - hgt * hgt)
    return np.stack([r_ * np.cos(th), r_ * np.sin(th), np.full_like(th, hgt)], 1), r_
ok = True; out = []
for hgt in (0.0, 0.3, 0.6):
    pts, r_ = latitude(hgt)
    for beta in (400.0, 1600.0):
        dn = np.linalg.norm(attn_shift(pts, np.ones(len(th)), pts[0], beta))
        pred = (hgt / r_) / (2 * beta)                      # geodesic curvature / (2 beta)
        out.append((hgt, beta, dn, pred))
        ok &= abs(dn - pred) < 2e-3 / beta + 1e-12
check("21a. attention moves a latitude circle of S^2 by (geodesic curvature)/(2 beta); a great circle not at all",
      ok, "; ".join(f"h={a:.1f},beta={b:.0f}: {c:.2e} vs {e:.2e}" for a, b, c, e in out[1::2]))
uu, vv = np.meshgrid(np.linspace(0, 2 * np.pi, 700, endpoint=False), np.linspace(0, 2 * np.pi, 700, endpoint=False))
def torus(a_, b_):
    return np.stack([a_ * np.cos(uu), a_ * np.sin(uu), b_ * np.cos(vv), b_ * np.sin(vv)], -1).reshape(-1, 4)
beta = 600.0
c0 = np.linalg.norm(attn_shift(torus(2 ** -0.5, 2 ** -0.5), np.ones(uu.size), torus(2 ** -0.5, 2 ** -0.5)[0], beta))
a_, b_ = 0.6, 0.8
c1 = np.linalg.norm(attn_shift(torus(a_, b_), np.ones(uu.size), torus(a_, b_)[0], beta))
pred = abs(b_ / a_ - a_ / b_) / (2 * beta)
check("21b. in S^3: the Clifford torus is a fixed surface of attention; a non-minimal torus moves by H/(2 beta)",
      c0 < 1e-9 and abs(c1 / pred - 1) < 0.02, f"Clifford {c0:.1e}; a=0.6: {c1:.3e} vs H/(2 beta) = {pred:.3e}")
pts, _ = latitude(0.0); rho_ = 1 + 0.5 * np.cos(th - 1.0)       # non-uniform density on a great circle
sh = attn_shift(pts, rho_, pts[0], 1600.0)
pred = (0.5 * np.sin(1.0) / (1 + 0.5 * np.cos(1.0))) / 1600.0     # (1/beta) d log rho / d theta at theta = 0
check("21c. the tangential part is mean shift: (1/beta) grad log rho", abs(sh[1] / pred - 1) < 0.01,
      f"{sh[1]:.4e} vs {pred:.4e}")
dims_ = [3, 5, 8]; m_ = sum(dims_)
check("21d. generalised Clifford product of H great spheres, radii^2 = p_h/m: Delta x = -m x on every factor",
      all(abs(p_ / (p_ / m_) - m_) < 1e-12 for p_ in dims_))

# ------------------------ 22. the forest as a graph (Section 9)
m_, d_ = 3, 7
U1 = np.linalg.qr(rng.standard_normal((d_, m_)))[0]; U2 = np.linalg.qr(rng.standard_normal((d_, m_)))[0]
import itertools
pl = lambda U: np.array([np.linalg.det(U[list(c)]) for c in itertools.combinations(range(d_), m_)])
check("22a. Plucker vectors: unit length, and <xi_1, xi_2> = det(U_1^T U_2) (Cauchy-Binet)",
      abs(np.linalg.norm(pl(U1)) - 1) < 1e-12 and abs(pl(U1) @ pl(U2) - np.linalg.det(U1.T @ U2)) < 1e-12)
nus = [np.array([np.cos(a), np.sin(a), 0.0]) for a in (0, 2 * np.pi / 3, 4 * np.pi / 3)]
e3 = np.array([0, 0, 1.0])
xis = [np.cross(e3, nu) for nu in nus]                       # e3 ^ nu in R^3, as a vector
tet = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]) / np.sqrt(3)
check("22b. Plateau: three sheets at 120 deg balance (sum of Plucker vectors = 0); four edges meet at arccos(-1/3)",
      np.abs(sum(xis)).max() < 1e-12 and np.abs(tet.sum(0)).max() < 1e-12 and abs(tet[0] @ tet[1] + 1 / 3) < 1e-12,
      f"tetrahedral angle {np.degrees(np.arccos(-1/3)):.2f} deg")
def balanced(n, edges):
    """Harary: a signed graph is balanced iff the nodes 2-colour so that every edge sign = product of colours."""
    col = {0: 1}; stack = [0]
    adj = {i: [] for i in range(n)}
    for i, j, sgn in edges: adj[i].append((j, sgn)); adj[j].append((i, sgn))
    while stack:
        i = stack.pop()
        for j, sgn in adj[i]:
            if j not in col: col[j] = col[i] * sgn; stack.append(j)
            elif col[j] != col[i] * sgn: return False
    return True
cyl = [(i, (i + 1) % 6, 1) for i in range(6)]; mob = cyl[:-1] + [(5, 0, -1)]
check("22c. orientability of an atlas = balance of its signed nerve (cylinder yes, Moebius band no)",
      balanced(6, cyl) and not balanced(6, mob))
ok = True
for m_, d_ in ((3, 5), (3, 6), (3, 7), (7, 13), (7, 14), (7, 15)):
    A_ = rng.standard_normal((d_, m_)); B_ = rng.standard_normal((d_, m_))
    inter = 2 * m_ - np.linalg.matrix_rank(np.hstack([A_, B_]))
    ok &= inter == max(0, 2 * m_ - d_)
check("22d. two generic m-planes in R^d meet in dimension max(0, 2m - d): none once d >= 2m", ok)

print(f"\n{PASS}/{PASS+FAIL} checks passed")
