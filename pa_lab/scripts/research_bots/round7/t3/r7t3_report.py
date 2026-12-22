"""R7-T3 summaries: periods (p3 ends 31 Dec 2025), net daily pnl for every cost variant, pooled MES+MNQ book,
1-contract dollars, luck-test helpers, markdown tables, TRIALS log."""
import csv
import datetime as dt
import io
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
for p in (LAB, LAB / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402

import r7t3_data as data  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round7" / "t3"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
BOT = "R7-T3"
PERIODS = [("p1", np.datetime64("2012-12-01"), np.datetime64("2021-10-01")),
           ("p2", np.datetime64("2021-10-01"), np.datetime64("2024-08-01")),
           ("p3", np.datetime64("2024-08-01"), np.datetime64("2026-01-01")),
           ("p23", np.datetime64("2021-10-01"), np.datetime64("2026-01-01")),
           ("all", np.datetime64("2012-12-01"), np.datetime64("2026-01-01"))]
BAD = 0.5            # 2 ticks on every stop / market fill
COSTS = {"real": dict(cost="real"), "x2": dict(cost="x2"), "bad": dict(cost="real", bad=1.0),
         "bad4": dict(cost="real", bad=2.0), "pct005": dict(pct=0.00005), "pct02": dict(pct=0.0002),
         "nano": dict(cost="nano"), "gross": dict()}


def cost_pts(key, kind):
    mk = data.MARKETS[key]
    return {"real": mk["cost"], "x2": 2 * mk["cost"], "nano": mk["nano_cost"], None: 0.0}[kind]


def per_trade_cost_pts(tr, key, cost=None, bad=0.0):
    """Points charged per trade: the round trip plus bad-fill ticks on stop/market entries and non-limit exits."""
    c = np.full(len(tr), cost_pts(key, cost))
    if bad:
        nbad = 1.0 + (tr.how.to_numpy() != 2)
        c = c + bad * BAD * nbad
    return c


def net(gross, tr, key, cost=None, bad=0.0, pct=0.0):
    """Net daily % pnl: gross minus each trade's cost (in % of its entry) on its exit day."""
    if len(tr) == 0:
        return gross.copy()
    c = per_trade_cost_pts(tr, key, cost, bad) / tr.ep.to_numpy() * 100 + pct * 100
    return gross - np.bincount(tr.dX.to_numpy().astype(int), c, len(gross))


def mask(dates, name):
    s, e = {p[0]: (p[1], p[2]) for p in PERIODS}[name]
    return (dates >= s) & (dates < e)


def sharpes(dates, pnl, names=("p1", "p2", "p3", "p23", "all")):
    return {n: lc.sharpe(pnl[mask(dates, n)]) for n in names}


def counts(dates, tr, names=("p1", "p2", "p3", "all")):
    d = dates[tr.dE.to_numpy().astype(int)] if len(tr) else np.zeros(0, "datetime64[D]")
    return {n: int(mask(d, n).sum()) for n in names}


def pool(series):
    """{key: (dates, pnl)} -> (union dates, average pnl; a market with no bar that day counts 0)."""
    alld = np.unique(np.concatenate([s[0] for s in series.values()]))
    tot = np.zeros(len(alld))
    for d, p in series.values():
        tot[np.searchsorted(alld, d)] += p
    return alld, tot / len(series)


def usd(tr, key, cost="real", bad=0.0):
    mk = data.MARKETS[key]
    pts = tr.side.to_numpy() * (tr.xp.to_numpy() - tr.ep.to_numpy())
    usd_pt = mk["nano_usd"] if cost == "nano" else mk["usd_pt"]
    return (pts - per_trade_cost_pts(tr, key, cost, bad)) * usd_pt


def _streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollars(tr, dates, key, cost="real", bad=0.0):
    """1-contract dollars (exit-date calendar)."""
    if len(tr) == 0:
        return {"trades": 0}
    u = usd(tr, key, cost, bad)
    xd = pd.to_datetime(dates[tr.dX.to_numpy().astype(int)])
    yr = pd.Series(u).groupby(xd.year).sum()
    mo = pd.Series(u).groupby(xd.year * 100 + xd.month).sum()
    eq = np.cumsum(u)
    ntop = math.ceil(0.01 * len(u))
    side = tr.side.to_numpy()
    years = (np.datetime64("2025-12-31") - np.datetime64("2012-12-01")).astype(int) / 365.25
    return {"trades": int(len(u)), "total_usd": round(float(u.sum())), "usd_per_year": round(float(u.sum() / years)),
            "avg_usd_trade": round(float(u.mean()), 1), "win_rate": round(float((u > 0).mean()), 3),
            "worst_month": round(float(mo.min())), "worst_drop": round(float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())),
            "longest_losing_streak": _streak(u), "without_best_1pct": round(float(np.sort(u)[:len(u) - ntop].sum())),
            "buys": f"{int((side > 0).sum())} trades ${round(float(u[side > 0].sum()))}",
            "sells": f"{int((side < 0).sum())} trades ${round(float(u[side < 0].sum()))}",
            "per_year": {int(y): round(float(v)) for y, v in yr.items()},
            "hold_median_min": round(float(np.median(tr.hold.to_numpy())), 0),
            "hold_max_min": round(float(np.max(tr.hold.to_numpy())), 0)}


def period_usd(tr, dates, key, cost="real", bad=0.0):
    if len(tr) == 0:
        return {n: 0 for n, *_ in PERIODS}
    u = usd(tr, key, cost, bad)
    d = dates[tr.dE.to_numpy().astype(int)]
    return {n: round(float(u[mask(d, n)].sum())) for n, *_ in PERIODS}


def trade_pct(tr, key, cost="real"):
    return tr.side.to_numpy() * (tr.xp.to_numpy() / tr.ep.to_numpy() - 1) * 100 - \
        per_trade_cost_pts(tr, key, cost) / tr.ep.to_numpy() * 100


def buy_hold(k):
    r = np.r_[0.0, k.dC[1:] / k.dC[:-1] - 1] * 100
    return sharpes(k.dates, r)


def robust_pick(rows, score_col, min_col=None, min_n=20, candidate_col="candidate"):
    """rows: DataFrame with fam, ix (tuple), score_col; robust = own averaged with +/-1 neighbours in its family."""
    rob = np.full(len(rows), np.nan)
    for fam, grp in rows.groupby("fam"):
        sh = {tuple(r["ix"]): r[score_col] for _, r in grp.iterrows()}
        sc = lc.robust(sh)
        for i, r in grp.iterrows():
            rob[i] = sc[tuple(r["ix"])]
    rows = rows.copy()
    rows["robust"] = rob
    ok = rows[candidate_col].astype(bool)
    if min_col:
        ok &= rows[min_col] >= min_n
    if not ok.any():
        return rows, None
    return rows, int(rows[ok].robust.idxmax())


def log_trials(idea, versions, window):
    buf = io.StringIO()
    w = csv.writer(buf)
    for v in versions:
        w.writerow([BOT, idea, v, window, dt.date.today().isoformat()])
    with open(TRIALS, "a", newline="") as fh:
        fh.write(buf.getvalue())


def n_trials():
    with open(TRIALS) as f:
        return sum(1 for _ in f) - 1


def deflated(pnl, n_tr, sd_ann):
    from scipy.stats import norm, skew, kurtosis
    pnl = np.asarray(pnl, float)
    sr_ann = lc.sharpe(pnl)
    sr = sr_ann / math.sqrt(252); sd = sd_ann / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_tr) + emc * norm.ppf(1 - 1 / (n_tr * math.e)))
    sk, ku = float(skew(pnl)), float(kurtosis(pnl, fisher=False))
    den = 1 - sk * sr + (ku - 1) / 4 * sr ** 2
    z = (sr - sr0) * math.sqrt(len(pnl) - 1) / math.sqrt(max(den, 1e-12))
    return {"dsr": round(float(norm.cdf(z)), 4), "sr0_ann": round(float(sr0 * math.sqrt(252)), 3), "n_trials": int(n_tr)}


def md(df, digits=2):
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:.{digits}f}"
        return str(x)
    cols = list(df.columns)
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(f(df[c].iloc[i]) for c in cols) + " |" for i in range(len(df))])
