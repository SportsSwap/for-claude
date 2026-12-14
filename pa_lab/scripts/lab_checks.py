"""The lab's standard checks (CLAUDE.md), as plain functions on arrays.

Days are date ordinals (datetime.date.toordinal()); R is profit / risk per trade; daily pnl is in % of price.
"""
import datetime as dt
import math

import numpy as np
import pandas as pd
from scipy import stats

NY = "America/New_York"


# ------------------------------------------------------------------ periods
def lab_periods():
    """[(name, first day, end day exclusive)] for p1, p2, p3 (6 Nov 2026 inclusive)."""
    d = lambda y, m, dd: dt.date(y, m, dd).toordinal()
    return [("p1", d(2012, 12, 1), d(2021, 10, 1)), ("p2", d(2021, 10, 1), d(2024, 8, 1)),
            ("p3", d(2024, 8, 1), d(2026, 11, 7))]


# ------------------------------------------------------------------ summaries
def _dd(x):
    """Deepest fall of the running sum below its best point (the start counts as 0)."""
    if len(x) == 0:
        return 0.0
    eq = np.cumsum(x)
    return float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max())


def sharpe(x):
    """Daily Sharpe, annualised with sqrt(252)."""
    x = np.asarray(x, float)
    if len(x) < 2:
        return 0.0
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(252)) if sd > 0 else 0.0


def trade_stats(r):
    """Trades, win rate, avg R, sum R, profit factor, max drawdown in R."""
    r = np.asarray(r, float)
    if len(r) == 0:
        return {"trades": 0, "win": np.nan, "avg_R": np.nan, "sum_R": 0.0, "pf": np.nan, "dd_R": 0.0}
    gain, loss = r[r > 0].sum(), -r[r < 0].sum()
    return {"trades": int(len(r)), "win": float((r > 0).mean()), "avg_R": float(r.mean()), "sum_R": float(r.sum()),
            "pf": float(gain / loss) if loss > 0 else math.inf, "dd_R": _dd(r)}


def daily_stats(pnl):
    """Sharpe, sum and max drawdown (additive) of a daily pnl series in %."""
    pnl = np.asarray(pnl, float)
    return {"days": int(len(pnl)), "sharpe": sharpe(pnl), "sum_pct": float(pnl.sum()), "dd_pct": _dd(pnl)}


def per_period(day, pnl, tday, r, bounds):
    """One row per (name, start, end-exclusive) of daily stats (day, pnl) and trade stats (tday, r)."""
    day, pnl, tday, r = (np.asarray(a) for a in (day, pnl, tday, r))
    rows = []
    for name, s, e in bounds:
        dm = (day >= s) & (day < e); tm = (tday >= s) & (tday < e)
        rows.append({"period": name, "from": dt.date.fromordinal(int(s)).isoformat(),
                     "to": dt.date.fromordinal(int(e) - 1).isoformat(), **daily_stats(pnl[dm]), **trade_stats(r[tm])})
    return pd.DataFrame(rows)


def per_year(day, pnl, tday, r):
    """per_period with one row per calendar year in `day`."""
    years = sorted({dt.date.fromordinal(int(x)).year for x in day})
    bounds = [(str(y), dt.date(y, 1, 1).toordinal(), dt.date(y + 1, 1, 1).toordinal()) for y in years]
    return per_period(day, pnl, tday, r, bounds)


# ------------------------------------------------------------------ grid robustness
def robust(sh):
    """{grid index tuple: value} -> own value averaged with the +/-1 neighbours on each dimension."""
    sc = {}
    for ix in sh:
        vals = [sh[ix]]
        for dmn in range(len(ix)):
            for st in (-1, 1):
                j = list(ix); j[dmn] += st; j = tuple(j)
                if j in sh:
                    vals.append(sh[j])
        sc[ix] = float(np.mean(vals))
    return sc


# ------------------------------------------------------------------ luck tests
def ttest_R(r, n_tests=1):
    """One-sample t on R per trade (mean 0), two-sided p and Bonferroni p = min(1, p * n_tests)."""
    r = np.asarray(r, float)
    if len(r) < 2 or r.std(ddof=1) == 0:
        return {"n": int(len(r)), "t": np.nan, "p": np.nan, "p_bonf": np.nan}
    t, p = stats.ttest_1samp(r, 0.0)
    return {"n": int(len(r)), "t": float(t), "p": float(p), "p_bonf": float(min(1.0, p * n_tests))}


def trade_order_mc(r, n=10000, seed=0, chunk=1000):
    """Reshuffle the trade order n times: max drawdown in R (median, 5%, 95%, worst), the real order's, final sum."""
    r = np.asarray(r, float)
    rng = np.random.default_rng(seed)
    dds = []
    if len(r):
        done = 0
        while done < n:
            m = min(chunk, n - done)
            eq = np.cumsum(rng.permuted(np.tile(r, (m, 1)), axis=1), axis=1)
            dds.append((np.maximum.accumulate(np.maximum(eq, 0.0), axis=1) - eq).max(axis=1))
            done += m
    dd = np.concatenate(dds) if dds else np.zeros(1)
    return {"n": int(n), "trades": int(len(r)), "final_R": float(r.sum()), "dd_real": _dd(r),
            "dd_median": float(np.median(dd)), "dd_p5": float(np.percentile(dd, 5)),
            "dd_p95": float(np.percentile(dd, 95)), "dd_worst": float(dd.max())}


def slot_shuffle(o, h, l, c, day, k, start_index, rng):
    """Round 7's market-structure null. Bars from start_index on: each takes the moves (gap from the last close,
    high/low/close against its open) of a random bar with the same time-of-day slot k from start_index on; the first
    bar of each day keeps its real gap. Prices are rebuilt by compounding the log moves from bar start_index - 1."""
    o, h, l, c = (np.asarray(a, float) for a in (o, h, l, c))
    day, k = np.asarray(day), np.asarray(k)
    n, n1 = len(c), int(start_index)
    if n1 < 1 or n1 >= n:
        raise ValueError("start_index must be inside the series and after its first bar")
    g = np.r_[0.0, np.log(o[1:] / c[:-1])]
    hh, ll, cc = np.log(h / o), np.log(l / o), np.log(c / o)
    # pick, for every later bar, a random later bar with the same slot (vectorised by sorting on k)
    order = n1 + np.argsort(k[n1:], kind="stable")
    ks = k[order]
    starts = np.r_[0, np.flatnonzero(ks[1:] != ks[:-1]) + 1]
    sizes = np.diff(np.r_[starts, len(ks)])
    grp = np.repeat(np.arange(len(starts)), sizes)
    pick = starts[grp] + (rng.random(len(ks)) * sizes[grp]).astype(np.int64)
    idx = np.arange(n)
    idx[order] = order[pick]
    newday = np.r_[True, day[1:] != day[:-1]]
    gg = g[idx].copy()
    first = np.flatnonzero(newday[n1:]) + n1
    gg[first] = g[first]
    seg = np.arange(n1, n)
    o2, h2, l2, c2 = o.copy(), h.copy(), l.copy(), c.copy()
    logc = np.log(c[n1 - 1]) + np.cumsum(gg[seg] + cc[idx[seg]])
    logo = logc - cc[idx[seg]]
    o2[seg] = np.exp(logo); c2[seg] = np.exp(logc)
    h2[seg] = np.exp(logo + hh[idx[seg]]); l2[seg] = np.exp(logo + ll[idx[seg]])
    h2 = np.maximum(h2, np.maximum(o2, c2)); l2 = np.minimum(l2, np.minimum(o2, c2))
    return o2, h2, l2, c2


def familywise_p(real_stats, sim_matrix):
    """Single p per pick and family-wise p (max over picks in each simulation), both (1 + count) / (1 + n)."""
    real = np.asarray(real_stats, float)
    sims = np.asarray(sim_matrix, float)
    n = sims.shape[0]
    single = (1 + (sims >= real[None, :]).sum(axis=0)) / (1 + n)
    mx = sims.max(axis=1)
    fam = (1 + (mx[:, None] >= real[None, :]).sum(axis=0)) / (1 + n)
    return single, fam


# ------------------------------------------------------------------ synthetic data
def _tod_vol(mins):
    """Per-minute volatility multiplier by New York minute of day (busy open, quiet night)."""
    v = np.full(len(mins), 0.5)
    v[(mins >= 480) & (mins < 570)] = 0.9          # 08:00-09:29
    v[(mins >= 570) & (mins < 600)] = 2.5          # 09:30-09:59
    v[(mins >= 600) & (mins < 960)] = 1.2          # 10:00-15:59
    return v


def random_walk_bars(n_days, seed=0, start="2015-01-01", session="24h", price0=10000.0, sigma=0.00025,
                     overnight_gap=0.004):
    """Synthetic driftless 1-minute bars in load_minutes format (ts_event UTC, open, high, low, close, volume) for
    n_days weekdays from `start`. session "24h": every New York minute; "rth": 04:00-15:59 (pre-market + 09:30-16:00),
    with a random overnight gap. High/low are drawn from the Brownian bridge between open and close."""
    rng = np.random.default_rng(seed)
    days = pd.bdate_range(start, periods=n_days)
    lo_min, hi_min = (0, 1440) if session == "24h" else (240, 960)
    mins = np.arange(lo_min, hi_min)
    per = len(mins)
    vol = np.tile(_tod_vol(mins), n_days) * sigma
    steps = rng.standard_normal(n_days * per) * vol          # each bar's open -> close move (log)
    gaps = np.zeros(n_days * per)                            # last close -> this open
    if session != "24h":
        gaps[per::per] = rng.standard_normal(n_days - 1) * overnight_gap
    b = np.log(price0) + np.cumsum(steps + gaps)
    a = b - steps
    u1, u2 = rng.random(len(a)), rng.random(len(a))
    s2 = vol ** 2
    hi = (a + b + np.sqrt((b - a) ** 2 - 2 * s2 * np.log(u1))) / 2
    lw = (a + b - np.sqrt((b - a) ** 2 - 2 * s2 * np.log(u2))) / 2
    local = (np.repeat(days.values, per) + np.tile(mins, n_days).astype("timedelta64[m]"))
    ts = pd.DatetimeIndex(local).tz_localize(NY).tz_convert("UTC")
    return pd.DataFrame({"ts_event": ts, "open": np.exp(a), "high": np.exp(hi), "low": np.exp(lw), "close": np.exp(b),
                         "volume": rng.integers(1, 500, len(a))})
