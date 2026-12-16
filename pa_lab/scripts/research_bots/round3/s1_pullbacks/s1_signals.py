"""R3-S1 entry rules of the six ideas (results/research_bots/round3/s1_pullbacks/*/DECLARATION.md).

raw_signals(idea, f, A) -> +1 / -1 / 0 per bar, from a dict of feature arrays (no filters).
Market(base_bars) builds 15m..4h bars, features and HTF bias, and returns signal tables for the simulator.
"""
import numpy as np
import pandas as pd
from numba import njit

import s1_bars as B
import s1_ind as I

TICK = 0.25
TFS = (15, 30, 45, 60, 120, 240)
HTF = {15: 60, 30: 120, 45: 240, 60: 240, 120: B.DAILY, 240: B.DAILY}
IDEAS = ("holy_grail", "dna_ema_ha", "dna_cci", "chew_50ema", "raschke_anti", "hoffman_irb")
# entry kind (0 = at the signal close, 1 = stop order), bars a stop order lives, time-stop bars
SPEC = {"holy_grail": (1, 3, 5), "dna_ema_ha": (0, 0, 10), "dna_cci": (0, 0, 10), "chew_50ema": (0, 0, 20),
        "raschke_anti": (1, 1, 4), "hoffman_irb": (1, 3, 10)}
SESS_LO, SESS_HI = 585, 960        # signal bar must end 09:45-16:00 NY with the session filter on


def _lag(x, k, fill=np.nan):
    out = np.full(len(x), fill, dtype=float)
    if k < len(x):
        out[k:] = x[:len(x) - k]
    return out


def _count_recent(cond, n):
    """Number of True values among the last n bars including this one."""
    c = np.cumsum(np.r_[0, cond.astype(np.int64)])
    i = np.arange(len(cond))
    return c[i + 1] - c[np.maximum(i + 1 - n, 0)]


@njit(cache=True)
def _first_touch(sig, adx, touch_long, touch_short):
    """Keep only the first long touch and the first short touch within each unbroken run of ADX > 30."""
    out = np.zeros(len(sig), np.int8)
    seen_l = False
    seen_s = False
    for i in range(len(sig)):
        if not adx[i] > 30.0:
            seen_l = False
            seen_s = False
            continue
        if touch_long[i]:
            if not seen_l and sig[i] == 1:
                out[i] = 1
            seen_l = True
        if touch_short[i]:
            if not seen_s and sig[i] == -1:
                out[i] = -1
            seen_s = True
    return out


def raw_signals(idea, f, A):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    with np.errstate(invalid="ignore"):
        if idea == "holy_grail":
            e = f["e20"]
            strong = f["adx"] > 30
            tl, ts = l <= e, h >= e
            lg = strong & (f["pdi"] > f["mdi"]) & tl & (_lag(l, 1) > _lag(e, 1))
            sh = strong & (f["mdi"] > f["pdi"]) & ts & (_lag(h, 1) < _lag(e, 1))
            s = lg.astype(np.int8) - sh.astype(np.int8)
            if A:
                s = _first_touch(s, np.nan_to_num(f["adx"], nan=0.0), tl, ts)
            return s.astype(np.int8)
        if idea in ("dna_ema_ha", "dna_cci"):
            e10, e30 = f["e10"], f["e30"]
            win = 1 if A else 3
            dip_l = _count_recent(l <= e10, win) > 0
            dip_s = _count_recent(h >= e10, win) > 0
            if idea == "dna_ema_ha":
                bull = f["hac"] > f["hao"]; bear = f["hac"] < f["hao"]
                trig_l = bull & ~_lag(bull, 1, 0).astype(bool)
                trig_s = bear & ~_lag(bear, 1, 0).astype(bool)
            else:
                cc = f["cci"]; cp = _lag(cc, 1)
                trig_l = (cp < -100) & (cc >= -100)
                trig_s = (cp > 100) & (cc <= 100)
            lg = (e10 > e30) & trig_l & (c > e10) & dip_l
            sh = (e10 < e30) & trig_s & (c < e10) & dip_s
        elif idea == "chew_50ema":
            e = f["e50"]
            po, pc = _lag(o, 1), _lag(c, 1)
            body, pbody = np.abs(c - o), np.abs(pc - po)
            lg = (c > o) & (pc < po) & (c >= po) & (o <= pc) & (body > pbody) & (c > e)
            sh = (c < o) & (pc > po) & (c <= po) & (o >= pc) & (body > pbody) & (c < e)
            if A:
                lg &= _count_recent(l <= e, 5) >= 2
                sh &= _count_recent(h >= e, 5) >= 2
            else:
                lg &= _count_recent(l <= e, 2) >= 1
                sh &= _count_recent(h >= e, 2) >= 1
        elif idea == "raschke_anti":
            K, D = f["K"], f["D"]
            k1, k2, d1 = _lag(K, 1), _lag(K, 2), _lag(D, 1)
            lg = (D > d1) & (k1 < k2) & (K > k1)
            sh = (D < d1) & (k1 > k2) & (K < k1)
            if A:
                lg &= k1 <= d1
                sh &= k1 >= d1
        elif idea == "hoffman_irb":
            e, rng = f["e20"], h - l
            lg = (rng > 0) & (h - np.maximum(o, c) >= 0.45 * rng)
            sh = (rng > 0) & (np.minimum(o, c) - l >= 0.45 * rng)
            if A:
                lg &= e - _lag(e, 5) >= 0.5 * f["atr"]
                sh &= _lag(e, 5) - e >= 0.5 * f["atr"]
            else:
                lg &= e > _lag(e, 1)
                sh &= e < _lag(e, 1)
        else:
            raise ValueError(idea)
    s = lg.astype(np.int8) - sh.astype(np.int8)
    return s


def apply_filters(side, bias, tod_end, htf_on, sess_on, warmup):
    s = np.asarray(side, np.int8).copy()
    if htf_on:
        s[(s * np.asarray(bias)) <= 0] = 0
    if sess_on:
        s[(np.asarray(tod_end) < SESS_LO) | (np.asarray(tod_end) > SESS_HI)] = 0
    s[:warmup] = 0
    return s


def features(tb):
    o, h, l, c = (tb[x].to_numpy(float) for x in ("o", "h", "l", "c"))
    adx, pdi, mdi = I.adx(h, l, c, 14)
    K, D = I.stoch(h, l, c, 7, 4, 10)
    hao, hac = I.heikin(o, h, l, c)
    return {"o": o, "h": h, "l": l, "c": c, "e10": I.ema(c, 10), "e20": I.ema(c, 20), "e30": I.ema(c, 30),
            "e50": I.ema(c, 50), "atr": I.atr(h, l, c, 14), "adx": adx, "pdi": pdi, "mdi": mdi, "K": K, "D": D,
            "cci": I.cci(h, l, c, 20), "hao": hao, "hac": hac}


def bias_of(htfb):
    c = htfb["c"].to_numpy(float)
    return np.sign(I.ema(c, 10) - I.ema(c, 30)).astype(np.int8)


class Market:
    """Bars, features and HTF bias for every bar size, from a base-bar frame (bars.base_bars)."""

    def __init__(self, base, tfs=TFS, tick=TICK):
        self.base = base
        self.tick = tick
        self.tf = {}
        cache = {}

        def get(t):
            if t not in cache:
                cache[t] = B.tf_bars(base, t)
            return cache[t]
        for tf in tfs:
            tb = get(tf)
            hb = get(HTF[tf])
            ix = B.htf_index(tb, hb)
            hbias = bias_of(hb)
            bias = np.where(ix >= 0, hbias[np.maximum(ix, 0)], 0).astype(np.int8)
            self.tf[tf] = {"bars": tb, "F": features(tb), "bias": bias}
        self._raw = {}

    def signals(self, idea, tf, A, htf_on, sess_on, warmup=300):
        """Signal table: side per bar, and for each signal j: side, kind, live, level, cancel, stop_bar,
        stop_swing, atr, tstop."""
        d = self.tf[tf]
        key = (idea, tf, A)
        if key not in self._raw:
            self._raw[key] = raw_signals(idea, d["F"], A)
        side = apply_filters(self._raw[key], d["bias"], d["bars"]["tod_end"].to_numpy(), htf_on, sess_on, warmup)
        F, t = d["F"], self.tick
        j = np.flatnonzero(side)
        sd = side[j].astype(np.int64)
        kind, live, tstop = SPEC[idea]
        lo10 = pd.Series(F["l"]).rolling(10, min_periods=1).min().to_numpy()
        hi10 = pd.Series(F["h"]).rolling(10, min_periods=1).max().to_numpy()
        hj, lj = F["h"][j], F["l"][j]
        return {"side": side, "j": j, "sd": sd, "kind": kind, "live": live, "tstop": tstop,
                "level": np.where(sd > 0, hj + t, lj - t), "cancel": np.where(sd > 0, lj - t, hj + t),
                "stop_bar": np.where(sd > 0, lj - t, hj + t),
                "stop_swing": np.where(sd > 0, lo10[j] - t, hi10[j] + t), "atr": F["atr"][j]}
