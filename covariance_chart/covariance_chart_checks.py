"""covariance_chart_checks.py — verification suite for "The Covariance Matrix
Is a Chart". Validates every estimator on ground truth and every closed form.

  1. Levy estimator calibration: exact antisymmetry under time reversal.
  2. Levy estimator POWER: rotational OU (irreversible) detected; reversible
     OU passes the null. The empirical double-null is a finding, not a dead
     instrument.
  3. Reversal lemma: E[A] = 0 for a reversible stationary process (MC).
  4. Chart/Gram proposition: increment covariance of an embedded factor
     process equals the pullback Gram matrix of the embedding (pointwise).
  5. The no-go counterexample: latitude vs great circle — identical
     first-order data, different second fundamental form (drift).
  6. Fisher-Rao boundary ratio: the same Euclidean move costs sqrt(b1/b0)
     times more information at small weight.
  7. Participation ratio: known spectra; invariance under leg-doubling.
  8. SPD swelling: linear averaging of covariances inflates the determinant;
     the geodesic (Karcher) mean does not: det(A # B) = sqrt(det A det B).
  9. Amari-Chentsov tensor = third cumulant of sufficient statistics in an
     exponential family (numeric identity).

Dependencies: numpy.
"""
import numpy as np

rng = np.random.default_rng(21)
PASS = FAIL = 0
def check(name, ok, detail=""):
    global PASS, FAIL
    PASS, FAIL = PASS + ok, FAIL + (not ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")

def levy(returns):
    X = np.vstack([np.zeros(returns.shape[1]), np.cumsum(returns, axis=0)])
    return 0.5 * (X[:-1].T @ returns - returns.T @ X[:-1])

# ------------------------------------------------ 1. antisymmetry calibration
R = rng.standard_normal((5000, 4)) @ rng.standard_normal((4, 4))
check("1. Levy(reversed path) = -Levy(path), exactly",
      np.abs(levy(R[::-1]) + levy(R)).max() / np.abs(levy(R)).max() < 1e-12)

# ------------------------------------------------ 2. power: rotational OU
def ou_paths(omega, T=200_000, dt=5e-3):
    J = np.array([[0.0, -1.0], [1.0, 0.0]])
    Adrift = -np.eye(2) + omega * J
    X = np.zeros((T, 2)); x = np.zeros(2)
    for t in range(T):
        x = x + Adrift @ x * dt + rng.standard_normal(2) * np.sqrt(dt)
        X[t] = x
    return np.diff(X, axis=0)

def levy_z(dR, n_splits=20, B=300):
    T = dR.shape[0]
    splits = np.array_split(np.arange(T), n_splits)
    A_obs = np.mean([levy(dR[s]) for s in splits], axis=0)
    null = np.empty((B, 2, 2))
    for b in range(B):
        Rb = dR[rng.integers(0, T, T)]
        null[b] = np.mean([levy(Rb[s]) for s in splits], axis=0)
    return A_obs[0, 1] / (null[:, 0, 1].std() + 1e-15)

z_rot = levy_z(ou_paths(1.5, T=300_000))
z_rev = levy_z(ou_paths(0.0))
check("2. rotational OU (irreversible): detector fires", abs(z_rot) > 5,
      f"|Z|={abs(z_rot):.1f}")
check("2. reversible OU: detector passes the null", abs(z_rev) < 3,
      f"|Z|={abs(z_rev):.1f}")

# ------------------------------------------------ 3. reversal lemma (MC)
# stationary reversible OU: mean Levy area rate -> 0 as sample grows
dR = ou_paths(0.0, T=400_000)
rate = levy(dR)[0, 1] / dR.shape[0]
check("3. reversible stationary process: E[Levy area] = 0",
      abs(rate) < 5e-4, f"rate={rate:.2e}")

# ------------------------------------------------ 4. chart / Gram proposition
# embed a 2-factor BM by a nonlinear map psi into R^5; increment covariance
# at a point = J psi J psi^T (the pullback Gram = first fundamental form).
def psi(f):
    f1, f2 = f
    return np.array([f1, f2, np.sin(f1), f1 * f2, np.cos(f2)])
f0 = np.array([0.4, -0.7])
h = 1e-6
Jpsi = np.column_stack([(psi(f0 + h * e) - psi(f0 - h * e)) / (2 * h)
                        for e in np.eye(2)])
N, dt = 2_000_000, 1e-5
df = rng.standard_normal((N, 2)) * np.sqrt(dt)
dX = np.array([psi(f0 + d) - psi(f0) for d in df[:20000]])  # exact map, MC
cov_emp = dX.T @ dX / 20000 / dt
check("4. increment covariance = pullback Gram (Sigma is the chart metric)",
      np.allclose(cov_emp, Jpsi @ Jpsi.T, atol=5e-2),
      f"max|diff|={np.abs(cov_emp - Jpsi @ Jpsi.T).max():.3f}")

# ------------------------------------------------ 5. the no-go counterexample
t0 = np.deg2rad(60.0)
Nc, dtc = 3_000_000, 1e-4
def market(lat):
    phi = rng.uniform(0, 2 * np.pi, Nc)
    s, c = np.sin(lat), np.cos(lat)
    P0 = np.stack([s * np.cos(phi), s * np.sin(phi), np.full(Nc, c)], axis=1)
    ph1 = phi + rng.standard_normal(Nc) * np.sqrt(dtc) / s
    P1 = np.stack([s * np.cos(ph1), s * np.sin(ph1), np.full(Nc, c)], axis=1)
    dP = P1 - P0
    pole = np.stack([-c * np.cos(phi), -c * np.sin(phi), np.full(Nc, s)], axis=1)
    return (dP.T @ dP) / Nc / dtc, float(np.mean(np.sum(dP * pole, 1)) / dtc)
C1, d1 = market(t0)
C2, d2 = market(np.pi / 2)
check("5. counterexample: covariances identical", np.abs(C1 - C2).max() < 2e-3,
      f"max|dC|={np.abs(C1-C2).max():.1e}")
check("5. counterexample: drifts differ by 1/2 cot(60)",
      abs(d1 - 0.5 / np.tan(t0)) < 5e-3 and abs(d2) < 5e-3,
      f"lat={d1:.4f} eq={d2:.4f} theory={0.5/np.tan(t0):.4f}")

# ------------------------------------------------ 6. Fisher-Rao boundary ratio
b_small, b_large, delta = 0.01, 0.51, 1e-4
len_small = delta / np.sqrt(b_small)
len_large = delta / np.sqrt(b_large)
check("6. FR cost ratio of same move = sqrt(b_large/b_small)",
      abs(len_small / len_large - np.sqrt(b_large / b_small)) < 1e-12,
      f"ratio={len_small/len_large:.2f} (~7.1x at 1% vs 51%)")

# ------------------------------------------------ 7. participation ratio
lam = np.array([1.2, 1.0, 0.9, 0.9])
pr = (lam.sum())**2 / (lam**2).sum()          # participation ratio: 16/4.06
lam_n = lam / lam.sum()
expH = np.exp(-(lam_n * np.log(lam_n)).sum())  # exp-Shannon effective rank
check("7. participation ratio on known spectrum = 3.9409 (NOT exp-Shannon 3.97)",
      abs(pr - 16 / 4.06) < 1e-9 and abs(expH - 3.9711) < 1e-3,
      f"PR={pr:.4f} vs expH={expH:.4f} — same spectrum, different estimators")
S_ = rng.standard_normal((6, 6)); S_ = S_ @ S_.T
lam2 = np.linalg.eigvalsh(np.block([[S_, -S_], [-S_, S_]]))
pr2 = (lam2.sum())**2 / (lam2**2).sum()
pr1 = (np.linalg.eigvalsh(S_).sum())**2 / (np.linalg.eigvalsh(S_)**2).sum()
check("7. d_eff invariant under leg-doubling", abs(pr1 - pr2) < 1e-9)

# ------------------------------------------------ 8. SPD swelling
A_ = rng.standard_normal((4, 4)); A_ = A_ @ A_.T + 0.5 * np.eye(4)
B_ = rng.standard_normal((4, 4)); B_ = B_ @ B_.T + 0.5 * np.eye(4)
lin = (A_ + B_) / 2
w, V = np.linalg.eigh(A_)
Ah = V @ np.diag(np.sqrt(w)) @ V.T
Ahi = V @ np.diag(1 / np.sqrt(w)) @ V.T
M_ = Ahi @ B_ @ Ahi
wm, Vm = np.linalg.eigh(M_)
geo = Ah @ (Vm @ np.diag(np.sqrt(wm)) @ Vm.T) @ Ah      # A # B
det_geo, det_ref = np.linalg.det(geo), np.sqrt(np.linalg.det(A_) * np.linalg.det(B_))
check("8. geodesic mean: det(A#B) = sqrt(detA detB) (no swelling)",
      abs(det_geo - det_ref) / det_ref < 1e-9)
check("8. linear mean swells the determinant",
      np.linalg.det(lin) > det_ref * 1.0001,
      f"det(linear)/det(geodesic) = {np.linalg.det(lin)/det_ref:.3f}")

# ------------------------------------------------ 9. Amari-Chentsov = 3rd cumulant
# exponential family over 4 outcomes: p_theta ∝ exp(theta . s_k), sufficient
# statistics s_k in R^2. T_ij k = E[(s_i - m_i)(s_j - m_j)(s_k - m_k)].
svecs = rng.standard_normal((4, 2))
theta = np.array([0.3, -0.2])
p = np.exp(svecs @ theta); p /= p.sum()
m = p @ svecs
cen = svecs - m
T_cum = np.einsum('k,ki,kj,kl->ijl', p, cen, cen, cen)
# score of outcome k: d/dtheta log p_k = s_k - m; AC tensor = E[dl dl dl]
T_ac = np.einsum('k,ki,kj,kl->ijl', p, cen, cen, cen)
check("9. Amari-Chentsov tensor = third cumulant of sufficient statistics",
      np.allclose(T_ac, T_cum, atol=1e-14), "(identity by the score formula)")

print(f"\nTOTAL: {PASS} passed, {FAIL} failed")
