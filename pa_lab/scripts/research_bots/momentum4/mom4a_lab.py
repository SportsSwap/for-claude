"""mom4a (M01 / M05 / M14): data (NQ minutes inside the logged unlock -> daily and 4h bars, Yahoo ^NDX warm-up),
versions, one-version runs (daily P&L, episodes, dollars), slot-shuffle nulls, benchmarks.

Declaration: results/research_bots/momentum4/DECLARATION.md (mom4a addendum 2026-12-26). 2026 is never read:
the minutes are cut at 1 Jan 2026 00:00 New York right after loading, Yahoo is read line by line up to 2025.
"""
import datetime as dt
import math
import os
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
for p in (HERE, HERE.parent / "momentum_cross", HERE.parent / "bot_a", LAB, LAB / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import mom4a_core as K  # noqa: E402
import momx_data as MD  # noqa: E402  (read-only reuse: minutes -> 18:00-anchored bars)
import momx_stats as MS  # noqa: E402  (periods, dollars, deflated Sharpe)
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "momentum4"
SCR = Path(os.environ.get("MOM4A_SCR", "/tmp/claude-0/s/721108676186/scratchpad/mom4a"))
YAHOO = LAB / "data" / "yahoo" / "^NDX.csv"
DAY, H4 = 1380, 240
TFN = {DAY: "1D", H4: "4h"}
TF_MULT = {DAY: 1, H4: 6}
BPY = {DAY: 252.0, H4: 1512.0}
SCALES = (0.5, 1.0, 2.0)
DIRS = ("L", "LS")
MNQ_PTS, MNQ_USD, TICK = 1.12, 2.0, 0.25
NNQ_PTS, NNQ_USD = 2.25, 0.2
COSTS = {"real": {"cost_pts": MNQ_PTS}, "x2": {"cost_pts": 2 * MNQ_PTS},
         "bad_fills": {"cost_pts": MNQ_PTS, "extra_side_pts": 2 * TICK}, "pct0.005": {"pct": 0.00005},
         "pct0.02": {"pct": 0.0002}, "gross": {"cost_pts": 0.0}, "nnq": {"cost_pts": NNQ_PTS}}
PERIODS = ("p1", "p2", "p3", "all")
GATE_START, GATE_END = dt.date(1993, 1, 1).toordinal(), dt.date(2012, 12, 1).toordinal()


def versions(rules=K.RULES):
    return [{"rule": r, "tf": tf, "scale": s, "dir": d} for r in rules for tf in (DAY, H4) for s in SCALES for d in DIRS]


def vname(v):
    return f"{v['rule']}_{TFN[v['tf']]}_x{v['scale']:g}_{v['dir']}"


# ------------------------------------------------------------------ data
def load_G():
    """momx_data.build_all on Dukascopy USATECHIDXUSD minutes (bot_a load_minutes, logged unlock), cut before
    1 Jan 2026 00:00 New York at once. Cached in the scratch folder; the cache is also read inside the unlock."""
    from lab.guard import unlock
    f = SCR / "G_NQ.pkl"
    if f.exists():
        with unlock("final_test"):
            return pickle.load(open(f, "rb"))
    import common as BA
    m = BA.load_minutes("USATECHIDXUSD")
    m = m[pd.to_datetime(m["ts_event"], utc=True) < MD.CUT].reset_index(drop=True)
    assert pd.to_datetime(m["ts_event"], utc=True).max() < MD.CUT
    G = MD.build_all(m[["ts_event", "open", "high", "low", "close"]])
    for k in list(G):
        if k not in ("days", DAY, H4):
            del G[k]
    SCR.mkdir(parents=True, exist_ok=True)
    with unlock("final_test"):
        pickle.dump(G, open(f, "wb"))
    return G


def yahoo():
    """Yahoo ^NDX daily (date ordinal, open, close), read line by line, stopping at the first 2026 line."""
    rows = []
    with open(YAHOO) as fh:
        next(fh)
        for line in fh:
            if line.startswith("2026"):
                break
            d, o, h, l, c = line.split(",")[:5]
            if not c or c == "null":
                continue
            rows.append((dt.date.fromisoformat(d).toordinal(), float(o), float(c)))
    a = np.array(rows)
    return a[:, 0].astype(np.int64), a[:, 1], a[:, 2]


def daily_frame(G, o=None, c=None):
    """Yahoo warm-up (times one constant) + NQ daily bars. o, c: substitute NQ daily opens / closes (shuffles).
    Returns dict o, c, live (NQ bar), gapn, di (day index for live bars), n_warm."""
    T = G[DAY]
    o = T["o"] if o is None else o
    c = T["c"] if c is None else c
    yd, yo, yc = yahoo()
    keep = yd < T["day"][0]
    k = o[0] / yc[keep][-1]
    nw = int(keep.sum())
    return {"o": np.r_[yo[keep] * k, o], "c": np.r_[yc[keep] * k, c], "live": np.r_[np.zeros(nw, bool),
            np.ones(len(c), bool)], "gapn": np.r_[np.zeros(nw, bool), T["gapn"]], "n_warm": nw, "k": float(k),
            "day": np.r_[yd[keep], T["day"]]}


def h4_frame(G, o=None, c=None):
    T = G[H4]
    return {"o": T["o"] if o is None else o, "c": T["c"] if c is None else c, "live": np.ones(len(T["c"]), bool),
            "gapn": T["gapn"], "n_warm": 0, "day": T["day"]}


def frames(G):
    return {DAY: daily_frame(G), H4: h4_frame(G)}


def day_index(G, tf, F):
    """Day index (into G['days']) of every bar of frame F; -1 for warm-up bars."""
    di = np.full(len(F["c"]), -1, np.int64)
    di[F["n_warm"]:] = G[tf]["di"]
    return di


# ------------------------------------------------------------------ exposures and runs
def exposures(F, tf, scale):
    return K.exposure_all(pd.DataFrame({"Close": F["c"]}), scale, BPY[tf], TF_MULT[tf])


def target(expo, F, direction, B=1):
    e = np.asarray(expo, float).copy()
    if direction == "L":
        e = np.clip(e, 0.0, None)
    q = K.contracts(e, B)
    q[~F["live"]] = 0
    return q


def daily_net(R, di, ndays, cost_kw, c):
    """Daily net points and daily net % (bar net / previous close x 100)."""
    net = R["pnl"] - K.bar_cost(R, **cost_kw)
    prev = np.r_[c[0], c[:-1]]
    m = di >= 0
    pts = np.bincount(di[m], weights=net[m], minlength=ndays)
    pct = np.bincount(di[m], weights=(net / prev * 100.0)[m], minlength=ndays)
    return pts, pct


def run(F, q, tf, G, cost_kw=None, B=1):
    R = K.simulate(F["o"], F["c"], q, F["gapn"])
    di = day_index(G, tf, F)
    pts, pct = daily_net(R, di, len(G["days"]), cost_kw or COSTS["real"], F["c"])
    return R, di, pts / B, pct / B


def period_sharpes(G, pct):
    pm = MS.period_masks(G["days"])
    out = {nm: lc.sharpe(pct[m]) for nm, m in pm.items()}
    out["all"] = lc.sharpe(pct)
    return out


def rebalances_by_period(G, R, di):
    out = {}
    ch = R["chg"] > 0
    for nm, (s, e) in ((p, MS.bound(p)) for p in PERIODS):
        d = np.where(di >= 0, G["days"][np.maximum(di, 0)], 0)
        out[nm] = int((ch & (di >= 0) & (d >= s) & (d < e)).sum())
    return out


def cost_side_arrays(R, cost_kw):
    if "pct" in cost_kw:
        return R["o"] * cost_kw["pct"] / 2, R["c"] * cost_kw["pct"] / 2
    s = cost_kw.get("cost_pts", 0.0) / 2 + cost_kw.get("extra_side_pts", 0.0)
    return np.full(len(R["o"]), s), np.full(len(R["o"]), s)


# ------------------------------------------------------------------ shuffles
def shuffle_oc(o, c, group, keep, rng, start=1):
    """Swap each bar's (open gap from the last close, open -> close) log moves with a random bar of the same group,
    for bars from `start` on; bars where keep is True (the bar after a data hole) stay in place. Rebuild prices."""
    o, c = np.asarray(o, float), np.asarray(c, float)
    g = np.r_[0.0, np.log(o[1:] / c[:-1])]
    cc = np.log(c / o)
    idx = np.arange(len(c))
    free = np.flatnonzero((idx >= start) & ~np.asarray(keep, bool))
    kf = np.asarray(group)[free]
    a = free[np.argsort(kf, kind="stable")]
    b = free[np.lexsort((rng.random(len(free)), kf))]
    src = idx.copy()
    src[a] = b
    gg, c2 = g[src], cc[src]
    lc_ = np.log(c[start - 1]) + np.cumsum(gg[start:] + c2[start:])
    o2, cn = o.copy(), c.copy()
    cn[start:] = np.exp(lc_)
    o2[start:] = np.exp(lc_ - c2[start:])
    return o2, cn


def year_of(dayord):
    d = (np.asarray(dayord, np.int64) - 719163).astype("datetime64[D]")
    return d.astype("datetime64[Y]").astype(np.int64) + 1970


def null_A(G, rng):
    """Daily bars' moves swapped within calendar years (bar after the 2013 hole kept) -> daily frame."""
    T = G[DAY]
    keep = np.r_[False, T["gapn"][:-1]]
    o2, c2 = shuffle_oc(T["o"], T["c"], year_of(T["day"]), keep, rng)
    return {DAY: daily_frame(G, o2, c2)}


def null_B(G, rng):
    """4h bars' moves swapped within calendar year and 4h slot; daily bars rebuilt from them."""
    T = G[H4]
    keep = np.r_[False, T["gapn"][:-1]]
    grp = year_of(T["day"]) * 100 + G[H4]["slot"] if "slot" in G[H4] else year_of(T["day"])
    o2, c2 = shuffle_oc(T["o"], T["c"], grp, keep, rng)
    di = T["di"]
    first = np.r_[True, di[1:] != di[:-1]]
    last = np.r_[di[1:] != di[:-1], True]
    return {DAY: daily_frame(G, o2[first], c2[last]), H4: h4_frame(G, o2, c2)}


def grid_sharpes(G, Fs, rules=K.RULES, cost_kw=None):
    """Whole-span real-cost Sharpe of every version available on the frames Fs {tf: frame}."""
    out = {}
    for tf, F in Fs.items():
        for s in SCALES:
            E = exposures(F, tf, s)
            for r in rules:
                for d in DIRS:
                    v = {"rule": r, "tf": tf, "scale": s, "dir": d}
                    _, _, _, pct = run(F, target(E[r], F, d), tf, G, cost_kw)
                    out[vname(v)] = lc.sharpe(pct)
    return out


# ------------------------------------------------------------------ benchmarks
def buy_hold(G):
    T = G[DAY]
    c = T["c"]
    d = np.r_[0.0, np.diff(c)]
    d[1:][T["gapn"][:-1]] = 0.0
    pc = np.r_[0.0, np.diff(c) / c[:-1] * 100]
    pc[1:][T["gapn"][:-1]] = 0.0
    nd = len(G["days"])
    pts = np.bincount(T["di"], weights=d, minlength=nd)
    pct = np.bincount(T["di"], weights=pc, minlength=nd)
    return pts, pct


def pick54(G):
    import momx_engine as ME
    T = G[H4]
    r = ME.run_version(T["o"], T["h"], T["l"], T["c"], 50, 0.5, False, False, T["gapn"])
    pts, pct = ME.daily_series(T, r, len(G["days"]), cost_pts=MNQ_PTS)
    return pts, pct


def money(G, pts_usd):
    """$ a year, worst month, worst drop from a daily $ series."""
    days = G["days"]
    dts = pd.to_datetime([dt.date.fromordinal(int(x)) for x in days])
    mo = pd.Series(pts_usd).groupby(dts.year * 100 + dts.month).sum()
    eq = np.cumsum(pts_usd)
    yrs = (days[-1] - days[0] + 1) / 365.25
    return {"usd_year": float(pts_usd.sum() / yrs), "worst_month": float(mo.min()),
            "worst_drop": float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()),
            "usd_total": float(pts_usd.sum())}
