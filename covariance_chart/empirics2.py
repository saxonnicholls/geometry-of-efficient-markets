"""empirics2.py — FX Levy contrast (minute vs daily) + honest E4 counterexample.

The ghost-rotation detector applied where cycles are real: currency triangles.
Prediction: cycle currents (nonzero Levy area) survive at minute scale,
are gone at daily scale — arbitrage as palindronisation across the RG flow.
"""
import json
import numpy as np
import pandas as pd

rng = np.random.default_rng(11)
BASE = "/Users/Shared/Development/geometry-of-efficient-markets/data/processed/"
OUT = {}

def levy_matrix(returns, per=1.0):
    X = np.vstack([np.zeros(returns.shape[1]), np.cumsum(returns, axis=0)])
    dX = returns
    A = 0.5 * (X[:-1].T @ dX - dX.T @ X[:-1])
    return A * per / returns.shape[0]

def levy_z(R, n_splits=20, B=600):
    """Mean Levy matrix over equal splits vs iid-shuffle null of the same statistic."""
    T, n = R.shape
    splits = np.array_split(np.arange(T), n_splits)
    A_obs = np.mean([levy_matrix(R[s]) for s in splits], axis=0)
    A_null = np.empty((B, n, n))
    for b in range(B):
        Rb = R[rng.integers(0, T, T)]
        A_null[b] = np.mean([levy_matrix(Rb[s]) for s in splits], axis=0)
    Z = A_obs / (A_null.std(axis=0) + 1e-18)
    return A_obs, Z

# ---- FX minute (Dec 2023, 14 pairs) vs FX daily (2015-2023, same pairs) ----
fxm = pd.read_parquet(BASE + "fx_spot_minute_returns.parquet").dropna()
fxd = pd.read_parquet(BASE + "fx_spot_daily_returns.parquet").dropna()
names = [c.replace("C:", "") for c in fxm.columns]
Am, Zm = levy_z(fxm.values, n_splits=20, B=600)
Ad, Zd = levy_z(fxd.values, n_splits=20, B=600)
iu = np.triu_indices(len(names), 1)

def summarize(A, Z, tag):
    o = np.argsort(-np.abs(Z[iu]))
    top = []
    for k in o[:5]:
        i, j = iu[0][k], iu[1][k]
        top.append({"pair": f"{names[i]} vs {names[j]}",
                    "Z": round(float(Z[i, j]), 2)})
    return {"tag": tag,
            "n_sig_2sigma": int((np.abs(Z[iu]) > 2).sum()),
            "n_sig_3sigma": int((np.abs(Z[iu]) > 3).sum()),
            "n_pairs": int(len(iu[0])),
            "max_absZ": round(float(np.abs(Z[iu]).max()), 2),
            "top": top}

OUT["FX_minute"] = summarize(Am, Zm, "minute")
OUT["FX_daily"] = summarize(Ad, Zd, "daily")

# ---- E4 honest counterexample: latitude vs equator, real simulation ----
# BM constrained to the latitude circle; measure (i) ambient increment
# covariance (averaged over the stationary angle) and (ii) the poleward
# component of the MEAN increment. No theory injected anywhere.
def market(lat, N=3_000_000, dt=1e-4):
    phi = rng.uniform(0, 2 * np.pi, N)
    s, c = np.sin(lat), np.cos(lat)
    P0 = np.stack([s * np.cos(phi), s * np.sin(phi), np.full(N, c)], axis=1)
    dphi = rng.standard_normal(N) * np.sqrt(dt) / s          # unit-speed intrinsic BM
    phi1 = phi + dphi
    P1 = np.stack([s * np.cos(phi1), s * np.sin(phi1), np.full(N, c)], axis=1)
    dP = P1 - P0
    pole = np.stack([-c * np.cos(phi), -c * np.sin(phi), np.full(N, s)], axis=1)
    drift_pole = float(np.mean(np.sum(dP * pole, axis=1)) / dt)
    cov = (dP.T @ dP) / N / dt                                # ambient 2nd moment rate
    return drift_pole, cov

d60, C60 = market(np.deg2rad(60))
d90, C90 = market(np.pi / 2)
OUT["E4"] = {
    "drift_latitude_60": round(d60, 4),
    "drift_equator": round(d90, 4),
    "theory_half_cot_60": round(0.5 / np.tan(np.deg2rad(60)), 4),
    "cov_max_abs_difference": float(np.abs(C60 - C90).max()),
    "cov_diagonal_latitude": [round(float(C60[i, i]), 4) for i in range(3)],
    "cov_diagonal_equator": [round(float(C90[i, i]), 4) for i in range(3)],
}

np.savez("/Users/Shared/Development/geometry-of-efficient-markets/covariance_chart/results_arrays2.npz",
         Am=Am, Zm=Zm, Ad=Ad, Zd=Zd, fx_names=np.array(names))
with open("/Users/Shared/Development/geometry-of-efficient-markets/covariance_chart/results2.json", "w") as f:
    json.dump(OUT, f, indent=2)
print(json.dumps(OUT, indent=2))
