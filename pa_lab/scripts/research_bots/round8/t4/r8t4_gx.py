"""R8-T4 gold / ASX rules (results/research_bots/round8/t4/i16..i21 DECLARATION.md), on r8t4_mk.LMkt tables.

Every minute rule returns the round-7 trades frame (r7t3_ideas.minute_trades: dE, dX, ep, xp, side, how, hold, gE, gX)
so the same report code runs on it. Daily rules use r8t4_core.hold_trades.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r8t4_core as K  # noqa: E402
import r7t3_ideas as I7  # noqa: E402

LONDON = "Europe/London"


def add_min(hhmm, mins):
    t = (hhmm // 100) * 60 + hhmm % 100 + mins
    return (t // 60) * 100 + t % 60


def span(k, i0, i1):
    """High / low of bars i0..i1 (nan where i0 < 0 or i1 < i0)."""
    hi = np.full(len(i0), np.nan); lo = np.full(len(i0), np.nan)
    for j in range(len(i0)):
        if i0[j] >= 0 and i1[j] >= i0[j]:
            hi[j] = k.h[i0[j]:i1[j] + 1].max(); lo[j] = k.l[i0[j]:i1[j] + 1].min()
    return hi, lo


def sigma_prior(x, eligible, n=20):
    """sd of x over the n prior days that are eligible and finite (the day itself never counts); nan if fewer."""
    x = np.asarray(x, float)
    ok = np.asarray(eligible, bool) & np.isfinite(x)
    idx = np.flatnonzero(ok)
    out = np.full(len(x), np.nan)
    pos = np.searchsorted(idx, np.arange(len(x)), side="left")          # eligible days strictly before d
    for d in range(len(x)):
        p = pos[d]
        if p >= n:
            out[d] = np.std(x[idx[p - n:p]], ddof=1)
    return out


# ================================================================== idea 17: central-bank overshoot fade
def fade_alldays(k, t_ref, t_ent, t_span, c, exit_kind, exit_same=None, exit_next=None, eligible=None,
                 need_window=None, min_full=0.8):
    """The fade on EVERY day of k: m = price(t_ent) / price(t_ref) - 1; trade if m != 0 and |m| >= c x sd of m over
    the 20 prior eligible days (c = 0: any non-zero move); enter AGAINST m at price(t_ent); disaster stop = the extreme
    of bars t_span..entry on the move's side +/- 0.5 x their range; exit at price(exit_same) the same day or
    price(exit_next) the next trading day (first bar at/after it if that morning starts late).
    need_window = (hh0, hh1, n_minutes): skip days with fewer than min_full x n bars in [hh0, hh1).
    Returns (trades on every qualifying day, m for every day, ok mask before the threshold)."""
    n = len(k.dn)
    d = np.arange(n)
    pR, iR = k.price_before(d, t_ref)
    pE, iE = k.price_before(d, t_ent)
    m = pE / pR - 1
    base = (iR >= 0) & (iE > iR) & np.isfinite(m)
    if need_window is not None:
        h0, h1, nm = need_window
        base &= k.count_between(d, h0, h1) >= min_full * nm
    elig = base if eligible is None else base & eligible
    sig = sigma_prior(np.where(base, m, np.nan), elig)
    thr_ok = base & (m != 0) & ((c == 0) | (np.isfinite(sig) & (np.abs(m) >= c * np.where(np.isfinite(sig), sig, 0))))
    i0 = k.at(d, t_span)
    hi, lo = span(k, i0, iE)
    rng = hi - lo
    side = -np.sign(m)
    S = np.where(side < 0, hi + 0.5 * rng, lo - 0.5 * rng)
    if exit_kind == "same":
        ix = k.before(d, exit_same)
        ok = thr_ok & (ix > iE)
    else:
        dn1 = np.minimum(d + 1, n - 1)
        ix = k.before(dn1, exit_next)
        late = k.at(dn1, exit_next, within=600)
        ix = np.where(ix > iE, ix, late)
        ok = thr_ok & (d + 1 < n) & (ix > iE) & ((k.dn[dn1] - k.dn[d]) <= 4) & ~k.hole_before[dn1]
    ok &= np.isfinite(S) & (i0 >= 0) & (i0 <= iE)
    sel = np.flatnonzero(ok)
    nanv = np.full(len(sel), np.nan)
    tr = I7.minute_trades(k, d[sel], iE[sel], pE[sel], side[sel], S[sel], nanv, ix[sel], 0)
    return tr, m, base


def gold17_versions():
    return [("G", ix, p) for ix, p in I7.grid({"E": [30, 60], "c": [0.0, 0.5], "X": ["17:00", "next03:00"]})]


def rba17_versions():
    v = [("R", ix, p) for ix, p in I7.grid({"E": [15, 30], "c": [0.0, 0.5], "X": ["16:25", "next10:15"]})]
    v += [("P", ix, p) for ix, p in I7.grid({"X": ["16:25", "next10:15"]})]         # report-only press conference
    return v


def gold17_alldays(k, prm, eligible):
    E = prm["E"]
    t_ent = add_min(1400, E)
    if prm["X"] == "17:00":
        return fade_alldays(k, 1410, t_ent, 1400, prm["c"], "same", exit_same=1700, eligible=eligible)
    return fade_alldays(k, 1410, t_ent, 1400, prm["c"], "next", exit_next=300, eligible=eligible)


def rba17_alldays(k, fam, prm, eligible):
    if fam == "P":
        ref, ent, sp_, c = 1530, 1600, 1530, 0.0
        win = (1530, 1625, 55)
    else:
        ref, ent, sp_, c = 1430, add_min(1430, prm["E"]), 1430, prm["c"]
        win = (1430, 1625, 115)
    if prm["X"] == "16:25":
        return fade_alldays(k, ref, ent, sp_, c, "same", exit_same=1625, eligible=eligible, need_window=win)
    return fade_alldays(k, ref, ent, sp_, c, "next", exit_next=1015, eligible=eligible, need_window=win)


# ================================================================== idea 20: settle-window momentum
def i20_signal(k):
    """s = price(13:00) / previous COMEX day's settle (13:29 bar close) - 1, entry index (12:59 bar), exit index
    (13:29 bar). Days need the previous day's settle bar."""
    n = len(k.dn)
    d = np.arange(n)
    p13, i13 = k.price_before(d, 1300)
    ps, iS = k.price_before(d, 1330)
    prev = np.r_[np.nan, ps[:-1]]
    s = p13 / prev - 1
    ok = (i13 >= 0) & (iS > i13) & np.isfinite(s) & (np.r_[-1, iS[:-1]] >= 0)
    return np.where(ok, s, np.nan), i13, iS


def i20_trades(k, c, sig=None):
    s, i13, iS = i20_signal(k) if sig is None else sig
    sd = sigma_prior(s, np.isfinite(s))
    ok = np.isfinite(s) & (s != 0)
    if c > 0:
        ok &= np.isfinite(sd) & (np.abs(s) >= c * np.where(np.isfinite(sd), sd, 0))
    sel = np.flatnonzero(ok)
    nanv = np.full(len(sel), np.nan)
    return I7.minute_trades(k, sel, i13[sel], k.c[i13[sel]], np.sign(s[sel]).astype(np.int64), nanv, nanv, iS[sel], 0)


# ================================================================== idea 21: short before the London fixes
def window_short(k, t0, t1, tz=LONDON, days=None, within=5):
    """Short at price(t0) and cover at price(t1), London time, on Mon-Fri gold days with both bars present."""
    d = np.arange(len(k.dn)) if days is None else np.asarray(days, np.int64)
    p0, i0 = k.price_before(d, t0, within=within, tz=tz)
    i1 = k.before(d, t1, within=within, tz=tz)
    ok = (i0 >= 0) & (i1 > i0)
    sel = np.flatnonzero(ok)
    nanv = np.full(len(sel), np.nan)
    return I7.minute_trades(k, d[sel], i0[sel], p0[sel], -np.ones(len(sel), np.int64), nanv, nanv, i1[sel], 0)


def i21_versions():
    return [("F", ix, p) for ix, p in I7.grid({"win": ["AM", "both", "PM"], "exit": ["start", "+5"]})]


I21_TIMES = {"AM": (1000, {"start": 1030, "+5": 1035}), "PM": (1430, {"start": 1500, "+5": 1505})}


def i21_trades(k, prm, starts=None):
    """starts = {"AM": hhmm, "PM": hhmm} replaces the fix windows (placebo clocks); the window length stays 30 / 35."""
    parts = []
    legs = ["AM", "PM"] if prm["win"] == "both" else [prm["win"]]
    for leg in legs:
        t0, ex = I21_TIMES[leg]
        t1 = ex[prm["exit"]]
        if starts is not None:
            ln = (t1 // 100 * 60 + t1 % 100) - (t0 // 100 * 60 + t0 % 100)
            t0 = starts[leg]; t1 = add_min(t0, ln)
        parts.append(window_short(k, t0, t1))
    tr = pd.concat(parts, ignore_index=True) if len(parts) > 1 else parts[0]
    return tr.sort_values("dE", kind="stable").reset_index(drop=True)


def placebo_starts():
    """Half-hour starts 07:00..16:00 London whose 35-minute window does not touch 10:00-10:35 or 14:30-15:05."""
    out = []
    for hh in range(7, 17):
        for mm in (0, 30):
            s = hh * 60 + mm
            if s > 16 * 60:
                continue
            e = s + 35
            if (s <= 10 * 60 + 35 and e >= 10 * 60) or (s <= 15 * 60 + 5 and e >= 14 * 60 + 30):
                continue
            out.append(hh * 100 + mm)
    return out


def placebo_pairs():
    st = placebo_starts()
    def m(x):
        return x // 100 * 60 + x % 100
    return [(a, b) for a in st for b in st if a != b and abs(m(a) - m(b)) >= 60]


# ================================================================== idea 19: gold calendar
def month_end_idx(dates):
    """Index of the last day of each calendar month in dates (sorted)."""
    ym = np.asarray(dates, "datetime64[M]")
    return np.flatnonzero(np.r_[ym[1:] != ym[:-1], True])


def i19_versions():
    v = [("a", ix, p) for ix, p in I7.grid({"hold": ["last2", "last3", "last2+first1"], "clock": ["close", "settle"]})]
    v += [("b", ix, p) for ix, p in I7.grid({"start": [-2, -1], "fest": ["all", "asian"]})]
    v += [("c", ix, p) for ix, p in I7.grid({"months": ["all", "active"]})]
    return v


def i19_plan(fam, prm, dates, festivals=None, og=None):
    """(entry day indices, side, H) on a day table with `dates`. festivals: {"all": dates, "asian": dates};
    og: (expiry dates, contract months)."""
    dates = np.asarray(dates, "datetime64[D]")
    n = len(dates)
    if fam == "a":
        last = month_end_idx(dates)
        last = last[last < n - 1] if prm["hold"] == "last2+first1" else last
        if prm["hold"] == "last2":
            return last - 2, np.ones(len(last), np.int64), 2
        if prm["hold"] == "last3":
            return last - 3, np.ones(len(last), np.int64), 3
        return last - 2, np.ones(len(last), np.int64), 3
    if fam == "b":
        f = np.asarray(festivals[prm["fest"]], "datetime64[D]")
        d0 = np.searchsorted(dates, f, side="left")
        ok = (d0 < n) & (d0 + prm["start"] >= 0)
        d0 = np.unique(d0[ok])
        H = 2 - prm["start"]
        return d0 + prm["start"], np.ones(len(d0), np.int64), H
    exp, mon = og
    if prm["months"] == "active":
        exp = exp[np.isin(mon, [2, 4, 6, 8, 10, 12])]
    ie = np.searchsorted(dates, exp, side="right") - 1               # expiry day, or the last day before it
    ok = (ie >= 5) & (exp >= dates[0]) & (exp <= dates[-1])
    ie = np.unique(ie[ok])
    return ie - 5, -np.ones(len(ie), np.int64), 5


def run19(D, fam, prm, festivals, og, a=None):
    a0, side, H = i19_plan(fam, prm, D.dates, festivals, og)
    if a is not None:
        a0 = np.asarray(a, np.int64)
        side = np.full(len(a0), side[0] if len(side) else (1 if fam != "c" else -1), np.int64)
    ok = a0 >= 0
    return K.hold_trades(D, a0[ok], side[ok], H, None)
