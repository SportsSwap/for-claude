"""R8-T3 minute-walk engine (results/research_bots/round8/t3/COMMON_DECLARATION.md, "Fills").

walk: a position is open before bar j0; bars j0..j1-1 are walked; a stop fills on a touch at the stop or at the bar's
open if it opens beyond it; a target fills only if a bar trades `tick` THROUGH it (touch=True: on a touch), at the
target or at the better open. Strict (tv=False): a stop is hit before a target inside one bar. TradingView way
(tv=True, used with touch=True): the bar is walked O-H-L-C if its open is nearer its high, else O-L-H-C.
If nothing is hit, the trade leaves at the close of bar j1-1 (the price at the exit clock time).
Shorts are run as longs on the mirrored prices.
"""
import numpy as np
from numba import njit

TIME, STOP, TARGET, NOFILL = 0, 1, 2, 3


@njit(cache=True)
def _bar(o, h, l, stop, tgt, thr, tv):
    """One bar for a long: (code, price) with code 0 none, 1 stop, 2 target."""
    if o <= stop:
        return STOP, o
    if o >= tgt + thr:
        return TARGET, o
    hit_s = l <= stop
    hit_t = h >= tgt + thr
    if hit_s and hit_t:
        if tv and (h - o) <= (o - l):          # O-H-L-C: the high comes first
            return TARGET, max(o, tgt)
        return STOP, stop
    if hit_s:
        return STOP, stop
    if hit_t:
        return TARGET, max(o, tgt)
    return TIME, np.nan


@njit(cache=True)
def walk(o, h, l, c, j0, j1, side, stop, tgt, tick, touch, tv):
    thr = 0.0 if touch else tick
    s = 1.0 if side > 0 else -1.0
    st, tg = s * stop, s * tgt
    for j in range(j0, j1):
        if s > 0:
            oo, hh, ll = o[j], h[j], l[j]
        else:
            oo, hh, ll = -o[j], -l[j], -h[j]
        code, px = _bar(oo, hh, ll, st, tg, thr, tv)
        if code != TIME:
            return s * px, j, code
    return c[j1 - 1], j1 - 1, TIME


@njit(cache=True)
def limit_fill(o, h, l, j0, j1, side, lim, tick, touch):
    """First bar in j0..j1-1 where a buy (side 1) / sell (side -1) limit at lim fills: (bar, price) or (-1, nan)."""
    thr = 0.0 if touch else tick
    for j in range(j0, j1):
        if side > 0:
            if l[j] <= lim - thr:
                return j, min(o[j], lim)
        else:
            if h[j] >= lim + thr:
                return j, max(o[j], lim)
    return -1, np.nan


@njit(cache=True)
def run_one(o, h, l, c, je, jl, jx, side, lim, stop, tgt, tick, touch, tv):
    """One trade on one day's bars. Market entry (lim nan): at the close of bar je-1, walk je..jx-1.
    Limit entry: may fill in bars je..jl-1; on the fill bar a stop beyond the limit is hit if the bar reaches it
    (TradingView way: a target too if the bar is walked O-L-H-C for a long); then walk to jx-1.
    Returns (entry, exit, exit bar, exit code, filled 0/1)."""
    s = 1.0 if side > 0 else -1.0
    thr = 0.0 if touch else tick
    if np.isnan(lim):
        ep = c[je - 1]
        px, j, code = walk(o, h, l, c, je, jx, side, stop, tgt, tick, touch, tv)
        return ep, px, j, code, 1
    jf, ep = limit_fill(o, h, l, je, min(jl, jx), side, lim, tick, touch)
    if jf < 0:
        return np.nan, np.nan, -1, NOFILL, 0
    if s > 0:
        oo, hh, ll = o[jf], h[jf], l[jf]
    else:
        oo, hh, ll = -o[jf], -l[jf], -h[jf]
    if ll <= s * stop:
        return ep, stop, jf, STOP, 1
    if tv and (hh - oo) > (oo - ll) and hh >= s * tgt + thr:    # O-L-H-C: after the low comes the high
        return ep, tgt, jf, TARGET, 1
    if jf + 1 >= jx:
        return ep, c[jx - 1], jx - 1, TIME, 1
    px, j, code = walk(o, h, l, c, jf + 1, jx, side, stop, tgt, tick, touch, tv)
    return ep, px, j, code, 1


@njit(cache=True)
def run_many(O, H, L, C, day, je, jl, jx, side, lim, stop, tgt, tick, touch, tv):
    """run_one for many trades on a day grid (rows = days). Returns arrays ep, xp, xj, code, filled."""
    n = len(day)
    ep = np.full(n, np.nan); xp = np.full(n, np.nan)
    xj = np.full(n, -1, np.int64); code = np.full(n, NOFILL, np.int64); fl = np.zeros(n, np.int64)
    for k in range(n):
        d = day[k]
        e, x, j, cd, f = run_one(O[d], H[d], L[d], C[d], je[k], jl[k], jx[k], side[k], lim[k], stop[k], tgt[k],
                                 tick, touch, tv)
        ep[k] = e; xp[k] = x; xj[k] = j; code[k] = cd; fl[k] = f
    return ep, xp, xj, code, fl
