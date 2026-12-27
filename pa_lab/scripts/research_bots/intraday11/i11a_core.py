"""i11a (rules I16, M01, I17, I01): day grid 08:55-15:59 New York with half days, the fill engine in both fill counts
(STRICT / TRADINGVIEW WAY) and the slot shuffle. Rules: results/research_bots/intraday11/DECLARATION.md.
Costs, frames, metrics and reports are reused from round 7 T2 (read-only)."""
import datetime as dt
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
for p in (LAB / "scripts" / "research_bots" / "round7" / "t3", LAB / "scripts" / "research_bots" / "round7" / "t2"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import r7t2_core as core  # noqa: E402
import r7t3_cal as cal  # noqa: E402

lc = core.lc
NY = core.NY
T0 = 535                      # column 0 = 08:55
NC = 960 - T0                 # columns 08:55 .. 15:59
C0930 = 570 - T0
TICK = 0.25
SCR = Path(os.environ.get("I11A_SCR", "/tmp/claude-0/s/721108676186/scratchpad/i11a"))
OUT = LAB / "results" / "research_bots" / "intraday11"
EPOCH = 719163


class Grid:
    """Days x minutes 08:55-15:59. end[i] = first column after the session (425 = 16:00, 245 = 13:00 half day)."""

    def __init__(self, days, o, h, l, c, present, end):
        self.days, self.o, self.h, self.l, self.c = np.asarray(days, np.int64), o, h, l, c
        self.present, self.end = present, np.asarray(end, np.int64)

    def copy(self):
        return Grid(self.days.copy(), *(x.copy() for x in (self.o, self.h, self.l, self.c, self.present, self.end)))

    def closes(self):
        return self.c[np.arange(len(self.days)), self.end - 1]


def session_days():
    d = cal.nyse_days("2012-12-01", "2025-12-31")
    return d.astype(np.int64) + EPOCH, np.isin(d, cal.half_days(2012, 2025))


def grid_from_minutes(m, stats=None):
    """Grid of the NYSE days with the 09:30 minute, the last session minute and >= 370 of its 390 minutes (half days 199 of 210)."""
    ts = pd.to_datetime(m["ts_event"], utc=True)
    m = m[ts < core.CUT]
    days, half = session_days()
    e = core.build_ext(m, days)
    s = slice(T0 + 360, core.EXT)                       # extended column = minutes since 18:00 the evening before
    g = Grid(days, *(e[k][:, s].copy() for k in ("o", "h", "l", "c", "present")),
             np.where(half, 780 - T0, 960 - T0))
    cnt = np.array([g.present[i, C0930:g.end[i]].sum() for i in range(len(days))])
    ok = g.present[:, C0930] & g.present[np.arange(len(days)), g.end - 1] & (cnt >= np.where(half, 199, 370))
    if stats is not None:
        bad = [dt.date.fromordinal(int(x)).isoformat() for x in days[~ok]]
        stats.update({"nyse_days": len(days), "kept": int(ok.sum()), "half_days_kept": int((ok & half).sum()),
                      "dropped": len(bad), "dropped_days": bad})
    return Grid(days[ok], g.o[ok], g.h[ok], g.l[ok], g.c[ok], g.present[ok], g.end[ok])


def load_grid(stats=None):
    f = SCR / "grid_NQ.npz"
    from lab.guard import unlock
    if f.exists() and stats is None:
        with unlock("final_test"):
            z = np.load(f)
            return Grid(*(z[k] for k in ("days", "o", "h", "l", "c", "present", "end")))
    import r5m_data
    g = grid_from_minutes(r5m_data.load_minutes("USATECHIDXUSD"), stats)     # unlocks (logged), already cut at 2025
    SCR.mkdir(parents=True, exist_ok=True)
    np.savez(f, days=g.days, o=g.o, h=g.h, l=g.l, c=g.c, present=g.present, end=g.end)
    return g


# ================================================================== engine
@njit(cache=True)
def _leg(a, z, side, stop, tgt):
    """Price moves from a to z inside a minute. Returns (0 none / 1 stop / 2 target)."""
    if z >= a:
        if side == -1 and z >= stop:
            return 1
        if side == 1 and z >= tgt:
            return 2
    if z <= a:
        if side == 1 and z <= stop:
            return 1
        if side == -1 and z <= tgt:
            return 2
    return 0


@njit(cache=True)
def _manage(O, H, L, C, i, first, side, stop, tgt, xend, tv):
    """Exit of an open position from the OPEN of minute `first`. nan stop / target = none. Returns price, minute, xt."""
    st = stop if not np.isnan(stop) else -side * np.inf
    tg = tgt if not np.isnan(tgt) else side * np.inf
    for b in range(first, xend + 1):
        o = O[i, b]; h = H[i, b]; l = L[i, b]; c = C[i, b]
        if (o - st) * side <= 0:
            return o, b, 1
        if tv:
            if (o - tg) * side >= 0:
                return o, b, 0
            hi_first = abs(h - o) < abs(o - l)
            p1 = h if hi_first else l
            p2 = l if hi_first else h
            r = _leg(o, p1, side, st, tg)
            if r == 0:
                r = _leg(p1, p2, side, st, tg)
            if r == 1:
                return st, b, 1
            if r == 2:
                return tg, b, 0
        else:
            if (side == 1 and l <= st) or (side == -1 and h >= st):
                return st, b, 1
            if (o - tg) * side > 0:
                return o, b, 0
            if (side == 1 and h > tg) or (side == -1 and l < tg):
                return tg, b, 0
    return C[i, xend], xend, 1


@njit(cache=True)
def _put(out, k, i, s, fp, xp, b0, xb, risk, xt):
    out[k, 0] = i; out[k, 1] = s; out[k, 2] = fp; out[k, 3] = xp
    out[k, 4] = b0; out[k, 5] = xb; out[k, 6] = risk; out[k, 7] = xt


@njit(cache=True)
def _timed(O, H, L, C, side, ebar, stop, tgtR, end, tv):
    n = O.shape[0]
    out = np.zeros((n, 8)); k = 0; skipped = 0
    for i in range(n):
        s = side[i]
        if s == 0:
            continue
        b0 = ebar[i]; fp = O[i, b0]
        if (fp - stop[i]) * s <= 0:
            skipped += 1
            continue
        risk = abs(fp - stop[i])
        tg = fp + s * tgtR * risk
        xp, xb, xt = _manage(O, H, L, C, i, b0, s, stop[i], tg, end[i] - 1, tv)
        _put(out, k, i, s, fp, xp, b0, xb, risk, xt); k += 1
    return out[:k], skipped


@njit(cache=True)
def _orb(O, H, L, C, valid, up, dn, start, last, sdist, end, tv):
    n = O.shape[0]
    out = np.zeros((n, 8)); k = 0
    for i in range(n):
        if not valid[i]:
            continue
        u = up[i]; d = dn[i]; xend = end[i] - 1
        for b in range(start, last[i] + 1):
            o = O[i, b]; h = H[i, b]; l = L[i, b]; c = C[i, b]
            hi_first = abs(h - o) < abs(o - l)
            s = 0; at_open = False; leg = 0
            if o >= u:
                s = 1; fp = o; at_open = True
            elif o <= d:
                s = -1; fp = o; at_open = True
            else:
                tu = h >= u; td = l <= d
                if tu and (not td or hi_first):
                    s = 1; fp = u; leg = 1 if hi_first else 2
                elif td:
                    s = -1; fp = d; leg = 2 if hi_first else 1
            if s == 0:
                continue
            st = fp - s * sdist[i]
            if at_open:
                xp, xb, xt = _manage(O, H, L, C, i, b, s, st, np.nan, xend, tv)
            else:
                if tv:                                   # only the path after the entry: entry leg goes the trade's way
                    hit = False
                    if leg == 1:
                        q = l if hi_first else h         # the second leg goes against the trade
                        hit = (q - st) * s <= 0
                    else:
                        hit = (c - st) * s <= 0
                else:
                    hit = (s == 1 and l <= st) or (s == -1 and h >= st)
                if hit:
                    xp = st; xb = b; xt = 1
                elif b + 1 > xend:
                    xp = c; xb = b; xt = 1
                else:
                    xp, xb, xt = _manage(O, H, L, C, i, b + 1, s, st, np.nan, xend, tv)
            _put(out, k, i, s, fp, xp, b, xb, sdist[i], xt); k += 1
            break
    return out[:k]


def to_frame(g, out):
    if len(out) == 0:
        return core.empty_frame()
    return core.frame(g.days[out[:, 0].astype(np.int64)], out[:, 1], out[:, 2], out[:, 3], out[:, 4].astype(np.int64),
                      out[:, 5].astype(np.int64), out[:, 6], 1, out[:, 7].astype(np.int64))


# ================================================================== slot shuffle (same minute of day, same year)
def shuffle_groups(g):
    """Sorted groups for draw(): (year, minute, after-the-close-of-a-half-day)."""
    n, nc = g.c.shape
    yr = np.array([dt.date.fromordinal(int(x)).year for x in g.days], np.int64)
    k = np.arange(nc)[None, :] + nc * 2 * (yr - yr.min())[:, None]
    k = (k + nc * (np.arange(nc)[None, :] >= g.end[:, None])).ravel()
    order = np.argsort(k, kind="stable"); ks = k[order]
    starts = np.r_[0, np.flatnonzero(ks[1:] != ks[:-1]) + 1]
    sizes = np.diff(np.r_[starts, len(ks)])
    return {"order": order, "starts": np.repeat(starts, sizes), "sizes": np.repeat(sizes, sizes)}


def draw(ix, rng):
    pick = ix["starts"] + (rng.random(len(ix["order"])) * ix["sizes"]).astype(np.int64)
    idx = np.empty(len(pick), np.int64)
    idx[ix["order"]] = ix["order"][pick]
    return idx


def shuffled(g, ix, rng):
    """Prices rebuilt from the drawn minutes' moves; each day's first gap is its real one (round-7 arithmetic)."""
    n, nc = g.c.shape
    src = draw(ix, rng)
    day = np.repeat(np.arange(n), nc)
    if not hasattr(g, "_mv"):
        o, h, l, c = (x.ravel() for x in (g.o, g.h, g.l, g.c))
        gap = np.r_[0.0, np.log(o[1:] / c[:-1])]
        g._mv = (gap, np.log(h / o), np.log(l / o), np.log(c / o), np.r_[True, day[1:] != day[:-1]])
    gap, hh, ll, cc, first = g._mv
    gg = np.where(first, gap, gap[src]); gg[0] = 0.0
    cs = cc[src]
    logc = np.log(g.o.flat[0]) + np.cumsum(gg + cs)
    logo = logc - cs
    o2, c2 = np.exp(logo), np.exp(logc)
    h2 = np.maximum(np.exp(logo + hh[src]), np.maximum(o2, c2)); l2 = np.minimum(np.exp(logo + ll[src]), np.minimum(o2, c2))
    return Grid(g.days, *(x.reshape(n, nc) for x in (o2, h2, l2, c2)), g.present, g.end)
