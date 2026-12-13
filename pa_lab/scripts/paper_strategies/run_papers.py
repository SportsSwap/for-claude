"""Published strategies tested as published; judged on the years after publication (see
results/paper_strategies/DECLARATION.md).  python scripts/paper_strategies/run_papers.py"""
import json, math, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
Y = ROOT / "data" / "yahoo"
OUT = ROOT / "results" / "paper_strategies"
COSTS = (0.0005, 0.0010)
SEED = 20220103


def load(t):
    d = pd.read_csv(Y / f"{t}.csv", parse_dates=["date"]).set_index("date")
    return d


PX = {t: load(t) for t in ["SPY", "QQQ", "EFA", "IEF", "VNQ", "DBC", "AGG", "BIL", "SHY"]}
DAYS = PX["SPY"].index


def tr(t):
    """Daily total return from the adjusted close, on the SPY calendar."""
    a = PX[t]["adjclose"].reindex(DAYS)
    return a.pct_change()


CASH = tr("BIL").where(DAYS >= "2007-06-01", tr("SHY")).fillna(0.0)


# ------------------------------------------------------------------ monthly helpers
def month_ends(idx):
    s = pd.Series(idx, index=idx)
    return s.groupby([idx.year, idx.month]).last().values


ME = pd.DatetimeIndex(month_ends(DAYS))


def run_weights(W, costs):
    """W: DataFrame of target weights decided at month ends (rows ME) -> daily returns incl. costs.
    Weights apply from the next trading day. Columns are tickers or 'CASH'."""
    Wd = W.reindex(DAYS).ffill().shift(1)                 # decided at the close, held from the next day
    rets = pd.DataFrame({c: (CASH if c == "CASH" else tr(c)) for c in W.columns}).reindex(DAYS)
    r = (Wd * rets.fillna(0)).sum(axis=1)
    turn = Wd.diff().abs().sum(axis=1).fillna(0)
    return r - turn * costs, Wd


def stats(r, cash):
    r = r.dropna()
    ex = r - cash.reindex(r.index).fillna(0)
    eq = (1 + r).cumprod()
    yrs = len(r) / 252
    cagr = eq.iloc[-1] ** (1 / yrs) - 1 if yrs > 0 else np.nan
    sh = ex.mean() / ex.std() * math.sqrt(252) if ex.std() > 0 else 0.0
    dd = (eq / eq.cummax() - 1).min()
    return {"cagr_%": round(100 * cagr, 2), "sharpe": round(sh, 3), "maxdd_%": round(100 * dd, 1), "years": round(yrs, 1)}


def boot_p(a, b, cash, n=5000, block=63):
    """Stationary block bootstrap p-value for Sharpe(a) - Sharpe(b) > 0 (excess over cash)."""
    df = pd.concat([a, b], axis=1).dropna()
    c = cash.reindex(df.index).fillna(0).to_numpy()
    x, y = df.iloc[:, 0].to_numpy() - c, df.iloc[:, 1].to_numpy() - c
    def sh(v):
        return v.mean() / v.std() * math.sqrt(252) if v.std() > 0 else 0.0
    obs = sh(x) - sh(y)
    rng = np.random.default_rng(SEED)
    T = len(x); diffs = np.empty(n)
    for i in range(n):
        idx = np.empty(T, dtype=np.int64); t = 0
        while t < T:
            s = rng.integers(T); L = min(rng.geometric(1 / block), T - t)
            idx[t:t + L] = (s + np.arange(L)) % T; t += L
        diffs[i] = sh(x[idx]) - sh(y[idx])
    return round(float(((diffs - obs) >= obs).mean()), 4), round(obs, 3)


# ------------------------------------------------------------------ strategies
def ma_signal(t, n):
    a = PX[t]["adjclose"].reindex(DAYS).ffill()
    m = a.reindex(ME)
    return (m > m.rolling(n).mean()), m.notna() & m.rolling(n).mean().notna()


def s1_faber(n=10):
    assets = ["SPY", "EFA", "IEF", "VNQ", "DBC"]
    W = pd.DataFrame(0.0, index=ME, columns=assets + ["CASH"])
    ok_all = pd.Series(True, index=ME)
    for t in assets:
        sig, ok = ma_signal(t, n)
        W[t] = np.where(sig & ok, 0.2, 0.0)
        ok_all &= ok
    W["CASH"] = 1 - W[assets].sum(axis=1)
    W[~ok_all] = np.nan
    B = pd.DataFrame(0.2, index=ME, columns=assets); B[~ok_all] = np.nan
    return W, B


def ret12(t, n=12):
    a = PX[t]["adjclose"].reindex(DAYS).ffill().reindex(ME)
    return a / a.shift(n) - 1


def cash12(n=12):
    c = (1 + CASH).cumprod().reindex(ME)
    return c / c.shift(n) - 1


def s2_gem(n=12):
    rs, re, rc = ret12("SPY", n), ret12("EFA", n), cash12(n)
    W = pd.DataFrame(0.0, index=ME, columns=["SPY", "EFA", "AGG"])
    up = rs > rc
    W.loc[up & (rs >= re), "SPY"] = 1.0
    W.loc[up & (re > rs), "EFA"] = 1.0
    W.loc[~up, "AGG"] = 1.0
    bad = rs.isna() | re.isna() | PX["AGG"]["adjclose"].reindex(DAYS).ffill().reindex(ME).isna()
    W[bad] = np.nan
    B = pd.DataFrame({"SPY": 1.0}, index=ME); B[bad] = np.nan
    return W, B


def s3_volman(t="SPY", cap=2.0):
    r = tr(t)
    rv = r.groupby([DAYS.year, DAYS.month]).var()
    rv.index = ME
    c = rv.expanding().median().shift(1)         # only past months
    w = (c / rv).clip(upper=cap)
    W = pd.DataFrame({t: w, "CASH": 1 - w}, index=ME)   # negative cash = borrowing at the cash rate
    W[c.isna()] = np.nan
    B = pd.DataFrame({t: 1.0}, index=ME); B[c.isna()] = np.nan
    return W, B


def s4_tsmom(t="SPY", n=12):
    up = ret12(t, n) > cash12(n)
    W = pd.DataFrame({t: up.astype(float), "CASH": 1 - up.astype(float)}, index=ME)
    bad = ret12(t, n).isna(); W[bad] = np.nan
    B = pd.DataFrame({t: 1.0}, index=ME); B[bad] = np.nan
    return W, B


def daily_rule(t, hold_mask, costs):
    """Hold t close-to-close on days where hold_mask (bool, on the day earning the return) is true."""
    r = tr(t)
    h = hold_mask.reindex(DAYS).fillna(False).astype(float)
    ch = h.diff().abs().fillna(h)
    return h * r.fillna(0) - ch * costs, h


def s5_overnight(t, costs):
    d = PX[t].reindex(DAYS)
    on = d["open"].shift(-1) / d["close"] - 1          # close today -> open tomorrow, booked today
    r = on.shift(1).fillna(0)                           # booked on the day it ends
    return r - 2 * costs * d["close"].notna().shift(1).fillna(False).astype(float), None


def fomc_days():
    a = pd.read_csv(ROOT / "data" / "news" / "fomc_history.csv"); b = pd.read_csv(ROOT / "data" / "news" / "news_calendar.csv")
    ev = pd.concat([a, b]); ev = ev[ev.event == "FOMC"]
    return pd.DatetimeIndex(sorted(set(pd.to_datetime(ev.date))))


def s6_prefomc(t, costs):
    f = fomc_days()
    return daily_rule(t, pd.Series(DAYS.isin(f), index=DAYS), costs)


def s7_tom(t, costs, last=1, first=3):
    s = pd.Series(DAYS, index=DAYS)
    ym = DAYS.year * 12 + DAYS.month
    fwd = s.groupby(ym).cumcount().to_numpy()
    back = s[::-1].groupby(ym[::-1]).cumcount()[::-1].to_numpy()
    return daily_rule(t, pd.Series((back < last) | (fwd < first), index=DAYS), costs)


def s8_halloween(t, costs):
    m = DAYS.month
    return daily_rule(t, pd.Series((m >= 11) | (m <= 4), index=DAYS), costs)


def bh(t):
    return tr(t).fillna(0)


# ------------------------------------------------------------------ run
PUB = {"S1": 2007, "S2": 2012, "S3": 2015, "S4": 2012, "S5": 2008, "S6": 2011, "S7": 2008, "S8": 2002}


def judge(name, label, strat, bench, start_year, rows, extra=None):
    post = strat.index >= f"{start_year + 1}-01-01"
    first = strat.dropna().index[0]
    pre = (strat.index < f"{start_year + 1}-01-01") & (strat.index >= first)
    s_post, b_post = strat[post].dropna(), bench[post].reindex(strat[post].dropna().index)
    sp, bp = stats(s_post, CASH), stats(b_post, CASH)
    p, d = boot_p(s_post, b_post, CASH)
    row = {"id": name, "strategy": label, "post_from": str(start_year + 1), **{f"post_{k}": v for k, v in sp.items()},
           **{f"bh_post_{k}": v for k, v in bh_stats(bp).items()}, "sharpe_diff": d, "boot_p": p}
    if pre.sum() > 252:
        ps = stats(strat[pre].dropna(), CASH); pb = stats(bench[pre].reindex(strat[pre].dropna().index), CASH)
        row.update({"pre_sharpe": ps["sharpe"], "pre_bh_sharpe": pb["sharpe"], "pre_years": ps["years"]})
    row["works_after_publication"] = bool(sp["sharpe"] > bp["sharpe"] and sp["maxdd_%"] > bp["maxdd_%"] and p <= 0.10)
    if extra:
        row.update(extra)
    rows.append(row)
    print(json.dumps(row), flush=True)


def bh_stats(d):
    return d


def main():
    rows = []
    for cost in COSTS:
        tag = {"cost_%": cost * 100}
        W, B = s1_faber(); r, _ = run_weights(W, cost); b, _ = run_weights(B, cost)
        judge("S1", "Faber GTAA 10-month MA (5 ETFs)", r.where(W.reindex(DAYS).ffill().shift(1).notna().any(axis=1)), b, PUB["S1"], rows, tag)
        W, B = s2_gem(); r, _ = run_weights(W, cost); b, _ = run_weights(B, cost)
        judge("S2", "Antonacci Dual Momentum GEM", r.where(W.reindex(DAYS).ffill().shift(1).notna().any(axis=1)), b, PUB["S2"], rows, tag)
        for t in ("SPY", "QQQ"):
            W, B = s3_volman(t); r, _ = run_weights(W, cost); b, _ = run_weights(B, cost)
            judge("S3", f"Moreira-Muir volatility-managed {t}", r.where(W.reindex(DAYS).ffill().shift(1).notna().any(axis=1)), b, PUB["S3"], rows, tag)
            W, B = s4_tsmom(t); r, _ = run_weights(W, cost); b, _ = run_weights(B, cost)
            judge("S4", f"Time-series momentum 12m {t}", r.where(W.reindex(DAYS).ffill().shift(1).notna().any(axis=1)), b, PUB["S4"], rows, tag)
            v = PX[t]["close"].reindex(DAYS).notna()
            r, _ = s5_overnight(t, cost); judge("S5", f"Overnight only {t}", r.where(v), bh(t).where(v), PUB["S5"], rows, tag)
            r, _ = s6_prefomc(t, cost); judge("S6", f"Pre-FOMC drift {t} (FOMC dates from 2013)", r.where(v & (DAYS >= "2013-01-01")), bh(t).where(v & (DAYS >= "2013-01-01")), PUB["S6"], rows, tag)
            r, _ = s7_tom(t, cost); judge("S7", f"Turn of the month {t}", r.where(v), bh(t).where(v), PUB["S7"], rows, tag)
            r, _ = s8_halloween(t, cost); judge("S8", f"Halloween Nov-Apr {t}", r.where(v), bh(t).where(v), PUB["S8"], rows, tag)
    pd.DataFrame(rows).to_csv(OUT / "results.csv", index=False)
    # neighbours of the published settings (robustness, not for choosing)
    nb = []
    for n in (8, 9, 10, 11, 12):
        W, B = s1_faber(n); r, _ = run_weights(W, COSTS[0]); b, _ = run_weights(B, COSTS[0])
        rr = r.where(W.reindex(DAYS).ffill().shift(1).notna().any(axis=1))
        nb.append({"id": "S1", "setting": f"{n}-month MA", **stats(rr[rr.index >= "2008-01-01"].dropna(), CASH)})
    for n in (6, 9, 10, 11, 12):
        W, B = s2_gem(n); r, _ = run_weights(W, COSTS[0])
        rr = r.where(W.reindex(DAYS).ffill().shift(1).notna().any(axis=1))
        nb.append({"id": "S2", "setting": f"{n}-month lookback", **stats(rr[rr.index >= "2013-01-01"].dropna(), CASH)})
        for t in ("SPY", "QQQ"):
            W, B = s4_tsmom(t, n); r, _ = run_weights(W, COSTS[0])
            rr = r.where(W.reindex(DAYS).ffill().shift(1).notna().any(axis=1))
            nb.append({"id": "S4", "setting": f"{t} {n}-month", **stats(rr[rr.index >= "2013-01-01"].dropna(), CASH)})
    for cap in (1.0, 1.5, 2.0, 3.0):
        for t in ("SPY", "QQQ"):
            W, B = s3_volman(t, cap); r, _ = run_weights(W, COSTS[0])
            rr = r.where(W.reindex(DAYS).ffill().shift(1).notna().any(axis=1))
            nb.append({"id": "S3", "setting": f"{t} cap {cap}x", **stats(rr[rr.index >= "2016-01-01"].dropna(), CASH)})
    pd.DataFrame(nb).to_csv(OUT / "neighbours.csv", index=False)
    print(pd.DataFrame(nb).to_string())


if __name__ == "__main__":
    main()
