"""Daily versus weekly versus monthly rebalancing, on daily data, same rules as backtest.py.

Fixed before the run:
- One daily price path. A strategy sets target weights on its rebalance days and drifts in between.
- EW: equal weight at daily, weekly (last trading day of the week) and monthly (last trading day of the month)
  rebalancing. Cover (Jeffreys alpha=1/2, sparse alpha=1/N) at daily and monthly: the integral averages the
  constant-rebalanced portfolios of that same frequency (daily relatives for daily, monthly relatives for monthly).
- Weights for a period use only earlier prices. Importance sampling from the prior, 50,000 draws, two seeds.
- Costs: one-way turnover times c, for c = 0, 10 and 25 bps. Breakeven cost against monthly EW is reported.
- Missing cells (-99.99) are set to a zero return; the count is printed.
"""
import sys, io, zipfile
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np, pandas as pd
from test_cover_up_backtest import ff_section, PROC

M = 50000


def load_ff25_daily():
    r = ff_section("25_Portfolios_5x5_Daily_CSV.zip", "Average Value Weighted Returns -- Daily") / 100.0
    r.index = pd.to_datetime(r.index, format="%Y%m%d")
    miss = int(r.isna().sum().sum())
    return r.fillna(0.0), miss


def period_ends(idx, freq):
    s = pd.Series(np.arange(len(idx)), index=idx)
    if freq == "D":
        return np.ones(len(idx), bool)
    key = idx.to_period("W" if freq == "W" else "M")
    last = s.groupby(key).transform("max").values
    return np.arange(len(idx)) == last


def up_path(Xp, alpha, seed):
    """Cover's weights per period from period relatives Xp (P, N), by importance sampling."""
    rng = np.random.default_rng(seed)
    P, N = Xp.shape
    B = rng.dirichlet(np.full(N, alpha), M)
    lw = np.zeros(M); out = np.empty((P, N)); mness = M
    for t in range(P):
        p = np.exp(lw - lw.max()); p /= p.sum()
        mness = min(mness, 1.0 / (p ** 2).sum())
        out[t] = p @ B; out[t] /= out[t].sum()
        lw += np.log(np.maximum(B @ Xp[t], 1e-300))
    return out, mness


def simulate(X, reb, targets):
    """X (T,N) daily relatives; reb (T,) bool, True when the period ENDS that day (rebalance at next open).
    targets: (number of periods, N) weights for each period, the first period starting on day 0."""
    T, N = X.shape
    g = np.empty(T); to = np.zeros(T)
    k = 0; held = targets[0].copy(); start = True
    for t in range(T):
        if start:
            tgt = targets[k]
            to[t] = 0.0 if t == 0 else 0.5 * np.abs(tgt - held).sum()
            held = tgt.copy(); start = False
        rp = held @ X[t]; g[t] = rp - 1; held = held * X[t] / rp
        if reb[t]:
            k += 1; start = True
    return g, to


def summarise(g, to, years):
    lg = np.log1p(g)
    out = {}
    for c in (0.0, 0.0010, 0.0025):
        out[c] = (lg.sum() + np.log1p(-c * to).sum()) / years
    return out, to.sum() / years


def run(name, R):
    X = (1 + R).values; T, N = X.shape
    years = (R.index[-1] - R.index[0]).days / 365.25
    rows = {}
    for freq in ("D", "W", "M"):
        reb = period_ends(R.index, freq)
        P = int(reb.sum()) + (0 if reb[-1] else 1)
        rows[f"EW {freq}"] = simulate(X, reb, np.full((P, N), 1 / N))
        if freq in ("D", "M"):
            # period relatives
            pid = np.concatenate([[0], np.cumsum(reb)[:-1]])
            Xp = np.exp(pd.DataFrame(np.log(X)).groupby(pid).sum().values)
            for lab, a in (("Cover J", 0.5), ("Cover S", 1.0 / N)):
                w0, e0 = up_path(Xp, a, 1); w1, e1 = up_path(Xp, a, 2)
                rows[f"{lab} {freq}"] = simulate(X, reb, 0.5 * (w0 + w1))
                print(f"  {name} {lab} {freq}: seeds differ by L1 {np.abs(w0 - w1).sum(1).mean():.4f} on average, "
                      f"min ESS {min(e0, e1):.0f} of {M}", flush=True)
    base, _ = summarise(*rows["EW M"], years)
    tab = []
    for lab, (g, to) in rows.items():
        s, tpa = summarise(g, to, years)
        gain = s[0.0] - base[0.0]; extra_turn = tpa - summarise(*rows["EW M"], years)[1]
        be = gain / extra_turn if extra_turn > 1e-9 else np.nan
        tab.append(dict(strategy=lab, gross=np.expm1(s[0.0]), net10=np.expm1(s[0.0010]), net25=np.expm1(s[0.0025]),
                        turnover_pa=tpa, breakeven_bps_vs_EW_M=be * 1e4))
    df = pd.DataFrame(tab).set_index("strategy")
    print(f"{name}: {R.index[0].date()} to {R.index[-1].date()}, {T} days, N={N}, {years:.1f} years")
    print(df.to_string(float_format=lambda x: f"{x:9.4f}"), flush=True)
    return df


if __name__ == "__main__":
    r, miss = load_ff25_daily()
    print(f"FF25 daily: {r.shape}, missing cells set to 0: {miss}", flush=True)
    full = run("FF25", r)
    run("FF25 since 1976", r.loc["1976":])
    sec = pd.read_parquet(PROC + "sector_etf_9_daily_returns.parquet")
    run("Sectors", sec)
