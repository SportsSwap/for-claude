"""R6-T3 simulator: the round-3 S1 walker generalised (5-minute base bars, signal exits, absolute stops/targets,
intraday flat at the last cash bar). Rules: results/research_bots/round6/t3/COMMON_DECLARATION.md.

Fills: protective stops on a touch (or the open if gapped through); targets only when traded 1 tick THROUGH
(`through=False` = touch variant); stop entries on a touch (or the gap open) inside cash hours, cancelled on a 1-tick
break of the setup bar's other extreme, after `live` bars, or by a newer signal; a stop entry that reaches the stop
in its fill bar is stopped there; stop before target inside one base bar; trailing / signal exits / time caps act at
bar closes from the bar after entry; intraday versions are flat at the session's last cash bar; max hold 10 sessions.
"""
import math

import numpy as np
import pandas as pd
from numba import njit

TICK = 0.25
MAXHOLD = 10
REASONS = ("stop", "target", "signal", "time", "eod", "maxhold", "end")
PERIOD_NAMES = ("p1", "p2", "p3")


class Book:
    """Base-bar arrays plus the mapping to one tf bar size."""

    def __init__(self, base, tb):
        self.o, self.h, self.l, self.c = (np.ascontiguousarray(base[x].to_numpy(float)) for x in ("o", "h", "l", "c"))
        sess = base["sess"].to_numpy()
        newsess = np.r_[True, sess[1:] != sess[:-1]]
        self.sessidx = (np.cumsum(newsess) - 1).astype(np.int64)
        self.sess_last = np.r_[sess[1:] != sess[:-1], True]
        self.sess_last_b = np.flatnonzero(self.sess_last).astype(np.int64)
        self.sess_dates = sess[self.sess_last_b]
        self.sess_ord = sess
        self.rth = base["rth"].to_numpy(bool)
        # last cash bar of each session
        rl = np.zeros(len(sess), bool)
        r = np.flatnonzero(self.rth)
        if len(r):
            si = self.sessidx[r]
            lastpos = np.r_[si[1:] != si[:-1], True]
            rl[r[lastpos]] = True
        self.rth_last = rl
        # last bar before a hole in the data (> 5 calendar days to the next session): trades are closed there
        gap = np.r_[np.diff(self.sess_dates) > 5, False]
        self.brk = np.zeros(len(sess), bool)
        self.brk[self.sess_last_b[gap]] = True
        self.tf_last_b = tb["last_b"].to_numpy().astype(np.int64)
        n = len(self.c)
        self.is_tf_last = np.zeros(n, bool)
        self.is_tf_last[self.tf_last_b] = True
        self.tfidx = np.searchsorted(self.tf_last_b, np.arange(n), side="left").astype(np.int64)

    def arrays(self):
        return (self.o, self.h, self.l, self.c, self.sessidx, self.sess_last, self.rth, self.rth_last, self.brk,
                self.tf_last_b, self.is_tf_last, self.tfidx)


@njit(cache=True)
def _tighter(stop, cand, side):
    if cand != cand:
        return stop
    if side > 0:
        return max(stop, cand)
    return min(stop, cand)


@njit(cache=True)
def walk(o, h, l, c, sessidx, sess_last, rth, rth_last, brk, tf_last_b, is_tf_last, tfidx,
         sj, ssd, slevel, scancel, sstop, sdist, stgt, kind, live, tR, trail, use_trail, xl, xs, tcap, eod_flat,
         through, tick, maxhold):
    """Trades as rows: entry_b, exit_b, side, entry, exit, risk, reason, j."""
    nb = len(c)
    ntf = len(tf_last_b)
    ns = len(sj)
    out = np.zeros((ns, 8))
    nt = 0
    free_from = -1
    thr = tick if through else 0.0
    for s in range(ns):
        j = sj[s]
        side = ssd[s]
        lb = tf_last_b[j]
        if lb < free_from:
            continue
        eb = -1
        fill = 0.0
        if kind == 0:
            if lb >= nb - 1:
                continue
            if eod_flat and (rth_last[lb] or not rth[lb]):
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
                if (eod_flat and sessidx[b] != sessidx[lb]) or brk[b - 1]:
                    break
                fav = h[b] if side > 0 else l[b]
                adv = l[b] if side > 0 else h[b]
                if rth[b] and side * (fav - lev) >= 0:
                    eb = b
                    fill = lev if side * (o[b] - lev) < 0 else o[b]
                    break
                if side * (adv - can) <= 0:
                    break
            if eb < 0:
                continue
        # initial stop and target
        stop = sstop[s]
        if stop != stop:
            stop = fill - side * sdist[s]
        if stop != stop:
            continue
        risk = side * (fill - stop)
        if risk <= 0:
            continue
        tgt = stgt[s]
        if tgt != tgt and tR > 0:
            tgt = fill + side * tR * risk
        has_t = tgt == tgt
        if has_t and side * (tgt - fill) <= 0:
            has_t = False
        entry_tf = tfidx[eb]
        es = sessidx[eb]
        xb = -1
        xp = 0.0
        reason = 6
        if kind == 1:
            adv = l[eb] if side > 0 else h[eb]
            if side * (adv - stop) <= 0:
                xb = eb
                xp = stop
                reason = 0
            elif eod_flat and rth_last[eb]:
                xb = eb
                xp = c[eb]
                reason = 4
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
                if has_t:
                    if side * (o[b] - tgt) >= thr:
                        xb = b; xp = o[b]; reason = 1
                        break
                    if side * (fav - tgt) >= thr:
                        xb = b; xp = tgt; reason = 1
                        break
                if is_tf_last[b]:
                    k = tfidx[b]
                    if use_trail:
                        stop = _tighter(stop, trail[k] - side * tick, side)
                    if (side > 0 and xl[k]) or (side < 0 and xs[k]):
                        xb = b; xp = c[b]; reason = 2
                        break
                    if tcap > 0 and k - entry_tf >= tcap:
                        xb = b; xp = c[b]; reason = 3
                        break
                if eod_flat and rth_last[b]:
                    xb = b; xp = c[b]; reason = 4
                    break
                if brk[b]:
                    xb = b; xp = c[b]; reason = 5
                    break
                if sess_last[b] and sessidx[b] - es >= maxhold - 1:
                    xb = b; xp = c[b]; reason = 5
                    break
            if xb < 0:
                xb = nb - 1; xp = c[nb - 1]; reason = 6
        out[nt, 0] = eb; out[nt, 1] = xb; out[nt, 2] = side; out[nt, 3] = fill; out[nt, 4] = xp
        out[nt, 5] = risk; out[nt, 6] = reason; out[nt, 7] = j
        nt += 1
        free_from = xb
    return out[:nt]


@njit(cache=True)
def daily(tr, c, sessidx, sess_last_b, nsess, cost_kind, cost):
    """Daily % pnl per session (marked at each session's last close); cost_kind 0 = points a round trip, 1 = %."""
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


def sharpe(x):
    x = np.asarray(x, float)
    if len(x) < 2:
        return 0.0
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(252)) if sd > 1e-12 else 0.0


def sig_args(s):
    f = lambda k: np.ascontiguousarray(np.asarray(s[k], float))
    return (np.ascontiguousarray(np.asarray(s["j"], np.int64)), np.ascontiguousarray(np.asarray(s["sd"], np.int64)),
            f("level"), f("cancel"), f("stop"), f("dist"), f("tgt"))


def run(book, s, v, through=True):
    """s: signal dict (j, sd, level, cancel, stop, dist, tgt); v: version dict (kind, live, tR, trail, use_trail,
    xl, xs, tcap, eod)."""
    return walk(*book.arrays(), *sig_args(s), int(v["kind"]), int(v["live"]), float(v["tR"]),
                np.ascontiguousarray(np.asarray(v["trail"], float)), bool(v["use_trail"]),
                np.ascontiguousarray(np.asarray(v["xl"], np.bool_)), np.ascontiguousarray(np.asarray(v["xs"], np.bool_)),
                int(v["tcap"]), bool(v["eod"]), bool(through), TICK, MAXHOLD)


def to_frame(tr):
    df = pd.DataFrame(tr, columns=["entry_b", "exit_b", "side", "entry", "exit", "risk", "reason", "j"])
    for k in ("entry_b", "exit_b", "side", "j"):
        df[k] = df[k].astype(np.int64)
    df["reason"] = [REASONS[int(x)] for x in df["reason"]]
    return df


def quick_stats(book, tr, per, cost_pts):
    """Real-cost daily Sharpe per period (p1, p2, p3, p2+p3), sums, trades per period (by entry session)."""
    d = daily(tr, book.c, book.sessidx, book.sess_last_b, len(book.sess_last_b), 0, float(cost_pts))
    out = {}
    for i, p in enumerate(PERIOD_NAMES):
        m = per == i
        out[f"{p}_sh"] = sharpe(d[m]); out[f"{p}_sum"] = float(d[m].sum())
    m = (per == 1) | (per == 2)
    out["p23_sh"] = sharpe(d[m])
    ep = per[book.sessidx[tr[:, 0].astype(np.int64)]] if len(tr) else np.zeros(0, np.int64)
    for i, p in enumerate(PERIOD_NAMES):
        out[f"{p}_trades"] = int((ep == i).sum())
    return out, d


def full_stats(book, tr, per, cost_pts):
    """quick_stats at real cost plus 0.005% / 0.02% sums and Sharpes."""
    out, d = quick_stats(book, tr, per, cost_pts)
    for nm, pct in (("lo", 0.005), ("hi", 0.02)):
        dd = daily(tr, book.c, book.sessidx, book.sess_last_b, len(book.sess_last_b), 1, pct)
        for i, p in enumerate(PERIOD_NAMES):
            m = per == i
            out[f"{p}_sh_{nm}"] = sharpe(dd[m]); out[f"{p}_sum_{nm}"] = float(dd[m].sum())
    return out, d
