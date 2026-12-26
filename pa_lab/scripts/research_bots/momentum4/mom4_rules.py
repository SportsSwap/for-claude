"""The research thread's own Python for M04, M07, M02 and M06, USED AS GIVEN (copied unchanged from the user's
research-thread chat, 2026-12-26; declaration results/research_bots/momentum4/DECLARATION.md).

Only `bars_per_year` is added (the thread used it but did not send it): 252 daily bars a year, unless the caller
passes bpy (the 4h versions pass 252 x 6). Inputs are DataFrames with a Close column, one row per completed bar.
Every rolling / ewm / expanding call below uses only rows up to the current one (tested in tests/test_mom4_rules.py).
"""
import math

import numpy as np
import pandas as pd


def bars_per_year(df):
    return 252.0


def ewvol(df, span=35, bpy=None):
    bpy = bpy or bars_per_year(df)
    r = df.Close.pct_change()
    v = r.ewm(span=span, adjust=False, min_periods=span).std() * math.sqrt(bpy)
    floor = v.rolling(int(2 * bpy), min_periods=int(bpy / 2)).quantile(0.05)
    return np.maximum(v, floor.fillna(v))
def forecast_to_exposure(df, forecast, vol, target_vol=0.20, cap=2.0):
    return ((forecast / 10.0) * target_vol / vol).clip(-cap, cap).fillna(0.0)
def direction_to_exposure(df, direction, vol, target_vol=0.20, cap=2.0):
    return (direction * target_vol / vol).clip(-cap, cap).fillna(0.0)
def scale_forecast(raw, target=10.0, min_bars=252, fallback=None):
    m = raw.abs().expanding(min_periods=20).mean()
    sc = target / m
    if fallback is not None:
        cnt = raw.notna().cumsum()
        sc = sc.where(cnt >= min_bars, fallback)
    return (raw * sc).clip(-20, 20)
def dynamic_speed_weight(df, slow=252, fast=21, a_co=0.10, a_re=0.60):
    S = np.sign(df.Close / df.Close.shift(slow) - 1)
    F = np.sign(df.Close / df.Close.shift(fast) - 1)
    w = pd.Series(np.nan, index=df.index)
    agree = S == F
    w[agree] = S[agree]
    w[(S > 0) & (F < 0)] = (1 - a_co) * 1 + a_co * -1
    w[(S < 0) & (F > 0)] = (1 - a_re) * -1 + a_re * 1
    return w.fillna(0.0)
def ahl_forecast(df, pairs=((8, 24), (16, 48), (32, 96))):
    us = []
    for s, l in pairs:
        x = df.Close.ewm(alpha=1/s, adjust=False).mean() - df.Close.ewm(alpha=1/l, adjust=False).mean()
        y = x / df.Close.rolling(63).std()
        z = y / y.rolling(252, min_periods=126).std()
        us.append(z * np.exp(-z**2 / 4) / 0.89)
    return (20 * pd.concat(us, axis=1).mean(axis=1)).clip(-20, 20)
def breakout_forecast(df, lookbacks=(20, 40, 80, 160, 320)):
    fs = []
    for n in lookbacks:
        hi = df.Close.rolling(n, min_periods=n).max()
        lo = df.Close.rolling(n, min_periods=n).min()
        raw = 40.0 * (df.Close - (hi + lo) / 2) / (hi - lo).replace(0, np.nan)
        sm = raw.ewm(span=max(n // 4, 1), adjust=False).mean()
        fs.append(scale_forecast(sm, fallback=0.82))
    return (pd.concat(fs, axis=1).mean(axis=1) * 1.19).clip(-20, 20)
def cubic_forecast(df, horizons=(16, 32, 64, 128, 256), phi_c=1.78):
    r = np.log(df.Close / df.Close.shift()).fillna(0)
    sd = r.rolling(252, min_periods=60).std()
    Rv = (r / sd).fillna(0).clip(-6, 6).values
    fs = []
    for T in horizons:
        a = math.exp(-2 / T); Mt = math.sqrt(1 - math.exp(-4 / T))
        Nt = (1 - math.exp(-4 / T)) ** 2 / math.sqrt(1 - math.exp(-8 / T))
        psi = phi = 0.0; out = np.zeros(len(Rv))
        for i, x in enumerate(Rv):
            psi = a * psi + Mt * x
            phi = a * phi + (Nt / Mt) * psi
            out[i] = phi
        p = np.clip(out, -2.5, 2.5)
        f = np.where(np.abs(p) > phi_c, 0.0, p - p**3 / phi_c**2)
        fs.append(pd.Series(f, index=df.index))
    raw = pd.concat(fs, axis=1).mean(axis=1)
    raw[sd.isna()] = np.nan
    return scale_forecast(raw)
