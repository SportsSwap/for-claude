"""i11a rules: I16 pre-open box breakout, M01 (I16 + 09:25 agree), I17 opening bar + 09:25 agree + 200-day average,
I01 Friday opening-range breakout. Each returns a round-7 T2 trade frame (one trade a day at most).
Keyword arguments beyond the declared grid exist only for the declared report-only checks."""
import numpy as np

import i11a_core as K

C0930 = K.C0930
C0900 = C0930 - 30
CUTOFF = 5                                  # the fill must come before the last 5 minutes


def _box(g, c0, c1, need):
    p = g.present[:, c0:c1]
    ok = p.sum(1) >= need
    hi = np.where(p, g.h[:, c0:c1], -np.inf).max(1)
    lo = np.where(p, g.l[:, c0:c1], np.inf).min(1)
    return ok, hi, lo


def agree_dir(g, shift=0):
    """Direction (+1 / -1 / 0) of the 09:25-09:29 bar (+ shift minutes): last present close against first present open."""
    a = C0930 - 5 + shift
    p = g.present[:, a:a + 5]
    r = np.arange(len(g.days))
    first = p.argmax(1); last = 4 - p[:, ::-1].argmax(1)
    dr = np.sign(g.c[r, a + last] - g.o[r, a + first])
    return np.where(p.sum(1) >= 3, dr, 0).astype(np.int64)


def i16_signal(g, bar, box_shift=0, watch=0, phase=0):
    """First `bar`-minute close outside the 09:00-09:29 box: side, fill minute, stop (the other side of the box)."""
    n = len(g.days)
    ok, hi, lo = _box(g, C0900 + box_shift, C0930 + box_shift, 20)
    cl = np.arange(C0930 + watch + phase + bar - 1, K.NC, bar)          # last minute of each signal bar
    x = g.c[:, cl]
    out = np.where(x > hi[:, None], 1, np.where(x < lo[:, None], -1, 0))
    out[(cl[None, :] + 1) >= (g.end[:, None] - CUTOFF)] = 0
    out[~ok] = 0
    j = (out != 0).argmax(1)
    side = out[np.arange(n), j]
    return side, cl[j] + 1, np.where(side == 1, lo, hi)


def i16(g, bar, R, agree=False, tv=False, late=0, box_shift=0, watch=0, phase=0, agree_shift=0, info=None):
    side, eb, stop = i16_signal(g, bar, box_shift, watch, phase)
    if agree:
        side = np.where(side == agree_dir(g, agree_shift), side, 0)
    out, sk = K._timed(g.o, g.h, g.l, g.c, side, np.minimum(eb + late, K.NC - 1), stop, float(R), g.end, tv)
    if info is not None:
        info["skipped_beyond_stop"] = sk
    return K.to_frame(g, out)


def sma_side(days, close, nd, ndx, n=200):
    """+1 if the last completed day's close is above its n-day average, -1 below. Days without a lab close use ^NDX
    scaled at the nearest earlier common day (the first common day for the warm-up)."""
    nd, ndx = np.asarray(nd, np.int64), np.asarray(ndx, float)
    alld = np.union1d(nd, days)
    lab = np.full(len(alld), np.nan); lab[np.searchsorted(alld, days)] = close
    y = np.full(len(alld), np.nan); y[np.searchsorted(alld, nd)] = ndx
    ratio = lab / y
    first = np.flatnonzero(np.isfinite(ratio))[0]
    ratio[:first] = ratio[first]
    ix = np.maximum.accumulate(np.where(np.isfinite(ratio), np.arange(len(alld)), 0))
    s = np.where(np.isfinite(lab), lab, y * ratio[ix])
    cs = np.r_[0.0, np.cumsum(s)]
    p = np.searchsorted(alld, days)
    out = np.zeros(len(days), np.int64)
    good = p >= n
    avg = (cs[p[good]] - cs[p[good] - n]) / n
    out[good] = np.sign(s[p[good] - 1] - avg)
    return out


def i17_signal(g, bar, phase=0):
    a, b = C0930 + phase, C0930 + phase + bar
    side = np.sign(g.c[:, b - 1] - g.o[:, a]).astype(np.int64)
    stop = np.where(side == 1, g.l[:, a:b].min(1) - K.TICK, g.h[:, a:b].max(1) + K.TICK)
    return side, np.full(len(g.days), b), stop


def i17(g, bar, R, sma, agree=True, tv=False, late=0, phase=0, agree_shift=0):
    """R None = no target. sma = sma_side() array or None (filter off)."""
    side, eb, stop = i17_signal(g, bar, phase)
    if agree:
        side = np.where(side == agree_dir(g, agree_shift), side, 0)
    if sma is not None:
        side = np.where(side == sma, side, 0)
    out, _ = K._timed(g.o, g.h, g.l, g.c, side, eb + late, stop, np.inf if R is None else float(R), g.end, tv)
    return K.to_frame(g, out)


def dow(days):
    return (np.asarray(days) - 1) % 7                    # Monday = 0


def i01(g, rng, stopx, dow=4, tv=False, late=0):
    a, b = C0930, C0930 + rng
    hi, lo = g.h[:, a:b].max(1), g.l[:, a:b].min(1)
    w = hi - lo
    valid = w > 0
    if dow is not None:
        valid = valid & (globals()["dow"](g.days) == dow)
    last = np.minimum(900 - K.T0 - 1, g.end - CUTOFF - 1)   # live to 14:59 (12:54 on half days)
    out = K._orb(g.o, g.h, g.l, g.c, valid, hi + K.TICK, lo - K.TICK, b + late, last, stopx * w, g.end, tv)
    return K.to_frame(g, out)
