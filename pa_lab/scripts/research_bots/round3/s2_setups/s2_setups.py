"""R3-S2 setup generators (DECLARATION.md of each idea): TTM Squeeze (17), Brooks H1/H2 (18), ICT Silver Bullet (19).

Each returns a dict of arrays, one row per order: bar (signal bar), act, expire, etype, side, level, stops (one column
per declared stop option, in declaration order), alt (an extra target price, nan if none), deadline.
"""
import numpy as np
from numba import njit

import s2_data as D
import s2_engine as E

TICK = 0.25
CAP_BARS = 100
ATR_KS = (1.0, 1.5, 2.0)


def _pack(bar, side, level, stops, alt, b, etype, expire_bars=None, cap=CAP_BARS):
    bar = np.asarray(bar, np.int64)
    nb = len(b["c"])
    act = b["last"][bar] + 1
    if expire_bars is None:
        expire = act.copy()
    else:
        expire = b["last"][np.minimum(bar + expire_bars, nb - 1)] + 1
    deadline = b["last"][np.minimum(bar + cap, nb - 1)]
    nm = len(b["mbar"])
    ok = act < nm
    return {"bar": bar[ok], "act": act[ok], "expire": expire[ok], "etype": np.full(ok.sum(), etype, np.int64),
            "side": np.asarray(side, np.int64)[ok], "level": np.asarray(level, float)[ok],
            "stops": np.asarray(stops, float).reshape(len(bar), -1 if len(bar) else 4)[ok], "alt": np.asarray(alt, float)[ok],
            "deadline": deadline[ok].astype(np.int64)}


# ================================================================== 17 TTM Squeeze
def run_length(on):
    out = np.zeros(len(on), np.int64)
    for i in range(len(on)):
        out[i] = (out[i - 1] + 1 if i else 1) if on[i] else 0
    return out


def fires(on, minsq):
    rl = run_length(on)
    f = np.zeros(len(on), np.bool_)
    f[1:] = on[:-1] & ~on[1:] & (rl[:-1] >= minsq)
    return f


def fade_flags(val):
    fl = np.zeros(len(val), np.bool_); fs = np.zeros(len(val), np.bool_)
    with np.errstate(invalid="ignore"):
        fl[2:] = (val[2:] < val[1:-1]) & (val[1:-1] < val[:-2])
        fs[2:] = (val[2:] > val[1:-1]) & (val[1:-1] > val[:-2])
    return fl, fs


def ttm_ind(b):
    c, h, l = b["c"], b["h"], b["l"]
    basis = D.sma(c, 20)
    dev = 2.0 * D.stdev(c, 20)
    rng = 1.5 * D.sma(D.true_range(h, l, c), 20)
    with np.errstate(invalid="ignore"):
        on = np.nan_to_num(dev, nan=np.inf) < np.nan_to_num(rng, nan=-np.inf)
    mid = ((D.highest(h, 20) + D.lowest(l, 20)) / 2.0 + basis) / 2.0
    val = D.linreg(c - mid, 20)
    fl, fs = fade_flags(val)
    return {"on": on, "val": val, "atr": D.atr(h, l, c, 14), "fade_l": fl, "fade_s": fs, "rl": run_length(on)}


def ttm_signals(b, ind, dval_prev, minsq, rising, daily, tick=TICK):
    """dval_prev[t]: momentum of the last completed session-day bar before bar t's day (nan if none)."""
    val, rl, l, h, c, atr = ind["val"], ind["rl"], b["l"], b["h"], b["c"], ind["atr"]
    bars, side, lvl, stops = [], [], [], []
    for t in np.flatnonzero(fires(ind["on"], minsq)):
        v = val[t]
        if not np.isfinite(v) or v == 0 or not np.isfinite(atr[t]):
            continue
        sd = 1 if v > 0 else -1
        if rising and not (sd * (v - val[t - 1]) > 0):
            continue
        if daily and not (np.isfinite(dval_prev[t]) and np.sign(dval_prev[t]) == sd):
            continue
        s0 = t - rl[t - 1]
        st = l[s0:t + 1].min() - tick if sd > 0 else h[s0:t + 1].max() + tick
        lv = c[t]
        bars.append(t); side.append(sd); lvl.append(lv)
        stops.append([st] + [lv - sd * k * atr[t] for k in ATR_KS])
    n = len(bars)
    return _pack(bars, side, lvl, np.array(stops, float).reshape(n, 4), np.full(n, np.nan), b, E.MARKET)


def daily_prev_val(a, b):
    db = D.bars(a, 1440)
    dval = ttm_ind(db)["val"]                 # one bar per session day, index = day index
    d = b["bday"] - 1
    out = np.full(len(d), np.nan)
    ok = d >= 0
    out[ok] = dval[d[ok]]
    return out


def ttm_from_minutes(a, tf=60, minsq=1, rising=0, daily=1):
    b = D.bars(a, tf)
    return ttm_signals(b, ttm_ind(b), daily_prev_val(a, b), minsq, rising, daily)


# ================================================================== 18 Brooks H1 / H2
@njit(cache=True)
def _brooks(o, h, l, c, ema, atr, entry, ematouch, trend, sigbar, tick):
    n = len(h)
    bar = np.empty(2 * n, np.int64); side = np.empty(2 * n, np.int64); lvl = np.empty(2 * n)
    stp = np.empty((2 * n, 5)); alt = np.empty(2 * n)
    m = 0
    for sd in (1, -1):
        # work on sign-flipped prices for shorts so one state machine serves both sides
        valid = False; SH = 0.0; cnt = 0; armed = False; pb = np.inf; leg = np.inf; touched = False
        for t in range(1, n):
            hi = h[t] if sd > 0 else -l[t]
            lo = l[t] if sd > 0 else -h[t]
            hp = h[t - 1] if sd > 0 else -l[t - 1]
            em = ema[t] * sd
            hh = hi
            for j in range(max(0, t - 19), t):
                hj = h[j] if sd > 0 else -l[j]
                if hj > hh:
                    hh = hj
            if hi >= hh or (valid and hi > SH):
                valid = True; SH = hi; cnt = 0; armed = False; pb = np.inf; leg = np.inf; touched = False
                continue
            if not valid:
                continue
            if cnt >= 1:
                leg = min(leg, lo)
            pb = min(pb, lo)
            if em == em and lo <= em:
                touched = True
            if hi > hp:
                if armed:
                    cnt += 1; armed = False
                    if cnt == 1:
                        leg = np.inf
                continue
            armed = True
            if cnt != entry - 1:
                continue
            e5 = ema[t - 5] * sd if t >= 5 else np.nan
            if not (em == em and e5 == e5 and em > e5):
                continue
            cl = c[t] * sd; op = o[t] * sd
            if trend == 1 and not (cl > em):
                continue
            if ematouch and not touched:
                continue
            if sigbar == 1 and not (cl > op and cl >= (hi + lo) / 2.0):
                continue
            if not (atr[t] == atr[t]):
                continue
            lv = hi + tick
            legl = leg if entry == 2 else pb
            bar[m] = t; side[m] = sd; lvl[m] = lv * sd; alt[m] = SH * sd
            stp[m, 0] = (lo - tick) * sd; stp[m, 1] = (legl - tick) * sd
            stp[m, 2] = (lv - 1.0 * atr[t]) * sd; stp[m, 3] = (lv - 1.5 * atr[t]) * sd; stp[m, 4] = (lv - 2.0 * atr[t]) * sd
            m += 1
    return bar[:m], side[:m], lvl[:m], stp[:m], alt[:m]


def brooks_signals(o, h, l, c, ema, atr, entry, ematouch, trend, sigbar, tick=TICK):
    bar, side, lvl, stp, alt = _brooks(np.asarray(o, float), np.asarray(h, float), np.asarray(l, float),
                                       np.asarray(c, float), np.asarray(ema, float), np.asarray(atr, float),
                                       int(entry), bool(ematouch), int(trend), int(sigbar), float(tick))
    order = np.argsort(bar, kind="stable")
    return {"bar": bar[order], "side": side[order], "level": lvl[order], "stops": stp[order], "alt": alt[order]}


def brooks_ind(b):
    return {"ema": D.ema(b["c"], 20), "atr": D.atr(b["h"], b["l"], b["c"], 14)}


def brooks_setups(b, ind, entry, ematouch, trend, sigbar, tick=TICK):
    s = brooks_signals(b["o"], b["h"], b["l"], b["c"], ind["ema"], ind["atr"], entry, ematouch, trend, sigbar, tick)
    return _pack(s["bar"], s["side"], s["level"], s["stops"], s["alt"], b, E.STOP_ENTRY, expire_bars=1)


def brooks_from_minutes(a, tf=15, entry=2, ematouch=0, trend=0, sigbar=0):
    b = D.bars(a, tf)
    return brooks_setups(b, brooks_ind(b), entry, ematouch, trend, sigbar)


# ================================================================== 19 ICT Silver Bullet (JadeCap)
SW_NONE, SW_PD, SW_ON, SW_LON, SW_ANY = 0, 1, 2, 3, 4
P_PD, P_ON, P_LON, P_ASIA = 0, 1, 2, 3


@njit(cache=True)
def _day_info(mh, ml, et, mday, nd):
    n = len(mh)
    hi = np.full((4, nd), -np.inf); lo = np.full((4, nd), np.inf)
    rth_hi = np.full(nd, -np.inf); rth_lo = np.full(nd, np.inf)
    mid = np.full(nd, -1, np.int64)
    for i in range(n):
        d = mday[i]; e = et[i]
        if 570 <= e < 960:
            rth_hi[d] = max(rth_hi[d], mh[i]); rth_lo[d] = min(rth_lo[d], ml[i])
        if e >= 1080 or e < 570:
            hi[P_ON, d] = max(hi[P_ON, d], mh[i]); lo[P_ON, d] = min(lo[P_ON, d], ml[i])
        if 120 <= e < 300:
            hi[P_LON, d] = max(hi[P_LON, d], mh[i]); lo[P_LON, d] = min(lo[P_LON, d], ml[i])
        if 1200 <= e < 1440:
            hi[P_ASIA, d] = max(hi[P_ASIA, d], mh[i]); lo[P_ASIA, d] = min(lo[P_ASIA, d], ml[i])
        if e < 1080 and mid[d] < 0:
            mid[d] = i
    for d in range(1, nd):
        hi[P_PD, d] = rth_hi[d - 1]; lo[P_PD, d] = rth_lo[d - 1]
    for p in range(4):
        for d in range(nd):
            if hi[p, d] == -np.inf:
                hi[p, d] = np.nan; lo[p, d] = np.nan
    big = n + 1
    swh = np.full((4, nd), big, np.int64); swl = np.full((4, nd), big, np.int64)
    for i in range(n):
        d = mday[i]; e = et[i]
        if e >= 1080:
            continue                      # sweeps are only counted after midnight
        for p in range(4):
            if p == P_ON and e < 570:
                continue
            if p == P_LON and e < 300:
                continue
            if hi[p, d] == hi[p, d]:
                if swh[p, d] == big and mh[i] > hi[p, d]:
                    swh[p, d] = i
                if swl[p, d] == big and ml[i] < lo[p, d]:
                    swl[p, d] = i
    return hi, lo, swh, swl, mid


def sb_day_info(a):
    hi, lo, swh, swl, mid = _day_info(a["mh"], a["ml"], a["et_mod"], a["mday"], len(a["days"]))
    return {"hi": hi, "lo": lo, "swh": swh, "swl": swl, "mid": mid}


@njit(cache=True)
def _sb(mh, ml, et, mday, bfirst, blast, bh, bl, bc, bday, tf, atr, swh, swl, mid, sweep, mingap, entry, ws, we, tick):
    nb = len(bh); nm = len(mh)
    out_bar = np.empty(nb, np.int64); out_side = np.empty(nb, np.int64); out_lvl = np.empty(nb)
    out_stp = np.empty((nb, 5)); act = np.empty(nb, np.int64); exp = np.empty(nb, np.int64)
    dl = np.empty(nb, np.int64)
    m = 0
    done_day = -1
    for j in range(2, nb):
        d = bday[j]
        if d == done_day or bday[j - 2] != d:
            continue
        s0 = et[bfirst[j - 2]] // tf * tf
        s1 = et[bfirst[j - 1]] // tf * tf
        s2 = et[bfirst[j]] // tf * tf
        if s0 >= 1080 or s0 < ws or s2 + tf > we or s1 != s0 + tf or s2 != s1 + tf:
            continue
        sd = 0
        if bl[j] > bh[j - 2] and bl[j] - bh[j - 2] >= mingap * bc[j]:
            sd = 1
        elif bh[j] < bl[j - 2] and bl[j - 2] - bh[j] >= mingap * bc[j]:
            sd = -1
        if sd == 0:
            continue
        t3 = blast[j]
        if sweep != 0:
            ok = False
            if sweep == 4:
                for p in (0, 2, 3):
                    if (sd > 0 and swl[p, d] <= t3) or (sd < 0 and swh[p, d] <= t3):
                        ok = True
            else:
                p = 0 if sweep == 1 else (1 if sweep == 2 else 2)
                ok = (sd > 0 and swl[p, d] <= t3) or (sd < 0 and swh[p, d] <= t3)
            if not ok:
                continue
        if not (atr[j] == atr[j]):
            continue
        a0 = t3 + 1
        if a0 >= nm or mday[a0] != d or et[a0] >= we:
            continue
        if sd > 0:
            lv = bl[j] if entry == 0 else (bh[j - 2] + bl[j]) / 2.0
            c1 = bl[j - 2] - tick
        else:
            lv = bh[j] if entry == 0 else (bl[j - 2] + bh[j]) / 2.0
            c1 = bh[j - 2] + tick
        ext = np.inf if sd > 0 else -np.inf
        st = mid[d] if mid[d] >= 0 else bfirst[j - 2]
        for i in range(st, t3 + 1):
            if sd > 0:
                ext = min(ext, ml[i])
            else:
                ext = max(ext, mh[i])
        e = a0
        while e < nm and mday[e] == d and et[e] < we:
            e += 1
        x = a0
        last_ok = -1
        while x < nm and mday[x] == d and et[x] < 1080:
            if et[x] < 960:
                last_ok = x
            x += 1
        if last_ok < a0:
            continue
        out_bar[m] = j; out_side[m] = sd; out_lvl[m] = lv
        out_stp[m, 0] = c1; out_stp[m, 1] = ext - sd * tick
        out_stp[m, 2] = lv - sd * 1.0 * atr[j]; out_stp[m, 3] = lv - sd * 1.5 * atr[j]; out_stp[m, 4] = lv - sd * 2.0 * atr[j]
        act[m] = a0; exp[m] = e; dl[m] = last_ok
        m += 1
        done_day = d
    return out_bar[:m], out_side[:m], out_lvl[:m], out_stp[:m], act[:m], exp[:m], dl[:m]


WINDOWS = {0: (600, 660), 1: (840, 900)}


def sb_signals(a, b, atr, info, sweep, mingap, entry, window, tick=TICK):
    ws, we = WINDOWS[window]
    tf = int(b["tf"])
    bar, side, lvl, stp, act, exp, dl = _sb(a["mh"], a["ml"], a["et_mod"], a["mday"], b["first"], b["last"], b["h"],
                                            b["l"], b["c"], b["bday"], tf, np.asarray(atr, float), info["swh"],
                                            info["swl"], info["mid"], int(sweep), float(mingap), int(entry), ws, we,
                                            float(tick))
    return {"bar": bar, "act": act, "expire": exp, "etype": np.full(len(bar), E.LIMIT_ENTRY, np.int64), "side": side,
            "level": lvl, "stops": stp, "alt": np.full(len(bar), np.nan), "deadline": dl}


def sb_from_minutes(a, bs=5, sweep=SW_NONE, mingap=0.0, entry=0, window=0):
    b = D.bars(a, bs)
    return sb_signals(a, b, D.atr(b["h"], b["l"], b["c"], 14), sb_day_info(a), sweep, mingap, entry, window)
