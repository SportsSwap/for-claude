"""Momentum 4, tester mom4d: bars (with the ^NDX warm-up), sizing, next-open simulator, grid, pick, null helpers.

Declaration: results/research_bots/momentum4/DECLARATION.md (main text + "all 15 rules" + "mom4d" addendum).
"""
import csv
import datetime as dt
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/mom4d")
# load_minutes reads this cache: a link to the copy that was cut at 31 Dec 2025 before it was written (no 2026 rows)
os.environ.setdefault("BOTA_CACHE", str(SCR / "cache"))
for p in (LAB, LAB / "scripts", HERE, HERE.parent / "bot_a", HERE.parent / "momentum_cross"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402
import mom4d_rules as R  # noqa: E402

OUT = LAB / "results" / "research_bots" / "momentum4"
NDX = LAB / "data" / "yahoo" / "^NDX.csv"
RULES = ("M11", "M12", "M13")
SCALES = (0.5, 1.0, 2.0)
TFS = ("1D", "4h")
RT = 1.12                                  # MNQ points per round trip per contract
USD = 2.0
_d = lambda y, m, d: dt.date(y, m, d).toordinal()
PERIODS = {"p1": (_d(2012, 12, 1), _d(2021, 10, 1)), "p2": (_d(2021, 10, 1), _d(2024, 8, 1)),
           "p3": (_d(2024, 8, 1), _d(2026, 1, 1)), "all": (_d(2012, 12, 1), _d(2026, 1, 1))}


# ------------------------------------------------------------------ sizing
@njit(cache=True)
def _vol(c, span, bpy):
    """mom4_rules.ewvol (EW stdev of simple returns, floored at its 2-year 5% quantile), in one pass."""
    m = len(c)
    out = np.full(m, np.nan)
    a = 2.0 / (span + 1.0)
    W, need = int(2 * bpy), int(bpy / 2)
    srt = np.empty(W + 1)
    raw = np.full(m, np.nan)
    cnt = 0
    mu = var = 0.0
    sw = 1.0
    for t in range(1, m):
        x = c[t] / c[t - 1] - 1.0
        if t == 1:
            mu, var, sw = x, 0.0, 1.0
        else:
            dl = x - mu
            var = (1 - a) * (var + a * dl * dl)
            mu += a * dl
            sw = (1 - a) ** 2 * sw + a * a
        if t < span or sw >= 1.0:
            continue
        v = math.sqrt(var / (1 - sw)) * math.sqrt(bpy)
        raw[t] = v
        i = np.searchsorted(srt[:cnt], v)
        srt[i + 1:cnt + 1] = srt[i:cnt].copy()
        srt[i] = v
        cnt += 1
        if cnt > W:
            i = np.searchsorted(srt[:cnt], raw[t - W])
            srt[i:cnt - 1] = srt[i + 1:cnt].copy()
            cnt -= 1
        out[t] = v
        if cnt >= need:
            q = 0.05 * (cnt - 1)
            j = int(q)
            f = srt[j] + (q - j) * (srt[min(j + 1, cnt - 1)] - srt[j])
            out[t] = max(v, f)
    return out


def vol(c, bpd):
    return _vol(np.ascontiguousarray(c, float), 35 * bpd, 252.0 * bpd)


def exposure(w, v, ls, target=0.20, cap=2.0):
    with np.errstate(invalid="ignore", divide="ignore"):
        e = np.clip(np.asarray(w, float) * target / v, -cap, cap)
    e = np.nan_to_num(e)
    return e if ls else np.maximum(e, 0.0) + 0.0


def contracts(e, B=1):
    e = np.nan_to_num(np.asarray(e, float)) * B
    return (np.sign(e) * np.floor(np.abs(e) + 0.5)).astype(np.int64)


# ------------------------------------------------------------------ simulator
@njit(cache=True)
def _sim(o, c, tgt, gapn, start):
    n = len(c)
    held = np.zeros(n, np.int64)
    pnl, turn = np.zeros(n), np.zeros(n)
    sides = np.zeros(n, np.int64)
    p = 0
    skip = True                               # no fill on the first scored bar, nor on the first bar after a hole
    for t in range(start, n):
        q = 0 if skip else tgt[t - 1]
        skip = False
        if t > start:
            pnl[t] += p * (o[t] - c[t - 1])
        k = abs(q - p)
        sides[t] += k
        turn[t] += k * o[t]
        p = q
        pnl[t] += p * (c[t] - o[t])
        held[t] = p
        if gapn[t] or t == n - 1:
            sides[t] += abs(p)
            turn[t] += abs(p) * c[t]
            p = 0
            skip = True
    return held, pnl, sides, turn


def simulate(o, c, tgt, gapn, start):
    """tgt[t] = contracts wanted, decided at the close of bar t, filled at the open of bar t+1. Everything is closed
    at the close of a bar before a data hole (gapn) and at the last bar. pnl in points (mark to market)."""
    f = lambda x: np.ascontiguousarray(x, float)
    h, p, s, u = _sim(f(o), f(c), np.ascontiguousarray(tgt, np.int64), np.ascontiguousarray(gapn, np.bool_), int(start))
    return {"held": h, "pnl": p, "sides": s, "turn": u}


def net(r, rt=RT, pct=None):
    """Net points per bar: every contract bought or sold pays half a round trip (points, or pct of its fill price)."""
    return r["pnl"] - (r["turn"] * pct / 2 if pct is not None else r["sides"] * rt / 2)


def episodes(r, x):
    """Flat -> held -> flat stretches (a flip starts a new one). net = the bars' net points; the exit cost and move
    on the exit bar belong to the episode that ends there (a flip bar goes to the old one)."""
    h = r["held"]
    rows, cur = [], None
    for t in range(len(h)):
        s = int(np.sign(h[t]))
        if cur is not None and s != cur["side"]:
            cur["net"] += x[t]; cur["end"] = t
            rows.append(cur); cur = None
            if s != 0:
                cur = {"side": s, "start": t, "end": t, "net": 0.0}
        elif cur is not None:
            cur["net"] += x[t]; cur["end"] = t
        elif s != 0:
            cur = {"side": s, "start": t, "end": t, "net": x[t]}
        if cur is not None and t + 1 < len(h) and h[t + 1] == 0 and r["pnl"][t + 1] == 0 and r["sides"][t + 1] == 0:
            rows.append(cur); cur = None               # closed at this bar's own close (hole)
    if cur is not None:
        rows.append(cur)
    return pd.DataFrame(rows, columns=["side", "start", "end", "net"])


# ------------------------------------------------------------------ versions, pick
def vname(v):
    return f"{v['rule']}_{v['tf']}_x{v['scale']:g}_{'LS' if v['ls'] else 'L'}"


def versions(rules=RULES):
    out = []
    for rule in rules:
        for tf in TFS:
            for ls in ((False,) if rule == "M12" else (False, True)):
                for s in SCALES:
                    v = {"rule": rule, "tf": tf, "scale": s, "ls": ls}
                    out.append({**v, "name": vname(v)})
    return out


def target_exposure(B, v, **kw):
    w = R.weight(v["rule"], B["h"], B["l"], B["c"], v["scale"], v["ls"], **kw)
    if "vol" not in B:
        B["vol"] = vol(B["c"], B["bpd"])
    return exposure(w, B["vol"], v["ls"])


def run(B, v, size=1, **kw):
    e = target_exposure(B, v, **kw)
    r = simulate(B["o"], B["c"], contracts(e, size), B["gapn"], B["start"])
    r["expo"] = e
    return r


def robust_pick(rows):
    """Own p1 Sharpe averaged with the one-step scale neighbours (same bar size and direction)."""
    sc = {}
    for key in {(r["tf"], r["ls"]) for r in rows}:
        g = {(SCALES.index(r["scale"]),): r for r in rows if (r["tf"], r["ls"]) == key}
        rb = lc.robust({i: r["sh_p1"] for i, r in g.items()})
        for i, r in g.items():
            sc[r["name"]] = rb[i]
    ok = [r for r in rows if r["n_p1"] >= 30] or rows
    return max(ok, key=lambda r: (round(sc[r["name"]], 12), r["sh_p1"])), sc


# ------------------------------------------------------------------ data
def read_ndx(last=dt.date(2025, 12, 31)):
    """Yahoo ^NDX daily bars, read line by line, stopping at the first line after `last` (2026 never parsed)."""
    rows = []
    with open(NDX) as f:
        rd = csv.reader(f)
        next(rd)
        for x in rd:
            d = dt.date.fromisoformat(x[0])
            if d > last:
                break
            if all(x[1:5]):
                rows.append((d.toordinal(), *map(float, x[1:5])))
    y = pd.DataFrame(rows, columns=["day", "o", "h", "l", "c"])
    y["h"] = y[["o", "h", "c"]].max(axis=1); y["l"] = y[["o", "l", "c"]].min(axis=1)
    return y


def load_bars():
    """{"1D": bars with the ^NDX warm-up (start = first NQ bar), "4h": bars without}; 18:00 New York days."""
    import common as A
    import momx_data as D
    m = A.load_minutes("USATECHIDXUSD")
    m = m[pd.to_datetime(m["ts_event"], utc=True) < D.CUT].reset_index(drop=True)
    G = D.build_all(m)
    out = {"days": G["days"], "G": G}
    T = G[D.DAY_MIN]
    y = read_ndx(dt.date(2012, 12, 31))
    d0 = int(T["day"][0])
    at = y[y.day == d0]
    if len(at) != 1:
        raise ValueError("first NQ day not in Yahoo")
    k = T["c"][0] / float(at.c.iloc[0])                         # one constant: levels meet on the splice day
    w = y[y.day < d0]
    n = len(w)
    out["1D"] = {x: np.r_[w[x].to_numpy() * k, T[x]] for x in "ohlc"}
    out["1D"].update(day=np.r_[w.day.to_numpy(np.int64), T["day"]], start=n, bpd=1, gapn=np.r_[np.zeros(n, bool), T["gapn"]],
                     t=np.r_[np.zeros(n, np.int64), T["t_close"]], key=np.r_[np.zeros(n, np.int64), T["day"]])
    Q = G[240]
    out["4h"] = {x: Q[x] for x in "ohlc"}
    out["4h"].update(day=Q["day"], start=0, bpd=6, gapn=Q["gapn"], t=Q["t_close"], slot=Q["slot"])
    yr = lambda d: np.array([dt.date.fromordinal(int(x)).year for x in d])
    out["1D"]["key"] = yr(out["1D"]["day"])
    out["4h"]["key"] = yr(Q["day"]) * 10 + Q["slot"]
    return out


def daily(B, x, days, pct=True):
    """Per-bar net points -> per day of `days`: % of the previous bar's close (pct) or points."""
    if pct:
        x = x / np.r_[B["c"][0], B["c"][:-1]] * 100.0
    s = B["start"]
    return np.bincount(np.searchsorted(days, B["day"][s:]), weights=x[s:], minlength=len(days))


def mask(days, p):
    s, e = PERIODS[p]
    return (days >= s) & (days < e)


# ------------------------------------------------------------------ nulls
def shuffle(o, h, l, c, key, gapn, start, rng):
    """Bars from `start`: each bar's moves (gap from the last close, high / low / close against its open) are kept
    together and permuted within `key`; the first bar and the bar after a hole keep their own moves."""
    g = np.r_[0.0, np.log(o[1:] / c[:-1])]
    hh, ll, cc = np.log(h / o), np.log(l / o), np.log(c / o)
    n = len(c)
    fixed = np.r_[False, np.asarray(gapn, bool)[:-1]]
    fixed[:max(start, 1)] = True
    free = np.flatnonzero(~fixed)
    kf = np.asarray(key)[free]
    a = free[np.argsort(kf, kind="stable")]
    b = free[np.lexsort((rng.random(len(free)), kf))]
    ix = np.arange(n)
    ix[a] = b
    s = max(start, 1)
    lc_ = np.log(c[s - 1]) + np.cumsum(g[ix[s:]] + cc[ix[s:]])
    lo_ = lc_ - cc[ix[s:]]
    o2, h2, l2, c2 = o.copy(), h.copy(), l.copy(), c.copy()
    o2[s:], c2[s:] = np.exp(lo_), np.exp(lc_)
    h2[s:], l2[s:] = np.exp(lo_ + hh[ix[s:]]), np.exp(lo_ + ll[ix[s:]])
    return o2, h2, l2, c2
