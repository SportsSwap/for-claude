"""R8-T3 summaries: trades -> net % under each cost model, daily pnl on every ASX day, period / year Sharpe,
A$ dollar report, robust pick, deflated Sharpe, t-test, trade-order Monte Carlo (lab_checks)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
if str(LAB / "scripts") not in sys.path:
    sys.path.insert(0, str(LAB / "scripts"))
import lab_checks as lc  # noqa: E402

AP_PT, AP_RT = 25.0, 2.24
MINI_PT, MINI_RT = 5.0, 3.2
MES_RT, MES_BAD = 0.75, 0.5
BAD_PTS = 2.0
PERIODS = [("p1", "2013-01-01", "2021-10-01"), ("p2", "2021-10-01", "2024-08-01"), ("p3", "2024-08-01", "2026-01-01")]
COSTS = ("ap", "mini", "bp05", "bp20", "2x", "bad", "gross")


def make_trades(day, xday, side, ep, xp, ekind=None, xkind=None, hold=None, hedge=None, hcost=None, hbad=None):
    """Trades as a DataFrame. ekind 0 = market/clock entry, 1 = limit; xkind 0 time, 1 stop, 2 target.
    hedge = hedge-leg return as a fraction of SPI notional (already signed), hcost = its real cost fraction
    (beta x 0.75 / ES price), hbad = its extra bad-fill fraction."""
    n = len(day)
    z = np.zeros(n)
    t = pd.DataFrame({"day": np.asarray(day, np.int64), "xday": np.asarray(xday, np.int64),
                      "side": np.asarray(side, np.int64), "ep": np.asarray(ep, float), "xp": np.asarray(xp, float),
                      "ekind": z.astype(int) if ekind is None else np.asarray(ekind, int),
                      "xkind": z.astype(int) if xkind is None else np.asarray(xkind, int),
                      "hold": z if hold is None else np.asarray(hold, float),
                      "hedge": z if hedge is None else np.asarray(hedge, float),
                      "hcost": z if hcost is None else np.asarray(hcost, float),
                      "hbad": z if hbad is None else np.asarray(hbad, float)})
    return t[np.isfinite(t.ep) & np.isfinite(t.xp)].reset_index(drop=True)


def net(t: pd.DataFrame, cost: str = "ap") -> np.ndarray:
    """Net return per trade as a fraction of the SPI entry price."""
    g = t.side * (t.xp - t.ep) / t.ep + t.hedge
    hedged = (t.hcost > 0).astype(float)
    if cost == "gross":
        return g.to_numpy()
    if cost == "ap":
        c = AP_RT / t.ep + t.hcost
    elif cost == "mini":
        c = MINI_RT / t.ep + t.hcost
    elif cost == "bp05":
        c = 0.00005 * (1 + hedged)
    elif cost == "bp20":
        c = 0.0002 * (1 + hedged)
    elif cost == "2x":
        c = 2 * (AP_RT / t.ep + t.hcost)
    elif cost == "bad":
        nm = (t.ekind == 0).astype(float) + (t.xkind != 2).astype(float)
        c = (AP_RT + BAD_PTS * nm) / t.ep + t.hcost + t.hbad
    else:
        raise KeyError(cost)
    return (g - c).to_numpy()


def dollars(t, contract="ap"):
    """A$ per trade on 1 contract (hedge leg converted at the SPI notional, FX ignored)."""
    if contract == "ap":
        return net(t, "ap") * t.ep.to_numpy() * AP_PT
    return net(t, "mini") * t.ep.to_numpy() * MINI_PT


def daily(t, ndays, cost="ap"):
    pnl = np.zeros(ndays)
    if len(t):
        np.add.at(pnl, t.xday.to_numpy(), net(t, cost))
    return pnl


def _mask(dates, a, b):
    return (dates >= np.datetime64(a)) & (dates < np.datetime64(b))


def period_row(t, dates, cost="ap"):
    """Sharpe, trades, mean net bp per trade and sum % per period + all."""
    pnl = daily(t, len(dates), cost)
    xd = dates[t.xday.to_numpy()] if len(t) else np.array([], "datetime64[D]")
    r = net(t, cost) if len(t) else np.array([])
    out = {}
    for name, a, b in PERIODS + [("all", "2013-01-01", "2026-01-01")]:
        dm = _mask(dates, a, b); tm = _mask(xd, a, b)
        out[f"sh_{name}"] = lc.sharpe(pnl[dm])
        out[f"n_{name}"] = int(tm.sum())
        out[f"bp_{name}"] = float(r[tm].mean() * 1e4) if tm.sum() else np.nan
    return out


def per_year(t, dates, cost="ap"):
    pnl = daily(t, len(dates), cost)
    yr = dates.astype("datetime64[Y]").astype(int) + 1970
    xd = yr[t.xday.to_numpy()] if len(t) else np.array([], int)
    usd = dollars(t, "ap") if len(t) else np.array([])
    rows = []
    for y in np.unique(yr):
        m = xd == y
        rows.append({"year": int(y), "trades": int(m.sum()), "sharpe": lc.sharpe(pnl[yr == y]),
                     "A$_AP": float(usd[m].sum()), "net_bp": float(net(t, cost)[m].mean() * 1e4) if m.sum() else np.nan})
    return pd.DataFrame(rows)


def streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollar_report(t, dates, contract="ap"):
    """A$ on 1 contract: per year, worst month, worst drop, longest losing streak, without best 1%, buys/sells."""
    if not len(t):
        return {}
    usd = dollars(t, contract)
    xd = pd.to_datetime(dates[t.xday.to_numpy()])
    years = (dates[-1] - dates[0]).astype(int) / 365.25
    mon = pd.Series(usd, index=xd).groupby(xd.to_period("M")).sum()
    k = max(1, int(round(0.01 * len(usd))))
    top = np.sort(usd)[::-1][:k].sum()
    side = t.side.to_numpy()
    eq = np.cumsum(usd)
    return {"contract": contract, "trades": int(len(usd)), "A$_total": float(usd.sum()),
            "A$_per_year": float(usd.sum() / years), "A$_per_trade": float(usd.mean()),
            "win_rate": float((usd > 0).mean()), "worst_month": float(mon.min()),
            "worst_drop": float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()),
            "losing_streak": int(streak(usd)), "A$_without_best_1pct": float(usd.sum() - top),
            "buys_A$": float(usd[side > 0].sum()), "buys_n": int((side > 0).sum()),
            "sells_A$": float(usd[side < 0].sum()), "sells_n": int((side < 0).sum()),
            "hold_min_median": float(np.median(t.hold)) if "hold" in t else np.nan}


def pick(rows: pd.DataFrame, axes: list, fam_col="family", min_n=20, key="sh_p1"):
    """Robust p1 score (own Sharpe averaged with +/-1 neighbours on each axis inside a family) and the pick."""
    rows = rows.copy()
    rows["robust"] = np.nan
    for fam, g in rows[rows.pickable].groupby(fam_col):
        ax = axes[fam]
        sh = {tuple(int(r[a]) for a in ax): r[key] for _, r in g.iterrows()}
        rb = lc.robust(sh)
        for i, r in g.iterrows():
            rows.loc[i, "robust"] = rb[tuple(int(r[a]) for a in ax)]
    cand = rows[rows.pickable & (rows.n_p1 >= min_n)]
    best = cand.robust.idxmax() if len(cand) else None
    return rows, best


def deflated(pnl, n_tr, sd_ann):
    """Bailey & Lopez de Prado deflated Sharpe (probability the true Sharpe beats the best of n_tr luck trials)."""
    from scipy.stats import kurtosis, norm, skew
    pnl = np.asarray(pnl, float)
    sr = lc.sharpe(pnl) / math.sqrt(252); sd = sd_ann / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_tr) + emc * norm.ppf(1 - 1 / (n_tr * math.e)))
    sk, ku = float(skew(pnl)), float(kurtosis(pnl, fisher=False))
    den = 1 - sk * sr + (ku - 1) / 4 * sr ** 2
    z = (sr - sr0) * math.sqrt(len(pnl) - 1) / math.sqrt(max(den, 1e-12))
    return {"dsr": float(norm.cdf(z)), "sr0_ann": float(sr0 * math.sqrt(252)), "n_trials": int(n_tr)}


def md(df, digits=2):
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:,.{digits}f}"
        return str(x)
    cols = list(df.columns)
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(f(df[c].iloc[i]) for c in cols) + " |" for i in range(len(df))])
