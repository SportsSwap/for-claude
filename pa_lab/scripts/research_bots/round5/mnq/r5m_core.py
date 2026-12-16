"""R5-M shared code: regular-hours grid, costs, periods (p3 ends 31 Dec 2025), daily pnl, dollar reports, trials
log, deflated Sharpe.

Trade lists are DataFrames with: day (date ordinal), side (+1/-1), entry, exit (index points), optional risk (points,
for R) and lev (exposure multiple for the source-sized version).
"""
import csv
import datetime as dt
import io
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[4]
for p in (LAB, LAB / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round5" / "mnq"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
NY = "America/New_York"
RTH = 390
BOT = "R5-M"

# costs: points a round trip, $ per point
MARKETS = {"NQ": {"sym": "USATECHIDXUSD", "usd_pt": 2.0, "main": 2.00, "lab": 1.12, "x2": 4.00, "name": "MNQ"},
           "ES": {"sym": "USA500IDXUSD", "usd_pt": 5.0, "main": 1.10, "lab": 0.75, "x2": 2.20, "name": "MES"}}
PCT_LO, PCT_HI = 0.00005, 0.0002


def d(y, m, dd):
    return dt.date(y, m, dd).toordinal()


def periods():
    """p1 Dec 2012-Sep 2021, p2 Oct 2021-Jul 2024, p3 Aug 2024-31 Dec 2025 (end exclusive)."""
    return [("p1", d(2012, 12, 1), d(2021, 10, 1)), ("p2", d(2021, 10, 1), d(2024, 8, 1)),
            ("p3", d(2024, 8, 1), d(2026, 1, 1))]


def all_bounds():
    return periods() + [("all", d(2012, 12, 1), d(2026, 1, 1))]


# ------------------------------------------------------------------ regular-hours grid
class Grid:
    """Days x 390 regular-hours minute arrays (o, h, l, c, v), New York; missing minutes flat at the last close."""

    def __init__(self, m, min_bars=370):
        loc = m["ts_event"].dt.tz_convert(NY).dt.tz_localize(None).to_numpy()
        dayn = loc.astype("datetime64[D]")
        mod = ((loc - dayn) // np.timedelta64(1, "m")).astype(np.int64)
        k = mod - 570
        keep = (k >= 0) & (k < RTH)
        day = dayn.astype(np.int64)[keep] + 719163
        k = k[keep]
        df = pd.DataFrame({"day": day, "k": k})
        g = df.groupby("day")["k"].agg(["size", "min", "max"])
        good = g.index[(g["size"] >= min_bars) & (g["min"] == 0) & (g["max"] == RTH - 1)].to_numpy()
        sel = np.isin(day, good)
        self.days = np.sort(good)
        row = np.searchsorted(self.days, day[sel])
        col = k[sel]
        shape = (len(self.days), RTH)
        arr = {}
        for c in ("open", "high", "low", "close", "volume"):
            a = np.full(shape, np.nan)
            src = m[c].to_numpy(float)[keep][sel] if c in m else np.ones(sel.sum())
            a[row, col] = src
            arr[c] = a
        cl = pd.DataFrame(arr["close"]).ffill(axis=1).to_numpy()
        for c in ("open", "high", "low"):
            arr[c] = np.where(np.isnan(arr[c]), cl, arr[c])
        self.o, self.h, self.l, self.c = arr["open"], arr["high"], arr["low"], cl
        self.v = np.nan_to_num(arr["volume"])
        self.finish()

    def finish(self):
        self.h = np.maximum(self.h, np.maximum(self.o, self.c))
        self.l = np.minimum(self.l, np.minimum(self.o, self.c))
        self.last = self.c[:, -1]
        self.prev = np.r_[np.nan, self.last[:-1]]
        ret = self.last / self.prev - 1.0
        self.ret = ret
        tp = (self.h + self.l + self.c) / 3
        v = np.where(self.v > 0, self.v, 1e-9)
        self.vwap = np.cumsum(tp * v, axis=1) / np.cumsum(v, axis=1)

    def sigma_daily(self, n):
        """std of the n close-to-close returns before each day (known before the day opens)."""
        return pd.Series(self.ret).rolling(n).std(ddof=1).shift(1).to_numpy()

    def replaced(self, o, h, l, c):
        """A copy with new prices (same days and volume)."""
        g = object.__new__(Grid)
        g.days, g.v = self.days, self.v
        g.o, g.h, g.l, g.c = o, h, l, c
        g.finish()
        return g


# ------------------------------------------------------------------ pnl and reports
def trade_pct(tr, cost_pts=0.0, cost_pct=0.0, sized=False):
    """Net % return per trade (of entry price); sized=True multiplies by tr.lev (cost too)."""
    side, en, ex = (tr[c].to_numpy(float) for c in ("side", "entry", "exit"))
    r = side * (ex / en - 1.0) * 100.0 - cost_pts / en * 100.0 - cost_pct * 100.0
    if sized:
        r = r * tr["lev"].to_numpy(float)
    return r


def daily_from_trades(tr, days, **kw):
    out = np.zeros(len(days))
    if len(tr):
        np.add.at(out, np.searchsorted(days, tr["day"].to_numpy()), trade_pct(tr, **kw))
    return out


def period_rows(days, pnl, tdays, tr_r, prefix=""):
    t = lc.per_period(days, pnl, tdays, tr_r, all_bounds())
    return t


def usd(tr, cost_pts, usd_pt):
    return (tr["side"].to_numpy(float) * (tr["exit"].to_numpy(float) - tr["entry"].to_numpy(float)) - cost_pts) * usd_pt


def _streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollar_report(tr, cost_pts, usd_pt, xday=None):
    """1-contract dollars: per year, worst month, worst drop, longest losing streak, without the best 1%, buys/sells.
    xday (exit day ordinals) is used for the calendar if given (multi-day trades), else tr.day."""
    u = usd(tr, cost_pts, usd_pt)
    days = tr["xday"].to_numpy() if "xday" in tr else tr["day"].to_numpy()
    dates = [dt.date.fromordinal(int(x)) for x in days]
    yr = pd.Series(u).groupby([x.year for x in dates]).sum()
    mo = pd.Series(u).groupby([x.year * 100 + x.month for x in dates]).sum()
    eq = np.cumsum(u)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max()) if len(u) else 0.0
    ntop = math.ceil(0.01 * len(u))
    srt = np.sort(u)
    side = tr["side"].to_numpy()
    part = lambda msk: {"trades": int(msk.sum()), "usd": round(float(u[msk].sum()), 0),  # noqa: E731
                        "win": round(float((u[msk] > 0).mean()), 3) if msk.any() else None}
    years = max(1e-9, (max(days) - min(days)) / 365.25) if len(u) else 1.0
    return {"trades": int(len(u)), "total_usd": round(float(u.sum()), 0), "usd_per_year": round(float(u.sum()) / years, 0),
            "per_year": {int(k): round(float(v), 0) for k, v in yr.items()},
            "worst_month": round(float(mo.min()), 0) if len(mo) else 0.0,
            "losing_months_share": round(float((mo < 0).mean()), 3) if len(mo) else 0.0,
            "worst_drop": round(dd, 0), "longest_losing_streak": _streak(u),
            "without_top1pct": round(float(srt[:len(srt) - ntop].sum()), 0) if len(srt) else 0.0,
            "buys": part(side > 0), "sells": part(side < 0)}


def buy_hold_usd(days, close, usd_pt):
    """Holding 1 contract (no cost): $ per calendar year and per period from daily closes."""
    s = pd.Series(np.r_[0.0, np.diff(close)] * usd_pt)
    yrs = [dt.date.fromordinal(int(x)).year for x in days]
    out = {"per_year": {int(k): round(float(v), 0) for k, v in s.groupby(yrs).sum().items()}}
    for nm, a, b in all_bounds():
        m = (days >= a) & (days < b)
        out[nm] = round(float(s[m].sum()), 0)
    pct = np.r_[0.0, np.diff(close) / close[:-1]] * 100
    out["sharpe"] = {nm: round(lc.sharpe(pct[(days >= a) & (days < b)]), 2) for nm, a, b in all_bounds()}
    return out


# ------------------------------------------------------------------ trials and deflated Sharpe
def log_trials(idea, versions, window):
    buf = io.StringIO()
    w = csv.writer(buf)
    for v in versions:
        w.writerow([BOT, idea, v, window, dt.date.today().isoformat()])
    with open(TRIALS, "a", newline="") as fh:
        fh.write(buf.getvalue())


def n_trials():
    with open(TRIALS) as f:
        return sum(1 for _ in f) - 1


def deflated_sharpe(pnl, n_tr, sd_ann):
    """Bailey & Lopez de Prado (2014) probability that the true Sharpe > 0 after n_tr trials (as the lab's tb2.py)."""
    from scipy.stats import norm, skew, kurtosis
    pnl = np.asarray(pnl, float)
    sr_ann = lc.sharpe(pnl)
    sr = sr_ann / math.sqrt(252)
    sd = sd_ann / math.sqrt(252)
    emc = 0.5772156649
    sr0 = sd * ((1 - emc) * norm.ppf(1 - 1 / n_tr) + emc * norm.ppf(1 - 1 / (n_tr * math.e)))
    sk, ku = float(skew(pnl)), float(kurtosis(pnl, fisher=False))
    den = 1 - sk * sr + (ku - 1) / 4 * sr ** 2
    z = (sr - sr0) * math.sqrt(len(pnl) - 1) / math.sqrt(max(den, 1e-12))
    return {"dsr": round(float(norm.cdf(z)), 4), "sr0_ann": round(float(sr0 * math.sqrt(252)), 3),
            "sharpe_ann": round(sr_ann, 3), "n_trials": int(n_tr)}
