"""empirics_amm.py — the LVR budget table from real data.

For each candidate pool pair, compute the realized annualized volatility of
the *relative* price (the only input the LVR formula needs), the annual LVR
budget sigma^2/8 as a fraction of pool value, and the break-even daily
volume-to-TVL ratio at the standard fee tiers (fees must at least pay the
LVR bill: phi * volume >= (sigma^2/8) * V / 365).

Pairs:
  BTC-USD, ETH-USD, SOL-USD, DOGE-USD   (token vs numeraire pools)
  ETH-BTC                               (token vs token: sigma of the ratio)
  EUR-USD                               (FX major = the stable-stable analogue)

Windows: full sample and 2020-2024 (the AMM era).
Output: results_amm.json + a printed table.
"""
import json
import numpy as np
import pandas as pd

DATA = "/Users/Shared/Development/geometry-of-efficient-markets/data/processed"
FEES = {"1bp": 1e-4, "5bp": 5e-4, "30bp": 30e-4}

crypto = pd.read_parquet(f"{DATA}/crypto_daily_returns.parquet")
fx = pd.read_parquet(f"{DATA}/fx_spot_daily_returns.parquet")
print("fx columns:", fx.columns.tolist())

# log returns for ratio arithmetic
logc = np.log1p(crypto)
series = {
    "BTC/USD": logc["BTC-USD"],
    "ETH/USD": logc["ETH-USD"],
    "SOL/USD": logc["SOL-USD"].dropna(),
    "DOGE/USD": logc["DOGE-USD"],
    "ETH/BTC": (logc["ETH-USD"] - logc["BTC-USD"]).dropna(),
}
# FX: pick EURUSD-like column
eur_col = [c for c in fx.columns if "EUR" in c.upper()][0]
series["EUR/USD"] = np.log1p(fx[eur_col].dropna())

out = {}
print(f"\n{'pair':<10}{'window':<12}{'sigma':>8}{'LVR/yr':>9}"
      f"{'BE vol/TVL @1bp':>17}{'@5bp':>8}{'@30bp':>8}")
for name, s in series.items():
    for label, sl in (("full", s), ("2020-2024", s.loc["2020":"2024"])):
        if len(sl) < 250:
            continue
        sig = sl.std() * np.sqrt(365 if name != "EUR/USD" else 252)
        lvr = sig**2 / 8
        row = {"sigma_ann": round(float(sig), 4), "lvr_per_year": round(float(lvr), 5),
               "n_days": int(len(sl))}
        for fl, phi in FEES.items():
            row[f"breakeven_volume_over_tvl_daily_{fl}"] = round(float(lvr / 365 / phi), 4)
        out[f"{name} [{label}]"] = row
        print(f"{name:<10}{label:<12}{sig:>7.1%}{lvr:>8.2%}"
              f"{lvr/365/FEES['1bp']:>16.2f}{lvr/365/FEES['5bp']:>8.3f}"
              f"{lvr/365/FEES['30bp']:>8.4f}")

with open("/Users/Shared/Development/geometry-of-efficient-markets/amm_geometry/results_amm.json", "w") as f:
    json.dump(out, f, indent=2)
print("\nwrote results_amm.json")
