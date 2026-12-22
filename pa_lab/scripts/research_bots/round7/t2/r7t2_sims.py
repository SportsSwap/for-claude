"""R7-T2 simulators (ideas 8-14). Declarations: results/research_bots/round7/t2/*/DECLARATION.md.

Three numba engines share one exit manager:
- bracket: resting OCO orders at two levels per day (stop orders = follow the break; limit orders = fade it), with
  optional 5-minute close confirmation and "one buy and one sell a day" mode;
- timed: an entry at a known bar's open or close with a known side;
- noise2: the round-5 noise area judged at the :00/:30 checks, with a second market's agreement.
Fills: stops on a touch or at the minute's open if gapped; limits / targets only when traded THROUGH (touch variant);
a stop inside the entry minute's range counts (worst case); stop beats target inside one minute.
"""
import numpy as np
import pandas as pd
from numba import njit

import r7t2_core as core

TICK = core.TICK
CHECKS = np.arange(29, 360, 30)          # closes at 10:00 ... 15:30


# ================================================================== engines
@njit(cache=True)
def _manage(O, H, L, C, i, first, side, stop, tgt, xend, touch):
    for b in range(first, xend + 1):
        o = O[i, b]; h = H[i, b]; lo = L[i, b]
        if not np.isnan(stop):
            if side == 1:
                if o <= stop:
                    return o, b, 1
                if lo <= stop:
                    return stop, b, 1
            else:
                if o >= stop:
                    return o, b, 1
                if h >= stop:
                    return stop, b, 1
        if not np.isnan(tgt):
            if side == 1:
                if o > tgt:
                    return o, b, 0
                if h > tgt or (touch and h >= tgt):
                    return tgt, b, 0
            else:
                if o < tgt:
                    return o, b, 0
                if lo < tgt or (touch and lo <= tgt):
                    return tgt, b, 0
    return C[i, xend], xend, 1


@njit(cache=True)
def _bracket(O, H, L, C, valid, up, dn, kind, start, last, xend, smode, lstop, sstop, sdist, tmode, ltgt, stgt,
             rmult, tdist, confirm, both, touch):
    n = O.shape[0]
    cap = 2 * n
    di = np.zeros(cap, np.int64); sd = np.zeros(cap); en = np.zeros(cap); ex = np.zeros(cap)
    eb = np.zeros(cap, np.int64); xb = np.zeros(cap, np.int64); rk = np.zeros(cap)
    ets = np.zeros(cap, np.int64); xts = np.zeros(cap, np.int64)
    k = 0
    s_up = 1 if kind == 0 else -1          # side taken when the upper level fills
    for i in range(n):
        if not valid[i]:
            continue
        u = up[i]; d = dn[i]
        used_up = np.isnan(u); used_dn = np.isnan(d)
        b = start
        while b <= last and not (used_up and used_dn):
            side = 0; fp = 0.0; et = 1; manage_from = b + 1; same = False
            if confirm > 0:
                if (b - start) % confirm == confirm - 1:
                    if not used_up and C[i, b] > u:
                        side = 1; fp = C[i, b]
                    elif not used_dn and C[i, b] < d:
                        side = -1; fp = C[i, b]
            elif kind == 0:
                if not used_up and H[i, b] >= u:
                    side = 1; fp = O[i, b] if O[i, b] >= u else u; same = True
                elif not used_dn and L[i, b] <= d:
                    side = -1; fp = O[i, b] if O[i, b] <= d else d; same = True
            else:
                if not used_up and (O[i, b] > u or H[i, b] > u or (touch and H[i, b] >= u)):
                    side = -1; fp = O[i, b] if O[i, b] > u else u; et = 0; same = True
                elif not used_dn and (O[i, b] < d or L[i, b] < d or (touch and L[i, b] <= d)):
                    side = 1; fp = O[i, b] if O[i, b] < d else d; et = 0; same = True
            if side == 0:
                b += 1
                continue
            if smode == 0:
                stop = lstop[i] if side == 1 else sstop[i]
            elif smode == 1:
                stop = fp - side * sdist[i]
            else:
                stop = np.nan
            if tmode == 1:
                tgt = ltgt[i] if side == 1 else stgt[i]
            elif tmode == 2 and not np.isnan(stop):
                tgt = fp + side * rmult * abs(fp - stop)
            elif tmode == 3:
                tgt = fp + side * tdist[i]
            else:
                tgt = np.nan
            risk = abs(fp - stop) if not np.isnan(stop) else np.nan
            xp = np.nan; xbar = b; xt = 1
            if not np.isnan(stop) and ((side == 1 and stop >= fp) or (side == -1 and stop <= fp)):
                xp = fp                                   # stop already on the wrong side: out at once
            elif same and not np.isnan(stop) and ((side == 1 and L[i, b] <= stop) or (side == -1 and H[i, b] >= stop)):
                xp = stop                                 # worst case inside the entry minute
            else:
                xp, xbar, xt = _manage(O, H, L, C, i, manage_from, side, stop, tgt, xend, touch)
            di[k] = i; sd[k] = side; en[k] = fp; ex[k] = xp; eb[k] = b; xb[k] = xbar; rk[k] = risk
            ets[k] = et; xts[k] = xt
            k += 1
            if (side == s_up and confirm == 0) or (confirm > 0 and side == 1):
                used_up = True
            else:
                used_dn = True
            if not both:
                break
            b = xbar + 1
    return di[:k], sd[:k], en[:k], ex[:k], eb[:k], xb[:k], rk[:k], ets[:k], xts[:k]


@njit(cache=True)
def _timed(O, H, L, C, valid, side, ebar, at_open, stop, tgt_r, xend, touch):
    n = O.shape[0]
    di = np.zeros(n, np.int64); sd = np.zeros(n); en = np.zeros(n); ex = np.zeros(n)
    eb = np.zeros(n, np.int64); xb = np.zeros(n, np.int64); rk = np.zeros(n)
    ets = np.ones(n, np.int64); xts = np.ones(n, np.int64)
    k = 0
    for i in range(n):
        s = side[i]
        if not valid[i] or s == 0:
            continue
        b0 = ebar[i]
        fp = O[i, b0] if at_open else C[i, b0]
        st = stop[i]
        if not np.isnan(st) and ((s == 1 and st >= fp) or (s == -1 and st <= fp)):
            continue
        tg = fp + s * tgt_r * abs(fp - st) if (tgt_r > 0 and not np.isnan(st)) else np.nan
        first = b0 if at_open else b0 + 1
        xp, xbar, xt = _manage(O, H, L, C, i, first, s, st, tg, xend, touch)
        di[k] = i; sd[k] = s; en[k] = fp; ex[k] = xp; eb[k] = b0; xb[k] = xbar
        rk[k] = abs(fp - st) if not np.isnan(st) else np.nan
        xts[k] = xt
        k += 1
    return di[:k], sd[:k], en[:k], ex[:k], eb[:k], xb[:k], rk[:k], ets[:k], xts[:k]


@njit(cache=True)
def _noise2(O, H, L, C, VW, sig, ub0, lb0, Cc, sigc, ubc, lbc, valid, checks, vm, agree, mode, first_only):
    n, nb = O.shape
    cap = n * (len(checks) + 1)
    di = np.zeros(cap, np.int64); sd = np.zeros(cap); en = np.zeros(cap); ex = np.zeros(cap)
    eb = np.zeros(cap, np.int64); xb = np.zeros(cap, np.int64); rk = np.zeros(cap)
    ischk = np.zeros(nb, np.bool_)
    for j in range(len(checks)):
        ischk[checks[j]] = True
    k = 0
    for i in range(n):
        if not valid[i]:
            continue
        pos = 0; entry = 0.0; ebar = 0; risk = 0.0; traded = False
        for b in range(nb):
            if b == nb - 1:
                if pos != 0:
                    di[k] = i; sd[k] = pos; en[k] = entry; ex[k] = C[i, b]; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    k += 1
                break
            if not ischk[b]:
                continue
            u = ub0[i] * (1.0 + vm * sig[i, b]); lo = lb0[i] * (1.0 - vm * sig[i, b]); px = C[i, b]
            if pos == 1:
                st = max(u, VW[i, b]) if mode == 0 else lo
                if px < st:
                    di[k] = i; sd[k] = 1; en[k] = entry; ex[k] = px; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    k += 1; pos = 0
            elif pos == -1:
                st = min(lo, VW[i, b]) if mode == 0 else u
                if px > st:
                    di[k] = i; sd[k] = -1; en[k] = entry; ex[k] = px; eb[k] = ebar; xb[k] = b; rk[k] = risk
                    k += 1; pos = 0
            if pos == 0 and not (first_only and traded):
                cl = Cc[i, b]
                if agree == 0:
                    al = True; ash = True
                else:
                    f = 1.0 if agree == 1 else 0.5
                    al = cl > ubc[i] * (1.0 + f * vm * sigc[i, b])
                    ash = cl < lbc[i] * (1.0 - f * vm * sigc[i, b])
                if px > u and al:
                    pos = 1; entry = px; ebar = b; traded = True
                    if mode == 0:
                        st = max(u, VW[i, b])
                        stv = st if st < px else u
                    else:
                        stv = lo
                    risk = px - stv
                elif px < lo and ash:
                    pos = -1; entry = px; ebar = b; traded = True
                    if mode == 0:
                        st = min(lo, VW[i, b])
                        stv = st if st > px else lo
                    else:
                        stv = u
                    risk = stv - px
    return di[:k], sd[:k], en[:k], ex[:k], eb[:k], xb[:k], rk[:k], np.ones(k, np.int64), np.ones(k, np.int64)


_KEYS = ("di", "side", "entry", "exit", "ebar", "xbar", "risk", "et", "xt")


def _dict(out):
    return dict(zip(_KEYS, out))


def bracket(O, H, L, C, valid, up, dn, kind, start, last, xend, smode, lstop, sstop, sdist, tmode, ltgt, stgt, rmult,
            tdist, confirm=0, both=False, touch=False):
    f = lambda x: np.ascontiguousarray(np.asarray(x, float))  # noqa: E731
    return _dict(_bracket(O, H, L, C, np.asarray(valid, np.bool_), f(up), f(dn), int(kind), int(start), int(last),
                          int(xend), int(smode), f(lstop), f(sstop), f(sdist), int(tmode), f(ltgt), f(stgt),
                          float(rmult), f(tdist), int(confirm), bool(both), bool(touch)))


def timed(O, H, L, C, valid, side, ebar, at_open, stop, tgt_r, xend, touch=False):
    return _dict(_timed(O, H, L, C, np.asarray(valid, np.bool_), np.asarray(side, float), np.asarray(ebar, np.int64),
                        bool(at_open), np.asarray(stop, float), float(tgt_r), int(xend), bool(touch)))


def noise2(O, H, L, C, VW, sig, ub0, lb0, Cc, sigc, ubc, lbc, valid, vm, agree, exit_mode, first_only):
    return _dict(_noise2(O, H, L, C, VW, sig, ub0, lb0, Cc, sigc, ubc, lbc, np.asarray(valid, np.bool_), CHECKS,
                         float(vm), int(agree), int(exit_mode), bool(first_only)))


def to_frame(t, days, mkt="NQ", qty=1.0, ref=None, tid=None):
    if len(t["side"]) == 0:
        return core.empty_frame()
    return core.frame(day=days[t["di"]], side=t["side"], entry=t["entry"], exit=t["exit"], ebar=t["ebar"],
                      xbar=t["xbar"], risk=t["risk"], et=t["et"], xt=t["xt"], qty=qty, ref=ref, tid=tid, mkt=mkt)


def _cat(frames):
    frames = [f for f in frames if len(f)]
    if not frames:
        return core.empty_frame()
    out = pd.concat(frames, ignore_index=True).sort_values(["day", "ebar"], kind="stable").reset_index(drop=True)
    out["tid"] = np.arange(len(out))
    return out


def _nanv(n):
    return np.full(n, np.nan)


def shift1(x):
    x = np.asarray(x, float)
    return np.r_[np.nan, x[:-1]]


def prior_mean(x, n):
    return shift1(pd.Series(np.asarray(x, float)).rolling(n).mean().to_numpy())


# ================================================================== idea 8: first-hour width
def fh_feats(g):
    hi = g.h[:, :60].max(axis=1); lo = g.l[:, :60].min(axis=1)
    w = hi - lo
    with np.errstate(invalid="ignore", divide="ignore"):
        W = w / prior_mean(w, 20)
    return {"hi": hi, "lo": lo, "w": w, "mid": (hi + lo) / 2, "W": W}


def _wide(g, f, valid, wide_exit, touch=False):
    n = len(g.days)
    t = bracket(g.o, g.h, g.l, g.c, valid, f["hi"] + TICK, f["lo"] - TICK, 0, 60, 359, 389, 0, f["mid"], f["mid"],
                _nanv(n), 3 if wide_exit == "1FH" else 0, _nanv(n), _nanv(n), 0.0, f["w"], touch=touch)
    return to_frame(t, g.days, getattr(g, "mkt", "NQ"))


def i8a_trades(g, w_hi, wide_exit, w_lo, arm, f=None, touch=False, part="both"):
    f = fh_feats(g) if f is None else f
    n = len(g.days)
    with np.errstate(invalid="ignore"):
        wide = np.isfinite(f["W"]) & (f["W"] >= w_hi) & (f["w"] > 0)
        narrow = np.isfinite(f["W"]) & (f["W"] <= w_lo) & (f["w"] > 0)
    frames = []
    if part in ("both", "wide"):
        frames.append(_wide(g, f, wide, wide_exit, touch))
    if arm == "on" and part in ("both", "narrow"):
        t = bracket(g.o, g.h, g.l, g.c, narrow, f["hi"] + 0.25 * f["w"], f["lo"] - 0.25 * f["w"], 1, 60, 359, 389, 1,
                    _nanv(n), _nanv(n), 0.75 * f["w"], 1, f["mid"], f["mid"], 0.0, _nanv(n), touch=touch)
        frames.append(to_frame(t, g.days, getattr(g, "mkt", "NQ")))
    return _cat(frames)


def i8_control(g, wide_exit, f=None, valid=None):
    f = fh_feats(g) if f is None else f
    v = (f["w"] > 0) if valid is None else valid
    return _cat([_wide(g, f, v, wide_exit)])


def i8b_trades(g, D, c, stop, target, f=None, touch=False, invert=False):
    f = fh_feats(g) if f is None else f
    n = len(g.days)
    atr = D.p["atr14"]
    with np.errstate(invalid="ignore"):
        ok = np.isfinite(atr) & (f["w"] > 0)
        cond = f["w"] <= c * atr
        valid = ok & (~cond if invert else cond)
    ls, ss = (f["lo"], f["hi"]) if stop == "opp" else (f["mid"], f["mid"])
    t = bracket(g.o, g.h, g.l, g.c, valid, f["hi"] + TICK, f["lo"] - TICK, 0, 60, 299, 389, 0, ls, ss, _nanv(n),
                3 if target == "1FH" else 0, _nanv(n), _nanv(n), 0.0, f["w"], touch=touch)
    return _cat([to_frame(t, g.days, getattr(g, "mkt", "NQ"))])


# ================================================================== idea 9: two-index noise area
def noise_sigma(g, n=14):
    dist = np.abs(g.c / g.o[:, :1] - 1.0)
    cs = np.vstack([np.zeros(dist.shape[1]), np.cumsum(dist, axis=0)])
    s = np.full(dist.shape, np.nan)
    idx = np.arange(n, len(dist))
    s[idx] = (cs[idx] - cs[idx - n]) / n
    return s


def i9_trades(gA, gB, vm, agree, exit_mode, entries, sA=None, sB=None, mkt="NQ"):
    """Trade market A (its bands) with market B's agreement; gA and gB on the same days."""
    assert (gA.days == gB.days).all()
    sA = noise_sigma(gA) if sA is None else sA
    sB = noise_sigma(gB) if sB is None else sB
    ubA = np.fmax(gA.o[:, 0], gA.prev); lbA = np.fmin(gA.o[:, 0], gA.prev)
    ubB = np.fmax(gB.o[:, 0], gB.prev); lbB = np.fmin(gB.o[:, 0], gB.prev)
    valid = np.isfinite(sA[:, 0]) & np.isfinite(sB[:, 0]) & np.isfinite(gA.prev) & np.isfinite(gB.prev)
    z = np.nan_to_num
    t = noise2(gA.o, gA.h, gA.l, gA.c, gA.vwap, z(sA), z(ubA), z(lbA), gB.c, z(sB), z(ubB), z(lbB), valid, vm,
               {"A0": 0, "A1": 1, "A2": 2}.get(agree, agree), 0 if exit_mode == "r5" else 1, entries == "first")
    return _cat([to_frame(t, gA.days, mkt)])


# ================================================================== idea 10: time-of-day expansion bar
def expansion_signals(g, width, e, include_open=False):
    n = len(g.days)
    nb = core.RTH // width
    Hb = g.h[:, :nb * width].reshape(n, nb, width).max(axis=2)
    Lb = g.l[:, :nb * width].reshape(n, nb, width).min(axis=2)
    Cb = g.c[:, width - 1::width][:, :nb]
    rng = Hb - Lb
    TR = pd.DataFrame(rng).rolling(40).median().shift(1).to_numpy()
    j0 = 0 if include_open else 60 // width - 1
    j1 = 300 // width - 1
    with np.errstate(invalid="ignore", divide="ignore"):
        pos = (Cb - Lb) / rng
        cond = (rng > 0) & (TR > 0) & (rng >= e * TR)
        lng = cond & (pos >= 0.75); sht = cond & (pos <= 0.25)
    side = np.zeros(n); ebar = np.zeros(n, np.int64); stop = np.full(n, np.nan)
    elig = np.zeros(nb, bool); elig[j0:j1 + 1] = True
    hit = (lng | sht) & elig[None, :]
    any_ = hit.any(axis=1)
    j = np.argmax(hit, axis=1)
    r = np.flatnonzero(any_)
    jj = j[r]
    side[r] = np.where(lng[r, jj], 1.0, -1.0)
    ebar[r] = width * jj + width - 1
    stop[r] = np.where(side[r] > 0, Lb[r, jj], Hb[r, jj])
    return side, ebar, stop


def i10_trades(g, D, e, exit_, trend, width, sig=None, touch=False, include_open=False):
    side, ebar, stop = expansion_signals(g, width, e, include_open) if sig is None else sig
    side = side.copy()
    if trend == "SMA50":
        sma = D.p["sma50"]
        with np.errstate(invalid="ignore"):
            okl = g.prev > sma; oks = g.prev < sma
        side = np.where((side > 0) & ~okl, 0.0, side)
        side = np.where((side < 0) & ~oks, 0.0, side)
    t = timed(g.o, g.h, g.l, g.c, np.ones(len(g.days), bool), side, ebar, False, stop, 2.0 if exit_ == "2R" else 0.0,
              389, touch)
    return _cat([to_frame(t, g.days, getattr(g, "mkt", "NQ"))])


# ================================================================== idea 11: opening drive
def open_drive_z(g):
    m5 = g.c[:, 4] - g.o[:, 0]
    with np.errstate(invalid="ignore", divide="ignore"):
        z = np.abs(m5) / prior_mean(np.abs(m5), 20)
    return z, m5


def i11_trades(g, D, Z, stop, target, atr_mult=0.10, zm=None, touch=False, below=False, ebar=5):
    z, m5 = open_drive_z(g) if zm is None else zm
    with np.errstate(invalid="ignore"):
        sel = np.isfinite(z) & ((z < Z) if below else (z >= Z))
    side = np.where(sel, np.sign(m5), 0.0)
    entry = g.o[:, ebar]
    if stop == "range":
        st = np.where(side > 0, g.l[:, :5].min(axis=1), g.h[:, :5].max(axis=1))
    else:
        st = entry - side * atr_mult * D.p["atr14"]
    valid = np.isfinite(st)
    t = timed(g.o, g.h, g.l, g.c, valid, side, np.full(len(g.days), ebar), True, np.nan_to_num(st, nan=np.nan),
              3.0 if target == "3R" else 0.0, 389, touch)
    return _cat([to_frame(t, g.days, getattr(g, "mkt", "NQ"))])


# ================================================================== idea 12: Asian range breakout (extended grid)
WINDOWS = {"tokyo": (125, 305), "asia": (0, 480), "prelondon": (510, 540)}
EXITS12 = {"16:00": core.EXT - 1, "11:30": core.RTH0 + 119}


def asia_range(e, win):
    a, b = WINDOWS[win]
    cov = e["present"][:, a:b].mean(axis=1)
    return e["h"][:, a:b].max(axis=1), e["l"][:, a:b].min(axis=1), cov


def i12_trades(e, D, win, entry, stop, target, exit_, rr=None, touch=False, mkt="NQ"):
    a, b = WINDOWS[win]
    rh, rl, cov = asia_range(e, win) if rr is None else rr
    n = len(e["days"])
    xend = EXITS12[exit_]
    valid = (cov >= 0.8) & (rh > rl)
    if stop == "far":
        smode, ls, ss, sdist = 0, rl, rh, _nanv(n)
    else:
        m = 0.5 if stop == "a05" else 1.0
        sdist = m * D.p["atr14"]
        with np.errstate(invalid="ignore"):
            valid = valid & np.isfinite(sdist) & ((rh - rl) <= sdist)
        smode, ls, ss = 1, _nanv(n), _nanv(n)
    tm = {"none": (0, 0.0), "2R": (2, 2.0), "3R": (2, 3.0)}[target]
    t = bracket(e["o"], e["h"], e["l"], e["c"], valid, rh, rl, 0, b, xend - 1, xend, smode, ls, ss,
                np.nan_to_num(sdist, nan=0.0), tm[0], _nanv(n), _nanv(n), tm[1], _nanv(n),
                confirm=5 if entry == "close5" else 0, both=True, touch=touch)
    return _cat([to_frame(t, e["days"], mkt)])


# ================================================================== idea 13: implied expected-move fade
def em_levels(g, vol_prev):
    return g.prev * np.asarray(vol_prev, float) / 100.0 / np.sqrt(252.0)


def i13_trades(g, vol_prev, k, target, gate, touch=False, mkt=None):
    n = len(g.days)
    EM = em_levels(g, vol_prev)
    pc = g.prev
    valid = np.isfinite(EM) & (EM > 0)
    if gate == "on":
        prev_em = shift1(EM)
        with np.errstate(invalid="ignore"):
            moved = np.abs(pc - shift1(pc)) > prev_em
        valid = valid & ~np.where(np.isfinite(prev_em), moved, False)
    tl, ts = (pc, pc) if target == "pc" else (pc - 0.5 * k * EM, pc + 0.5 * k * EM)
    t = bracket(g.o, g.h, g.l, g.c, valid, pc + k * EM, pc - k * EM, 1, 0, 359, 384, 0, pc - (k + 0.5) * EM,
                pc + (k + 0.5) * EM, _nanv(n), 1, tl, ts, 0.0, _nanv(n), touch=touch)
    return _cat([to_frame(t, g.days, mkt or getattr(g, "mkt", "NQ"))])


def i13_mirror(g, vol_prev, k, mkt=None):
    n = len(g.days)
    EM = em_levels(g, vol_prev)
    pc = g.prev
    valid = np.isfinite(EM) & (EM > 0)
    t = bracket(g.o, g.h, g.l, g.c, valid, pc + k * EM, pc - k * EM, 0, 0, 359, 384, 0, pc, pc, _nanv(n), 0,
                _nanv(n), _nanv(n), 0.0, _nanv(n))
    return _cat([to_frame(t, g.days, mkt or getattr(g, "mkt", "NQ"))])


def em_touch_rates(g, vol_prev, ks=(0.75, 1.0, 1.25)):
    EM = em_levels(g, vol_prev)
    pc = g.prev
    ok = np.isfinite(EM) & (EM > 0)
    hi = g.h[:, :360].max(axis=1); lo = g.l[:, :360].min(axis=1)
    out = {}
    for k in ks:
        out[f"reach_{k}"] = round(float(((hi > pc + k * EM) | (lo < pc - k * EM))[ok].mean()), 4)
    out["close_inside_1EM"] = round(float((np.abs(g.last - pc) <= EM)[ok].mean()), 4)
    return out


# ================================================================== idea 14: NQ-ES overnight-gap pair
def pair_feats(gN, gE, n=60):
    assert (gN.days == gE.days).all()
    rN, rE = pd.Series(gN.ret), pd.Series(gE.ret)
    beta = (rN.rolling(n).cov(rE) / rE.rolling(n).var()).shift(1).to_numpy()
    oN = gN.c[:, 0] / gN.prev - 1.0
    oE = gE.c[:, 0] / gE.prev - 1.0
    gg = oN - beta * oE
    s = pd.Series(gg).rolling(n).std().shift(1).to_numpy()
    with np.errstate(invalid="ignore"):
        nmes = np.maximum(1, np.round(beta * 2.0 * gN.prev / (5.0 * gE.prev)))
    return {"beta": beta, "g": gg, "s": s, "nmes": nmes}


def i14_trades(gN, gE, k, exit_, legs, f=None):
    f = pair_feats(gN, gE) if f is None else f
    n = len(gN.days)
    with np.errstate(invalid="ignore"):
        side = np.where(f["g"] > k * f["s"], -1.0, np.where(f["g"] < -k * f["s"], 1.0, 0.0))
    side = np.where(np.isfinite(f["s"]) & np.isfinite(f["beta"]), side, 0.0)
    xend = 389 if exit_ == "16:00" else 149
    ones = np.ones(n, bool); eb = np.zeros(n, np.int64); nost = _nanv(n)
    tN = timed(gN.o, gN.h, gN.l, gN.c, ones, side, eb, False, nost, 0.0, xend)
    refN = gN.c[tN["di"], 0] * core.MK["NQ"]["upt"]
    frames = []
    if legs in ("pair", "nq"):
        frames.append(to_frame(tN, gN.days, "NQ", ref=refN, tid=tN["di"]))
    if legs in ("pair", "es"):
        tE = timed(gE.o, gE.h, gE.l, gE.c, ones, -side, eb, False, nost, 0.0, xend)
        qty = f["nmes"][tE["di"]] if legs == "pair" else 1.0
        refE = gN.c[tE["di"], 0] * core.MK["NQ"]["upt"] if legs == "pair" else gE.c[tE["di"], 0] * core.MK["ES"]["upt"]
        frames.append(to_frame(tE, gE.days, "ES", qty=qty, ref=refE, tid=tE["di"]))
    frames = [x for x in frames if len(x)]
    if not frames:
        return core.empty_frame()
    return pd.concat(frames, ignore_index=True).sort_values(["day", "mkt"], kind="stable").reset_index(drop=True)
