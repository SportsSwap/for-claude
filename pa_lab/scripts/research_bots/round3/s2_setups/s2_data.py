"""R3-S2 data: minute loading (logged unlock), session days starting 18:00 New York, 18:00-aligned bars, indicators."""
import datetime as dt
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

LAB = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB / "scripts"))
sys.path.insert(0, str(LAB / "scripts" / "two_breaks" / "round2"))
NY = "America/New_York"
LAST_DAY = dt.date(2026, 11, 6)
SCRATCH = Path("/tmp/claude-0/s/721108676186/scratchpad")
CACHES = [SCRATCH / "bota", SCRATCH / "r3s2"]


def load(sym):
    """1-minute bars (ts_event UTC, open, high, low, close) up to 6 Nov 2026, read inside the logged unlock."""
    from lab.guard import unlock
    with unlock("final_test"):
        for c in CACHES:
            f = c / f"{sym}_1m.parquet"
            if f.exists():
                m = pd.read_parquet(f)
                break
        else:
            import cache_loader
            m = cache_loader.cached_minutes(sym)[["ts_event", "open", "high", "low", "close"]]
            CACHES[-1].mkdir(parents=True, exist_ok=True)
            tmp = CACHES[-1] / f"{sym}_1m.{os.getpid()}.parquet"
            m.to_parquet(tmp)
            tmp.rename(CACHES[-1] / f"{sym}_1m.parquet")
    ts = pd.to_datetime(m["ts_event"], utc=True)
    keep = ts < pd.Timestamp("2026-11-06 22:00", tz="UTC")       # 17:00 NY on 6 Nov 2026 (session day 6 Nov)
    return m[keep].reset_index(drop=True)


def minute_arrays(m):
    """Arrays for the engine: mo/mh/ml/mc, et_mod (New York minute of day), mday (index into days), days (session-day
    ordinals; a session day starts 18:00 New York), day_last (last minute index of each day)."""
    loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(NY).dt.tz_localize(None).to_numpy()
    dayn = loc.astype("datetime64[D]")
    et_mod = ((loc - dayn) // np.timedelta64(1, "m")).astype(np.int64)
    sd = (loc + np.timedelta64(6, "h")).astype("datetime64[D]").astype(np.int64) + 719163
    days, mday = np.unique(sd, return_inverse=True)
    day_last = np.r_[np.flatnonzero(np.diff(mday)), len(mday) - 1]
    return {"mo": m["open"].to_numpy(float), "mh": m["high"].to_numpy(float), "ml": m["low"].to_numpy(float),
            "mc": m["close"].to_numpy(float), "et_mod": et_mod, "mday": mday.astype(np.int64), "days": days,
            "day_last": day_last.astype(np.int64)}


@njit(cache=True)
def _bars(mo, mh, ml, mc, key):
    n = len(mo)
    first = np.empty(n, np.int64); last = np.empty(n, np.int64)
    o = np.empty(n); h = np.empty(n); l = np.empty(n); c = np.empty(n)
    mbar = np.empty(n, np.int64)
    nb = -1
    for i in range(n):
        if i == 0 or key[i] != key[i - 1]:
            nb += 1
            first[nb] = i; o[nb] = mo[i]; h[nb] = mh[i]; l[nb] = ml[i]
        else:
            h[nb] = max(h[nb], mh[i]); l[nb] = min(l[nb], ml[i])
        c[nb] = mc[i]; last[nb] = i; mbar[i] = nb
    nb += 1
    return first[:nb], last[:nb], o[:nb], h[:nb], l[:nb], c[:nb], mbar


def bars(a, tf):
    """tf-minute bars aligned to 18:00 New York inside each session day (tf=1440: one bar per session day)."""
    smod = (a["et_mod"] - 1080) % 1440
    key = a["mday"] * 10000 + smod // tf
    first, last, o, h, l, c, mbar = _bars(a["mo"], a["mh"], a["ml"], a["mc"], key)
    bar_end = np.zeros(len(mbar), np.bool_)
    bar_end[last] = True
    return {"tf": tf, "first": first, "last": last, "o": o, "h": h, "l": l, "c": c, "mbar": mbar, "bar_end": bar_end,
            "bday": a["mday"][first]}


# ------------------------------------------------------------------ indicators (Pine-style, nan until warm)
def sma(x, n):
    return pd.Series(x).rolling(n).mean().to_numpy()


def stdev(x, n):
    return pd.Series(x).rolling(n).std(ddof=0).to_numpy()


def highest(x, n):
    return pd.Series(x).rolling(n).max().to_numpy()


def lowest(x, n):
    return pd.Series(x).rolling(n).min().to_numpy()


@njit(cache=True)
def _rma_seeded(x, n, alpha):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    s = 0.0
    for i in range(n):
        s += x[i]
    out[n - 1] = s / n
    for i in range(n, len(x)):
        out[i] = out[i - 1] + alpha * (x[i] - out[i - 1])
    return out


def ema(x, n):
    return _rma_seeded(np.asarray(x, float), n, 2.0 / (n + 1))


def true_range(h, l, c):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    tr[0] = h[0] - l[0]
    return tr


def atr(h, l, c, n=14):
    return _rma_seeded(true_range(h, l, c), n, 1.0 / n)


@njit(cache=True)
def linreg(y, n):
    """Value at the last point of the least-squares line through the last n points (Pine ta.linreg(y, n, 0))."""
    out = np.full(len(y), np.nan)
    xm = (n - 1) / 2.0
    sxx = 0.0
    for j in range(n):
        sxx += (j - xm) ** 2
    for i in range(n - 1, len(y)):
        ym = 0.0
        ok = True
        for j in range(n):
            v = y[i - n + 1 + j]
            if v != v:
                ok = False
                break
            ym += v
        if not ok:
            continue
        ym /= n
        sxy = 0.0
        for j in range(n):
            sxy += (j - xm) * (y[i - n + 1 + j] - ym)
        b = sxy / sxx
        out[i] = ym + b * (n - 1 - xm)
    return out
