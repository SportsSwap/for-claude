"""R4-C simulator (DECLARATION.md): signals at 4h / 8h bar closes, trades walked on the 1h base bars.

Entry at the signal bar's close. Fixed stop = entry -/+ stop_mult x ATR14 (stop_mult 0 = no stop): fills on a touch,
or at the 1h open if price gaps through. Target = entry +/- target x risk (0 = none): fills only when traded beyond
it by thr_abs + thr_rel x target (both 0 = touch variant); a 1h open already beyond it fills at that open.
Stop before target in one 1h bar. Signal exit at a bar close, checked from the first bar after entry; a new entry
may follow at that same close. One position at a time. Open trades close at the last bar.
Trade rows: entry_b, exit_b, side, entry, exit, risk, reason (0 stop, 1 target, 2 signal, 3 end), entry_j.
"""
import numpy as np
from numba import njit

REASONS = ("stop", "target", "signal", "end")


@njit(cache=True)
def walk(o, h, l, c, last_b, el, es, xl, xs, atr, stop_mult, target, exit_on, thr_abs, thr_rel, runit):
    nb = len(c)
    ntf = len(last_b)
    out = np.zeros((ntf + 2, 8))
    nt = 0
    pos = 0
    entry = 0.0; stop = 0.0; tgt = 0.0; risk = 0.0; eb = 0; ej = 0
    for j in range(ntf):
        lb = last_b[j]
        if pos != 0:
            b0 = last_b[j - 1] + 1
            done = False
            xp = 0.0; xb = 0; reason = 0
            for b in range(b0, lb + 1):
                fav = h[b] if pos > 0 else l[b]
                adv = l[b] if pos > 0 else h[b]
                if stop_mult > 0:
                    if pos * (o[b] - stop) <= 0:
                        xp = o[b]; xb = b; reason = 0; done = True
                        break
                    if pos * (adv - stop) <= 0:
                        xp = stop; xb = b; reason = 0; done = True
                        break
                if target > 0:
                    thr = thr_abs + thr_rel * tgt
                    if pos * (o[b] - tgt) >= thr and pos * (o[b] - tgt) > 0:
                        xp = o[b]; xb = b; reason = 1; done = True
                        break
                    if pos * (fav - tgt) >= thr:
                        xp = tgt; xb = b; reason = 1; done = True
                        break
            if not done and exit_on and j > ej:
                if (pos > 0 and xl[j]) or (pos < 0 and xs[j]):
                    xp = c[lb]; xb = lb; reason = 2; done = True
            if done:
                out[nt, 0] = eb; out[nt, 1] = xb; out[nt, 2] = pos; out[nt, 3] = entry; out[nt, 4] = xp
                out[nt, 5] = risk; out[nt, 6] = reason; out[nt, 7] = ej
                nt += 1
                pos = 0
        if pos == 0 and j < ntf - 1:
            side = 0
            if el[j]:
                side = 1
            elif es[j]:
                side = -1
            if side != 0:
                a = atr[j]
                if a == a and a > 0:
                    pos = side; entry = c[lb]; eb = lb; ej = j
                    if stop_mult > 0:
                        risk = stop_mult * a
                        stop = entry - side * risk
                    else:
                        risk = runit * a
                        stop = 0.0
                    tgt = entry + side * target * risk
    if pos != 0:
        out[nt, 0] = eb; out[nt, 1] = nb - 1; out[nt, 2] = pos; out[nt, 3] = entry; out[nt, 4] = c[nb - 1]
        out[nt, 5] = risk; out[nt, 6] = 3; out[nt, 7] = ej
        nt += 1
    return out[:nt]


@njit(cache=True)
def daily(tr, c, dayidx, day_last_b, nday, cost_kind, cost):
    """Daily % pnl (of the entry price) per day index; cost_kind 0 = price points a round trip, 1 = % a round trip."""
    d = np.zeros(nday)
    for t in range(tr.shape[0]):
        eb = int(tr[t, 0]); xb = int(tr[t, 1]); side = tr[t, 2]; ep = tr[t, 3]; xp = tr[t, 4]
        mark = ep
        for s in range(dayidx[eb], dayidx[xb]):
            m = c[day_last_b[s]]
            d[s] += side * (m - mark) / ep * 100.0
            mark = m
        cc = cost / ep * 100.0 if cost_kind == 0 else cost
        d[dayidx[xb]] += side * (xp - mark) / ep * 100.0 - cc
    return d


@njit(cache=True)
def daily_pts(tr, c, dayidx, day_last_b, nday, cost_pts):
    """Daily pnl in price points (for $ per contract), cost in points a round trip on the exit day."""
    d = np.zeros(nday)
    for t in range(tr.shape[0]):
        eb = int(tr[t, 0]); xb = int(tr[t, 1]); side = tr[t, 2]; xp = tr[t, 4]
        mark = tr[t, 3]
        for s in range(dayidx[eb], dayidx[xb]):
            m = c[day_last_b[s]]
            d[s] += side * (m - mark)
            mark = m
        d[dayidx[xb]] += side * (xp - mark) - cost_pts
    return d


class Book:
    """Base bars of one instrument with its day index (for daily marks)."""

    def __init__(self, base):
        self.o, self.h, self.l, self.c = (np.ascontiguousarray(base[k].to_numpy(float)) for k in ("o", "h", "l", "c"))
        day = base["day"].to_numpy()
        new = np.r_[True, day[1:] != day[:-1]]
        self.dayidx = (np.cumsum(new) - 1).astype(np.int64)
        self.day_last_b = np.flatnonzero(np.r_[day[1:] != day[:-1], True]).astype(np.int64)
        self.days = day[self.day_last_b]

    def run(self, last_b, sig, stop_mult, target, exit_on, thr_abs, thr_rel, runit=2.0):
        return walk(self.o, self.h, self.l, self.c, np.asarray(last_b, np.int64), sig["el"], sig["es"], sig["xl"],
                    sig["xs"], np.asarray(sig["atr"], float), float(stop_mult), float(target), bool(exit_on),
                    float(thr_abs), float(thr_rel), float(runit))

    def daily_pts(self, tr, cost_pts):
        return daily_pts(tr, self.c, self.dayidx, self.day_last_b, len(self.days), float(cost_pts))

    def daily(self, tr, cost_kind, cost):
        return daily(tr, self.c, self.dayidx, self.day_last_b, len(self.days), cost_kind, float(cost))


def trade_R(tr, cost_kind, cost):
    """Net R per trade (cost in points, or % of the entry price a round trip)."""
    if len(tr) == 0:
        return np.zeros(0)
    cc = np.full(len(tr), cost) if cost_kind == 0 else tr[:, 3] * cost / 100.0
    return (tr[:, 2] * (tr[:, 4] - tr[:, 3]) - cc) / tr[:, 5]


def trade_pct(tr, cost_kind, cost):
    """Net % of the entry price per trade."""
    if len(tr) == 0:
        return np.zeros(0)
    cc = np.full(len(tr), cost) / tr[:, 3] * 100.0 if cost_kind == 0 else np.full(len(tr), cost)
    return tr[:, 2] * (tr[:, 4] - tr[:, 3]) / tr[:, 3] * 100.0 - cc
