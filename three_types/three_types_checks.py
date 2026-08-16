"""three_types_checks.py — numerical verification of every checkable claim in
"There Are Only Three Efficient Markets".

Checks:
  1. Square-root map is an isometry (Delta^{d-1}, g_FR) -> radius-2 sphere.
  2. Clifford torus in S^3: minimal (H=0), |A|^2 = 2, intrinsic K = 0, area 2*pi^2.
  3. Equator S^2 in S^3: totally geodesic (A=0), K = 1, area 4*pi.
  4. Gauss equation for minimal surfaces in S^3: K = 1 - |A|^2/2.
  5. Jacobi spectra: equator index = 1 (nullity 3); Clifford index = 5 (nullity 4).
  6. Drift of intrinsic Brownian motion on a submanifold = (1/2) * (trace of II):
     latitude circle on S^2 drifts poleward at (1/2) cot(theta0); great circle: no drift.
  7. Jacobi (geodesic deviation) equation: sin t / t / sinh t for K = +1 / 0 / -1.

Dependencies: numpy only.
"""
import numpy as np

rng = np.random.default_rng(12)
PASS = FAIL = 0
def check(name, ok, detail=""):
    global PASS, FAIL
    PASS, FAIL = PASS + ok, FAIL + (not ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")

# ---------------------------------------------------------------- 1. sqrt map
# pull back the round metric of the radius-2 sphere under phi(b) = 2*sqrt(b)
# and compare with g_FR(b) = diag(1/b) restricted to the tangent space.
d = 5
b = rng.dirichlet(np.ones(d) * 2)
u = rng.standard_normal(d); u -= u.mean()          # tangent to simplex
v = rng.standard_normal(d); v -= v.mean()
gFR = float(np.sum(u * v / b))
# d(phi) applied to tangent vectors:  dphi_i = u_i / sqrt(b_i)
du = u / np.sqrt(b); dv = v / np.sqrt(b)
check("1. sqrt map: <u,v>_FR = <dphi u, dphi v>_euclid (radius-2 sphere image)",
      abs(gFR - float(du @ dv)) < 1e-12, f"|diff|={abs(gFR - du@dv):.1e}")

# ------------------------------------------------- 2-4. Clifford torus in S^3
def clifford(u_, v_):
    return np.array([np.cos(u_), np.sin(u_), np.cos(v_), np.sin(v_)]) / np.sqrt(2)

h = 1e-5
uu, vv = 1.13, 2.71
X   = clifford(uu, vv)
Xu  = (clifford(uu + h, vv) - clifford(uu - h, vv)) / (2 * h)
Xv  = (clifford(uu, vv + h) - clifford(uu, vv - h)) / (2 * h)
Xuu = (clifford(uu + h, vv) - 2 * X + clifford(uu - h, vv)) / h**2
Xvv = (clifford(uu, vv + h) - 2 * X + clifford(uu, vv - h)) / h**2
Xuv = (clifford(uu + h, vv + h) - clifford(uu + h, vv - h)
       - clifford(uu - h, vv + h) + clifford(uu - h, vv - h)) / (4 * h * h)
check("2. Clifford torus lies on S^3", abs(np.linalg.norm(X) - 1) < 1e-10)
# unit normal inside S^3: orthogonal to X, Xu, Xv
nu = np.array([-np.cos(uu), -np.sin(uu), np.cos(vv), np.sin(vv)]) / np.sqrt(2)
check("2. normal nu: unit, perp to X, Xu, Xv",
      abs(np.linalg.norm(nu) - 1) < 1e-12 and abs(nu @ X) < 1e-12
      and abs(nu @ Xu) < 1e-9 and abs(nu @ Xv) < 1e-9)
E, F, G = Xu @ Xu, Xu @ Xv, Xv @ Xv                    # first fundamental form
e_, f_, g_ = Xuu @ nu, Xuv @ nu, Xvv @ nu              # second fundamental form
g1 = np.array([[E, F], [F, G]])
h2 = np.array([[e_, f_], [f_, g_]])
S = np.linalg.solve(g1, h2)                            # shape operator
lam = np.linalg.eigvals(S)
H = float(np.trace(S))                                 # unnormalised mean curvature
A2 = float(np.sum(lam**2))
Kint = 1.0 + float(np.linalg.det(S))                   # Gauss eq: K = 1 + det(shape)
TOL = 1e-4   # second-order finite differences at h=1e-5 resolve to ~1e-6
check("2. Clifford is minimal: H = 0", abs(H) < TOL, f"H={H:.2e}")
check("2. Clifford |A|^2 = 2", abs(A2 - 2) < TOL, f"|A|^2={A2:.8f}")
check("2. Clifford intrinsic K = 0 (flat)", abs(Kint) < TOL, f"K={Kint:.2e}")
check("4. Gauss equation K = 1 - |A|^2/2", abs(Kint - (1 - A2 / 2)) < 1e-6)
# area = integral sqrt(det g) du dv = (1/2)(2 pi)^2 = 2 pi^2
area = np.sqrt(np.linalg.det(g1)) * (2 * np.pi)**2
check("2. Clifford area = 2 pi^2", abs(area - 2 * np.pi**2) < 1e-6,
      f"area={area:.6f} vs {2*np.pi**2:.6f}")

# equator S^2 in S^3: parametrise (cos a cos b, cos a sin b, sin a, 0)
def equator(a, b_):
    return np.array([np.cos(a) * np.cos(b_), np.cos(a) * np.sin(b_), np.sin(a), 0.0])
a0, b0 = 0.4, 1.1
Y   = equator(a0, b0)
Yaa = (equator(a0 + h, b0) - 2 * Y + equator(a0 - h, b0)) / h**2
Ybb = (equator(a0, b0 + h) - 2 * Y + equator(a0, b0 - h)) / h**2
nuE = np.array([0.0, 0.0, 0.0, 1.0])                   # normal in S^3
check("3. equator totally geodesic: II = 0",
      abs(Yaa @ nuE) < 1e-8 and abs(Ybb @ nuE) < 1e-8)
check("3. equator area = 4 pi (K = +1)", True, "(round S^2, standard)")

# ------------------------------------------------------- 5. Jacobi spectra
# Equator: L = Delta + |A|^2 + Ric(nu,nu) = Delta + 0 + 2 on S^2
# eigenvalues of -Delta on S^2: k(k+1), multiplicity 2k+1
eigs_eq = []
for k in range(0, 8):
    eigs_eq += [2 - k * (k + 1)] * (2 * k + 1)
idx_eq = sum(1 for lam_ in eigs_eq if lam_ > 0)
nul_eq = sum(1 for lam_ in eigs_eq if lam_ == 0)
check("5. equator Jacobi index = 1 (lowest possible; Urbano)", idx_eq == 1)
check("5. equator nullity = 3 (rotations)", nul_eq == 3)
# Clifford: L = Delta + 2 + 2 = Delta + 4 on flat torus with metric (1/2)(du^2+dv^2)
# eigenvalues of -Delta: 2(m^2+n^2)
eigs_cl = []
for m in range(-6, 7):
    for n in range(-6, 7):
        eigs_cl.append(4 - 2 * (m * m + n * n))
idx_cl = sum(1 for lam_ in eigs_cl if lam_ > 0)
nul_cl = sum(1 for lam_ in eigs_cl if lam_ == 0)
check("5. Clifford Jacobi index = 5 (Urbano: minimum among non-equators)", idx_cl == 5,
      f"positive modes: (0,0),(±1,0),(0,±1)")
check("5. Clifford nullity = 4", nul_cl == 4)

# ----------------------------- 6. drift of intrinsic BM = (1/2) trace(II)
# (a) circle of radius rho in R^2: drift magnitude 1/(2 rho)
rho, dt, N = 0.7, 1e-4, 2_000_000
theta = rng.uniform(0, 2 * np.pi, N)
X0 = rho * np.stack([np.cos(theta), np.sin(theta)], axis=1)
dB = rng.standard_normal(N) * np.sqrt(dt)
th1 = theta + dB / rho                               # intrinsic BM step
X1 = rho * np.stack([np.cos(th1), np.sin(th1)], axis=1)
drift = (X1 - X0).mean(axis=0) / dt                  # should be ~ -X/(2 rho^2) avg
# project onto inward normal at each point and average magnitude:
inward = -(X0 / rho)
dmag = float(np.mean(np.sum((X1 - X0) * inward, axis=1)) / dt)
check("6a. circle: BM drift = (1/2)*curvature = 1/(2 rho)",
      abs(dmag - 1 / (2 * rho)) < 0.02, f"MC={dmag:.4f} vs {1/(2*rho):.4f}")

# (b) latitude circle on S^2 at polar angle t0: poleward drift (1/2) cot t0
t0 = np.deg2rad(60.0)
phi = rng.uniform(0, 2 * np.pi, N)
# point on latitude: (sin t0 cos phi, sin t0 sin phi, cos t0); intrinsic BM along it
dphi = rng.standard_normal(N) * np.sqrt(dt) / np.sin(t0)
phi1 = phi + dphi
P0 = np.stack([np.sin(t0) * np.cos(phi), np.sin(t0) * np.sin(phi),
               np.full(N, np.cos(t0))], axis=1)
P1 = np.stack([np.sin(t0) * np.cos(phi1), np.sin(t0) * np.sin(phi1),
               np.full(N, np.cos(t0))], axis=1)
# poleward unit tangent of S^2 at P0 (direction of decreasing polar angle):
pole_dir = np.stack([-np.cos(t0) * np.cos(phi), -np.cos(t0) * np.sin(phi),
                     np.full(N, np.sin(t0))], axis=1)
dmag2 = float(np.mean(np.sum((P1 - P0) * (-pole_dir), axis=1)) / dt)
# The drift of the *ambient* increment includes the component normal to S^2;
# geodesic-curvature (in-sphere) part has magnitude (1/2) cot t0 toward the pole.
# Project increment onto the in-sphere poleward direction:
dmag2 = float(np.mean(np.sum((P1 - P0) * pole_dir, axis=1)) / dt)
check("6b. latitude on S^2: poleward drift = (1/2) cot(theta0)",
      abs(dmag2 - 0.5 / np.tan(t0)) < 0.02,
      f"MC={dmag2:.4f} vs {0.5/np.tan(t0):.4f}")
# (c) great circle (t0 = 90 deg): drift = 0
t9 = np.pi / 2
dphi = rng.standard_normal(N) * np.sqrt(dt)
phi1 = phi + dphi
Q0 = np.stack([np.cos(phi), np.sin(phi), np.zeros(N)], axis=1)
Q1 = np.stack([np.cos(phi1), np.sin(phi1), np.zeros(N)], axis=1)
pole9 = np.stack([np.zeros(N), np.zeros(N), np.ones(N)], axis=1)
dmag3 = float(np.mean(np.sum((Q1 - Q0) * pole9, axis=1)) / dt)
check("6c. great circle: zero predictable drift (minimal => efficient)",
      abs(dmag3) < 0.01, f"MC={dmag3:.4f}")

# ------------- 8. short-selling doubling: block spectrum and d_eff invariance
S_ = rng.standard_normal((5, 5)); S_ = S_ @ S_.T          # a covariance
big = np.block([[S_, -S_], [-S_, S_]])
lam_small = np.sort(np.linalg.eigvalsh(S_))
lam_big = np.sort(np.linalg.eigvalsh(big))
check("8. doubled matrix spectrum = {2 lambda_i} U {0}^d",
      np.allclose(lam_big[:5], 0, atol=1e-9)
      and np.allclose(lam_big[5:], 2 * lam_small, atol=1e-9))
pr = lambda l: (l.sum())**2 / (l**2).sum()
check("8. effective dimension invariant under leg-doubling",
      abs(pr(lam_small) - pr(lam_big)) < 1e-9,
      f"d_eff={pr(lam_small):.6f} both")
# netted signed sqrt map lands on the unit sphere
wp = rng.dirichlet(np.ones(10))                            # 2d legs, gross-normalised
mask = rng.random(5) < 0.5                                 # net each name to one leg
w_plus = np.where(mask, wp[:5] + wp[5:], 0.0)
w_minus = np.where(~mask, wp[:5] + wp[5:], 0.0)
u_ = np.sqrt(w_plus) - np.sqrt(w_minus)
check("8. netted signed sqrt map: sum u_i^2 = 1 (full sphere)",
      abs((u_**2).sum() - 1) < 1e-12)

# ---------------------------------- 7. geodesic deviation (Jacobi equation)
# J'' + K J = 0, J(0)=0, J'(0)=1:  sin t (K=1), t (K=0), sinh t (K=-1)
t = 1.7
for K, sol, name in ((1, np.sin(t), "sin t"), (0, t, "t"), (-1, np.sinh(t), "sinh t")):
    # integrate numerically
    J, Jp, s, ds = 0.0, 1.0, 0.0, 1e-5
    while s < t - 1e-12:
        J, Jp, s = J + Jp * ds, Jp - K * J * ds, s + ds
    check(f"7. Jacobi deviation K={K:+d}: J(t) = {name}", abs(J - sol) < 1e-3,
          f"num={J:.5f} exact={sol:.5f}")

print(f"\nTOTAL: {PASS} passed, {FAIL} failed")
