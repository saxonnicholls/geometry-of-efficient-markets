"""amm_checks.py — verification suite for "The Geometry of Automated Market
Making". Every identity in the paper, simulated or computed exactly.

  1. G3M value law: an arbitraged geometric-mean pool with weight w has
     value V(S) = V0 (S/S0)^w, exactly.
  2. The headline identity: log V_CRP - log V_LP = gamma* t with
     gamma* = (1/2) w (1-w) sigma^2 — LVR is Fernholz's excess growth rate,
     verified by simulation at w = 1/2 and w = 0.2.
  3. The MMRT dollar-gamma form: LVR rate = -(1/2) sigma^2 S^2 V''(S)
     equals gamma* V for the G3M family.
  4. Static replication: LP payoff = cash + forward - option strip with
     density |V''(K)|; discrete-strike replication converges.
  5. Impermanent loss closed form: IL(r) = 2 sqrt(r)/(1+r) - 1 (CPMM).
  6. The zero-IL inverse pool: CPMM of a token and its exact inverse has
     constant value 2 sqrt(kc) under arbitrage across a 10x price sweep;
     an imperfect inverse (funding basis) breaks the pin measurably.

Dependencies: numpy.
"""
import numpy as np

rng = np.random.default_rng(33)
PASS = FAIL = 0
def check(name, ok, detail=""):
    global PASS, FAIL
    PASS, FAIL = PASS + ok, FAIL + (not ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")

# ---------------------------------------------------------------- 1. G3M law
# pool holds x risky (price S), y cash, invariant x^w y^(1-w) = k; arbitrage
# sets marginal price = S. Then x = w V / S, y = (1-w) V, and V = C S^w.
def g3m_value(S, w, k):
    # x^w y^(1-w) = k with x = wV/S, y = (1-w)V  =>  V = k (S/w)^w (1/(1-w))^(1-w)...
    # derive: (wV/S)^w ((1-w)V)^(1-w) = k => V (w/S)^w (1-w)^(1-w) = k
    return k / ((w / S) ** w * (1 - w) ** (1 - w))
w = 0.3; k = 1.0
S0, S1 = 1.7, 4.1
r = g3m_value(S1, w, k) / g3m_value(S0, w, k)
check("1. G3M value law V ~ S^w (arbitraged pool)",
      abs(r - (S1 / S0) ** w) < 1e-12, f"ratio={r:.6f} vs {(S1/S0)**w:.6f}")

# ------------------------------------------- 2. LVR = gamma* (the identity)
def simulate_identity(w, sigma, T=2.0, steps=100_000):
    dt = T / steps
    S = 1.0
    V_lp0 = g3m_value(S, w, 1.0)
    # constant-mix self-financing portfolio, same initial value
    V_crp = V_lp0
    for _ in range(steps):
        z = rng.standard_normal() * np.sqrt(dt)
        ret = np.exp(-0.5 * sigma**2 * dt + sigma * z)   # driftless GBM
        S_new = S * ret
        V_crp = V_crp * (w * (S_new / S) + (1 - w))       # rebalance each step
        S = S_new
    V_lp = g3m_value(S, w, 1.0)
    return np.log(V_crp) - np.log(V_lp), T

for w_, sig in ((0.5, 0.6), (0.2, 0.6)):
    gaps = np.array([simulate_identity(w_, sig, T=2.0, steps=20_000)[0]
                     for _ in range(30)])
    gamma_star = 0.5 * w_ * (1 - w_) * sig**2
    est = gaps.mean() / 2.0
    se = gaps.std() / np.sqrt(len(gaps)) / 2.0
    check(f"2. log V_CRP - log V_LP = gamma* t  (w={w_})",
          abs(est - gamma_star) < 3 * se + 2e-4,
          f"sim={est:.5f}/yr vs gamma*={gamma_star:.5f}/yr")

# ------------------------------------------- 3. MMRT dollar-gamma = gamma* V
S_ = 2.3; w_ = 0.35
h = 1e-4
Vpp = (g3m_value(S_ + h, w_, 1.0) - 2 * g3m_value(S_, w_, 1.0)
       + g3m_value(S_ - h, w_, 1.0)) / h**2
sigma = 0.5
lvr_gamma = -0.5 * sigma**2 * S_**2 * Vpp
lvr_fern = 0.5 * w_ * (1 - w_) * sigma**2 * g3m_value(S_, w_, 1.0)
check("3. -(1/2) sigma^2 S^2 V'' = gamma* V (dollar-gamma = Fernholz)",
      abs(lvr_gamma - lvr_fern) / lvr_fern < 1e-6,
      f"{lvr_gamma:.6f} vs {lvr_fern:.6f}")

# ------------------------------------------- 4. static strip replication
# CPMM: V(S) = 2 sqrt(kS); replicate with V(F) + V'(F)(S-F) - puts/calls strip
kk, F = 1.0, 1.0
V = lambda s: 2 * np.sqrt(kk * s)
Ks_put = np.linspace(0.02, F, 4000)
Ks_call = np.linspace(F, 25.0, 8000)
dens = lambda K: np.sqrt(kk) / (2 * K**1.5)             # |V''(K)|
Sgrid = np.array([0.1, 0.4, 0.8, 1.0, 1.6, 3.0, 8.0])
rep = []
for s in Sgrid:
    puts = np.trapezoid(dens(Ks_put) * np.clip(Ks_put - s, 0, None), Ks_put)
    calls = np.trapezoid(dens(Ks_call) * np.clip(s - Ks_call, 0, None), Ks_call)
    rep.append(V(F) + (np.sqrt(kk / F)) * (s - F) - puts - calls)
err = np.abs(np.array(rep) - V(Sgrid)).max()
check("4. LP = index - option strip (Carr-Madan, density sqrt(k)/2K^1.5)",
      err < 5e-3, f"max replication error {err:.1e} (strike truncation)")

# ------------------------------------------- 5. impermanent loss closed form
r_ = 3.7
il_formula = 2 * np.sqrt(r_) / (1 + r_) - 1
V_hold = 0.5 * r_ + 0.5                                  # HODL of initial 50/50
V_pool = np.sqrt(r_)                                     # 2sqrt(kS)/2sqrt(k), S0=1
check("5. IL(r) = 2 sqrt(r)/(1+r) - 1", abs(V_pool / V_hold - 1 - il_formula) < 1e-12,
      f"IL(3.7)={il_formula:.4f}")

# ------------------------------------------- 6. the zero-IL inverse pool
# tokens T (price p) and T* (price c/p); CPMM x y = k arbitraged:
# y/x = p/p* => closed form x = sqrt(k c)/p... value = x p + y p*
c = 4.0; kpool = 9.0
def inverse_pool_value(p, eps=0.0):
    pstar = c / p**(1 + eps)                             # eps = funding basis
    xx = np.sqrt(kpool * pstar / p)
    yy = np.sqrt(kpool * p / pstar)
    return xx * p + yy * pstar
ps = np.geomspace(0.5, 5.0, 200)                         # 10x sweep
vals = np.array([inverse_pool_value(p) for p in ps])
check("6. perfect-inverse pool value pinned at 2 sqrt(k c)",
      np.abs(vals - 2 * np.sqrt(kpool * c)).max() < 1e-9,
      f"value={vals[0]:.6f} across 10x price sweep")
vals_eps = np.array([inverse_pool_value(p, eps=0.05) for p in ps])
drift = np.abs(vals_eps - 2 * np.sqrt(kpool * c)).max() / (2 * np.sqrt(kpool * c))
check("6. imperfect inverse (5% basis) breaks the pin measurably",
      drift > 0.005, f"max deviation {100*drift:.1f}% of pool value")

print(f"\nTOTAL: {PASS} passed, {FAIL} failed")
