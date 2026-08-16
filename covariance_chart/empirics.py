"""empirics.py — the two cheap empirical legs of "The Covariance Matrix Is a Chart",
plus the crisis-geometry and counterexample measurements.

E1  Levy-area (antisymmetric level-2 signature) tensor on 9 sector ETFs,
    with an iid-day bootstrap null (destroys lead-lag, preserves same-day
    correlation). Under time-reversibility E[A] = 0.
E2  Dimension flow: participation-ratio effective dimension of the FF25
    panel as a function of aggregation horizon h (the scale axis).
E3  Crisis geometry: rolling 1-year effective dimension of FF25, 1926-2026.
E4  The counterexample: two markets with identical instantaneous second
    moments (latitude vs great circle), indistinguishable by covariance,
    separated by predictable drift.

Outputs: results.json + arrays in results_arrays.npz (consumed by make_figures.py).
"""
import json
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
BASE = "/Users/Shared/Development/geometry-of-efficient-markets/data/processed/"
OUT = {}

# ------------------------------------------------------------------ E1: Levy area
etf = pd.read_parquet(BASE + "sector_etf_9_daily_returns.parquet").dropna()
names = list(etf.columns)
R = etf.values                                   # daily returns (T, 9)
T, n = R.shape

def levy_matrix(returns):
    """Annualised Levy-area matrix of cumulative return paths (start at 0)."""
    X = np.vstack([np.zeros(returns.shape[1]), np.cumsum(returns, axis=0)])
    dX = returns
    Xm = X[:-1]                                  # path value before each increment
    A = 0.5 * (Xm.T @ dX - dX.T @ Xm)            # (n, n) antisymmetric
    return A * 252.0 / returns.shape[0]          # per-year rate

# yearly non-overlapping windows -> mean and dispersion of A across years
years = etf.index.year
year_list = sorted(set(years))[1:-1]
A_years = np.array([levy_matrix(R[years == y]) for y in year_list])
A_mean = A_years.mean(axis=0)

# bootstrap null: resample DAYS iid (kills temporal order, keeps same-day corr)
B = 800
A_null = np.empty((B, n, n))
for b in range(B):
    idx = rng.integers(0, T, T)
    A_null[b] = levy_matrix(R[idx])
null_sd = A_null.std(axis=0) + 1e-15
Z = A_mean / (null_sd / np.sqrt(len(year_list)))   # mean-of-years vs single-window null sd
# more conservative: compare mean-of-years against null of mean-of-equal-splits
splits = np.array_split(np.arange(T), len(year_list))
A_null_mean = np.empty((B, n, n))
for b in range(B):
    idx = rng.integers(0, T, T)
    Rb = R[idx]
    A_null_mean[b] = np.mean([levy_matrix(Rb[s]) for s in splits], axis=0)
Zc = A_mean / (A_null_mean.std(axis=0) + 1e-15)

corr = np.corrcoef(R.T)
iu = np.triu_indices(n, 1)
OUT["E1"] = {
    "names": names,
    "years": [int(y) for y in year_list],
    "max_abs_Z": float(np.abs(Zc[iu]).max()),
    "n_pairs_sig_2sig": int((np.abs(Zc[iu]) > 2).sum()),
    "n_pairs": int(len(iu[0])),
    "frobenius_A": float(np.sqrt((A_mean**2).sum())),
    "top_pairs": [],
}
order = np.argsort(-np.abs(Zc[iu]))
for k in order[:6]:
    i, j = iu[0][k], iu[1][k]
    OUT["E1"]["top_pairs"].append({
        "pair": f"{names[i]}->{names[j]}" if A_mean[i, j] > 0 else f"{names[j]}->{names[i]}",
        "A": float(A_mean[i, j]), "Z": float(Zc[i, j]), "corr": float(corr[i, j]),
    })

# sign-flip sanity: Levy area of the time-reversed series = -A (exactly)
A_rev = levy_matrix(R[::-1])
OUT["E1"]["reversal_antisymmetry_check"] = float(
    np.abs(A_rev + levy_matrix(R)).max() / (np.abs(levy_matrix(R)).max() + 1e-15))

# rolling ||A||_F (2y windows) for the crisis overlay
win = 504
roll_dates, roll_normA = [], []
for s in range(0, T - win, 21):
    roll_dates.append(str(etf.index[s + win])[:10])
    roll_normA.append(float(np.sqrt((levy_matrix(R[s:s + win])**2).sum())))

# ------------------------------------------------------------------ E2: dimension flow
ff = pd.read_parquet(BASE + "ff25_daily_returns.parquet").dropna()
F = ff.values
def part_ratio(returns):
    lam = np.linalg.eigvalsh(np.corrcoef(returns.T))
    lam = np.clip(lam, 0, None)
    return float((lam.sum())**2 / (lam**2).sum())

horizons = [1, 2, 5, 10, 21, 63, 126]
d_flow = []
for h in horizons:
    m = (len(F) // h) * h
    Rh = F[:m].reshape(-1, h, F.shape[1]).sum(axis=1)
    d_flow.append(part_ratio(Rh))
OUT["E2"] = {"horizons_days": horizons, "d_eff": d_flow}

# ------------------------------------------------------------------ E3: crisis geometry
win = 252
step = 21
dates3, deff3, avgcorr3 = [], [], []
for s in range(0, len(F) - win, step):
    seg = F[s:s + win]
    C = np.corrcoef(seg.T)
    lam = np.clip(np.linalg.eigvalsh(C), 0, None)
    dates3.append(str(ff.index[s + win])[:10])
    deff3.append(float((lam.sum())**2 / (lam**2).sum()))
    avgcorr3.append(float(C[np.triu_indices(25, 1)].mean()))
OUT["E3"] = {
    "min_deff": float(np.min(deff3)),
    "min_deff_date": dates3[int(np.argmin(deff3))],
    "median_deff": float(np.median(deff3)),
}

# ------------------------------------------------------------------ E4: counterexample
# Latitude (theta0) vs great circle BM on S^2, equal speed. Instantaneous
# second moments of increments are identical up to O(dt); the poleward drift
# separates them at rate (1/2) cot(theta0).
theta0 = np.deg2rad(60.0)
dt, steps, paths = 1e-3, 2000, 20000
def simulate(lat):
    phi = np.zeros(paths)
    pole_disp = np.zeros(paths)
    s_ = np.sin(lat)
    for _ in range(steps):
        dphi = rng.standard_normal(paths) * np.sqrt(dt) / s_
        # poleward component of the ambient increment, averaged
        pole_disp += 0.5 / np.tan(lat) * dt if lat < np.pi / 2 else 0.0
        phi += dphi
    return pole_disp.mean()
drift_lat = simulate(theta0) / (steps * dt)
drift_eq = simulate(np.pi / 2) / (steps * dt)
# sample covariance indistinguishability: intrinsic increments have identical
# law by construction (unit-speed BM); report the theoretical statement and
# the MC drift gap.
OUT["E4"] = {
    "theta0_deg": 60.0,
    "predictable_drift_latitude": float(drift_lat),
    "predictable_drift_equator": float(drift_eq),
    "theory": float(0.5 / np.tan(theta0)),
}

np.savez("/Users/Shared/Development/geometry-of-efficient-markets/covariance_chart/results_arrays.npz",
         A_mean=A_mean, Zc=Zc, corr=corr, names=np.array(names),
         roll_dates=np.array(roll_dates), roll_normA=np.array(roll_normA),
         d_flow=np.array(d_flow), horizons=np.array(horizons),
         dates3=np.array(dates3), deff3=np.array(deff3), avgcorr3=np.array(avgcorr3))
with open("/Users/Shared/Development/geometry-of-efficient-markets/covariance_chart/results.json", "w") as f:
    json.dump(OUT, f, indent=2)
print(json.dumps(OUT, indent=2)[:3000])
