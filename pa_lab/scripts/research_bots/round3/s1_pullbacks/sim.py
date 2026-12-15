"""R3-S1 simulator (COMMON_DECLARATION.md): signals on any bar size, trades walked on 15-minute base bars.

Fills: protective stops on a touch (or the open if gapped through); targets only when traded 1 tick THROUGH
(`through=False` = touch variant); stop entries on a touch (or the gap open), cancelled on a 1-tick break of the setup
bar's other extreme, after `live` bars, or by a newer signal; a stop entry that reaches the stop in its fill bar is
stopped there; stop before target inside one base bar; break-even / trailing / time stop act from the next bar;
max hold 10 sessions. One position at a time. Daily pnl in % of the entry price, marked at each session's last close.
"""
import math

import numpy as np
import pandas as pd
from numba import njit, prange

TICK = 0.25
MAXHOLD = 10
STOP_NAMES = ("bar", "swing", "1ATR", "1.5ATR", "2ATR")
STOP_MULT = np.array([0.0, 0.0, 1.0, 1.5, 2.0])
TARGETS = (1.0, 1.5, 2.0, 3.0, 4.0, 0.0)          # 0 = no target
TRAILS = ("off", "EMA", "ATR")
REASONS = ("stop", "target", "time", "maxhold", "end")
PERIODS = ("p1", "p2", "p3", "p23", "all")
STATS = ("sh_real", "sum_real", "sh_lo", "sum_lo", "sh_hi", "sum_hi", "trades", "wins", "longs", "long_sum_real",
         "sum_R")
NCOL = len(PERIODS) * len(STATS)
COST_LO, COST_HI = 0.005, 0.02                    # % of price a round trip


def col(period, stat):
    return PERIODS.index(period) * len(STATS) + STATS.index(stat)


class Book:
    """Base bars (o, h, l, c, sess, rth) plus one bar size (its last_b) and that size's EMA20 / ATR14 arrays."""

    def __init__(self, base, tb, F):
        self.o, self.h, self.l, self.c = (np.ascontiguousarray(base[x].to_numpy(float)) for x in ("o", "h", "l", "c"))
        sess = base["sess"].to_numpy()
        self.sess_ord = sess
        newsess = np.r_[True, sess[1:] != sess[:-1]]
        self.sessidx = (np.cumsum(newsess) - 1).astype(np.int64)
        self.sess_last = np.r_[sess[1:] != sess[:-1], True]
        self.sess_last_b = np.flatnonzero(self.sess_last).astype(np.int64)
        self.sess_dates = sess[self.sess_last_b]
        self.rth = base["rth"].to_numpy(bool)
        self.tf_last_b = tb["last_b"].to_numpy().astype(np.int64)
        n = len(self.c)
        self.is_tf_last = np.zeros(n, bool)
        self.is_tf_last[self.tf_last_b] = True
        self.tfidx = np.searchsorted(self.tf_last_b, np.arange(n), side="left").astype(np.int64)
        self.e20 = np.ascontiguousarray(np.asarray(F["e20"], float))
        self.atr = np.ascontiguousarray(np.asarray(F["atr"], float))

    def arrays(self):
        return (self.o, self.h, self.l, self.c, self.sessidx, self.sess_last, self.rth, self.tf_last_b,
                self.is_tf_last, self.tfidx, self.e20, self.atr)


@njit(cache=True)
def _tighter(stop, cand, side):
    if cand != cand:
        return stop
    if side > 0:
        return max(stop, cand)
    return min(stop, cand)


@njit(cache=True)
def _walk(o, h, l, c, sessidx, sess_last, rth, tf_last_b, is_tf_last, tfidx, e20, atr,
          sj, ssd, slevel, scancel, sbar, sswing, satr, kind, live, tstop_n,
          target, stop_type, be, trail, tstop_on, sess_on, through, tick, maxhold):
    """Trades as rows: entry_b, exit_b, side, entry, exit, risk, reason, stop0, signal j."""
    nb = len(c)
    ntf = len(tf_last_b)
    ns = len(sj)
    out = np.zeros((ns, 9))
    nt = 0
    free_from = -1                     # last exit base bar
    thr = tick if through else 0.0
    mult = (0.0, 0.0, 1.0, 1.5, 2.0)[stop_type]
    for s in range(ns):
        j = sj[s]
        side = ssd[s]
        lb = tf_last_b[j]
        if lb < free_from:
            continue
        # ---- entry
        eb = -1
        fill = 0.0
        if kind == 0:
            if lb >= nb - 1:
                continue
            eb = lb
            fill = c[lb]
        else:
            end = tf_last_b[j + live] if j + live < ntf else nb - 1
            if s + 1 < ns:
                nxt = tf_last_b[sj[s + 1]]
                if nxt < end:
                    end = nxt
            lev = slevel[s]
            can = scancel[s]
            for b in range(lb + 1, end + 1):
                fav = h[b] if side > 0 else l[b]
                adv = l[b] if side > 0 else h[b]
                if (not sess_on or rth[b]) and side * (fav - lev) >= 0:
                    eb = b
                    fill = lev if side * (o[b] - lev) < 0 else o[b]
                    break
                if side * (adv - can) <= 0:
                    break
            if eb < 0:
                continue
        # ---- initial stop and target
        if stop_type == 0:
            stop = sbar[s]
        elif stop_type == 1:
            stop = sswing[s]
        else:
            stop = fill - side * mult * satr[s]
        if stop != stop:
            continue
        risk = side * (fill - stop)
        if risk <= 0:
            continue
        tgt = fill + side * target * risk
        stop0 = stop
        entry_tf = tfidx[eb]
        es = sessidx[eb]
        hh = fill
        be_done = False
        xb = -1
        xp = 0.0
        reason = 4
        if kind == 1:
            adv = l[eb] if side > 0 else h[eb]
            if side * (adv - stop) <= 0:
                xb = eb
                xp = stop
                reason = 0
        if xb < 0:
            for b in range(eb + 1, nb):
                fav = h[b] if side > 0 else l[b]
                adv = l[b] if side > 0 else h[b]
                if side * (o[b] - stop) <= 0:
                    xb = b; xp = o[b]; reason = 0
                    break
                if side * (adv - stop) <= 0:
                    xb = b; xp = stop; reason = 0
                    break
                if target > 0:
                    if side * (o[b] - tgt) >= thr:
                        xb = b; xp = o[b]; reason = 1
                        break
                    if side * (fav - tgt) >= thr:
                        xb = b; xp = tgt; reason = 1
                        break
                # updates once bar b has completed
                if side * (fav - hh) > 0:
                    hh = fav
                if be and not be_done and side * (fav - (fill + side * risk)) >= 0:
                    stop = _tighter(stop, fill, side)
                    be_done = True
                if is_tf_last[b]:
                    k = tfidx[b]
                    if trail == 1:
                        stop = _tighter(stop, e20[k] - side * tick, side)
                    elif trail == 2:
                        stop = _tighter(stop, hh - side * 2.0 * atr[k], side)
                    if tstop_on and k - entry_tf >= tstop_n:
                        xb = b; xp = c[b]; reason = 2
                        break
                if sess_last[b] and sessidx[b] - es >= maxhold - 1:
                    xb = b; xp = c[b]; reason = 3
                    break
            if xb < 0:
                xb = nb - 1; xp = c[nb - 1]; reason = 4
        out[nt, 0] = eb; out[nt, 1] = xb; out[nt, 2] = side; out[nt, 3] = fill; out[nt, 4] = xp
        out[nt, 5] = risk; out[nt, 6] = reason; out[nt, 7] = stop0; out[nt, 8] = j
        nt += 1
        free_from = xb
    return out[:nt]


@njit(cache=True)
def _daily(tr, c, sessidx, sess_last_b, nsess, cost_kind, cost):
    """Daily % pnl per session index; cost_kind 0 = index points a round trip, 1 = % of price."""
    d = np.zeros(nsess)
    for t in range(tr.shape[0]):
        eb = int(tr[t, 0]); xb = int(tr[t, 1]); side = tr[t, 2]; ep = tr[t, 3]; xp = tr[t, 4]
        mark = ep
        for s in range(sessidx[eb], sessidx[xb]):
            m = c[sess_last_b[s]]
            d[s] += side * (m - mark) / ep * 100.0
            mark = m
        cc = cost / ep * 100.0 if cost_kind == 0 else cost
        d[sessidx[xb]] += side * (xp - mark) / ep * 100.0 - cc
    return d


@njit(cache=True)
def _sharpe_sum(d, per, p):
    n = 0
    s = 0.0
    ss = 0.0
    for i in range(len(d)):
        q = per[i]
        if (p < 3 and q == p) or (p == 3 and (q == 1 or q == 2)) or (p == 4 and q >= 0):
            n += 1
            s += d[i]
            ss += d[i] * d[i]
    if n < 2:
        return 0.0, s
    mu = s / n
    var = (ss - n * mu * mu) / (n - 1)
    if var <= 1e-18:
        return 0.0, s
    return mu / math.sqrt(var) * math.sqrt(252.0), s


@njit(cache=True)
def _stats(tr, c, sessidx, sess_last_b, per, cost_pts):
    nsess = len(sess_last_b)
    out = np.zeros(55)
    dr = _daily(tr, c, sessidx, sess_last_b, nsess, 0, cost_pts)
    dl = _daily(tr, c, sessidx, sess_last_b, nsess, 1, 0.005)
    dh = _daily(tr, c, sessidx, sess_last_b, nsess, 1, 0.02)
    for p in range(5):
        b = p * 11
        out[b + 0], out[b + 1] = _sharpe_sum(dr, per, p)
        out[b + 2], out[b + 3] = _sharpe_sum(dl, per, p)
        out[b + 4], out[b + 5] = _sharpe_sum(dh, per, p)
    for t in range(tr.shape[0]):
        eb = int(tr[t, 0]); side = tr[t, 2]; ep = tr[t, 3]; xp = tr[t, 4]; risk = tr[t, 5]
        pp = per[sessidx[eb]]
        if pp < 0:
            continue
        pnl = side * (xp - ep) / ep * 100.0 - cost_pts / ep * 100.0
        rr = (side * (xp - ep) - cost_pts) / risk
        for b in (pp * 11, 33 if pp > 0 else -1, 44):
            if b < 0:
                continue
            out[b + 6] += 1
            if pnl > 0:
                out[b + 7] += 1
            if side > 0:
                out[b + 8] += 1
                out[b + 9] += pnl
            out[b + 10] += rr
    return out


@njit(cache=True, parallel=True)
def _grid(arr_o, arr_h, arr_l, arr_c, sessidx, sess_last, rth, tf_last_b, is_tf_last, tfidx, e20, atr,
          sj, ssd, slevel, scancel, sbar, sswing, satr, kind, live, tstop_n, G, sess_on, through, tick, maxhold,
          sess_last_b, per, cost_pts):
    out = np.zeros((G.shape[0], 55))
    for v in prange(G.shape[0]):
        tr = _walk(arr_o, arr_h, arr_l, arr_c, sessidx, sess_last, rth, tf_last_b, is_tf_last, tfidx, e20, atr,
                   sj, ssd, slevel, scancel, sbar, sswing, satr, kind, live, tstop_n,
                   G[v, 0], int(G[v, 1]), G[v, 2] > 0, int(G[v, 3]), G[v, 4] > 0, sess_on, through, tick, maxhold)
        out[v] = _stats(tr, arr_c, sessidx, sess_last_b, per, cost_pts)
    return out


# ------------------------------------------------------------------ python API
def exit_grid():
    """360 exit versions as rows (target, stop code, be, trail code, time stop), declared order."""
    rows = [(t, s, be, tr, ts) for t in TARGETS for s in range(5) for be in (0, 1) for tr in range(3) for ts in (0, 1)]
    return np.array(rows, float)


def row_params(r):
    return {"target": float(r[0]), "stop": int(r[1]), "be": bool(r[2]), "trail": int(r[3]), "tstop": bool(r[4])}


def _sig_args(s):
    f = lambda k: np.ascontiguousarray(np.asarray(s[k], float))
    return (np.ascontiguousarray(np.asarray(s["j"], np.int64)), np.ascontiguousarray(np.asarray(s["sd"], np.int64)),
            f("level"), f("cancel"), f("stop_bar"), f("stop_swing"), f("atr"), int(s["kind"]), int(s["live"]),
            int(s["tstop"]))


def raw_trades(book, s, p, through=True, sess_on=False):
    return _walk(*book.arrays(), *_sig_args(s), float(p["target"]), int(p["stop"]), bool(p["be"]), int(p["trail"]),
                 bool(p["tstop"]), bool(sess_on), bool(through), TICK, MAXHOLD)


def trades(book, s, p, through=True, sess_on=False):
    tr = raw_trades(book, s, p, through, sess_on)
    df = pd.DataFrame(tr, columns=["entry_b", "exit_b", "side", "entry", "exit", "risk", "reason", "stop0", "j"])
    for k in ("entry_b", "exit_b", "side", "j"):
        df[k] = df[k].astype(np.int64)
    df["reason"] = [REASONS[int(x)] for x in df["reason"]]
    return df


def daily_pnl(book, tr, cost_pts=None, pct=None):
    a = tr[["entry_b", "exit_b", "side", "entry", "exit", "risk"]].to_numpy(float)
    kind, cost = (0, float(cost_pts)) if cost_pts is not None else (1, float(pct))
    return _daily(a, book.c, book.sessidx, book.sess_last_b, len(book.sess_last_b), kind, cost)


def version_stats(book, s, p, cost_pts, periods, through=True, sess_on=False):
    tr = raw_trades(book, s, p, through, sess_on)
    return _stats(tr, book.c, book.sessidx, book.sess_last_b, np.asarray(periods, np.int64), float(cost_pts))


def grid_stats(book, s, G, cost_pts, periods, through=True, sess_on=False):
    return _grid(*book.arrays(), *_sig_args(s), np.ascontiguousarray(G, float), bool(sess_on), bool(through), TICK,
                 MAXHOLD, book.sess_last_b, np.asarray(periods, np.int64), float(cost_pts))
