"""R3-S2 shared trade engine: setups -> trades, walked on 1-minute bars with honest fills (COMMON_RULES.md).

A setup is one order: act (first minute it is live), expire (first minute it is dead), etype (MARKET: filled at the
close of minute act-1 at `level`; STOP_ENTRY / LIMIT_ENTRY at `level`), side (+1/-1), stop, tgt (nan = none) and
deadline (exit at that minute's close at the latest). Trades come back as a tuple
(n, entry_i, entry_px, exit_i, exit_px, risk, side, setup, reason); entry_i of a market entry is act-1.
"""
import numpy as np
import pandas as pd
from numba import njit

MARKET, STOP_ENTRY, LIMIT_ENTRY = 0, 1, 2
R_STOP, R_TARGET, R_FADE, R_TIME, R_DEADLINE, R_END = 1, 2, 3, 4, 5, 6
REASONS = {R_STOP: "stop", R_TARGET: "target", R_FADE: "fade", R_TIME: "time", R_DEADLINE: "deadline", R_END: "end"}


@njit(cache=True)
def simulate(mo, mh, ml, mc, bar_end, mbar, act, expire, etype, side, level, stop, tgt, deadline,
             fade_l, fade_s, use_fade, be, trail, tstop, touch_tgt, touch_lim):
    ns = len(act)
    nm = len(mo)
    ent_i = np.empty(ns, np.int64); ent_px = np.empty(ns); ex_i = np.empty(ns, np.int64); ex_px = np.empty(ns)
    rk = np.empty(ns); sdo = np.empty(ns, np.int64); sid = np.empty(ns, np.int64); rsn = np.empty(ns, np.int64)
    n = 0
    busy = -1
    for s in range(ns):
        a = act[s]
        if a <= busy or a >= nm:
            continue
        sd = side[s]; lv = level[s]; st = stop[s]; tg = tgt[s]
        risk = abs(lv - st)
        if not (risk > 0.0) or (sd > 0 and st >= lv) or (sd < 0 and st <= lv):
            continue
        # ---------------------------------------------------------------- entry
        if etype[s] == MARKET:
            ei = a - 1; epx = lv; start = a
        else:
            ei = -1; epx = 0.0
            for i in range(a, min(expire[s], nm)):
                if etype[s] == STOP_ENTRY:
                    if sd > 0 and mh[i] >= lv:
                        ei = i; epx = max(mo[i], lv)
                    elif sd < 0 and ml[i] <= lv:
                        ei = i; epx = min(mo[i], lv)
                else:
                    if sd > 0 and (ml[i] < lv or (touch_lim and ml[i] <= lv)):
                        ei = i; epx = min(mo[i], lv)
                    elif sd < 0 and (mh[i] > lv or (touch_lim and mh[i] >= lv)):
                        ei = i; epx = max(mo[i], lv)
                if ei >= 0:
                    break
            if ei < 0:
                continue
            start = ei + 1
        cur = st
        best = epx
        nb = 0
        be_done = False
        xi = -1; xpx = 0.0; why = 0
        # entry minute of a stop/limit entry: only the stop is checked (assumed hit if the range reaches it)
        if etype[s] != MARKET:
            if sd > 0 and ml[ei] <= cur:
                xi = ei; xpx = min(epx, cur); why = R_STOP
            elif sd < 0 and mh[ei] >= cur:
                xi = ei; xpx = max(epx, cur); why = R_STOP
            elif ei >= deadline[s]:
                xi = ei; xpx = mc[ei]; why = R_DEADLINE
            elif bar_end[ei]:
                nb += 1
                if use_fade and ((sd > 0 and fade_l[mbar[ei]]) or (sd < 0 and fade_s[mbar[ei]])):
                    xi = ei; xpx = mc[ei]; why = R_FADE
                elif tstop > 0 and nb >= tstop:
                    xi = ei; xpx = mc[ei]; why = R_TIME
        # ---------------------------------------------------------------- walk the minutes
        if xi < 0:
            for i in range(start, nm):
                o = mo[i]; h = mh[i]; l = ml[i]
                if sd > 0:
                    if o <= cur:
                        xi = i; xpx = o; why = R_STOP; break
                    if tg == tg and (o > tg or (touch_tgt and o >= tg)):
                        xi = i; xpx = o; why = R_TARGET; break
                    if l <= cur:
                        xi = i; xpx = cur; why = R_STOP; break
                    if tg == tg and (h > tg or (touch_tgt and h >= tg)):
                        xi = i; xpx = tg; why = R_TARGET; break
                else:
                    if o >= cur:
                        xi = i; xpx = o; why = R_STOP; break
                    if tg == tg and (o < tg or (touch_tgt and o <= tg)):
                        xi = i; xpx = o; why = R_TARGET; break
                    if h >= cur:
                        xi = i; xpx = cur; why = R_STOP; break
                    if tg == tg and (l < tg or (touch_tgt and l <= tg)):
                        xi = i; xpx = tg; why = R_TARGET; break
                if i >= deadline[s]:
                    xi = i; xpx = mc[i]; why = R_DEADLINE; break
                if sd > 0:
                    best = max(best, h)
                else:
                    best = min(best, l)
                if bar_end[i]:
                    nb += 1
                    if use_fade and ((sd > 0 and fade_l[mbar[i]]) or (sd < 0 and fade_s[mbar[i]])):
                        xi = i; xpx = mc[i]; why = R_FADE; break
                    if tstop > 0 and nb >= tstop:
                        xi = i; xpx = mc[i]; why = R_TIME; break
                    if trail:
                        if sd > 0:
                            cur = max(cur, best - risk)
                        else:
                            cur = min(cur, best + risk)
                if be and not be_done:
                    if sd > 0 and h >= epx + risk:
                        cur = max(cur, epx); be_done = True
                    elif sd < 0 and l <= epx - risk:
                        cur = min(cur, epx); be_done = True
            if xi < 0:
                xi = nm - 1; xpx = mc[nm - 1]; why = R_END
        ent_i[n] = ei; ent_px[n] = epx; ex_i[n] = xi; ex_px[n] = xpx; rk[n] = risk; sdo[n] = sd; sid[n] = s
        rsn[n] = why
        n += 1
        busy = xi
    return n, ent_i[:n], ent_px[:n], ex_i[:n], ex_px[:n], rk[:n], sdo[:n], sid[:n], rsn[:n]


def trades_frame(tr):
    n, ei, ep, xi, xp, rk, sd, sid, rsn = tr
    return pd.DataFrame({"entry_i": ei, "entry_px": ep, "exit_i": xi, "exit_px": xp, "risk": rk, "side": sd,
                         "setup": sid, "reason": rsn})


@njit(cache=True)
def _mtm(ei, ep, xi, xp, sd, mc, mday, day_last, nd, cost_pct, cost_pts):
    pnl = np.zeros(nd)
    for t in range(len(ei)):
        d0 = mday[ei[t]]; d1 = mday[xi[t]]
        p = ep[t]
        for d in range(d0, d1 + 1):
            q = xp[t] if d == d1 else mc[day_last[d]]
            pnl[d] += sd[t] * (q - p) / ep[t] * 100.0
            p = q
        pnl[d0] -= cost_pct * 100.0 + cost_pts / ep[t] * 100.0
    return pnl


def daily_mtm(tr, mc, mday, day_last, nd, cost_pct=0.0, cost_pts=0.0):
    """Daily % pnl (marked to each session day's last close); the round-trip cost is charged on the entry day."""
    n, ei, ep, xi, xp, rk, sd, sid, rsn = tr
    return _mtm(ei, ep, xi, xp, sd.astype(np.float64), mc, mday, day_last, nd, cost_pct, cost_pts)
