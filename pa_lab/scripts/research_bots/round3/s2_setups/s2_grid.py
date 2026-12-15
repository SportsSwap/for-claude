"""R3-S2 grids (as declared) and per-version stats. One row per version: grid indices + stats (STAT_COLS)."""
import datetime as dt
import itertools

import numpy as np
import pandas as pd
from numba import njit

import s2_data as D
import s2_engine as E
import s2_setups as S

PERIODS = ("p1", "p2", "p3", "p23", "all")
COSTS = ("real", "lo", "hi")
STAT_COLS = ([f"sh_{c}_{p}" for c in COSTS for p in PERIODS] + [f"{k}_{p}" for k in ("n", "win", "avgR", "pct")
                                                                  for p in PERIODS] + [f"pcthi_{p}" for p in PERIODS])
LAB_PERIODS = [("p1", "2012-12-01", "2021-10-01"), ("p2", "2021-10-01", "2024-08-01"), ("p3", "2024-08-01", "2026-11-07")]
COST_LO, COST_HI = 0.00005, 0.0002

TARGETS = {"ttm": [1, 1.5, 2, 3, 4, None], "brooks": [1, 1.5, 2, 3, 4, None, "swing"], "sb": [1, 1.5, 2, 3, 4, None]}
STOPS = {"ttm": ["structure", "1atr", "1.5atr", "2atr"], "brooks": ["signal_bar", "leg_low", "1atr", "1.5atr", "2atr"],
         "sb": ["candle1", "sweep_extreme", "1atr", "1.5atr", "2atr"]}
TSTOPS = {"ttm": [5, 15, 0], "brooks": [5, 15, 0], "sb": ["60min", 0]}
ENTRY_DIMS = {
    "ttm": [("tf", [30, 60, 120, 240]), ("minsq", [1, 3, 6]), ("rising", [0, 1]), ("daily", [0, 1])],
    "brooks": [("tf", [15, 30, 60, 120]), ("entry", [1, 2]), ("ematouch", [0, 1]), ("trend", [0, 1]),
               ("sigbar", [0, 1])],
    "sb": [("bar", [1, 3, 5]), ("sweep", [S.SW_NONE, S.SW_PD, S.SW_ON, S.SW_LON, S.SW_ANY]), ("mingap", [0.0, 0.0002]),
           ("entry", [0, 1]), ("window", [0, 1])],
}


def exit_dims(idea):
    d = [("target", TARGETS[idea]), ("stop", STOPS[idea]), ("be", [0, 1]), ("trail", [0, 1]), ("tstop", TSTOPS[idea])]
    if idea == "ttm":
        d.append(("fade", [0, 1]))
    return d


def dims(idea):
    return ENTRY_DIMS[idea] + exit_dims(idea)


def n_versions(idea):
    return int(np.prod([len(v) for _, v in dims(idea)]))


def period_bounds(days, periods=LAB_PERIODS):
    """[[start, end)] day-index bounds for each period, then the union of all but the first (p23), then all."""
    ix = lambda s: int(np.searchsorted(days, dt.date.fromisoformat(s).toordinal()))
    b = [[ix(s), ix(e)] for _, s, e in periods]
    return np.array(b + [[b[1][0], b[-1][1]], [b[0][0], b[-1][1]]], np.int64)


@njit(cache=True)
def _sharpe(x):
    n = len(x)
    if n < 2:
        return 0.0
    m = x.mean()
    sd = np.sqrt(((x - m) ** 2).sum() / (n - 1))
    return m / sd * np.sqrt(252.0) if sd > 0 else 0.0


@njit(cache=True)
def _vstats(ei, ep, xi, xp, sd, rk, mc, mday, day_last, nd, pb, cost_pts, c_lo, c_hi):
    out = np.zeros(15 + 20 + 5)
    costs = np.array([0.0, c_lo, c_hi])
    for ci in range(3):
        pnl = np.zeros(nd)
        for t in range(len(ei)):
            d0 = mday[ei[t]]; d1 = mday[xi[t]]; p = ep[t]
            for d in range(d0, d1 + 1):
                q = xp[t] if d == d1 else mc[day_last[d]]
                pnl[d] += sd[t] * (q - p) / ep[t] * 100.0
                p = q
            pnl[d0] -= (cost_pts / ep[t] * 100.0) if ci == 0 else costs[ci] * 100.0
        for k in range(5):
            out[ci * 5 + k] = _sharpe(pnl[pb[k, 0]:pb[k, 1]])
    for k in range(5):
        n = 0; w = 0; rs = 0.0; ps = 0.0; ph = 0.0
        for t in range(len(ei)):
            d0 = mday[ei[t]]
            if d0 < pb[k, 0] or d0 >= pb[k, 1]:
                continue
            g = sd[t] * (xp[t] - ep[t])
            n += 1
            if g - cost_pts > 0:
                w += 1
            rs += (g - cost_pts) / rk[t]
            ps += (g - cost_pts) / ep[t] * 100.0
            ph += g / ep[t] * 100.0 - c_hi * 100.0
        out[15 + k] = n
        out[20 + k] = w / n if n else np.nan
        out[25 + k] = rs / n if n else np.nan
        out[30 + k] = ps
        out[35 + k] = ph
    return out


def vstats(tr, mc, mday, day_last, nd, pb, cost_pts):
    n, ei, ep, xi, xp, rk, sd, sid, rsn = tr
    return _vstats(ei, ep, xi, xp, sd.astype(np.float64), rk, mc, mday, day_last, nd, pb, float(cost_pts),
                   COST_LO, COST_HI)


# ------------------------------------------------------------------ building setups for an entry version
class Prep:
    """Bars and indicators per bar size, built once per minute series."""

    def __init__(self, a, idea):
        self.a, self.idea, self.cache = a, idea, {}
        if idea == "sb":
            self.info = S.sb_day_info(a)

    def bars(self, tf):
        if tf not in self.cache:
            b = D.bars(self.a, tf)
            if self.idea == "ttm":
                ind = S.ttm_ind(b); ind["dprev"] = S.daily_prev_val(self.a, b)
            elif self.idea == "brooks":
                ind = S.brooks_ind(b)
            else:
                ind = {"atr": D.atr(b["h"], b["l"], b["c"], 14)}
            self.cache[tf] = (b, ind)
        return self.cache[tf]

    def setups(self, ev):
        """ev: dict of entry parameter values -> (bars, indicators, setups)."""
        if self.idea == "ttm":
            b, ind = self.bars(ev["tf"])
            s = S.ttm_signals(b, ind, ind["dprev"], ev["minsq"], ev["rising"], ev["daily"])
        elif self.idea == "brooks":
            b, ind = self.bars(ev["tf"])
            s = S.brooks_setups(b, ind, ev["entry"], ev["ematouch"], ev["trend"], ev["sigbar"])
        else:
            b, ind = self.bars(ev["bar"])
            s = S.sb_signals(self.a, b, ind["atr"], self.info, ev["sweep"], ev["mingap"], ev["entry"], ev["window"])
        return b, ind, s


def simulate_version(a, b, ind, s, idea, xv, touch_tgt=False, touch_lim=False):
    """Run one exit version xv (dict target, stop, be, trail, tstop, fade) on setups s."""
    k = STOPS[idea].index(xv["stop"])
    stop = s["stops"][:, k].copy()
    risk = np.abs(s["level"] - stop)
    t = xv["target"]
    if t is None:
        tgt = np.full(len(stop), np.nan)
    elif t == "swing":
        tgt = s["alt"].astype(float)
    else:
        tgt = s["level"] + s["side"] * t * risk
    ts = xv["tstop"]
    if ts == "60min":
        ts = 60 // int(b["tf"])
    fl = ind.get("fade_l", np.zeros(len(b["c"]), np.bool_)); fs = ind.get("fade_s", np.zeros(len(b["c"]), np.bool_))
    return E.simulate(a["mo"], a["mh"], a["ml"], a["mc"], b["bar_end"], b["mbar"], s["act"], s["expire"], s["etype"],
                      s["side"], s["level"], stop, tgt, s["deadline"], fl, fs, bool(xv.get("fade", 0)),
                      bool(xv["be"]), bool(xv["trail"]), int(ts), touch_tgt, touch_lim)


def version_list(idea):
    """All versions as (entry index tuple, exit index tuple, entry values dict, exit values dict)."""
    ed, xd = ENTRY_DIMS[idea], exit_dims(idea)
    out = []
    for ei in itertools.product(*[range(len(v)) for _, v in ed]):
        ev = {n: v[i] for (n, v), i in zip(ed, ei)}
        for xi in itertools.product(*[range(len(v)) for _, v in xd]):
            xv = {n: v[i] for (n, v), i in zip(xd, xi)}
            out.append((ei, xi, ev, xv))
    return out


def run_grid(a, idea, pb, cost_pts, sample=None, seed=0, entry_filter=None, progress=False):
    """Stats for every version (or a random sample of them) -> DataFrame (grid index columns + STAT_COLS)."""
    vl = version_list(idea)
    if sample is not None:
        rng = np.random.default_rng(seed)
        vl = [vl[i] for i in sorted(rng.choice(len(vl), sample, replace=False))]
    if entry_filter is not None:
        vl = [v for v in vl if entry_filter(v[0])]
    prep = Prep(a, idea)
    names = [n for n, _ in dims(idea)]
    rows = []
    last_e, cur = None, None
    for j, (ei, xi, ev, xv) in enumerate(vl):
        if ei != last_e:
            cur = prep.setups(ev); last_e = ei
            if progress:
                print(idea, ev, len(cur[2]["act"]), "setups", flush=True)
        b, ind, s = cur
        tr = simulate_version(a, b, ind, s, idea, xv)
        st = vstats(tr, a["mc"], a["mday"], a["day_last"], len(a["days"]), pb, cost_pts)
        rows.append(list(ei) + list(xi) + list(st))
    df = pd.DataFrame(rows, columns=names + STAT_COLS)
    for n in names:
        df[n] = df[n].astype(np.int64)
    return df
