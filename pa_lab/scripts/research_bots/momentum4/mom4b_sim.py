"""Momentum 4, tester mom4b: bars, exposure -> contracts, the next-open simulator, daily series and episodes.

Decide at the close of bar t (completed bars only), fill at the open of bar t+1. Contracts = round half up of
exposure x B (sign kept). Any position is closed at the last close before a data hole longer than 5 days, stays flat
at the first bar after the hole (fresh decision at its close), and is closed at the last bar of the data.
Costs: each contract changed pays half a round trip (points, or a % of the fill price).
Declaration: results/research_bots/momentum4/DECLARATION.md (mom4b addendum).
"""
import datetime as dt
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
for p in (HERE, LAB, LAB / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import mom4_rules as TR  # noqa: E402  (the thread's own ewvol / direction_to_exposure, read-only)

GAP_NS = 5 * 86400 * 10 ** 9
BPY = {"1D": 252.0, "4h": 252.0 * 6}
SPAN = {"1D": 35, "4h": 35 * 6}


# ------------------------------------------------------------------ sizing
def round_half_up(x):
    x = np.asarray(x, float)
    return np.sign(x) * np.floor(np.abs(x) + 0.5)


def vol(c, tf):
    """The thread's ewvol on a close series (span 35 days; 4h: 210 bars, 1,512 bars a year)."""
    return TR.ewvol(pd.DataFrame({"Close": np.asarray(c, float)}), span=SPAN[tf], bpy=BPY[tf]).to_numpy(float)


def exposure(w, v):
    """The thread's direction_to_exposure: weight x 0.20 / vol, clip +-2, nan -> 0."""
    return TR.direction_to_exposure(None, pd.Series(np.asarray(w, float)), pd.Series(np.asarray(v, float))).to_numpy(float)


# ------------------------------------------------------------------ simulator
@njit(cache=True)
def _sim(o, c, q, gapn, cps_o, cps_c):
    """q[t] = contracts wanted from the open of t+1. Returns per bar: held (during bar t after the open), held_end
    (at its close), pnl (points, net), changes (contracts traded), and the episode id of each part."""
    n = len(c)
    held = np.zeros(n)
    hend = np.zeros(n)
    pnl = np.zeros(n)
    chg = np.zeros(n)
    epi = np.full(n, -1, np.int64)
    # episodes: id, side, first bar, last bar, net points, contract-bars, max contracts
    e_side = np.zeros(n, np.int64); e_s = np.zeros(n, np.int64); e_e = np.zeros(n, np.int64)
    e_net = np.zeros(n); e_cb = np.zeros(n); e_max = np.zeros(n); e_exit_open = np.zeros(n, np.bool_)
    ne = 0
    cur = -1
    for t in range(n):
        prev = hend[t - 1] if t > 0 else 0.0
        want = 0.0
        if t > 0 and not gapn[t - 1]:
            want = q[t - 1]
        # gap part (previous close -> this open) belongs to the previous position
        if t > 0 and prev != 0.0:
            g = prev * (o[t] - c[t - 1])
            pnl[t] += g
            e_net[cur] += g
        # open: change from prev to want
        if want != prev:
            if prev != 0.0 and (want == 0.0 or np.sign(want) != np.sign(prev)):
                x = abs(prev) * cps_o[t]
                pnl[t] -= x; e_net[cur] -= x; chg[t] += abs(prev)
                e_e[cur] = t - 1; e_exit_open[cur] = True
                cur = -1
                prev = 0.0
            if want != 0.0:
                if cur < 0:
                    cur = ne; ne += 1
                    e_side[cur] = 1 if want > 0 else -1; e_s[cur] = t
                x = abs(want - prev) * cps_o[t]
                pnl[t] -= x; e_net[cur] -= x; chg[t] += abs(want - prev)
        held[t] = want
        if want != 0.0:
            b = want * (c[t] - o[t])
            pnl[t] += b
            e_net[cur] += b
            e_cb[cur] += abs(want)
            if abs(want) > e_max[cur]:
                e_max[cur] = abs(want)
            epi[t] = cur
        # forced close at this close: data hole ahead or the last bar
        if want != 0.0 and (gapn[t] or t == n - 1):
            x = abs(want) * cps_c[t]
            pnl[t] -= x; e_net[cur] -= x; chg[t] += abs(want)
            e_e[cur] = t; e_exit_open[cur] = False
            cur = -1
            hend[t] = 0.0
        else:
            hend[t] = want
    return (held, hend, pnl, chg, epi, e_side[:ne], e_s[:ne], e_e[:ne], e_net[:ne], e_cb[:ne], e_max[:ne],
            e_exit_open[:ne])


def side_cost(o, c, cost_pts=None, pct=None, extra_pts=0.0):
    """Cost of one contract changed at the open and at the close of every bar (points)."""
    if pct is not None:
        return np.asarray(o, float) * pct / 2 + extra_pts, np.asarray(c, float) * pct / 2 + extra_pts
    x = np.full(len(c), (cost_pts or 0.0) / 2 + extra_pts)
    return x, x


def simulate(T, q, cost_pts=None, pct=None, extra_pts=0.0):
    """T: bar dict (o, c, gapn, ...). q: target contracts per bar (decided at the close)."""
    co, cc = side_cost(T["o"], T["c"], cost_pts, pct, extra_pts)
    f = lambda x: np.ascontiguousarray(x, np.float64)
    out = _sim(f(T["o"]), f(T["c"]), f(q), np.ascontiguousarray(T["gapn"], np.bool_), f(co), f(cc))
    keys = ("held", "hend", "pnl", "chg", "epi", "e_side", "e_s", "e_e", "e_net", "e_cb", "e_max", "e_exit_open")
    return dict(zip(keys, out))


def daily(T, r, ndays):
    """Daily net points and daily net % (bar pnl / previous close x 100) on the session-day index T['di']."""
    c = T["c"]
    prev = np.r_[T["o"][0], c[:-1]]
    pts = np.bincount(T["di"], weights=r["pnl"], minlength=ndays)
    pct = np.bincount(T["di"], weights=r["pnl"] / prev * 100.0, minlength=ndays)
    return pts, pct


# ------------------------------------------------------------------ bars
def bars_dict(df, days=None):
    """DataFrame (day, slot, o, h, l, c, t_close) -> dict of arrays with gapn and the day index."""
    B = {k: df[k].to_numpy(float) for k in ("o", "h", "l", "c")}
    B["day"] = df["day"].to_numpy(np.int64)
    B["slot"] = df["slot"].to_numpy(np.int64)
    B["t_close"] = df["t_close"].to_numpy(np.int64)
    B["gapn"] = np.r_[np.diff(B["t_close"]) > GAP_NS, False]
    B["skip"] = np.r_[False, B["gapn"][:-1]]          # the bar right after a hole: its move spans the hole
    dd = np.unique(B["day"]) if days is None else days
    B["di"] = np.searchsorted(dd, B["day"])
    return B


def daily_from_4h(b4):
    """4h bars (DataFrame) -> futures-day bars: first open, max high, min low, last close, last t_close."""
    g = b4.groupby("day", sort=True)
    d = pd.DataFrame({"o": g["o"].first(), "h": g["h"].max(), "l": g["l"].min(), "c": g["c"].last(),
                      "t_close": g["t_close"].last()}).reset_index()
    d["slot"] = 0
    return d[["day", "slot", "o", "h", "l", "c", "t_close"]]


def read_yahoo(path, before_ord):
    """Yahoo daily OHLC rows dated before `before_ord` (date ordinal), read line by line; stops at the first 2026
    line (2026 is never parsed)."""
    rows = []
    with open(path) as f:
        f.readline()
        for line in f:
            if line.startswith("2026"):
                break
            p = line.rstrip("\n").split(",")
            d = dt.date.fromisoformat(p[0]).toordinal()
            if d >= before_ord:
                break
            try:
                o, h, l, c = (float(x) for x in p[1:5])
            except ValueError:
                continue
            if not all(math.isfinite(x) and x > 0 for x in (o, h, l, c)):
                continue
            rows.append((d, o, h, l, c))
    return pd.DataFrame(rows, columns=["day", "o", "h", "l", "c"])


def splice(yahoo, dnq):
    """Warm-up rows (Yahoo, multiplied by one constant so its last close equals the first NQ day's open) + NQ days.
    Returns (combined arrays dict, index of the first NQ row)."""
    k = dnq["o"].iloc[0] / yahoo["c"].iloc[-1]
    W = {x: np.r_[yahoo[x].to_numpy(float) * k, dnq[x].to_numpy(float)] for x in ("o", "h", "l", "c")}
    nW = len(yahoo)
    skip = np.zeros(nW + len(dnq), bool)
    gapn = np.r_[np.diff(dnq["t_close"].to_numpy(np.int64)) > GAP_NS, False]
    skip[nW + 1:] = gapn[:-1]
    W["skip"] = skip
    return W, nW


# ------------------------------------------------------------------ periods
def _d(y, m, dd):
    return dt.date(y, m, dd).toordinal()


PERIODS = {"p1": (_d(2012, 12, 1), _d(2021, 10, 1)), "p2": (_d(2021, 10, 1), _d(2024, 8, 1)),
           "p3": (_d(2024, 8, 1), _d(2026, 1, 1)), "all": (_d(2012, 12, 1), _d(2026, 1, 1))}


def sharpe(x):
    x = np.asarray(x, float)
    if len(x) < 2:
        return 0.0
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(252)) if sd > 0 else 0.0


def period_sharpes(days, pct):
    return {nm: sharpe(pct[(days >= s) & (days < e)]) for nm, (s, e) in PERIODS.items()}
