"""R4-C signals for ideas 8-13 (DECLARATION.md), all known at a bar's close.

signals(idea, bars, vol_filter=True, vwap_days=7, hours=4) -> dict of bool arrays el / es (enter long / short at this
close) and xl / xs (signal exit of a long / short at this close), plus atr (ATR14) - one value per bar.
"""
import numpy as np
import pandas as pd

import r4c_ind as I

IDEAS = (8, 9, 10, 11, 12, 13)
NAMES = {8: "Vortex+MACD", 9: "BB squeeze", 10: "RSI vs its EMA9", 11: "Rolling VWAP+MACD", 12: "EMA 34/55/200",
         13: "3 green candles"}
VIDEO_TF = {8: 4, 9: 8, 10: 4, 11: 4, 12: 4, 13: 8}
LONG_SHORT = {11, 12}
WARMUP = 200


def ema_valid(x, n):
    """EMA that starts at the first non-NaN value (NaN before)."""
    x = np.asarray(x, float)
    out = np.full(len(x), np.nan)
    ok = np.flatnonzero(~np.isnan(x))
    if len(ok):
        out[ok[0]:] = I.ema(x[ok[0]:].copy(), n)
    return out


def _prev(x):
    return I.shift(np.asarray(x, float), 1)


def _prevb(x):
    x = np.asarray(x, bool)
    return np.r_[False, x[:-1]]


def signals(idea, bars, vol_filter=True, vwap_days=7, hours=4):
    o, h, l, c, v = (np.asarray(bars[k], float) for k in ("o", "h", "l", "c", "v"))
    n = len(c)
    e200 = I.ema(c, 200)
    atr = I.atr(h, l, c, 14)
    volok = (v > I.sma(v, 20)) if vol_filter else np.ones(n, bool)
    no = np.zeros(n, bool)
    el, es, xl, xs = no.copy(), no.copy(), no.copy(), no.copy()
    if idea == 8:
        vip, vim = I.vortex(h, l, c, 14)
        m, s, _ = I.macd(c)
        trig = I.within(I.cross_up(vip, vim) | I.cross_up(m, s), 3)
        el = (c > e200) & (vip > vim) & trig & volok
        bear = vim > vip
        xl = (bear & _prevb(bear)) | (c < e200)
    elif idea == 9:
        mid, up, lo = I.bbands(c, 20, 2.0)
        w = (up - lo) / mid
        q25 = pd.Series(w).rolling(50, min_periods=50).quantile(0.25).to_numpy()
        sq = w <= q25
        el = (c > e200) & I.within(sq, 15) & (c > up) & (I.roc(c, 10) > 4.0)
        xl = c < mid
    elif idea == 10:
        r = I.rsi(c, 14)
        re = ema_valid(r, 9)
        a = I.cross_up(r, re) & (re > 50)
        hi_before = I.within(_prevb(r > 56), 10)
        b = hi_before & (r >= 44) & (r <= 55) & (_prev(r) > 55)
        el = (c > e200) & (a | b)
        xl = I.ema(c, 20) < I.ema(c, 50)
    elif idea == 11:
        nb = int(round(vwap_days * 24 / hours))
        vw = I.rolling_vwap(h, l, c, v, nb)
        m, s, hist = I.macd(c)
        r = I.rsi(c, 14)
        rising = hist > _prev(hist)
        falling = hist < _prev(hist)
        el = I.cross_up(c, vw) & I.within(I.cross_up(m, s), 5) & rising & (r > 50) & volok & (c > e200)
        es = I.cross_up(vw, c) & I.within(I.cross_up(s, m), 5) & falling & (r < 50) & volok & (c < e200)
        below, above = c < vw, c > vw
        xl = below & _prevb(below)
        xs = above & _prevb(above)
    elif idea == 12:
        e34, e55 = I.ema(c, 34), I.ema(c, 55)
        el = I.cross_up(e34, e55) & (c > e55) & (c > e200)
        es = I.cross_up(e55, e34) & (c < e55) & (c < e200)
        xl = e34 < e55
        xs = e34 > e55
    elif idea == 13:
        g = c > o
        three = g & _prevb(g) & _prevb(_prevb(g))
        el = three & (c > e200) & (e200 > _prev(e200))
        xl = I.rvgi(o, h, l, c, 10) < 0
    else:
        raise ValueError(idea)
    el = np.asarray(el, bool).copy(); es = np.asarray(es, bool).copy()
    el[:WARMUP] = False; es[:WARMUP] = False
    bad = np.isnan(atr)
    el[bad] = False; es[bad] = False
    return {"el": el, "es": es, "xl": np.asarray(xl, bool), "xs": np.asarray(xs, bool), "atr": atr}


def macd_baseline(bars, slow=144, long_short=False):
    """MACD(12, slow, 9): long while MACD > signal (short while below if long_short). Returns el/es/xl/xs/atr."""
    c = np.asarray(bars["c"], float)
    m, s, _ = I.macd(c, 12, slow, 9)
    up = m > s
    el = up.copy(); el[:WARMUP] = False
    es = (~up) if long_short else np.zeros(len(c), bool)
    es = es.copy(); es[:WARMUP] = False
    atr = I.atr(np.asarray(bars["h"], float), np.asarray(bars["l"], float), c, 14)
    return {"el": el, "es": es, "xl": ~up, "xs": up.copy(), "atr": atr}
