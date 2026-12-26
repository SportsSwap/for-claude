"""Momentum threshold cross: the declared grid, periods (to 31 Dec 2025), robust pick, dollars, luck helpers."""
import datetime as dt
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
for p in (LAB, LAB / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402

TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
TFS = (15, 60, 240, 1380)
KS = (10, 20, 50)
ZS = (0.5, 1.0, 1.5)
DIRS = ("LS", "L")
EXITS = ("opp", "fade")
TFN = {15: "15m", 60: "1h", 240: "4h", 1380: "1D"}


def versions(zs=ZS):
    return [{"tf": tf, "k": k, "z": z, "dir": d, "exit": e}
            for tf in TFS for k in KS for z in zs for d in DIRS for e in EXITS]


def vname(v):
    return f"{TFN[v['tf']]}_k{v['k']}_z{v['z']:g}_{v['dir']}_{v['exit']}"


def _d(y, m, dd):
    return dt.date(y, m, dd).toordinal()


def bounds():
    return [("p1", _d(2012, 12, 1), _d(2021, 10, 1)), ("p2", _d(2021, 10, 1), _d(2024, 8, 1)),
            ("p3", _d(2024, 8, 1), _d(2026, 1, 1))]


def bound(name):
    if name == "all":
        return _d(2012, 12, 1), _d(2026, 1, 1)
    return {n: (s, e) for n, s, e in bounds()}[name]


def period_masks(days):
    days = np.asarray(days)
    return {n: (days >= s) & (days < e) for n, s, e in bounds()}


def sharpe(x):
    return lc.sharpe(np.asarray(x, float))


# ------------------------------------------------------------------ pick
def robust_pick(rows, key="sh_p1", min_trades=30):
    """Robust score = own p1 Sharpe averaged with grid neighbours (tf, k, z one step; same direction and exit).
    Returns (best eligible row, {name: score})."""
    sc = {}
    for d in DIRS:
        for e in EXITS:
            grp = {(TFS.index(r["tf"]), KS.index(r["k"]), ZS.index(r["z"])): r for r in rows
                   if r["dir"] == d and r["exit"] == e}
            rb = lc.robust({ix: r[key] for ix, r in grp.items()})
            for ix, r in grp.items():
                sc[r["name"]] = rb[ix]
    elig = [r for r in rows if r["n_p1"] >= min_trades]
    best = max(elig, key=lambda r: sc[r["name"]])
    return best, sc


def neighbours(rows, pick):
    ix = (TFS.index(pick["tf"]), KS.index(pick["k"]), ZS.index(pick["z"]))
    out = []
    for r in rows:
        if r["dir"] != pick["dir"] or r["exit"] != pick["exit"]:
            continue
        j = (TFS.index(r["tf"]), KS.index(r["k"]), ZS.index(r["z"]))
        if sum(abs(a - b) for a, b in zip(ix, j)) == 1:
            out.append(r)
    return out


# ------------------------------------------------------------------ dollars
def _streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollars(T, days, dpnl_pts, cost_pts, usd):
    """1-contract dollars from a trade dict (side, entry, exit, t_entry, t_exit in UTC ns) and the daily net points
    (mark to market) on `days`: per year (by exit), per trade, worst month and worst drop (daily mark to market),
    longest losing streak, without the best 1% of trades, buys vs sells, hold time, trades a year."""
    side = np.asarray(T["side"]); en = np.asarray(T["entry"], float); ex = np.asarray(T["exit"], float)
    u = (side * (ex - en) - cost_pts) * usd
    if "net_pts" in T:
        u = np.asarray(T["net_pts"], float) * usd
    tx = pd.to_datetime(np.asarray(T["t_exit"], np.int64), unit="ns", utc=True)
    hold = (np.asarray(T["t_exit"]) - np.asarray(T["t_entry"])) / 3.6e12
    yrs = pd.Series(u).groupby(tx.year).sum()
    dd_usd = np.asarray(dpnl_pts, float) * usd
    dts = pd.to_datetime([dt.date.fromordinal(int(x)) for x in days])
    mo = pd.Series(dd_usd).groupby(dts.year * 100 + dts.month).sum()
    eq = np.cumsum(dd_usd)
    drop = float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max()) if len(eq) else 0.0
    nyears = max((days[-1] - days[0] + 1) / 365.25, 1e-9)
    k = math.ceil(0.01 * len(u))
    srt = np.sort(u)
    return {"trades": int(len(u)), "usd_total": float(u.sum()), "usd_year": float(dd_usd.sum() / nyears),
            "avg_usd": float(u.mean()) if len(u) else 0.0, "win": float((u > 0).mean()) if len(u) else float("nan"),
            "worst_month": float(mo.min()), "worst_drop": drop, "longest_losing_streak": _streak(u),
            "usd_wo_best1pct": float(srt[:len(srt) - k].sum()), "n_best1pct": k,
            "buys_n": int((side == 1).sum()), "buys_usd": float(u[side == 1].sum()),
            "sells_n": int((side == -1).sum()), "sells_usd": float(u[side == -1].sum()),
            "hold_median_h": float(np.median(hold)) if len(hold) else 0.0,
            "hold_mean_h": float(hold.mean()) if len(hold) else 0.0,
            "trades_a_year": float(len(u) / nyears),
            "per_year": {int(y): float(v) for y, v in yrs.items()}}


# ------------------------------------------------------------------ luck
def deflated_sharpe(pnl, n_tr, sd_ann):
    """Bailey & Lopez de Prado probability that the true Sharpe > 0 after n_tr trials (as round 8 t2)."""
    from scipy.stats import kurtosis, norm, skew
    pnl = np.asarray(pnl, float)
    sr_ann = lc.sharpe(pnl)
    sr = sr_ann / math.sqrt(252)
    sd = sd_ann / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_tr) + emc * norm.ppf(1 - 1 / (n_tr * math.e)))
    sk, ku = float(skew(pnl)), float(kurtosis(pnl, fisher=False))
    den = 1 - sk * sr + (ku - 1) / 4 * sr ** 2
    z = (sr - sr0) * math.sqrt(len(pnl) - 1) / math.sqrt(max(den, 1e-12))
    return {"dsr": float(norm.cdf(z)), "sr0_ann": float(sr0 * math.sqrt(252)), "sharpe_ann": float(sr_ann),
            "n_trials": int(n_tr)}


def shuffle_closes(c, day, slot, gapn, rng):
    """Slot-shuffle null on a close series: every bar-to-bar log return is swapped with a random one from the same
    calendar year and the same time-of-day slot; the return across a data hole (bar after gapn) stays in place.
    Prices are rebuilt from the first close."""
    c = np.asarray(c, float)
    r = np.diff(np.log(c))
    dd = np.asarray(day, np.int64)[1:] - 719163
    yr = dd.astype("datetime64[D]").astype("datetime64[Y]").astype(np.int64)
    key = yr * 10000 + np.asarray(slot, np.int64)[1:]
    free = np.flatnonzero(~np.asarray(gapn, bool)[:-1])
    kf = key[free]
    a = free[np.argsort(kf, kind="stable")]
    b = free[np.lexsort((rng.random(len(free)), kf))]
    r2 = r.copy()
    r2[a] = r[b]
    return c[0] * np.exp(np.r_[0.0, np.cumsum(r2)])


def n_trials():
    with open(TRIALS) as f:
        return sum(1 for _ in f) - 1
