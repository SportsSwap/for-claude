"""R5-M intraday simulators on the regular-hours grid (r5m_core.Grid): idea 1 noise area, idea 2 last-30-minute
momentum, idea 7 5-minute opening range breakout. Declarations: results/research_bots/round5/mnq/i*/DECLARATION.md.

Bar b of a day is the minute starting 09:30 + b; its close is the price at 09:31 + b.
"""
import numpy as np
import pandas as pd
from numba import njit

import r5m_core as core

CHECKS = np.arange(29, 360, 30)          # closes at 10:00, 10:30, ..., 15:30
LAST = core.RTH - 1                      # 15:59 bar, its close is 16:00


def _frame(out, k, days, lev=None):
    di, side, en, ex, eb, xb, risk = (a[:k] for a in out)
    tr = pd.DataFrame({"day": days[di], "side": side, "entry": en, "exit": ex, "ebar": eb, "xbar": xb, "risk": risk})
    tr["lev"] = lev[di] if lev is not None else 1.0
    return tr


# ================================================================== idea 1: noise area
def noise_sigma(g, n):
    """sigma[i, b] = mean over the previous n days of |close[b] / open[0] - 1| (prior days only)."""
    dist = np.abs(g.c / g.o[:, :1] - 1.0)
    cs = np.vstack([np.zeros(core.RTH), np.cumsum(dist, axis=0)])
    s = np.full(dist.shape, np.nan)
    idx = np.arange(n, len(dist))
    s[idx] = (cs[idx] - cs[idx - n]) / n
    return s


@njit(cache=True)
def _noise(O, H, L, C, VW, sig, ub0, lb0, valid, checks, vm, mode, tgt_r, touch):
    n = O.shape[0]
    cap = n * (len(checks) + 1)
    di = np.zeros(cap, np.int64); sd = np.zeros(cap); en = np.zeros(cap); ex = np.zeros(cap)
    eb = np.zeros(cap, np.int64); xb = np.zeros(cap, np.int64); rk = np.zeros(cap)
    k = 0
    ischk = np.zeros(O.shape[1], np.bool_)
    for j in range(len(checks)):
        ischk[checks[j]] = True
    for i in range(n):
        if not valid[i]:
            continue
        pos = 0; entry = 0.0; ebar = 0; stop = 0.0; tgt = 0.0; risk = 0.0
        for b in range(O.shape[1]):
            xp = np.nan
            if pos != 0 and b > ebar:
                if mode == 1:
                    if pos == 1:
                        if O[i, b] <= stop:
                            xp = O[i, b]
                        elif L[i, b] <= stop:
                            xp = stop
                    else:
                        if O[i, b] >= stop:
                            xp = O[i, b]
                        elif H[i, b] >= stop:
                            xp = stop
                if mode == 2 and np.isnan(xp):
                    if pos == 1:
                        if O[i, b] > tgt:
                            xp = O[i, b]
                        elif H[i, b] > tgt or (touch and H[i, b] >= tgt):
                            xp = tgt
                    else:
                        if O[i, b] < tgt:
                            xp = O[i, b]
                        elif L[i, b] < tgt or (touch and L[i, b] <= tgt):
                            xp = tgt
                if not np.isnan(xp):
                    di[k] = i; sd[k] = pos; en[k] = entry; ex[k] = xp; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    k += 1; pos = 0
            if b == O.shape[1] - 1:
                if pos != 0:
                    di[k] = i; sd[k] = pos; en[k] = entry; ex[k] = C[i, b]; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    k += 1; pos = 0
                break
            if not ischk[b]:
                continue
            u = ub0[i] * (1.0 + vm * sig[i, b]); lo = lb0[i] * (1.0 - vm * sig[i, b]); px = C[i, b]
            if pos == 1:
                st = max(u, VW[i, b])
                if px < st:
                    di[k] = i; sd[k] = 1; en[k] = entry; ex[k] = px; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    k += 1; pos = 0
                else:
                    stop = st
            elif pos == -1:
                st = min(lo, VW[i, b])
                if px > st:
                    di[k] = i; sd[k] = -1; en[k] = entry; ex[k] = px; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    k += 1; pos = 0
                else:
                    stop = st
            if pos == 0:
                if px > u:
                    pos = 1; entry = px; ebar = b
                    st = max(u, VW[i, b])
                    stop = st if st < px else u
                    risk = px - stop; tgt = px + tgt_r * risk
                elif px < lo:
                    pos = -1; entry = px; ebar = b
                    st = min(lo, VW[i, b])
                    stop = st if st > px else lo
                    risk = stop - px; tgt = px - tgt_r * risk
    return di, sd, en, ex, eb, xb, rk, k


def noise_trades(g, sig, vm, exit_mode, touch=False, lev_days=14):
    """exit_mode: 'check', 'resting' or 'check+2R'."""
    mode = {"check": 0, "resting": 1, "check+2R": 2}[exit_mode]
    ub0 = np.fmax(g.o[:, 0], g.prev); lb0 = np.fmin(g.o[:, 0], g.prev)
    valid = np.isfinite(sig[:, 0]) & np.isfinite(g.prev)
    sig0 = np.nan_to_num(sig)
    out = _noise(g.o, g.h, g.l, g.c, g.vwap, sig0, np.nan_to_num(ub0), np.nan_to_num(lb0), valid, CHECKS,
                 float(vm), mode, 2.0, bool(touch))
    sd = g.sigma_daily(lev_days)
    lev = np.minimum(4.0, 0.02 / np.where(np.isfinite(sd) & (sd > 0), sd, np.inf))
    return _frame(out[:7], out[7], g.days, lev)


# ================================================================== idea 2: last 30 minutes
def last30_trades(g, gmult, stop_pct):
    e = 359                                   # close of the 15:29 bar = price at 15:30
    pT = g.c[:, e]
    r = pT / g.prev - 1.0
    s20 = g.sigma_daily(20)
    with np.errstate(invalid="ignore"):
        ok = np.isfinite(r) & (r != 0)
        if gmult > 0:
            ok &= np.isfinite(s20) & (np.abs(r) >= gmult * s20)
    idx = np.flatnonzero(ok)
    side = np.sign(r[idx])
    xp = g.c[idx, LAST].copy(); xb = np.full(len(idx), LAST)
    if stop_pct > 0:
        lvl = pT[idx] * (1 - side * stop_pct)
        done = np.zeros(len(idx), bool)
        for b in range(e + 1, core.RTH):
            o, h, l = g.o[idx, b], g.h[idx, b], g.l[idx, b]
            gap = ~done & np.where(side > 0, o <= lvl, o >= lvl)
            hit = ~done & ~gap & np.where(side > 0, l <= lvl, h >= lvl)
            xp[gap] = o[gap]; xp[hit] = lvl[hit]; xb[gap | hit] = b
            done |= gap | hit
    return pd.DataFrame({"day": g.days[idx], "side": side, "entry": pT[idx], "exit": xp, "ebar": e, "xbar": xb,
                         "risk": pT[idx] * (stop_pct if stop_pct > 0 else 0.003), "lev": 1.0, "r_abs": np.abs(r[idx])})


# ================================================================== idea 7: 5-minute ORB
@njit(cache=True)
def _orb(O, H, L, C, etype, half, T, touch):
    n = O.shape[0]
    di = np.zeros(n, np.int64); sd = np.zeros(n); en = np.zeros(n); ex = np.zeros(n)
    eb = np.zeros(n, np.int64); xb = np.zeros(n, np.int64); rk = np.zeros(n)
    k = 0
    nb = O.shape[1]
    for i in range(n):
        o5 = O[i, 0]; c5 = C[i, 4]
        h5 = H[i, 0]; l5 = L[i, 0]
        for b in range(1, 5):
            h5 = max(h5, H[i, b]); l5 = min(l5, L[i, b])
        rng = h5 - l5
        if rng <= 0:
            continue
        side = 0; entry = 0.0; ebar = -1
        if etype == 0:
            if c5 > o5:
                side = 1
            elif c5 < o5:
                side = -1
            else:
                continue
            entry = O[i, 5]; ebar = 5
        else:
            for b in range(5, nb):
                up = H[i, b] >= h5; dn = L[i, b] <= l5
                if up and dn:
                    break
                if up:
                    side = 1; entry = max(O[i, b], h5); ebar = b
                    break
                if dn:
                    side = -1; entry = min(O[i, b], l5); ebar = b
                    break
            if side == 0:
                continue
        if half:
            stop = entry - side * 0.5 * rng
        else:
            stop = l5 if side == 1 else h5
        risk = side * (entry - stop)
        if risk <= 0:
            continue
        tgt = entry + side * T * risk
        xp = np.nan; xbar = nb - 1
        for b in range(ebar, nb):
            if side == 1:
                if b > ebar and O[i, b] <= stop:
                    xp = O[i, b]
                elif L[i, b] <= stop:
                    xp = stop
            else:
                if b > ebar and O[i, b] >= stop:
                    xp = O[i, b]
                elif H[i, b] >= stop:
                    xp = stop
            if np.isnan(xp) and T > 0 and (b > ebar or etype == 0):
                if side == 1:
                    if b > ebar and O[i, b] > tgt:
                        xp = O[i, b]
                    elif H[i, b] > tgt or (touch and H[i, b] >= tgt):
                        xp = tgt
                else:
                    if b > ebar and O[i, b] < tgt:
                        xp = O[i, b]
                    elif L[i, b] < tgt or (touch and L[i, b] <= tgt):
                        xp = tgt
            if not np.isnan(xp):
                xbar = b
                break
        if np.isnan(xp):
            xp = C[i, nb - 1]
        di[k] = i; sd[k] = side; en[k] = entry; ex[k] = xp; eb[k] = ebar; xb[k] = xbar; rk[k] = risk
        k += 1
    return di, sd, en, ex, eb, xb, rk, k


def orb_trades(g, entry, stop, target, touch=False):
    """entry 'A' (first-candle direction at 09:35 open) or 'B' (breakout); stop 'full'/'half'; target R or None."""
    out = _orb(g.o, g.h, g.l, g.c, 0 if entry == "A" else 1, stop == "half", float(target or 0.0), bool(touch))
    tr = _frame(out[:7], out[7], g.days)
    tr["lev"] = np.minimum(0.01 / (tr["risk"] / tr["entry"]), 4.0) if len(tr) else 1.0
    return tr
