"""Independent rebuild of M01 (as sent) and I17 (no 200-day average). Written before opening any i11a_* file.

Grid: one row per trading day, one column per New York minute 08:00-15:59 (column 90 = 09:30), NaN where missing.
Bars are start-stamped: column 90 covers 09:30:00-09:30:59. Nothing after 31 Dec 2025 is loaded.
"""
import datetime as dt
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[4]
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/i11v")
for p in (LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "round5" / "mnq"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
O0 = 90          # column of 09:30
NC = 480         # 08:00 .. 15:59
TICK = 0.25
COST = 1.12
o_ = lambda y, m, d: dt.date(y, m, d).toordinal()
PER = {"U": (o_(2012, 12, 1), o_(2019, 5, 1)), "seen": (o_(2019, 5, 1), o_(2026, 1, 1)),
       "p1": (o_(2012, 12, 1), o_(2021, 10, 1)), "p2": (o_(2021, 10, 1), o_(2024, 8, 1)),
       "p3": (o_(2024, 8, 1), o_(2026, 1, 1)), "all": (o_(2012, 12, 1), o_(2026, 1, 1))}


def is_half(d):
    if d.month == 7 and d.day == 3 or d.month == 12 and d.day == 24:
        return True
    return d.month == 11 and d.weekday() == 4 and 23 <= d.day <= 29


def make_grid(m, trading_days):
    """m: ts_event (UTC), open, high, low, close. trading_days: set of date ordinals the exchange was open."""
    loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).to_numpy()
    d0 = loc.astype("datetime64[D]")
    col = ((loc - d0) // np.timedelta64(1, "m")).astype(int) - 480
    day = d0.astype(np.int64) + 719163
    ok = (col >= 0) & (col < NC) & np.isin(day, np.fromiter(trading_days, np.int64))
    day, col = day[ok], col[ok]
    days = np.unique(day)
    row = np.searchsorted(days, day)
    g = {}
    for k in ("open", "high", "low", "close"):
        a = np.full((len(days), NC), np.nan)
        a[row, col] = m[k].to_numpy(float)[ok]
        g[k[0]] = a
    end = np.array([O0 + (210 if is_half(dt.date.fromordinal(int(d))) else 390) for d in days])
    keep = []
    for i, e in enumerate(end):
        p = np.isfinite(g["o"][i, O0:e])
        keep.append(p[0] and p[-1] and p.sum() >= (370 if e == NC else 199))
        g_e = e
        for k in "ohlc":
            g[k][i, g_e:] = np.nan
    keep = np.array(keep)
    out = {k: v[keep] for k, v in g.items()}
    out["days"], out["end"] = days[keep], end[keep]
    out["dropped"] = days[~keep]
    return out


def load_grid():
    f = SCR / "grid.npz"
    from lab.guard import unlock
    if f.exists():
        with unlock("final_test"):
            z = np.load(f)
            return {k: z[k] for k in z.files}
    import r5m_data
    m = r5m_data.load_minutes("USATECHIDXUSD")          # logged unlock inside; already cut at 31 Dec 2025
    assert m["ts_event"].max() < pd.Timestamp("2026-01-01 05:00", tz="UTC")
    y = pd.read_csv(LAB / "data" / "yahoo" / "^NDX.csv", usecols=["date"])["date"].str[:10]
    td = {dt.date.fromisoformat(s).toordinal() for s in y if "2012-12-01" <= s <= "2025-12-31"}
    g = make_grid(m, td)
    SCR.mkdir(parents=True, exist_ok=True)
    np.savez(f, **g)
    return g


def bar(g, i, a, b):
    """open, high, low, close, count of the minutes [a, b) that exist, or None."""
    o = g["o"][i, a:b]
    ix = np.flatnonzero(np.isfinite(o))
    if len(ix) == 0:
        return None
    return (o[ix[0]], np.nanmax(g["h"][i, a:b]), np.nanmin(g["l"][i, a:b]), g["c"][i, a + ix[-1]], len(ix))


def first_min(g, i, a):
    ix = np.flatnonzero(np.isfinite(g["o"][i, a:g["end"][i]]))
    return a + ix[0] if len(ix) else None


def run_trade(g, i, e, side, fill, stop, tgt, mode):
    """Walk the minutes from e (filled at its open) and return (exit price, exit column, why)."""
    E = g["end"][i]
    o, h, l, c = (g[k][i, e:E] for k in "ohlc")
    if side > 0:
        sh = l <= stop
        th = (h > tgt) if mode == "strict" else (h >= tgt)
    else:
        sh = h >= stop
        th = (l < tgt) if mode == "strict" else (l <= tgt)
    hit = np.flatnonzero(sh | th)
    if len(hit) == 0:
        k = np.flatnonzero(np.isfinite(c))[-1]
        return c[k], e + k, "close"
    k = hit[0]
    op = o[k]
    if sh[k] and side * (op - stop) <= 0:
        return op, e + k, "stop"                               # gapped through (or opened on it)
    if mode == "tv" and th[k] and side * (op - tgt) >= 0:
        return op, e + k, "target"
    if sh[k] and th[k]:
        if mode == "strict":
            return stop, e + k, "stop"
        up_first = (h[k] - op) < (op - l[k])                   # open nearer the high: O-H-L-C
        return (tgt, e + k, "target") if up_first == (side > 0) else (stop, e + k, "stop")
    return (stop, e + k, "stop") if sh[k] else (tgt, e + k, "target")


def _add(tr, g, i, e, side, stop, R, mode, late):
    e = first_min(g, i, e + late)
    if e is None or e >= g["end"][i] - 5:
        return "late"
    fill = g["o"][i, e]
    risk = side * (fill - stop)
    if risk <= 0:
        return "beyond"
    x, xk, why = run_trade(g, i, e, side, fill, stop, fill + side * R * risk, mode)
    tr.append((g["days"][i], i, side, fill, x, e, xk, risk, why))
    return None


COLS = ["day", "i", "side", "entry", "exit", "ecol", "xcol", "risk", "why"]


def m01(g, mode="strict", R=3.0, tf=5, filt=True, box=(60, 90), late=0, shift=0, rows=None):
    """Box 09:00-09:29; first 5-minute close outside; needs the 09:25-09:29 bar to point the same way."""
    tr, skip = [], {"box": 0, "disagree": 0, "never": 0, "late": 0, "beyond": 0, "no925": 0}
    for i in (range(len(g["days"])) if rows is None else rows):
        b = bar(g, i, *box)
        if b is None or b[4] < 20:
            skip["box"] += 1; continue
        f = bar(g, i, 85, 90)
        if filt and (f is None or f[4] < 3):
            skip["no925"] += 1; continue
        a, done = O0 + shift, False
        while a + tf < g["end"][i] - 5:
            s = bar(g, i, a, a + tf)
            a += tf
            if s is None or b[2] <= s[3] <= b[1]:
                continue
            done = True
            side = 1 if s[3] > b[1] else -1
            if filt and np.sign(f[3] - f[0]) != side:
                skip["disagree"] += 1; break
            r = _add(tr, g, i, a, side, b[2] if side > 0 else b[1], R, mode, late)
            if r: skip[r] += 1
            break
        if not done:
            skip["never"] += 1
    return pd.DataFrame(tr, columns=COLS), skip


def i17(g, mode="strict", R=10.0, tf=5, filt=True, late=0, shift=0, rows=None):
    """First bar's direction from 09:30(+shift), agreeing with 09:25-09:29; stop 1 tick beyond that bar."""
    tr, skip = [], {"no925": 0, "doji": 0, "disagree": 0, "late": 0, "beyond": 0}
    for i in (range(len(g["days"])) if rows is None else rows):
        f = bar(g, i, 85, 90)
        s = bar(g, i, O0 + shift, O0 + shift + tf)
        if f is None or f[4] < 3 or s is None:
            skip["no925"] += 1; continue
        side = int(np.sign(s[3] - s[0]))
        if side == 0:
            skip["doji"] += 1; continue
        if filt and np.sign(f[3] - f[0]) != side:
            skip["disagree"] += 1; continue
        stop = s[2] - TICK if side > 0 else s[1] + TICK
        r = _add(tr, g, i, O0 + shift + tf, side, stop, R, mode, late)
        if r: skip[r] += 1
    return pd.DataFrame(tr, columns=COLS), skip


def pts(tr, cost=COST, xticks=0):
    """Points after costs; xticks = extra ticks a side on market and stop orders (targets are limits: entry only)."""
    p = tr.side * (tr.exit - tr.entry) - cost
    return (p - xticks * TICK * (1 + (tr.why != "target"))).to_numpy(float)


def daily(g, tr, p, unit="pct"):
    out = np.zeros(len(g["days"]))
    v = {"pct": p / tr.entry.to_numpy() * 100, "usd": p * 2.0}[unit]
    out[tr.i.to_numpy()] += v
    return out


def sharpe(x):
    s = x.std(ddof=1)
    return x.mean() / s * math.sqrt(252) if len(x) > 2 and s > 0 else 0.0


def summary(g, tr, p=None):
    p = pts(tr) if p is None else p
    D, d = daily(g, tr, p), g["days"]
    rows = {}
    for k, (a, b) in PER.items():
        m = (d >= a) & (d < b); t = (tr.day >= a) & (tr.day < b)
        t = t.to_numpy()
        r = p[t] / tr.risk.to_numpy()[t]
        yrs = m.sum() / 252
        rows[k] = dict(days=int(m.sum()), n=int(t.sum()), sharpe=sharpe(D[m]), usd_yr=2 * p[t].sum() / yrs,
                       bp=(p[t] / tr.entry.to_numpy()[t]).mean() * 1e4 if t.any() else np.nan,
                       R=r.mean() if t.any() else np.nan, win=(p[t] > 0).mean() if t.any() else np.nan)
    return pd.DataFrame(rows).T
