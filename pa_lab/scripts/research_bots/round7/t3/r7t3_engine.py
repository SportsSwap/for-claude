"""R7-T3 engine (results/research_bots/round7/t3/COMMON_DECLARATION.md): honest exits on minute bars, OCO stop-entry
brackets, a daily-bar walker for close-to-close trades, marking minute trades to daily closes, the round-5 noise area
with an allowed-direction filter, and the 60/40 threshold-rebalancing signal.

Minute arrays: t = minutes (New York local, int64), o/h/l/c floats. A gap between two bars longer than 5 days (the
Feb-May 2013 Dukascopy hole) closes any open trade at the last close before it (how = 3).
how: 0 time exit, 1 stop, 2 target, 3 data-hole close.
"""
import numpy as np
from numba import njit

HOLE_MIN = 5 * 1440
HOLE_DAYS = 5


@njit(cache=True)
def exit_walk(t, o, h, l, c, ie, ep, side, S, T, ix, same, touch, tick):
    """Per trade: entry bar ie (entry price ep), stop S / target T (nan = none), time exit at the close of bar ix.
    same=True: the entry bar itself is checked for the stop (stop-entry fill bars; worst case)."""
    n = len(ie)
    xi = np.empty(n, np.int64); xp = np.empty(n); how = np.zeros(n, np.int64)
    for k in range(n):
        s = side[k]; st = S[k]; tg = T[k]; a = ie[k]; b = ix[k]
        xi[k] = b; xp[k] = c[b]; how[k] = 0
        if same and st == st:
            if (s > 0 and l[a] <= st) or (s < 0 and h[a] >= st):
                xi[k] = a; xp[k] = st; how[k] = 1
                continue
        for i in range(a + 1, b + 1):
            if t[i] - t[i - 1] > HOLE_MIN:
                xi[k] = i - 1; xp[k] = c[i - 1]; how[k] = 3
                break
            px = np.nan; hw = 0
            if st == st:
                if s > 0:
                    if o[i] <= st:
                        px = o[i]; hw = 1
                    elif l[i] <= st:
                        px = st; hw = 1
                else:
                    if o[i] >= st:
                        px = o[i]; hw = 1
                    elif h[i] >= st:
                        px = st; hw = 1
            if hw == 0 and tg == tg:
                thr = 0.0 if touch else tick
                if s > 0:
                    if o[i] >= tg + thr:
                        px = o[i]; hw = 2
                    elif h[i] >= tg + thr:
                        px = tg; hw = 2
                else:
                    if o[i] <= tg - thr:
                        px = o[i]; hw = 2
                    elif l[i] <= tg - thr:
                        px = tg; hw = 2
            if hw > 0:
                xi[k] = i; xp[k] = px; how[k] = hw
                break
    return xi, xp, how


@njit(cache=True)
def bracket_fill(o, h, l, i0, i1, up, dn):
    """OCO buy stop `up` / sell stop `dn` live on bars i0..i1: (side, bar, fill price) or (0, -1, 0.0).
    A bar opening beyond a level fills at its open; a bar touching both fills the level nearer its open."""
    for i in range(i0, i1 + 1):
        if up == up and o[i] >= up:
            return 1, i, o[i]
        if dn == dn and o[i] <= dn:
            return -1, i, o[i]
        uh = up == up and h[i] >= up
        dh = dn == dn and l[i] <= dn
        if uh and dh:
            if up - o[i] <= o[i] - dn:
                return 1, i, up
            return -1, i, dn
        if uh:
            return 1, i, up
        if dh:
            return -1, i, dn
    return 0, -1, 0.0


@njit(cache=True)
def daily_walk(o, h, l, c, dates, a, b, side, S, ep, ph, pl):
    """Close-to-close trades on daily bars (o = first price after the previous close, h/l over the whole 24 h).
    Entry at index a at price ep; ph/pl = high/low of day a after the entry (nan when entered at the close).
    Exit at the close of b, or the stop (gap at the open, else touch), or the last close before a > 5-day gap.
    Returns exit index, exit price, how, and the daily % pnl marked at each close."""
    n = len(a)
    xi = np.empty(n, np.int64); xp = np.empty(n); how = np.zeros(n, np.int64)
    pnl = np.zeros(len(c))
    for k in range(n):
        s = side[k]; st = S[k]; e = ep[k]; aa = a[k]; bb = b[k]
        xi[k] = bb; xp[k] = c[bb]; how[k] = 0
        if st == st and ph[k] == ph[k]:
            if (s > 0 and pl[k] <= st) or (s < 0 and ph[k] >= st):
                xi[k] = aa; xp[k] = st; how[k] = 1
                pnl[aa] += s * (st / e - 1.0) * 100.0
                continue
        pnl[aa] += s * (c[aa] / e - 1.0) * 100.0
        prev = c[aa]
        for j in range(aa + 1, bb + 1):
            if dates[j] - dates[j - 1] > HOLE_DAYS:
                xi[k] = j - 1; xp[k] = c[j - 1]; how[k] = 3
                break
            px = np.nan
            if st == st:
                if s > 0:
                    if o[j] <= st:
                        px = o[j]
                    elif l[j] <= st:
                        px = st
                else:
                    if o[j] >= st:
                        px = o[j]
                    elif h[j] >= st:
                        px = st
            if px == px:
                xi[k] = j; xp[k] = px; how[k] = 1
                pnl[j] += s * (px / prev - 1.0) * 100.0
                break
            pnl[j] += s * (c[j] / prev - 1.0) * 100.0
            prev = c[j]
    return xi, xp, how, pnl


@njit(cache=True)
def mark_days(c, last, ie, ep, ix, xp, side, ndays):
    """Daily % pnl of minute trades marked at each day's close bar (last = index of each day's 16:00 close bar).
    A bar after day d's close belongs to the next day."""
    pnl = np.zeros(ndays)
    for k in range(len(ie)):
        dE = np.searchsorted(last, ie[k])
        dX = np.searchsorted(last, ix[k])
        if dX >= ndays:
            dX = ndays - 1
        prev = ep[k]
        for d in range(dE, dX):
            p = c[last[d]]
            pnl[d] += side[k] * (p / prev - 1.0) * 100.0
            prev = p
        pnl[dX] += side[k] * (xp[k] / prev - 1.0) * 100.0
    return pnl


@njit(cache=True)
def noise_day_trades(O, H, L, C, VW, sig, ub0, lb0, valid, allow, checks, vm):
    """Round-5 noise area (check exits, flips, flat at the last bar) on a days x bars grid; allow per day:
    2 both sides, 1 longs only, -1 shorts only, 0 no trading. Returns day, side, entry, exit, entry bar, exit bar, k."""
    n, nb = O.shape
    cap = n * (len(checks) + 1)
    di = np.zeros(cap, np.int64); sd = np.zeros(cap); en = np.zeros(cap); ex = np.zeros(cap)
    eb = np.zeros(cap, np.int64); xb = np.zeros(cap, np.int64)
    ischk = np.zeros(nb, np.bool_)
    for j in range(len(checks)):
        ischk[checks[j]] = True
    k = 0
    for i in range(n):
        if not valid[i] or allow[i] == 0:
            continue
        al = allow[i]
        pos = 0; entry = 0.0; ebar = 0
        for b in range(nb):
            if b == nb - 1:
                if pos != 0:
                    di[k] = i; sd[k] = pos; en[k] = entry; ex[k] = C[i, b]; eb[k] = ebar; xb[k] = b
                    k += 1
                break
            if not ischk[b]:
                continue
            u = ub0[i] * (1.0 + vm * sig[i, b]); lo = lb0[i] * (1.0 - vm * sig[i, b]); px = C[i, b]
            if pos == 1:
                if px < max(u, VW[i, b]):
                    di[k] = i; sd[k] = 1; en[k] = entry; ex[k] = px; eb[k] = ebar; xb[k] = b
                    k += 1; pos = 0
            elif pos == -1:
                if px > min(lo, VW[i, b]):
                    di[k] = i; sd[k] = -1; en[k] = entry; ex[k] = px; eb[k] = ebar; xb[k] = b
                    k += 1; pos = 0
            if pos == 0:
                if px > u and (al == 2 or al == 1):
                    pos = 1; entry = px; ebar = b
                elif px < lo and (al == 2 or al == -1):
                    pos = -1; entry = px; ebar = b
    return di[:k], sd[:k], en[:k], ex[:k], eb[:k], xb[:k], k


@njit(cache=True)
def threshold_signal(eq, bond, deltas):
    """Average over the bands of the 60/40 equity-weight drift (weight - 0.6) at each close BEFORE that close's
    reset; each copy resets to 60/40 at a close where |drift| >= its band (Harvey, Mazzoleni & Melone 2025)."""
    n = len(eq); m = len(deltas)
    out = np.full(n, np.nan)
    we = np.full(m, 0.6); wb = np.full(m, 0.4)
    start = -1
    for t in range(n):
        if eq[t] == eq[t] and bond[t] == bond[t]:
            start = t
            break
    if start < 0:
        return out
    last = start
    for t in range(start, n):
        if not (eq[t] == eq[t] and bond[t] == bond[t]):
            continue
        if t > start:
            for j in range(m):
                we[j] = we[j] * eq[t] / eq[last]; wb[j] = wb[j] * bond[t] / bond[last]
        last = t
        tot = 0.0
        for j in range(m):
            w = we[j] / (we[j] + wb[j])
            dr = w - 0.6
            tot += dr
            if abs(dr) >= deltas[j] - 1e-15:
                s = we[j] + wb[j]
                we[j] = 0.6 * s; wb[j] = 0.4 * s
        out[t] = tot / m
    return out


def calendar_drift(eq, bond, month_end):
    """60/40 weight drift since the last month-end close (reset at every close where month_end is True)."""
    n = len(eq)
    out = np.full(n, np.nan)
    base = -1
    for t in range(n):
        if not (np.isfinite(eq[t]) and np.isfinite(bond[t])):
            continue
        if base >= 0:
            re = eq[t] / eq[base] - 1.0; rb = bond[t] / bond[base] - 1.0
            out[t] = 0.6 * (1 + re) / (0.6 * (1 + re) + 0.4 * (1 + rb)) - 0.6
        if month_end[t]:
            base = t
    return out
