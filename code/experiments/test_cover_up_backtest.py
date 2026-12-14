"""Cover's universal portfolio on real data: a pre-registered monthly backtest.

Rules fixed before any run (no tuning afterwards):
- Monthly rebalancing. Weights for month t use price relatives up to month t-1 only.
- Strategies: CAP (cap-weighted, FF25 only), BH (buy and hold from equal weights), EW (monthly 1/N CRP),
  UP-J (Cover, Dirichlet(1/2) Jeffreys prior), UP-S (Cover, Dirichlet(1/N): alpha0 = 1, sparse),
  BCRP (best constant-rebalanced portfolio in hindsight: an oracle, reference only, not investable).
- Cover's integral: sequential Monte Carlo. M particles from the prior, weighted by exact accumulated wealth;
  when the effective sample size falls below M/2, systematic resampling then K geodesic random-walk
  Metropolis moves on the sphere u = sqrt(b) against the exact posterior over the history so far.
  Two independent seeds; their difference is the reported Monte Carlo error.
- Costs: one-way turnover times 10 bps, deducted each month. Turnover is measured against drifted weights.
"""
import io, sys, zipfile, json
import numpy as np
import pandas as pd
from scipy.optimize import minimize

FF = "/Users/Shared/Development/geometry-of-efficient-markets/data/raw/fama_french/"
PROC = "/Users/Shared/Development/geometry-of-efficient-markets/data/processed/"
COST = 0.0010
import os
REJUVENATE = os.environ.get('UP_REJUVENATE', '0') == '1'  # off: plain importance sampling from the prior (exact in expectation); its ESS is reported


def ff_section(zname, title, nrows_hint=None):
    text = zipfile.ZipFile(FF + zname).read(zipfile.ZipFile(FF + zname).namelist()[0]).decode("latin-1")
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == title)
    header = lines[start + 1]
    rows = []
    for l in lines[start + 2:]:
        if not l.strip() or not l.strip()[0].isdigit():
            break
        rows.append(l)
    df = pd.read_csv(io.StringIO(header + "\n" + "\n".join(rows)), index_col=0)
    df.index = df.index.astype(str).str.strip()
    df = df.apply(pd.to_numeric, errors="coerce")
    df[(df <= -99.99) | (df == -999)] = np.nan
    return df


def load_ff25():
    r = ff_section("25_Portfolios_5x5_CSV.zip", "Average Value Weighted Returns -- Monthly") / 100.0
    n = ff_section("25_Portfolios_5x5_CSV.zip", "Number of Firms in Portfolios")
    s = ff_section("25_Portfolios_5x5_CSV.zip", "Average Market Cap")
    cap = (n * s).reindex(r.index)
    idx = pd.to_datetime(r.index, format="%Y%m")
    r.index = idx; cap.index = idx
    assert r.isna().sum().sum() == 0, "FF25 monthly has missing returns"
    return r, cap


def load_sectors():
    d = pd.read_parquet(PROC + "sector_etf_9_daily_returns.parquet")
    m = (1 + d).resample("ME").prod() - 1
    return m


def load_market():
    f = pd.read_parquet(PROC + "ff5_factors_daily.parquet")
    mkt = (1 + f["Mkt-RF"] + f["RF"]).resample("ME").prod() - 1
    rf = (1 + f["RF"]).resample("ME").prod() - 1
    return mkt, rf


# ---------- Cover's universal portfolio by sequential Monte Carlo ----------
def up_smc(X, alpha, M=10000, K=5, seed=0):
    """X: (T, N) price relatives. Returns (T, N): row t is the weight held in month t (uses X[:t])."""
    rng = np.random.default_rng(seed)
    T, N = X.shape
    B = rng.dirichlet(np.full(N, alpha), M)
    lw = np.zeros(M)
    out = np.empty((T, N)); ess_log = []; acc_log = []
    step = 0.3
    logX = None

    def log_target(Bm, t):  # exact log-wealth over months 0..t-1 plus Dirichlet log-prior (density on the simplex)
        w = np.log(np.maximum(Bm @ X[:t].T, 1e-300)).sum(1) if t > 0 else np.zeros(len(Bm))
        return w + (alpha - 1.0) * np.log(np.maximum(Bm, 1e-300)).sum(1)

    for t in range(T):
        p = np.exp(lw - lw.max()); p /= p.sum()
        ess = 1.0 / (p ** 2).sum(); ess_log.append(ess)
        if REJUVENATE and ess < M / 2:
            # systematic resampling
            u0 = (rng.random() + np.arange(M)) / M
            idx = np.minimum(np.searchsorted(np.cumsum(p), u0), M - 1)
            B = B[idx]; lw = np.zeros(M)
            # geodesic random-walk Metropolis on the sphere; on-sphere density of b = u^2 is
            # W(b) * prod |u_i|^(2 alpha - 1) (the Jacobian of u -> u^2 turns Dirichlet(alpha) into that)
            U = np.sqrt(B)
            cur = log_target(B, t) - (alpha - 1.0) * np.log(np.maximum(B, 1e-300)).sum(1) \
                + (2 * alpha - 1.0) * np.log(np.maximum(U, 1e-300)).sum(1)
            acc_tot = 0
            for _ in range(K):
                Z = rng.normal(size=(M, N))
                Z -= (Z * U).sum(1, keepdims=True) * U
                Z /= np.linalg.norm(Z, axis=1, keepdims=True)
                th = step * rng.normal(size=(M, 1))
                Up = np.abs(U * np.cos(th) + Z * np.sin(th))
                Up /= np.linalg.norm(Up, axis=1, keepdims=True)
                Bp = Up ** 2
                prop = log_target(Bp, t) - (alpha - 1.0) * np.log(np.maximum(Bp, 1e-300)).sum(1) \
                    + (2 * alpha - 1.0) * np.log(np.maximum(Up, 1e-300)).sum(1)
                acc = np.log(rng.random(M)) < prop - cur
                U[acc] = Up[acc]; cur[acc] = prop[acc]; acc_tot += acc.mean()
            B = U ** 2
            rate = acc_tot / K; acc_log.append(rate)
            step *= np.exp(rate - 0.3)  # adapt between rejuvenations only
            p = np.full(M, 1.0 / M)
        out[t] = p @ B
        out[t] /= out[t].sum()
        lw += np.log(np.maximum(B @ X[t], 1e-300))
    return out, np.array(ess_log), np.array(acc_log)


def bcrp(X):
    N = X.shape[1]
    f = lambda b: -np.log(X @ b).sum()
    g = lambda b: -(X / (X @ b)[:, None]).sum(0)
    r = minimize(f, np.full(N, 1 / N), jac=g, method="SLSQP", bounds=[(0, 1)] * N,
                 constraints=({"type": "eq", "fun": lambda b: b.sum() - 1},), options={"maxiter": 500, "ftol": 1e-12})
    return r.x


# ---------- simulation of holdings ----------
def run(W, X, cost=COST):
    """W: (T,N) target weights at start of each month (None rows = drift/no trade). Returns net and gross monthly
    returns and one-way turnover."""
    T, N = X.shape
    gross = np.empty(T); net = np.empty(T); turn = np.empty(T)
    held = None
    for t in range(T):
        tgt = W[t]
        to = 0.0 if held is None else 0.5 * np.abs(tgt - held).sum()
        if held is None:
            to = 0.0  # initial purchase not charged, for every strategy alike
        rp = tgt @ X[t]
        gross[t] = rp - 1
        net[t] = (1 - cost * to) * rp - 1
        turn[t] = to
        held = tgt * X[t] / rp
    return gross, net, turn


def stats(r, periods=12):
    lg = np.log1p(r)
    cagr = np.exp(lg.mean() * periods) - 1
    vol = r.std(ddof=1) * np.sqrt(periods)
    w = np.exp(np.cumsum(lg)); dd = (w / np.maximum.accumulate(w) - 1).min()
    return cagr, vol, dd


def diff_t(a, b, periods=12):
    d = np.log1p(a) - np.log1p(b)
    return d.mean() * periods, d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))


def universe(name, R, cap=None, M=int(__import__("os").environ.get("UP_M", "10000"))):
    X = (1 + R).values
    T, N = X.shape
    res = {}
    W = {}
    W["EW"] = np.full((T, N), 1 / N)
    # buy and hold from equal weights: target = drifted weights
    bh = np.empty((T, N)); h = np.full(N, 1 / N)
    for t in range(T):
        bh[t] = h; h = h * X[t] / (h @ X[t])
    W["BH"] = bh
    if cap is not None:
        c = cap.shift(1).bfill().values  # caps known at the start of the month: no look-ahead
        W["CAP"] = c / c.sum(1, keepdims=True)
    info = {}
    for lab, a in [("UP-J", 0.5), ("UP-S", 1.0 / N)]:
        w0, ess0, acc0 = up_smc(X, a, M=M, seed=1)
        w1, ess1, acc1 = up_smc(X, a, M=M, seed=2)
        W[lab] = 0.5 * (w0 + w1)
        info[lab] = dict(mc_l1_mean=float(np.abs(w0 - w1).sum(1).mean()), mc_l1_max=float(np.abs(w0 - w1).sum(1).max()),
                         rejuvenations=int(len(acc0)), min_ess=float(min(ess0.min(), ess1.min())), particles=M, acc_mean=float(acc0.mean()) if len(acc0) else None,
                         dist_from_ew_end=float(np.abs(W[lab][-1] - 1 / N).sum()),
                         max_weight_end=float(W[lab][-1].max()), top_end=list(R.columns[np.argsort(-W[lab][-1])[:5]]),
                         top_w_end=[float(x) for x in np.sort(W[lab][-1])[::-1][:5]])
    b = bcrp(X)
    W["BCRP*"] = np.tile(b, (T, 1))
    info["BCRP*"] = dict(nonzero=int((b > 1e-4).sum()), top=list(R.columns[np.argsort(-b)[:5]]),
                         top_w=[float(x) for x in np.sort(b)[::-1][:5]])
    out = {}
    for lab, w in W.items():
        g, n, to = run(w, X)
        out[lab] = dict(g=g, n=n, to=to)
    return out, info, W


def table(name, R, out, mkt=None):
    rows = []
    for lab, o in out.items():
        cg, v, dd = stats(o["g"]); cn, _, _ = stats(o["n"])
        dew, tew = diff_t(o["n"], out["EW"]["n"])
        rows.append(dict(strategy=lab, cagr_gross=cg, cagr_net=cn, vol=v, maxdd=dd,
                         turnover_pa=o["to"][1:].mean() * 12, vs_ew_net=dew, t_vs_ew=tew))
    if mkt is not None:
        m = mkt.reindex(R.index).values
        ok = ~np.isnan(m)
        cg, v, dd = stats(m[ok])
        rows.append(dict(strategy="US market (FF)", cagr_gross=cg, cagr_net=cg, vol=v, maxdd=dd, turnover_pa=np.nan,
                         vs_ew_net=diff_t(m[ok], out["EW"]["n"][ok])[0], t_vs_ew=diff_t(m[ok], out["EW"]["n"][ok])[1]))
    return pd.DataFrame(rows).set_index("strategy")


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", None); pd.set_option("display.float_format", lambda x: f"{x:8.4f}")
    mkt, rf = load_market()
    results = {}
    r25, cap25 = load_ff25()
    print("FF25", r25.shape, r25.index[0].date(), r25.index[-1].date(), flush=True)
    out, info, W = universe("FF25", r25, cap25)
    full = table("FF25", r25, out)
    print(full); print(json.dumps(info, indent=1))
    half = len(r25) // 2
    for nm, sl in [("first half", slice(0, half)), ("second half", slice(half, None))]:
        sub = {k: dict(g=v["g"][sl], n=v["n"][sl], to=v["to"][sl]) for k, v in out.items()}
        print(f"FF25 {nm}: {r25.index[sl][0].date()} to {r25.index[sl][-1].date()}")
        print(table("FF25", r25.iloc[sl], sub))
    sec = load_sectors()
    print("Sectors", sec.shape, sec.index[0].date(), sec.index[-1].date(), flush=True)
    out_s, info_s, W_s = universe("Sectors", sec)
    print(table("Sectors", sec, out_s, mkt=mkt)); print(json.dumps(info_s, indent=1))
    np.savez("/private/tmp/claude-501/s/553178095334/scratchpad/cover/results.npz",
             **{f"ff25_{k}": v["n"] for k, v in out.items()}, **{f"sec_{k}": v["n"] for k, v in out_s.items()},
             ff25_up_s_w=W["UP-S"], ff25_up_j_w=W["UP-J"], ff25_index=r25.index.values.astype("datetime64[D]").astype(str))
