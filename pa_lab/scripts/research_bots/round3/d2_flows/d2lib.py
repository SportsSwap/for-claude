"""R3-D2 shared engine (results/research_bots/round3/d2_flows/COMMON_RULES.md).

Daily bars (Yahoo, or 16:00-to-16:00 New York bars built from Dukascopy minutes), the NYSE calendar, planned trades ->
merged trades -> exits (daily-bar or minute engine) -> mark-to-market daily pnl in %, costs, summaries, robust pick.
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
LAB = HERE.parents[3]
for p in (LAB, LAB / "scripts", LAB / "scripts" / "two_breaks" / "round2", LAB / "scripts" / "paper_strategies"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round3" / "d2_flows"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
YAHOO = LAB / "data" / "yahoo"
CACHE = Path(os.environ.get("D2_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/d2/cache"))
NY = "America/New_York"
LAST_DAY = np.datetime64("2026-11-06")
GATE_END = "2012-11-30"
TICK = 0.25
MARKETS = {"NQ": ("USATECHIDXUSD", 1.12, 2.0), "ES": ("USA500IDXUSD", 0.75, 5.0)}   # symbol, pts a round trip, $/pt
P2_START = np.datetime64("2021-10-01")
PERIODS = [("p1", np.datetime64("2012-12-01"), np.datetime64("2021-10-01")),
           ("p2", np.datetime64("2021-10-01"), np.datetime64("2024-08-01")),
           ("p3", np.datetime64("2024-08-01"), np.datetime64("2026-11-07"))]
NAN = float("nan")


# ------------------------------------------------------------------ NYSE calendar (known in advance)
SPECIAL_CLOSED = ["1994-04-27", "2001-09-11", "2001-09-12", "2001-09-13", "2001-09-14", "2004-06-11", "2007-01-02",
                  "2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09"]


def _observed(d):
    """Saturday holiday -> Friday, Sunday -> Monday (NYSE does not move a Saturday New Year to the Friday before)."""
    if d.weekday() == 5:
        return None if (d.month == 1 and d.day == 1) else d - dt.timedelta(days=1)
    if d.weekday() == 6:
        return d + dt.timedelta(days=1)
    return d


def _nth_weekday(y, m, wd, n):
    d = dt.date(y, m, 1)
    d += dt.timedelta(days=(wd - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def _last_weekday(y, m, wd):
    d = dt.date(y, m + 1, 1) - dt.timedelta(days=1) if m < 12 else dt.date(y, 12, 31)
    return d - dt.timedelta(days=(d.weekday() - wd) % 7)


def _easter(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    month = (h + l_ - 7 * m + 114) // 31
    day = ((h + l_ - 7 * m + 114) % 31) + 1
    return dt.date(y, month, day)


def nyse_holidays(y0=1992, y1=2028):
    out = set()
    for y in range(y0, y1 + 1):
        fixed = [dt.date(y, 1, 1), dt.date(y, 7, 4), dt.date(y, 12, 25)]
        if y >= 2022:
            fixed.append(dt.date(y, 6, 19))
        for d in fixed:
            o = _observed(d)
            if o is not None:
                out.add(o)
        if y >= 1998:
            out.add(_nth_weekday(y, 1, 0, 3))                       # Martin Luther King Jr. day
        out.add(_nth_weekday(y, 2, 0, 3))                           # Presidents' day
        out.add(_easter(y) - dt.timedelta(days=2))                  # Good Friday
        out.add(_last_weekday(y, 5, 0))                             # Memorial day
        out.add(_nth_weekday(y, 9, 0, 1))                           # Labor day
        out.add(_nth_weekday(y, 11, 3, 4))                          # Thanksgiving
    out |= {dt.date.fromisoformat(x) for x in SPECIAL_CLOSED}
    return np.array(sorted(np.datetime64(d) for d in out), dtype="datetime64[D]")


_HOL = nyse_holidays()


def nyse_days(start, end):
    """NYSE trading days from start to end inclusive (datetime64[D])."""
    d = np.arange(np.datetime64(start, "D"), np.datetime64(end, "D") + np.timedelta64(1, "D"))
    return d[np.is_busday(d, holidays=_HOL)]


def is_month_end(day):
    """True if the next NYSE trading day is in a later month."""
    nxt = np.busday_offset(np.datetime64(day, "D"), 1, roll="forward", holidays=_HOL)
    return nxt.astype("datetime64[M]") != np.datetime64(day, "D").astype("datetime64[M]")


def busdays_between(a, b):
    """Number of NYSE trading days from a to b (b later: positive), as np.busday_count."""
    return np.busday_count(np.asarray(a, "datetime64[D]"), np.asarray(b, "datetime64[D]"), holidays=_HOL)


# ------------------------------------------------------------------ data
class Daily:
    """Daily bars: dates (datetime64[D]), o, h, l, c, atr; optional minutes (mo, mh, ml, mc, close_idx, late_idx)."""

    def __init__(self, dates, o, h, l, c, name="", minutes=None):
        self.dates = np.asarray(dates, "datetime64[D]")
        self.o, self.h, self.l, self.c = (np.asarray(x, float) for x in (o, h, l, c))
        self.name = name
        self.atr = atr(self.h, self.l, self.c, 14)
        self.minutes = minutes
        self.extra = {}

    def __len__(self):
        return len(self.dates)

    def cut(self, end):
        m = self.dates <= np.datetime64(end, "D")
        k = int(m.sum())
        d = Daily(self.dates[:k], self.o[:k], self.h[:k], self.l[:k], self.c[:k], self.name, None)
        if self.minutes is not None:
            mm = dict(self.minutes)
            last = int(mm["close_idx"][k - 1])
            for key in ("mo", "mh", "ml", "mc"):
                mm[key] = mm[key][:last + 1]
            mm["close_idx"] = mm["close_idx"][:k]
            mm["late_idx"] = np.minimum(mm["late_idx"][:k], last)
            d.minutes = mm
        d.extra = {key: v[:k] for key, v in self.extra.items()}
        return d

    def with_prices(self, o, h, l, c):
        d = Daily(self.dates, o, h, l, c, self.name, None)
        d.extra = {k: v for k, v in self.extra.items() if k in ("bond", "vix", "fomc", "wk")}   # not price-derived
        return d


def atr(h, l, c, n=14):
    """Simple n-day average true range; value at day t uses days up to and including t (complete at its close)."""
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.vstack([h - l, np.abs(h - pc), np.abs(l - pc)]), axis=0)
    tr[0] = h[0] - l[0]
    out = np.full(len(c), np.nan)
    if len(c) >= n:
        cs = np.cumsum(tr)
        out[n - 1:] = (cs[n - 1:] - np.r_[0.0, cs[:-n]]) / n
    return out


def load_yahoo(sym, start, end=GATE_END, cols=("open", "high", "low", "close")):
    """Yahoo daily csv clipped to [start, end] (never later than 6 Nov 2026), NYSE days only."""
    end = min(np.datetime64(end, "D"), LAST_DAY)
    d = pd.read_csv(YAHOO / f"{sym}.csv")
    d["date"] = pd.to_datetime(d["date"]).values.astype("datetime64[D]")
    d = d[(d.date >= np.datetime64(start, "D")) & (d.date <= end)].dropna(subset=["close"])
    d = d[np.isin(d.date.values.astype("datetime64[D]"), nyse_days(start, end))].reset_index(drop=True)
    return d


def yahoo_daily(sym, start, end=GATE_END):
    d = load_yahoo(sym, start, end)
    d = d.dropna(subset=["open", "high", "low"])
    d = d[(d.high >= d.low) & (d.open > 0)].reset_index(drop=True)
    o, c = d.open.to_numpy(float), d.close.to_numpy(float)
    h = np.maximum.reduce([d.high.to_numpy(float), o, c]); l = np.minimum.reduce([d.low.to_numpy(float), o, c])
    return Daily(d.date.values, o, h, l, c, sym)


def align(dates, sym, col="close", start="1990-01-01", end="2026-11-06"):
    """A Yahoo series aligned to `dates` (last known value carried; NaN before its first day)."""
    d = load_yahoo(sym, start, end)
    s = pd.Series(d[col].to_numpy(float), index=d.date.values.astype("datetime64[D]"))
    return s.reindex(pd.Index(np.asarray(dates, "datetime64[D]"))).ffill().to_numpy(float) if len(s) else \
        np.full(len(dates), np.nan)


def synthetic_bond_index(dates, start="1990-01-01", end="2026-11-06"):
    """Total-return index of a 10-year par Treasury from ^TNX (DECLARATION idea 9), aligned to `dates`."""
    y = align(dates, "^TNX", "close", start, end) / 100.0
    r = np.zeros(len(y))
    for t in range(1, len(y)):
        y0, y1 = y[t - 1], y[t]
        if not (np.isfinite(y0) and np.isfinite(y1)):
            continue
        cpn = y0 / 2
        v = (1 + y1 / 2) ** -20
        price = cpn / (y1 / 2) * (1 - v) + v if y1 > 0 else 1.0 + cpn * 20
        r[t] = y0 / 252 + price - 1.0
    return np.cumprod(1 + r)


def minutes_daily(market, end=str(LAST_DAY)):
    """16:00 New York daily bars from Dukascopy minutes (COMMON_RULES), read inside the logged unlock."""
    sym = MARKETS[market][0]
    f = CACHE / f"{sym}_daily_minutes.npz"
    if f.exists():
        z = np.load(f)
    else:
        from lab.guard import unlock
        with unlock("final_test"):
            pq = Path("/tmp/claude-0/s/721108676186/scratchpad/bota") / f"{sym}_1m.parquet"
            if pq.exists():
                m = pd.read_parquet(pq)
            else:
                import cache_loader
                m = cache_loader.cached_minutes(sym)[["ts_event", "open", "high", "low", "close"]]
        ts = pd.to_datetime(m["ts_event"], utc=True)
        m = m[ts < pd.Timestamp("2026-11-07", tz="UTC")]
        et = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(NY).dt.tz_localize(None).to_numpy()
        order = np.argsort(et, kind="stable")
        et = et[order].astype("datetime64[m]")
        mo, mh, ml, mc = (np.round(m[x].to_numpy(float)[order] / TICK) * TICK for x in ("open", "high", "low", "close"))
        mh = np.maximum.reduce([mh, mo, mc]); ml = np.minimum.reduce([ml, mo, mc])
        day = et.astype("datetime64[D]")
        mod = (et - day).astype(np.int64)
        rth = (mod >= 570) & (mod < 960)
        ud, cnt = np.unique(day[rth], return_counts=True)
        cal = nyse_days(str(ud[0]), str(min(ud[-1], LAST_DAY)))
        days = ud[(cnt >= 60) & np.isin(ud, cal) & (ud <= LAST_DAY)]
        upto = np.flatnonzero(mod <= 959)
        close_idx = upto[np.searchsorted(day[upto], days, side="right") - 1]
        upto2 = np.flatnonzero(mod <= 1019)
        late_idx = upto2[np.searchsorted(day[upto2], days, side="right") - 1]
        CACHE.mkdir(parents=True, exist_ok=True)
        np.savez(f, mo=mo, mh=mh, ml=ml, mc=mc, days=days.astype("datetime64[D]").astype(np.int64),
                 close_idx=close_idx, late_idx=late_idx,
                 missing=np.setdiff1d(cal, days).astype("datetime64[D]").astype(np.int64))
        z = np.load(f)
    mo, mh, ml, mc = z["mo"], z["mh"], z["ml"], z["mc"]
    days = z["days"].astype("datetime64[D]")
    keep = days <= np.datetime64(end, "D")
    days, ci, li = days[keep], z["close_idx"][keep], z["late_idx"][keep]
    o, h, l = _span_ohl(mo, mh, ml, ci)
    d = Daily(days, o, h, l, mc[ci], market,
              {"mo": mo[:ci[-1] + 1], "mh": mh[:ci[-1] + 1], "ml": ml[:ci[-1] + 1], "mc": mc[:ci[-1] + 1],
               "close_idx": ci, "late_idx": np.minimum(li, ci[-1])})
    d.missing = z["missing"].astype("datetime64[D]")
    return d


@njit(cache=True)
def _span_ohl(mo, mh, ml, ci):
    n = len(ci)
    o = np.empty(n); h = np.empty(n); l = np.empty(n)
    for j in range(n):
        a = ci[j - 1] + 1 if j > 0 else max(ci[0] - 389, 0)
        b = ci[j]
        o[j] = mo[a]; hh = mh[a]; ll = ml[a]
        for i in range(a + 1, b + 1):
            if mh[i] > hh:
                hh = mh[i]
            if ml[i] < ll:
                ll = ml[i]
        h[j] = hh; l[j] = ll
    return o, h, l


# ------------------------------------------------------------------ trades
def merge(a, b, side):
    """Sort planned trades, drop overlaps, merge same-side trades where one exits at the close the next enters."""
    a, b, side = (np.asarray(x, np.int64) for x in (a, b, side))
    if len(a) == 0:
        return a, b, side
    o = np.argsort(a, kind="stable")
    a, b, side = a[o], b[o], side[o]
    A, B, S = [int(a[0])], [int(b[0])], [int(side[0])]
    for x, y, s in zip(a[1:], b[1:], side[1:]):
        if x < B[-1] or y <= x:
            continue
        if x == B[-1] and s == S[-1]:
            B[-1] = int(y)
        else:
            A.append(int(x)); B.append(int(y)); S.append(int(s))
    return np.array(A, np.int64), np.array(B, np.int64), np.array(S, np.int64)


@njit(cache=True)
def _check(s, o, h, l, S, T, thr, touch):
    """One bar after the entry: (price, how) or (nan, 0). Open first, then stop before target."""
    if s > 0:
        if S == S and o <= S:
            return o, 1
        if T == T and o >= T:
            return o, 2
        if S == S and l <= S:
            return S, 1
        if T == T and ((touch and h >= T) or (not touch and ((thr > 0 and h >= T + thr) or (thr <= 0 and h > T)))):
            return T, 2
    else:
        if S == S and o >= S:
            return o, 1
        if T == T and o <= T:
            return o, 2
        if S == S and h >= S:
            return S, 1
        if T == T and ((touch and l <= T) or (not touch and ((thr > 0 and l <= T - thr) or (thr <= 0 and l < T)))):
            return T, 2
    return np.nan, 0


@njit(cache=True)
def _sim_daily(o, h, l, c, a, b, side, S, T, thr, touch):
    n = len(a)
    ex_day = np.empty(n, np.int64); ex_px = np.empty(n); how = np.zeros(n, np.int64)
    pnl = np.zeros(len(c))
    for t in range(n):
        s = side[t]; prev = c[a[t]]; ex_day[t] = b[t]; ex_px[t] = c[b[t]]
        for j in range(a[t] + 1, b[t] + 1):
            px, hw = _check(s, o[j], h[j], l[j], S[t], T[t], thr, touch)
            if hw > 0:
                ex_day[t] = j; ex_px[t] = px; how[t] = hw
                pnl[j] += s * (px / prev - 1.0) * 100.0
                break
            pnl[j] += s * (c[j] / prev - 1.0) * 100.0
            prev = c[j]
    return ex_day, ex_px, how, pnl


@njit(cache=True)
def _sim_minutes(mo, mh, ml, mc, ci, dc, a, b, side, S, T, thr, touch):
    n = len(a)
    ex_day = np.empty(n, np.int64); ex_px = np.empty(n); how = np.zeros(n, np.int64)
    pnl = np.zeros(len(ci))
    for t in range(n):
        s = side[t]; ex_day[t] = b[t]; ex_px[t] = dc[b[t]]
        j = a[t] + 1
        for i in range(ci[a[t]] + 1, ci[b[t]] + 1):
            while ci[j] < i:
                j += 1
            px, hw = _check(s, mo[i], mh[i], ml[i], S[t], T[t], thr, touch)
            if hw > 0:
                ex_day[t] = j; ex_px[t] = px; how[t] = hw
                break
        prev = dc[a[t]]
        for k in range(a[t] + 1, ex_day[t] + 1):
            p = ex_px[t] if k == ex_day[t] else dc[k]
            pnl[k] += s * (p / prev - 1.0) * 100.0
            prev = p
    return ex_day, ex_px, how, pnl


def _pack(a, b, side, ex_day, ex_px, how, pnl, entry, at):
    return {"a": a, "b": b, "side": side, "exit_day": ex_day, "exit_px": ex_px, "how": how, "pnl": pnl,
            "entry": entry, "atr": at}


def simulate(o, h, l, c, a, b, side, S, T, thr=0.0, touch=False, at=None):
    """Daily-bar engine (COMMON_RULES). Returns per-trade exits and gross daily pnl in %."""
    a, b, side = (np.asarray(x, np.int64) for x in (a, b, side))
    S, T = np.asarray(S, float), np.asarray(T, float)
    r = _sim_daily(o, h, l, c, a, b, side, S, T, float(thr), bool(touch))
    return _pack(a, b, side, *r, c[a] if len(a) else np.zeros(0), None if at is None else at[a])


def simulate_minutes(mo, mh, ml, mc, close_idx, a, b, side, S, T, thr=TICK, touch=False, dc=None, at=None):
    """Minute engine: exits on every minute after the entry close; daily pnl marked at the daily closes dc."""
    a, b, side = (np.asarray(x, np.int64) for x in (a, b, side))
    S, T = np.asarray(S, float), np.asarray(T, float)
    ci = np.asarray(close_idx, np.int64)
    dc = mc[ci] if dc is None else dc
    r = _sim_minutes(mo, mh, ml, mc, ci, dc, a, b, side, S, T, float(thr), bool(touch))
    return _pack(a, b, side, *r, dc[a] if len(a) else np.zeros(0), None if at is None else at[a])


def stops_targets(D, a, side, stop_k, tgt_R):
    """Stop at stop_k x ATR from the entry close (None = no stop); target tgt_R x R, R = stop distance or 2 ATR."""
    at = D.atr[a]; E = D.c[a]
    S = np.full(len(a), np.nan); T = np.full(len(a), np.nan)
    if stop_k:
        S = E - side * stop_k * at
    if tgt_R:
        R = (stop_k if stop_k else 2.0) * at
        T = E + side * tgt_R * R
    return S, T


def run(D, a, b, side, stop_k=None, tgt_R=None, engine="daily", touch=False):
    a, b, side = merge(a, b, side)
    ok = (b < len(D)) & np.isfinite(D.atr[a]) if len(a) else np.zeros(0, bool)
    a, b, side = a[ok], b[ok], side[ok]
    S, T = stops_targets(D, a, side, stop_k, tgt_R)
    if engine == "minute":
        m = D.minutes
        return simulate_minutes(m["mo"], m["mh"], m["ml"], m["mc"], m["close_idx"], a, b, side, S, T, TICK, touch,
                                dc=D.c, at=D.atr)
    thr = TICK if D.minutes is not None else 0.0
    return simulate(D.o, D.h, D.l, D.c, a, b, side, S, T, thr, touch, at=D.atr)


def late_run(D, a, b, side):
    """Reported check: the same merged trades entered and exited at the 16:59 New York minute close (no stops)."""
    a, b, side = merge(a, b, side)
    ok = b < len(D)
    a, b, side = a[ok], b[ok], side[ok]
    m = D.minutes
    p = m["mc"][m["late_idx"]]
    pts = side * (p[b] - p[a])
    return {"a": a, "b": b, "side": side, "entry": p[a], "pts": pts}


def cost_pnl(tr, n, pts=None, pct=None):
    """Daily cost array (in %, positive = cost) charged on each trade's exit day."""
    out = np.zeros(n)
    if len(tr["entry"]) == 0:
        return out
    c = (pts / tr["entry"] * 100.0) if pts is not None else np.full(len(tr["entry"]), pct)
    np.add.at(out, tr["exit_day"], c)
    return out


# ------------------------------------------------------------------ summaries
def trade_frame(D, tr, pts_cost, usd_pt):
    pts = tr["side"] * (tr["exit_px"] - tr["entry"])
    df = pd.DataFrame({"entry_date": D.dates[tr["a"]], "exit_date": D.dates[tr["exit_day"]], "side": tr["side"],
                       "entry": tr["entry"], "exit": tr["exit_px"], "how": tr["how"], "atr": D.atr[tr["a"]],
                       "pts": pts, "pts_net": pts - pts_cost})
    df["usd"] = df.pts_net * usd_pt
    df["pct_gross"] = pts / tr["entry"] * 100
    df["R_net"] = df.pts_net / df.atr
    df["exit_i"] = tr["exit_day"]
    return df


def period_mask(dates, name):
    if name == "all":
        return (dates >= PERIODS[0][1]) & (dates < PERIODS[-1][2])
    s, e = {p[0]: (p[1], p[2]) for p in PERIODS}[name]
    return (dates >= s) & (dates < e)


def sharpe_in(D, pnl, name):
    return lc.sharpe(pnl[period_mask(D.dates, name)])


def streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollars(df):
    """1-contract dollars: per year, worst month, worst drop, longest losing streak, without best 1%, buys vs sells."""
    usd = df.usd.to_numpy()
    if len(usd) == 0:
        return {"trades": 0}
    d = pd.to_datetime(df.exit_date)
    yr = df.groupby(d.dt.year).usd.sum()
    mo = df.groupby(d.dt.year * 100 + d.dt.month).usd.sum()
    eq = np.cumsum(usd)
    ntop = math.ceil(0.01 * len(usd))
    years = (d.max() - pd.to_datetime(df.entry_date).min()).days / 365.25
    return {"trades": len(usd), "total_usd": float(usd.sum()), "usd_per_year": float(usd.sum() / max(years, 1e-9)),
            "worst_year": float(yr.min()), "worst_month": float(mo.min()),
            "max_drop_usd": float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()),
            "longest_losing_streak": streak(usd), "without_best_1pct": float(np.sort(usd)[:len(usd) - ntop].sum()),
            "buys_n": int((df.side > 0).sum()), "buys_usd": float(df.usd[df.side > 0].sum()),
            "sells_n": int((df.side < 0).sum()), "sells_usd": float(df.usd[df.side < 0].sum())}


def robust_scores(ix, values):
    """ix: list of (family, grid index tuple); neighbours (+/-1 on one dimension) only within a family."""
    out = [0.0] * len(ix)
    fams = {}
    for k, (f, t) in enumerate(ix):
        fams.setdefault(f, {})[tuple(t)] = values[k]
    for f, sh in fams.items():
        sc = lc.robust(sh)
        for k, (ff, t) in enumerate(ix):
            if ff == f:
                out[k] = sc[tuple(t)]
    return out


def md(df, digits=3):
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:.{digits}f}"
        return str(x)
    cols = list(df.columns)
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(f(df[cc].iloc[i]) for cc in cols) + " |" for i in range(len(df))])


def log_trials(idea, versions, window):
    """Append all rows in ONE write (other testers append too)."""
    import io
    buf = io.StringIO()
    w = csv.writer(buf)
    for v in versions:
        w.writerow(["R3-D2", idea, v, window, dt.date.today().isoformat()])
    with open(TRIALS, "a", newline="") as fh:
        fh.write(buf.getvalue())


def deflated_sharpe(sr_ann, n_days, n_trials, sr_ann_all_trials_sd, skew=0.0, kurt=3.0):
    """Bailey & Lopez de Prado (2014), as scripts/two_breaks/round2/tb2.py."""
    from scipy.stats import norm
    sr = sr_ann / math.sqrt(252); sd = sr_ann_all_trials_sd / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_trials) + emc * norm.ppf(1 - 1 / (n_trials * math.e)))
    z = (sr - sr0) * math.sqrt(n_days - 1) / math.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr ** 2)
    return float(norm.cdf(z)), float(sr0 * math.sqrt(252))


def random_walk_daily(n_days, seed, start="1995-01-02", price0=1000.0, sigma=0.012):
    """Driftless daily OHLC on NYSE days (for the simulator no-edge check)."""
    rng = np.random.default_rng(seed)
    days = nyse_days(start, "2030-12-31")[:n_days]
    gap = rng.standard_normal(n_days) * sigma * 0.3
    body = rng.standard_normal(n_days) * sigma * 0.9
    c = price0 * np.exp(np.cumsum(gap + body))
    o = c / np.exp(body)
    ext = np.abs(rng.standard_normal((2, n_days))) * sigma * 0.5
    h = np.maximum(o, c) * np.exp(ext[0]); l = np.minimum(o, c) * np.exp(-ext[1])
    return Daily(days, o, h, l, c, f"RW{seed}")
