"""R6-T2 simulators (numba) on the regular-hours grid. Bar b of a day is the minute starting 09:30 + b; its close is
the price at 09:31 + b. Declarations: results/research_bots/round6/t2/i*/DECLARATION.md.

Every simulator returns arrays (di, side, entry, exit, ebar, xbar, risk, xdi, k): entry day index, ..., exit day index.
"""
import numpy as np
import pandas as pd
from numba import njit

import r6t2_core as core

RTH = core.RTH
CHECKS = np.arange(29, 360, 30)          # closes at 10:00, 10:30, ..., 15:30
LASTB = RTH - 1


def frame(out, days):
    di, sd, en, ex, eb, xb, rk, xdi, k = out
    return pd.DataFrame({"day": days[di[:k]], "xday": days[xdi[:k]], "side": sd[:k], "entry": en[:k], "exit": ex[:k],
                         "ebar": eb[:k], "xbar": xb[:k], "risk": rk[:k]})


@njit(cache=True)
def _alloc(cap):
    return (np.zeros(cap, np.int64), np.zeros(cap), np.zeros(cap), np.zeros(cap), np.zeros(cap, np.int64),
            np.zeros(cap, np.int64), np.zeros(cap), np.zeros(cap, np.int64))


@njit(cache=True)
def _step(O, H, L, i, b, side, stop, tgt, touch, tgt_ok):
    """One bar of a live position: stop first (touch or gap), then a traded-through target. nan = still open."""
    if side == 1:
        if O[i, b] <= stop:
            return O[i, b]
        if L[i, b] <= stop:
            return stop
        if tgt_ok and not np.isnan(tgt):
            if O[i, b] > tgt:
                return O[i, b]
            if H[i, b] > tgt or (touch and H[i, b] >= tgt):
                return tgt
    else:
        if O[i, b] >= stop:
            return O[i, b]
        if H[i, b] >= stop:
            return stop
        if tgt_ok and not np.isnan(tgt):
            if O[i, b] < tgt:
                return O[i, b]
            if L[i, b] < tgt or (touch and L[i, b] <= tgt):
                return tgt
    return np.nan


# ================================================================== idea 13: noise area + day filter
@njit(cache=True)
def _noise(O, H, L, C, VW, sig, ub0, lb0, valid, checks, vm, mode, tgt_r, touch, first_only):
    n = O.shape[0]
    cap = n * (len(checks) + 1)
    di, sd, en, ex, eb, xb, rk, xdi = _alloc(cap)
    k = 0
    ischk = np.zeros(O.shape[1], np.bool_)
    for j in range(len(checks)):
        ischk[checks[j]] = True
    for i in range(n):
        if not valid[i]:
            continue
        pos = 0; entry = 0.0; ebar = 0; stop = 0.0; tgt = 0.0; risk = 0.0; done = False
        for b in range(O.shape[1]):
            xp = np.nan
            if pos != 0 and b > ebar and mode == 2:
                xp = _step(O, H, L, i, b, pos, -1e18 if pos == 1 else 1e18, tgt, touch, True)
                if not np.isnan(xp):
                    di[k] = i; sd[k] = pos; en[k] = entry; ex[k] = xp; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    xdi[k] = i; k += 1; pos = 0
                    if first_only:
                        done = True
            if b == O.shape[1] - 1:
                if pos != 0:
                    di[k] = i; sd[k] = pos; en[k] = entry; ex[k] = C[i, b]; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    xdi[k] = i; k += 1; pos = 0
                break
            if not ischk[b]:
                continue
            u = ub0[i] * (1.0 + vm * sig[i, b]); lo = lb0[i] * (1.0 - vm * sig[i, b]); px = C[i, b]
            if pos == 1:
                st = max(u, VW[i, b])
                if px < st:
                    di[k] = i; sd[k] = 1; en[k] = entry; ex[k] = px; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    xdi[k] = i; k += 1; pos = 0
                    if first_only:
                        done = True
            elif pos == -1:
                st = min(lo, VW[i, b])
                if px > st:
                    di[k] = i; sd[k] = -1; en[k] = entry; ex[k] = px; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    xdi[k] = i; k += 1; pos = 0
                    if first_only:
                        done = True
            if pos == 0 and not done:
                if px > u:
                    pos = 1; entry = px; ebar = b
                    st = max(u, VW[i, b])
                    stp = st if st < px else u
                    risk = px - stp; tgt = px + tgt_r * risk
                elif px < lo:
                    pos = -1; entry = px; ebar = b
                    st = min(lo, VW[i, b])
                    stp = st if st > px else lo
                    risk = stp - px; tgt = px - tgt_r * risk
    return di, sd, en, ex, eb, xb, rk, xdi, k


def noise_sigma(g, n):
    """sigma[i, b] = mean over the previous n days of |close[b] / open[0] - 1| (prior days only)."""
    dist = np.abs(g.c / g.o[:, :1] - 1.0)
    cs = np.vstack([np.zeros(RTH), np.cumsum(dist, axis=0)])
    s = np.full(dist.shape, np.nan)
    idx = np.arange(n, len(dist))
    s[idx] = (cs[idx] - cs[idx - n]) / n
    return s


def bands0(g):
    return np.fmax(g.o[:, 0], g.prev), np.fmin(g.o[:, 0], g.prev)


def noise_trades(g, sig, vm, exit_mode, day_mask=None, first_only=False, touch=False):
    ub0, lb0 = bands0(g)
    valid = np.isfinite(sig[:, 0]) & np.isfinite(g.prev)
    if day_mask is not None:
        valid &= day_mask
    out = _noise(g.o, g.h, g.l, g.c, g.vwap, np.nan_to_num(sig), np.nan_to_num(ub0), np.nan_to_num(lb0), valid,
                 CHECKS, float(vm), {"check": 0, "check+2R": 2}[exit_mode], 2.0, bool(touch), bool(first_only))
    return frame(out, g.days)


# ================================================================== idea 14: pullback entry
@njit(cache=True)
def _pullback(O, H, L, C, VW, sig, ub0, lb0, valid, a5, vm, etype, nstreak, kmult, W, market, overlay, touch):
    """etype 0 = streak of nstreak 5m bars against the signal; 1 = limit at signal -/+ kmult * a5 (traded through)."""
    n, nb = O.shape
    cap = n * 20
    di, sd, en, ex, eb, xb, rk, xdi = _alloc(cap)
    k = 0
    for i in range(n):
        if not valid[i]:
            continue
        pos = 0; entry = 0.0; ebar = 0; risk = 0.0; fav = 0
        pend = 0; pbar = 0; pprice = 0.0; streak = 0; lvl = 0.0; prisk = 0.0
        for b in range(nb):
            # ---- intrabar: pending limit fill
            if pend != 0 and etype == 1 and b > pbar and b <= 374:
                fp = np.nan
                if pend == 1:
                    if O[i, b] < lvl:
                        fp = O[i, b]
                    elif L[i, b] < lvl or (touch and L[i, b] <= lvl):
                        fp = lvl
                else:
                    if O[i, b] > lvl:
                        fp = O[i, b]
                    elif H[i, b] > lvl or (touch and H[i, b] >= lvl):
                        fp = lvl
                if not np.isnan(fp):
                    pos = pend; entry = fp; ebar = b; risk = prisk; pend = 0; fav = 0
            if b == nb - 1:
                if pos != 0:
                    di[k] = i; sd[k] = pos; en[k] = entry; ex[k] = C[i, b]; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    xdi[k] = i; k += 1; pos = 0
                break
            fivend = (b % 5) == 4
            # ---- close of bar: overlay exit
            if pos != 0 and overlay and fivend and b - 4 > ebar:
                if pos * (C[i, b] - O[i, b - 4]) > 0:
                    fav += 1
                else:
                    fav = 0
                if fav >= 3 and pos * (C[i, b] - entry) > 0:
                    di[k] = i; sd[k] = pos; en[k] = entry; ex[k] = C[i, b]; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    xdi[k] = i; k += 1; pos = 0
            # ---- close of bar: the :00/:30 check
            if b >= 29 and b < 360 and (b - 29) % 30 == 0:
                u = ub0[i] * (1.0 + vm * sig[i, b]); lo = lb0[i] * (1.0 - vm * sig[i, b]); px = C[i, b]
                if pos == 1 and b > ebar and px < max(u, VW[i, b]):
                    di[k] = i; sd[k] = 1; en[k] = entry; ex[k] = px; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    xdi[k] = i; k += 1; pos = 0
                elif pos == -1 and b > ebar and px > min(lo, VW[i, b]):
                    di[k] = i; sd[k] = -1; en[k] = entry; ex[k] = px; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    xdi[k] = i; k += 1; pos = 0
                if pend == 1 and not px > u:
                    pend = 0
                elif pend == -1 and not px < lo:
                    pend = 0
                if pos == 0 and pend == 0:
                    if px > u:
                        pend = 1
                    elif px < lo:
                        pend = -1
                    if pend != 0:
                        pbar = b; pprice = px; streak = 0
                        lvl = px - pend * kmult * a5[i]
                        st = max(u, VW[i, b]) if pend == 1 else min(lo, VW[i, b])
                        prisk = abs(px - st) if (pend * (px - st)) > 0 else abs(px - (u if pend == 1 else lo))
                        continue
            # ---- close of bar: streak entries and the market-at-W rule
            if pend != 0 and b > pbar:
                if etype == 0 and fivend and b - 4 > pbar:
                    if pend * (C[i, b] - O[i, b - 4]) < 0:
                        streak += 1
                    else:
                        streak = 0
                    if streak >= nstreak and b <= 374:
                        pos = pend; entry = C[i, b]; ebar = b; risk = prisk; pend = 0; fav = 0
                        continue
                if b - pbar >= W:
                    if market and b <= 374:
                        pos = pend; entry = C[i, b]; ebar = b; risk = prisk; fav = 0
                    pend = 0
    return di, sd, en, ex, eb, xb, rk, xdi, k


def pullback_trades(g, sig, a5, etype, W, market, overlay, touch=False, vm=1.5):
    """etype in S1, S2, S3, K05, K10."""
    ub0, lb0 = bands0(g)
    valid = np.isfinite(sig[:, 0]) & np.isfinite(g.prev) & np.isfinite(a5)
    t, ns, km = (0, int(etype[1]), 0.0) if etype[0] == "S" else (1, 0, {"K05": 0.5, "K10": 1.0}[etype])
    out = _pullback(g.o, g.h, g.l, g.c, g.vwap, np.nan_to_num(sig), np.nan_to_num(ub0), np.nan_to_num(lb0), valid,
                    np.nan_to_num(a5), float(vm), t, ns, km, int(W), bool(market), bool(overlay), bool(touch))
    return frame(out, g.days)


# ================================================================== idea 15: noise fade
@njit(cache=True)
def _fade(O, H, L, C, sig, ub0, lb0, valid, a30, atr, vm, tmode, smode, wend, touch):
    n, nb = O.shape
    di, sd, en, ex, eb, xb, rk, xdi = _alloc(n)
    k = 0
    for i in range(n):
        if not valid[i]:
            continue
        side = 0; b0 = -1; px = 0.0
        for b in range(29, wend + 1, 30):
            u = ub0[i] * (1.0 + vm * sig[i, b]); lo = lb0[i] * (1.0 - vm * sig[i, b]); px = C[i, b]
            if px > u:
                side = -1; b0 = b
                break
            if px < lo:
                side = 1; b0 = b
                break
        if side == 0:
            continue
        op = O[i, 0]
        tgt = op if tmode == 0 else px + 0.5 * (op - px)
        if smode == 0:
            stop = px - side * a30[i]
        else:
            if side == -1:
                hh = H[i, 0]
                for b in range(b0 + 1):
                    hh = max(hh, H[i, b])
                stop = hh + 0.1 * atr[i]
            else:
                ll = L[i, 0]
                for b in range(b0 + 1):
                    ll = min(ll, L[i, b])
                stop = ll - 0.1 * atr[i]
        xp = np.nan; xbar = nb - 1
        for b in range(b0 + 1, nb):
            xp = _step(O, H, L, i, b, side, stop, tgt, touch, True)
            if not np.isnan(xp):
                xbar = b
                break
        if np.isnan(xp):
            xp = C[i, nb - 1]
        di[k] = i; sd[k] = side; en[k] = px; ex[k] = xp; eb[k] = b0; xb[k] = xbar; rk[k] = abs(px - stop)
        xdi[k] = i; k += 1
    return di, sd, en, ex, eb, xb, rk, xdi, k


def fade_trades(g, sig, a30, atr14_p, regime_mask, T, S, Wend, touch=False):
    ub0, lb0 = bands0(g)
    valid = np.isfinite(sig[:, 0]) & np.isfinite(g.prev) & np.isfinite(a30) & np.isfinite(atr14_p) & regime_mask
    wb = {"12:00": 149, "14:30": 299}[Wend]
    out = _fade(g.o, g.h, g.l, g.c, np.nan_to_num(sig), np.nan_to_num(ub0), np.nan_to_num(lb0), valid,
                np.nan_to_num(a30), np.nan_to_num(atr14_p), 1.0, 0 if T == "T1" else 1, 0 if S == "S1" else 1, wb,
                bool(touch))
    return frame(out, g.days)


# ================================================================== idea 16: gap fade / go
@njit(cache=True)
def _gap(O, H, L, C, prev, atr, gmin, ok, mode, ebar, tmode, smode, tend, rmult, touch):
    """mode 0 = FADE (ok = stress days), 1 = GO (ok = calm days with the gap in the trend's direction)."""
    n, nb = O.shape
    di, sd, en, ex, eb, xb, rk, xdi = _alloc(n)
    k = 0
    for i in range(n):
        if not ok[i] or not (atr[i] > 0):
            continue
        gap = O[i, 0] - prev[i]
        if abs(gap) < gmin * atr[i] or gap == 0:
            continue
        gs = 1 if gap > 0 else -1
        px = C[i, ebar]
        hh = H[i, 0]; ll = L[i, 0]
        for b in range(ebar + 1):
            hh = max(hh, H[i, b]); ll = min(ll, L[i, b])
        if mode == 0:
            if gs * (px - (prev[i] + 0.5 * gap)) <= 0:
                continue                                  # already more than half filled
            side = -gs
            tgt = prev[i] if tmode == 0 else prev[i] + 0.5 * gap
            if smode == 0:
                stop = hh + 0.1 * atr[i] if side == -1 else ll - 0.1 * atr[i]
            else:
                stop = px - side * abs(gap)
        else:
            if gs * (px - O[i, 0]) <= 0:
                continue
            side = gs
            stop = ll if side == 1 else hh
            if side * (px - stop) <= 0:
                continue
            tgt = px + side * rmult * abs(px - stop)
        xp = np.nan; xbar = tend
        for b in range(ebar + 1, tend + 1):
            xp = _step(O, H, L, i, b, side, stop, tgt, touch, True)
            if not np.isnan(xp):
                xbar = b
                break
        if np.isnan(xp):
            xp = C[i, tend]
        di[k] = i; sd[k] = side; en[k] = px; ex[k] = xp; eb[k] = ebar; xb[k] = xbar; rk[k] = abs(px - stop)
        xdi[k] = i; k += 1
    return di, sd, en, ex, eb, xb, rk, xdi, k


TEND = {"10:30": 59, "12:00": 149, "16:00": 389}


def gap_fade_trades(g, atr14_p, gmin, stress, E, T, S, tend, touch=False):
    out = _gap(g.o, g.h, g.l, g.c, np.nan_to_num(g.prev), np.nan_to_num(atr14_p), float(gmin),
               stress & np.isfinite(g.prev), 0, {"09:35": 4, "10:00": 29}[E], 0 if T == "full" else 1,
               0 if S == "OR" else 1, TEND[tend], 0.0, bool(touch))
    return frame(out, g.days)


def gap_go_trades(g, atr14_p, gmin, calm_trend_ok, R, tend, touch=False):
    out = _gap(g.o, g.h, g.l, g.c, np.nan_to_num(g.prev), np.nan_to_num(atr14_p), float(gmin),
               calm_trend_ok & np.isfinite(g.prev), 1, 14, 0, 0, TEND[tend], float(R), bool(touch))
    return frame(out, g.days)


# ================================================================== idea 17: Momentum Pinball
@njit(cache=True)
def _pinball(O, H, L, C, setup, rw, atr, afilt, emode, touch):
    """setup[i] = +1 buy day / -1 sell day / 0 (from the prior day's close). emode 1..5 as declared."""
    n, nb = O.shape
    di, sd, en, ex, eb, xb, rk, xdi = _alloc(n)
    k = 0
    skip_next = -1
    for i in range(n):
        if i == skip_next or setup[i] == 0:
            continue
        hh = H[i, 0]; ll = L[i, 0]
        for b in range(rw):
            hh = max(hh, H[i, b]); ll = min(ll, L[i, b])
        rng = hh - ll
        if rng <= 0:
            continue
        if afilt and not (rng <= 0.8 * atr[i]):
            continue
        side = setup[i]
        lvl = hh + 0.25 if side == 1 else ll - 0.25
        stop = ll if side == 1 else hh
        entry = np.nan; ebar = -1
        for b in range(rw, 360):
            if side == 1:
                if O[i, b] >= lvl:
                    entry = O[i, b]
                elif H[i, b] >= lvl:
                    entry = lvl
            else:
                if O[i, b] <= lvl:
                    entry = O[i, b]
                elif L[i, b] <= lvl:
                    entry = lvl
            if not np.isnan(entry):
                ebar = b
                break
        if ebar < 0:
            continue
        tgt = np.nan
        if emode == 4:
            tgt = entry + side * 1.0 * rng
        elif emode == 5:
            tgt = entry + side * 2.0 * rng
        xp = np.nan; xbar = nb - 1; xi = i
        # entry minute: the stop counts if touched in that minute (worst case)
        if (side == 1 and L[i, ebar] <= stop) or (side == -1 and H[i, ebar] >= stop):
            xp = stop; xbar = ebar
        else:
            for b in range(ebar + 1, nb):
                xp = _step(O, H, L, i, b, side, stop, tgt, touch, True)
                if not np.isnan(xp):
                    xbar = b
                    break
        if np.isnan(xp):
            if (emode == 2 or emode == 3) and side * (C[i, nb - 1] - entry) > 0 and i + 1 < n:
                j = i + 1
                end = 29 if emode == 2 else nb - 1
                for b in range(0, end + 1):
                    xp = _step(O, H, L, j, b, side, stop, np.nan, touch, False)
                    if not np.isnan(xp):
                        xbar = b
                        break
                if np.isnan(xp):
                    xp = C[j, end]; xbar = end
                xi = j
                skip_next = j
            else:
                xp = C[i, nb - 1]
        di[k] = i; sd[k] = side; en[k] = entry; ex[k] = xp; eb[k] = ebar; xb[k] = xbar; rk[k] = abs(entry - stop)
        xdi[k] = xi; k += 1
    return di, sd, en, ex, eb, xb, rk, xdi, k


def pinball_setup(D, osc, th, trend):
    lo, hi = {"30/70": (30, 70), "20/80": (20, 80)}[th]
    x = D.p[{"LBR1": "lbr1", "LBR2": "lbr2"}[osc]]
    with np.errstate(invalid="ignore"):
        s = np.where(x < lo, 1, np.where(x > hi, -1, 0))
        if trend == "SMA200":
            pc, sm = shift1(D.C), D.p["sma200"]
            s = np.where((s == 1) & ~(pc > sm), 0, s)
            s = np.where((s == -1) & ~(pc < sm), 0, s)
    return s.astype(np.int64)


def shift1(x):
    return core.shift1(x)


def pinball_trades(g, D, osc, th, trend, rw, af, emode, touch=False):
    setup = pinball_setup(D, osc, th, trend)
    out = _pinball(g.o, g.h, g.l, g.c, setup, {"60": 60, "30": 30}[rw], np.nan_to_num(D.p["atr14"]), bool(af),
                   int(emode), bool(touch))
    return frame(out, g.days)


# ================================================================== idea 18a: 15-minute ORB
@njit(cache=True)
def _orb15(O, H, L, C, VW, valid, hc, he, hends, cut, tmode_r, rearm, fmode, touch):
    """fmode 0 none, 1 = last completed 1-hour close vs its EMA50, 2 = VWAP now vs 15 minutes earlier."""
    n, nb = O.shape
    di, sd, en, ex, eb, xb, rk, xdi = _alloc(n * 4)
    k = 0
    nh = len(hends)
    for i in range(n):
        if not valid[i]:
            continue
        rh = H[i, 0]; rl = L[i, 0]
        for b in range(15):
            rh = max(rh, H[i, b]); rl = min(rl, L[i, b])
        if rh <= rl:
            continue
        ntr = 0; armed = True; pos = 0; entry = 0.0; ebar = 0; stop = 0.0; tgt = np.nan
        for b in range(15, nb):
            if pos != 0 and b > ebar:
                xp = _step(O, H, L, i, b, pos, stop, tgt, touch, True)
                if np.isnan(xp) and b == 384:
                    xp = C[i, b]
                if not np.isnan(xp):
                    di[k] = i; sd[k] = pos; en[k] = entry; ex[k] = xp; eb[k] = ebar; xb[k] = b; rk[k] = rh - rl
                    xdi[k] = i; k += 1; pos = 0; ntr += 1
                    if not rearm:
                        break
                    armed = False
            if b >= 384:
                break
            if (b % 5) != 4 or b > cut:
                continue
            px = C[i, b]
            if pos == 0 and not armed and px <= rh and px >= rl:
                armed = True
                continue
            if pos != 0 or not armed or ntr >= (3 if rearm else 1):
                continue
            s = 1 if px > rh else (-1 if px < rl else 0)
            if s == 0:
                continue
            if fmode == 1:
                j = 0
                while j < nh and hends[j] < b + 1 and hends[j] <= b:
                    j += 1
                # j = number of hourly bars of today completed at this close
                if j > 0:
                    c1 = hc[i, j - 1]; e1 = he[i, j - 1]
                elif i > 0:
                    c1 = hc[i - 1, nh - 1]; e1 = he[i - 1, nh - 1]
                else:
                    continue
                if s * (c1 - e1) <= 0:
                    continue
            elif fmode == 2:
                if s * (VW[i, b] - VW[i, b - 15]) <= 0:
                    continue
            pos = s; entry = px; ebar = b
            stop = rl if s == 1 else rh
            tgt = np.nan if tmode_r <= 0 else entry + s * tmode_r * abs(entry - stop)
    return di, sd, en, ex, eb, xb, rk, xdi, k


def orb15_trades(g, valid, hc, he, hends, T, C, RA, F, touch=False):
    cut = {"11:30": 119, "15:00": 329}[C]
    out = _orb15(g.o, g.h, g.l, g.c, g.vwap, valid, hc, he, hends, cut, 0.0 if T is None else float(T), RA == "rearm",
                 {"none": 0, "H1": 1, "VW": 2}[F], bool(touch))
    return frame(out, g.days)


# ================================================================== idea 18b: Crabel stretch
@njit(cache=True)
def _crabel(O, H, L, C, valid, st, overnight):
    n, nb = O.shape
    di, sd, en, ex, eb, xb, rk, xdi = _alloc(n)
    k = 0
    for i in range(n):
        if not valid[i] or not (st[i] > 0):
            continue
        op = O[i, 0]
        bs = op + st[i]; ss = op - st[i]
        side = 0; entry = 0.0; ebar = -1; xp = np.nan; xbar = nb - 1
        for b in range(1, 360):
            up = H[i, b] >= bs; dn = L[i, b] <= ss
            if up and dn:
                side = 1; entry = max(O[i, b], bs); ebar = b; xp = ss; xbar = b
                break
            if up:
                side = 1; entry = max(O[i, b], bs); ebar = b
                break
            if dn:
                side = -1; entry = min(O[i, b], ss); ebar = b
                break
        if side == 0:
            continue
        stop = ss if side == 1 else bs
        xi = i
        if np.isnan(xp):
            for b in range(ebar + 1, nb):
                xp = _step(O, H, L, i, b, side, stop, np.nan, False, False)
                if not np.isnan(xp):
                    xbar = b
                    break
        if np.isnan(xp):
            if overnight and i + 1 < n:
                xp = O[i + 1, 0]; xbar = 0; xi = i + 1
            else:
                xp = C[i, nb - 1]
        di[k] = i; sd[k] = side; en[k] = entry; ex[k] = xp; eb[k] = ebar; xb[k] = xbar; rk[k] = 2 * st[i]
        xdi[k] = xi; k += 1
    return di, sd, en, ex, eb, xb, rk, xdi, k


def crabel_trades(g, D, valid, m, X):
    st = np.nan_to_num(D.p["noise10"]) * m
    out = _crabel(g.o, g.h, g.l, g.c, valid, st, X == "next_open")
    return frame(out, g.days)


# ================================================================== idea 19: dip + add-on
def leg1_trades(g, D):
    """IBS < 0.2 at the close -> buy; exit first close > SMA5 or the 15th day's close; stop 6 x ATR14 (touch / gap).
    Returns (trades, list of (entry index, exit index, exit price, stop minute on the exit day or -1))."""
    O, H, L, C = D.O, D.H, D.L, D.C
    rng = H - L
    with np.errstate(invalid="ignore", divide="ignore"):
        ibs = np.where(rng > 0, (C - L) / rng, np.nan)
    atr = D.f["atr14"]; s5 = D.f["sma5"]
    n = len(C)
    rows, legs = [], []
    i = 0
    while i < n - 1:
        if not (ibs[i] < 0.2) or not np.isfinite(atr[i]):
            i += 1
            continue
        e = C[i]; stop = e - 6.0 * atr[i]
        xj, xp, sb = None, None, -1
        for j in range(i + 1, min(n, i + 16)):
            if O[j] <= stop:
                xj, xp, sb = j, O[j], 0
                break
            if L[j] <= stop:
                hit = np.flatnonzero(g.l[j] <= stop)
                xj, xp, sb = j, stop, int(hit[0]) if len(hit) else LASTB
                break
            if C[j] > s5[j] or j == i + 15:
                xj, xp = j, C[j]
                break
        if xj is None:
            break
        rows.append((g.days[i], g.days[xj], 1, e, xp, LASTB, sb if sb >= 0 else LASTB, 6.0 * atr[i]))
        legs.append((i, xj, xp, sb))
        i = xj + 1 if xj > i else i + 1
    tr = pd.DataFrame(rows, columns=["day", "xday", "side", "entry", "exit", "ebar", "xbar", "risk"])
    return tr, legs


@njit(cache=True)
def _addon(O, H, L, C, VW, cand, lim, sig, ub0, vm, trig, c15, e15, lmode, hold_to, hold_px):
    """cand: day indices to try; lim[q]: leg-1 stop minute that day (no add-on entry from then; a held L2 add-on
    shares the stop); trig 0 = noise band, 1 = Chew 15m.
    lmode 1 = day trade; 2 = VWAP stop in the entry session, else hold to (hold_to[j], hold_px[j])."""
    m = len(cand)
    di, sd, en, ex, eb, xb, rk, xdi = _alloc(m)
    k = 0
    nb = O.shape[1]
    for q in range(m):
        i = cand[q]
        entry = np.nan; ebar = -1
        for b in range(29, min(330, lim[q])):
            if trig == 0:
                if (b - 29) % 30 != 0:
                    continue
                u = ub0[i] * (1.0 + vm * sig[i, b])
                if C[i, b] > u and C[i, b] > VW[i, b]:
                    entry = C[i, b]; ebar = b
                    break
            else:
                if (b % 15) != 14:
                    continue
                j = (b - 14) // 15
                cp, op_ = c15[i, j], O[i, b - 14]
                cpp, opp = c15[i, j - 1], O[i, b - 29]
                if cp > op_ and cpp < opp and cp >= opp and op_ <= cpp and cp > e15[i, j]:
                    entry = cp; ebar = b
                    break
        if ebar < 0:
            continue
        xp = np.nan; xbar = nb - 1; xi = i
        for b in range(ebar + 1, nb):
            if lmode == 2 and b >= lim[q]:
                xp = hold_px[q]; xbar = b                 # leg 1 stopped this minute: the held add-on shares it
                break
            if b < 360 and (b - 29) % 30 == 0:
                if lmode == 1:
                    lvl = VW[i, b] if trig == 1 else max(VW[i, b], ub0[i] * (1.0 + vm * sig[i, b]))
                else:
                    lvl = VW[i, b]
                if C[i, b] < lvl:
                    xp = C[i, b]; xbar = b
                    break
        if np.isnan(xp):
            if lmode == 2 and hold_to[q] > i:
                xp = hold_px[q]; xi = hold_to[q]; xbar = nb - 1
            else:
                xp = C[i, nb - 1]
        di[k] = i; sd[k] = 1; en[k] = entry; ex[k] = xp; eb[k] = ebar; xb[k] = xbar; rk[k] = 0.0
        xdi[k] = xi; k += 1
    return di, sd, en, ex, eb, xb, rk, xdi, k


def addon_trades(g, legs, sig20, c15, e15, A, Lm, TR, control=False):
    """Leg-2 trades. control=True: the same trigger and same-session exits on every day with no leg-1 position."""
    ub0, _ = bands0(g)
    n = len(g.days)
    vm = {"NB1.0": 1.0, "NB1.5": 1.5, "CH": 1.0}[TR]
    trig = 1 if TR == "CH" else 0
    cand, lim, hto, hpx = [], [], [], []
    if not control:
        for (i, xj, xp, sb) in legs:
            for j in range(i + 1, min(i + 1 + A, xj + 1)):
                cand.append(j)
                lim.append(sb if (j == xj and sb >= 0) else RTH)
                hto.append(xj)
                hpx.append(xp)
    else:
        busy = np.zeros(n, bool)
        for (i, xj, xp, sb) in legs:
            busy[i + 1:xj + 1] = True
        for j in np.flatnonzero(~busy):
            cand.append(j); lim.append(RTH); hto.append(j); hpx.append(np.nan)
    if not cand:
        return frame(_addon_empty(), g.days)
    valid_sig = np.nan_to_num(sig20)
    out = _addon(g.o, g.h, g.l, g.c, g.vwap, np.array(cand, np.int64), np.array(lim, np.int64), valid_sig,
                 np.nan_to_num(ub0), vm, trig, c15, e15, 1 if Lm == "L1" else 2,
                 np.array(hto, np.int64), np.array(hpx, float))
    tr = frame(out, g.days)
    if not control and len(tr):
        # one add-on per leg-1 position: the first triggering day of each leg
        legid = {}
        for q, (i, xj, xp, sb) in enumerate(legs):
            for j in range(i + 1, min(i + 1 + A, xj + 1)):
                legid[g.days[j]] = q
        tr["leg"] = tr["day"].map(legid)
        tr = tr.sort_values("day").drop_duplicates("leg", keep="first").drop(columns="leg").reset_index(drop=True)
    return tr


def _addon_empty():
    z = np.zeros(0, np.int64)
    f = np.zeros(0)
    return z, f, f, f, z, z, f, z, 0
