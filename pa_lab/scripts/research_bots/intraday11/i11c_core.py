"""i11c shared code for I10 Fed day long, I11 Turn of the month (day session) and I18 Momentum Pinball (day trade).

Declaration: results/research_bots/intraday11/DECLARATION.md (rules, sender's exact code, i11c addendum).
Grid G: every calendar trading day (half days included) x 390 New York regular-hours minutes, column 0 = 09:30.
Missing minutes are flat at the last close; `present` says which are real. `send` = minutes in the session (390 / 210).
Costs, dollars and trade frames come read-only from round 7's r7t2_core.
"""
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
for p in (LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "round7" / "t2"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402
import r7t2_core as R7  # noqa: E402

OUT = LAB / "results" / "research_bots" / "intraday11"
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/i11c")
MIN = Path("/tmp/claude-0/s/721108676186/scratchpad/r5m/USATECHIDXUSD_1m_to2025.parquet")
NY = "America/New_York"
N = 390
TICK = 0.25
BONF_N = 177
HALF = {dt.date.fromisoformat(x).toordinal() for x in (
    "2012-12-24 2013-07-03 2013-11-29 2013-12-24 2014-07-03 2014-11-28 2014-12-24 2015-11-27 2015-12-24 2016-11-25 "
    "2017-07-03 2017-11-24 2018-07-03 2018-11-23 2018-12-24 2019-07-03 2019-11-29 2019-12-24 2020-11-27 2020-12-24 "
    "2021-11-26 2022-11-25 2023-07-03 2023-11-24 2024-07-03 2024-11-29 2024-12-24 2025-07-03 2025-11-28 "
    "2025-12-24").split()}


def d(y, m, dd):
    return dt.date(y, m, dd).toordinal()


BOUNDS = [("U", d(2012, 12, 1), d(2019, 5, 1)), ("p1", d(2012, 12, 1), d(2021, 10, 1)),
          ("p2", d(2021, 10, 1), d(2024, 8, 1)), ("p3", d(2024, 8, 1), d(2026, 1, 1)),
          ("seen", d(2019, 5, 1), d(2026, 1, 1)), ("all", d(2012, 12, 1), d(2026, 1, 1))]


# ------------------------------------------------------------------ data
def calendar():
    """Trading days Dec 2012 - Dec 2025 from Yahoo ^NDX."""
    y = pd.read_csv(LAB / "data" / "yahoo" / "^NDX.csv", parse_dates=["date"])
    o = np.array([x.toordinal() for x in y["date"].dt.date])
    return np.sort(o[(o >= d(2012, 12, 1)) & (o < d(2026, 1, 1))])


def load_minutes():
    from lab.guard import unlock
    with unlock("final_test"):
        m = pd.read_parquet(MIN)
    return m[m["ts_event"] < R7.CUT]


def build(m, cal, half=HALF):
    loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(NY).dt.tz_localize(None).to_numpy()
    dayn = loc.astype("datetime64[D]")
    k = ((loc - dayn) // np.timedelta64(1, "m")).astype(np.int64) - 570
    day = dayn.astype(np.int64) + 719163
    keep = (k >= 0) & (k < N) & np.isin(day, cal)
    row, col = np.searchsorted(cal, day[keep]), k[keep]
    send = np.where(np.isin(cal, list(half)), 210, N)
    inses = col < send[row]
    row, col = row[inses], col[inses]
    a = {}
    for c in ("open", "high", "low", "close"):
        x = np.full((len(cal), N), np.nan)
        x[row, col] = m[c].to_numpy(float)[keep][inses]
        a[c] = x
    pres = np.isfinite(a["close"])
    cl = pd.Series(a["close"].ravel()).ffill().bfill().to_numpy().reshape(len(cal), N)
    o, h, l = (np.where(np.isnan(a[c]), cl, a[c]) for c in ("open", "high", "low"))
    h = np.maximum(h, np.maximum(o, cl)); l = np.minimum(l, np.minimum(o, cl))
    return finish({"cal": np.asarray(cal), "send": send, "o": o, "h": h, "l": l, "c": cl, "present": pres})


def finish(G):
    """Coverage flags and the daily features known before each day opens."""
    p, s = G["present"], G["send"]
    n = len(s)
    G["cover"] = p.sum(axis=1) / s
    last = np.where(p.any(axis=1), N - 1 - p[:, ::-1].argmax(axis=1), -1)
    G["good"] = (G["cover"] >= 0.8) & (last >= s - 15)
    G["full"] = np.array([G["cover"][i] >= 0.95 and p[i, :2].all() and p[i, s[i] - 5:s[i]].all() for i in range(n)])
    H, L, C = G["h"].max(axis=1), G["l"].min(axis=1), G["c"][np.arange(n), s - 1]
    # half days: only the session's own columns count
    for i in np.flatnonzero(s < N):
        H[i], L[i] = G["h"][i, :s[i]].max(), G["l"][i, :s[i]].min()
    # leading flat minutes before the first real one hold yesterday's price: leave them out of high and low
    for i in np.flatnonzero(G["good"] & ~p[:, 0]):
        f = p[i].argmax()
        H[i], L[i] = G["h"][i, f:s[i]].max(), G["l"][i, f:s[i]].min()
    g = np.flatnonzero(G["good"])
    day, hh, ll, cc = G["cal"][g], H[g], L[g], C[g]
    gap = np.r_[False, np.diff(day) > 5]
    pc = np.r_[np.nan, cc[:-1]]; pc[gap] = np.nan
    tr = np.fmax(hh - ll, np.fmax(np.abs(hh - pc), np.abs(ll - pc)))
    atr = R7.C6.rma(tr, 14)
    lbr = R7.C6.rsi(cc - pc, 3)
    pos = np.searchsorted(g, np.arange(n)) - 1            # last good day strictly before day i
    ok = pos >= 0
    G["atr_p"] = np.where(ok, atr[np.maximum(pos, 0)], np.nan)
    G["lbr_p"] = np.where(ok, lbr[np.maximum(pos, 0)], np.nan)
    G["days"] = day                                        # days counted in the Sharpe
    return G


def load():
    f = SCR / "G.npz"
    from lab.guard import unlock
    if f.exists():
        with unlock("final_test"):
            z = np.load(f)
            return finish({k: z[k] for k in ("cal", "send", "o", "h", "l", "c", "present")})
    G = build(load_minutes(), calendar())
    SCR.mkdir(parents=True, exist_ok=True)
    np.savez(f, **{k: G[k] for k in ("cal", "send", "o", "h", "l", "c", "present")})
    return G


# ------------------------------------------------------------------ dates
def fomc():
    """(day ordinals, has press conference) of scheduled 14:00 statements 2013-2025 (see the i11c addendum)."""
    f = pd.concat([pd.read_csv(LAB / "data" / "news" / x) for x in ("fomc_history.csv", "news_calendar.csv")])
    f = f[(f["event"] == "FOMC") & (f["release_et"] == "14:00")]
    t = pd.to_datetime(f["date"])
    t = t[(t >= "2012-12-01") & (t < "2026-01-01")].sort_values()
    o = np.array([x.toordinal() for x in t.dt.date])
    pres = ((t.dt.year >= 2019) | t.dt.month.isin([3, 6, 9, 12])).to_numpy()
    return o, pres


def month_pos(cal):
    """(from_end, from_start): 1 = last / first trading day of the month."""
    ym = np.array([dt.date.fromordinal(int(x)).year * 12 + dt.date.fromordinal(int(x)).month for x in cal])
    s = pd.Series(np.arange(len(cal))).groupby(ym)
    return (s.cumcount(ascending=False) + 1).to_numpy(), (s.cumcount() + 1).to_numpy()


# ------------------------------------------------------------------ simulators
@njit(cache=True)
def _timed(O, H, L, C, rows, ebar, xbar, at_open, sdist):
    """Long from the open of ebar to the open (at_open) or close of xbar, optional stop sdist below the fill."""
    n = len(rows)
    en = np.zeros(n); ex = np.zeros(n); xb = np.zeros(n, np.int64); hit = np.zeros(n, np.bool_)
    for j in range(n):
        i = rows[j]; e = ebar[j]; x = xbar[j]
        en[j] = O[i, e]
        st = en[j] - sdist[j]
        last = x - 1 if at_open else x
        done = False
        if not np.isnan(st):
            for b in range(e, last + 1):
                if b > e and O[i, b] <= st:
                    ex[j] = O[i, b]; done = True
                elif L[i, b] <= st:
                    ex[j] = st; done = True
                if done:
                    xb[j] = b; hit[j] = True
                    break
            if not done and at_open and O[i, x] <= st:
                hit[j] = True
        if not done:
            ex[j] = O[i, x] if at_open else C[i, x]
            xb[j] = x
    return en, ex, xb, hit


@njit(cache=True)
def _pinball(O, H, L, C, side, up, dn, lstop, sstop, start, last, xend, tv):
    """One resting stop entry a day (side +1 at up, -1 at dn), stop at a fixed level (nan = none), out at the close."""
    n = len(side)
    di = np.zeros(n, np.int64); sd = np.zeros(n); en = np.zeros(n); ex = np.zeros(n)
    eb = np.zeros(n, np.int64); xb = np.zeros(n, np.int64); rk = np.zeros(n); hit = np.zeros(n, np.bool_)
    k = 0
    for i in range(n):
        s = side[i]
        if s == 0:
            continue
        for b in range(start, last[i] + 1):
            o = O[i, b]; h = H[i, b]; lo = L[i, b]; c = C[i, b]
            if s == 1 and h >= up[i]:
                fp = max(o, up[i]); st = lstop[i]
                gapped = o >= up[i]
            elif s == -1 and lo <= dn[i]:
                fp = min(o, dn[i]); st = sstop[i]
                gapped = o <= dn[i]
            else:
                continue
            xp = np.nan; xx = b; ht = False
            if not np.isnan(st):
                touch = lo <= st if s == 1 else h >= st
                if tv and touch and not gapped:
                    hi_first = (h - o) < (o - lo)
                    fav_first = hi_first if s == 1 else not hi_first
                    if not fav_first:                       # the stop's side was visited before the entry filled
                        touch = c <= st if s == 1 else c >= st
                if touch:
                    xp = st; ht = True
                else:
                    for q in range(b + 1, xend[i] + 1):
                        oq = O[i, q]
                        if (s == 1 and oq <= st) or (s == -1 and oq >= st):
                            xp = oq; xx = q; ht = True
                            break
                        if (s == 1 and L[i, q] <= st) or (s == -1 and H[i, q] >= st):
                            xp = st; xx = q; ht = True
                            break
            if not ht:
                xx = xend[i]; xp = C[i, xx]
            di[k] = i; sd[k] = s; en[k] = fp; ex[k] = xp; eb[k] = b; xb[k] = xx; rk[k] = abs(fp - st); hit[k] = ht
            k += 1
            break
    return di[:k], sd[:k], en[:k], ex[:k], eb[:k], xb[:k], rk[:k], hit[:k]


def _frame(G, rows, side, en, ex, eb, xb, risk, hit):
    if len(rows) == 0:
        f = R7.empty_frame()
        f["hit"] = np.zeros(0, bool)
        return f
    f = R7.frame(day=G["cal"][rows], side=side, entry=en, exit=ex, ebar=eb, xbar=xb, risk=risk)
    f["hit"] = hit
    return f


def i10_ok(G, e, x):
    p = G["present"]
    return (G["send"] == N) & G["good"] & p[:, e] & p[:, x] & (p[:, e:x + 1].mean(axis=1) >= 0.95)


def i10_trades(G, rows, e=265, x=325, stop=0.5):
    """Fed day long: buy the open of minute e (265 = 13:55), sell the open of minute x (325 = 14:55)."""
    rows = np.asarray(rows, np.int64)
    if len(rows):
        rows = rows[i10_ok(G, e, x)[rows]]
        if stop:
            rows = rows[np.isfinite(G["atr_p"][rows])]
    n = len(rows)
    sdist = stop * G["atr_p"][rows] if stop else np.full(n, np.nan)
    en, ex, xb, hit = _timed(G["o"], G["h"], G["l"], G["c"], rows, np.full(n, e), np.full(n, x), True, sdist)
    return _frame(G, rows, 1, en, ex, e, xb, sdist, hit)


def i11_trades(G, rows, e=1):
    """Day-session long: buy the open of minute e (1 = 09:31), sell the session's last close."""
    rows = np.asarray(rows, np.int64)
    if len(rows):
        rows = rows[(G["full"] & G["good"])[rows]]
    n = len(rows)
    en, ex, xb, hit = _timed(G["o"], G["h"], G["l"], G["c"], rows, np.full(n, e), G["send"][rows] - 1, False,
                             np.full(n, np.nan))
    return _frame(G, rows, 1, en, ex, e, xb, np.nan, hit)


def i11_rows(G, a, b, shift=0):
    """Days of the window (last a, first b trading days), moved by `shift` trading days."""
    fe, fs = month_pos(G["cal"])
    r = np.flatnonzero((fe <= a) | (fs <= b)) + shift
    return r[(r >= 0) & (r < len(G["cal"]))]


def i18_trades(G, lo=30, hi=70, rng=60, stop=True, tv=False, side=None):
    h1, l1 = G["h"][:, :rng].max(axis=1), G["l"][:, :rng].min(axis=1)
    if side is None:
        z = G["lbr_p"]
        with np.errstate(invalid="ignore"):
            side = np.where(z < lo, 1, np.where(z > hi, -1, 0))
    side = np.where(G["full"] & G["good"], side, 0).astype(np.int64)
    nanv = np.full(len(side), np.nan)
    ls, ss = (l1 - TICK, h1 + TICK) if stop else (nanv, nanv)
    di, sd, en, ex, eb, xb, rk, hit = _pinball(G["o"], G["h"], G["l"], G["c"], side, h1 + TICK, l1 - TICK, ls, ss,
                                               rng, G["send"] - 31, G["send"] - 1, tv)
    return _frame(G, di, sd, en, ex, eb, xb, rk, hit)


# ------------------------------------------------------------------ metrics
def daily(tr, days, cost="main", extra=0.0):
    if len(tr) == 0:
        return np.zeros(len(days))
    if cost == "sender":
        t = tr.assign(cpt=2.0)
        return R7.daily(t, days, "main")
    if extra:
        t = tr.assign(cpt=tr["cpt"] + extra)
        return R7.daily(t, days, "main")
    return R7.daily(tr, days, cost)


def usd(tr, cost="main"):
    if cost == "sender":
        return R7.usd(tr.assign(cpt=2.0), "main")
    return R7.usd(tr, cost)


def sharpe(tr, days, cost="main", per="all", extra=0.0):
    a, b = {n: (s, e) for n, s, e in BOUNDS}[per]
    return lc.sharpe(daily(tr, days, cost, extra)[(days >= a) & (days < b)])


def years(a, b, days):
    a, b = max(a, days[0]), min(b, days[-1] + 1)
    return max(1e-9, (b - a) / 365.25)


def row(tr, days):
    """Sharpe, trades, $ a year and $ a trade per period at the main cost, plus the other costs."""
    r = {}
    u, dy = usd(tr), tr["day"].to_numpy()
    for p, a, b in BOUNDS:
        s = (dy >= a) & (dy < b)
        r[f"{p}_sharpe"] = round(sharpe(tr, days, "main", p), 3)
        r[f"{p}_trades"] = int(s.sum())
        r[f"{p}_usd_year"] = round(float(u[s].sum()) / years(a, b, days), 0)
        r[f"{p}_usd_trade"] = round(float(u[s].mean()), 2) if s.any() else None
        for c in ("x2", "bad", "lo", "hi", "sender"):
            r[f"{p}_{c}"] = round(sharpe(tr, days, c, p), 3)
    return r


# ------------------------------------------------------------------ slot shuffle (same minute, same calendar year)
def shuffled(G, rng):
    g = np.flatnonzero(G["good"])
    mask = np.arange(N)[None, :] < G["send"][g][:, None]
    r, c = np.nonzero(mask)
    yr = np.array([dt.date.fromordinal(int(x)).year for x in G["cal"][g]])
    slot = (yr[r] - 2012) * N + c
    f = [G[k][g][mask] for k in "ohlc"]
    idx = R7.joint_index(r, slot, 1, rng)
    out = {k: G[k] for k in ("cal", "send", "present")}
    for k, x in zip("ohlc", R7.apply_index(*f, idx, r, 1)):
        a = np.full(G["o"].shape, np.nan)
        a[g[r], c] = x
        out[k] = a
    cl = pd.Series(out["c"].ravel()).ffill().bfill().to_numpy().reshape(G["c"].shape)
    for k in "ohl":
        out[k] = np.where(np.isnan(out[k]), cl, out[k])
    out["c"] = cl
    return finish(out)


def deflated(pnl, n_tr, sd_ann):
    sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "momentum4"))
    import mom4_core as M4
    return M4.deflated_sharpe(pnl, n_tr, sd_ann)


def longest(x):
    return R7._streak(x)


def drop(x):
    eq = np.cumsum(x)
    return float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max()) if len(eq) else 0.0


def trade_order_usd(u, n=10000, seed=1):
    m = lc.trade_order_mc(u, n=n, seed=seed)
    return {k.replace("_R", "_usd"): (round(v, 0) if isinstance(v, float) else v) for k, v in m.items()}


__all__ = [k for k in dir() if not k.startswith("__")]
