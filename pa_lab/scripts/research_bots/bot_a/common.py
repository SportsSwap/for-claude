"""Bot A shared code: data loading (logged unlock), session bars, trade lists -> daily pnl and dollar reports.

Trade lists are DataFrames with columns day (date ordinal), side (+1 buy / -1 sell), entry, exit (index points).
"""
import csv
import datetime as dt
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB / "scripts"))
sys.path.insert(0, str(LAB / "scripts" / "two_breaks" / "round2"))
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "bot_a"
TRIALS = LAB / "results" / "research_bots" / "TRIALS.csv"
CACHE = Path(os.environ.get("BOTA_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/bota"))
NY = "America/New_York"
LAST_DAY = dt.date(2026, 11, 6)
MNQ_PTS, MNQ_USD = 1.12, 2.0
COST_LO, COST_HI = 0.00005, 0.0002


# ------------------------------------------------------------------ data
def load_minutes(sym):
    """Dukascopy 1-minute bars of `sym` (UTC ts_event, open, high, low, close), up to 6 Nov 2026.
    Always read inside the lab's logged unlock (needs LAB_UNLOCK=final_test); a parquet copy speeds re-reads."""
    from lab.guard import unlock
    with unlock("final_test"):
        f = CACHE / f"{sym}_1m.parquet"
        if f.exists():
            m = pd.read_parquet(f)
        else:
            import cache_loader
            m = cache_loader.cached_minutes(sym)[["ts_event", "open", "high", "low", "close"]]
            CACHE.mkdir(parents=True, exist_ok=True)
            m.to_parquet(f)
    ts = pd.to_datetime(m["ts_event"], utc=True)
    m = m[ts < pd.Timestamp(LAST_DAY + dt.timedelta(days=1), tz="UTC")].reset_index(drop=True)
    return m


def local_minutes(m, tz):
    """(date ordinal, minute of day) in local time `tz` for every row."""
    loc = m["ts_event"].dt.tz_convert(tz).dt.tz_localize(None).to_numpy()
    dayn = loc.astype("datetime64[D]")
    mod = ((loc - dayn) // np.timedelta64(1, "m")).astype(np.int64)
    return dayn.astype(np.int64) + 719163, mod


def session_minutes(m, tz, open_min, close_min, min_share=300 / 390, max_late=5):
    """Minutes of the local session [open_min, close_min) with k = minutes since the open and day = local date.
    Keeps days with at least min_share of the session's minutes whose first minute is within max_late of the open."""
    day, mod = local_minutes(m, tz)
    k = mod - open_min
    n = close_min - open_min
    keep = (k >= 0) & (k < n)
    s = pd.DataFrame({"day": day[keep], "k": k[keep], "o": m["open"].to_numpy(float)[keep],
                      "h": m["high"].to_numpy(float)[keep], "l": m["low"].to_numpy(float)[keep],
                      "c": m["close"].to_numpy(float)[keep]}).sort_values(["day", "k"], kind="stable")
    g = s.groupby("day")["k"].agg(["size", "min"])
    good = g.index[(g["size"] >= math.ceil(min_share * n - 1e-9)) & (g["min"] <= max_late)]
    return s[s["day"].isin(set(good))].reset_index(drop=True)


def agg_bars(s, tf):
    """Session minutes -> tf-minute bars aligned to the open (o, h, l, c, k = first minute slot start, day)."""
    slot = s["k"].to_numpy() // tf
    b = s.assign(slot=slot).groupby(["day", "slot"], sort=True).agg(
        o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), klast=("k", "last")).reset_index()
    b["k"] = b["slot"] * tf
    return b[["day", "k", "o", "h", "l", "c", "klast"]]


# ------------------------------------------------------------------ results
def daily_pnl(tr, days, pct=None, pts=None):
    """Daily % pnl over `days` (all trading days, zeros where no trade). Cost: `pct` of price a round trip, or
    `pts` index points a round trip (charged against the entry price)."""
    side, en, ex = (tr[c].to_numpy(float) for c in ("side", "entry", "exit"))
    r = side * (ex / en - 1.0) * 100.0
    if pct is not None:
        r = r - pct * 100.0
    if pts is not None:
        r = r - pts / en * 100.0
    out = np.zeros(len(days))
    idx = np.searchsorted(days, tr["day"].to_numpy())
    np.add.at(out, idx, r)
    return out


def net_usd(tr, pts_cost=MNQ_PTS, usd_per_pt=MNQ_USD):
    return (tr["side"].to_numpy(float) * (tr["exit"].to_numpy(float) - tr["entry"].to_numpy(float)) - pts_cost) * usd_per_pt


def _streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def dollar_report(tr, pts_cost=MNQ_PTS, usd_per_pt=MNQ_USD):
    """1-contract dollars: per year, per month (worst), worst drop, longest losing streak, without the best 1% of
    trades, buys vs sells."""
    usd = net_usd(tr, pts_cost, usd_per_pt)
    dates = [dt.date.fromordinal(int(d)) for d in tr["day"]]
    yr = pd.Series(usd).groupby([d.year for d in dates]).sum()
    mo = pd.Series(usd).groupby([d.year * 100 + d.month for d in dates]).sum()
    eq = np.cumsum(usd)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max()) if len(usd) else 0.0
    ntop = math.ceil(0.01 * len(usd))
    srt = np.sort(usd)
    side = tr["side"].to_numpy()
    part = lambda msk: {"trades": int(msk.sum()), "usd": float(usd[msk].sum()),
                        "win": float((usd[msk] > 0).mean()) if msk.any() else float("nan")}
    return {"trades": int(len(usd)), "total": float(usd.sum()), "per_year": {int(k): float(v) for k, v in yr.items()},
            "per_month_avg": float(mo.mean()) if len(mo) else 0.0, "worst_month": float(mo.min()) if len(mo) else 0.0,
            "losing_months_share": float((mo < 0).mean()) if len(mo) else 0.0,
            "max_dd": dd, "longest_losing_streak": _streak(usd),
            "without_top1pct": float(srt[:len(srt) - ntop].sum()) if len(srt) else 0.0,
            "buys": part(side > 0), "sells": part(side < 0)}


def period_table(tr, days, **cost):
    """lab_checks.per_period on p1/p2/p3 plus the whole span, daily % pnl with the given cost."""
    pnl = daily_pnl(tr, days, **cost)
    r = (tr["side"].to_numpy(float) * (tr["exit"].to_numpy(float) / tr["entry"].to_numpy(float) - 1) * 100)
    b = lc.lab_periods() + [("all", lc.lab_periods()[0][1], lc.lab_periods()[-1][2])]
    return lc.per_period(days, pnl, tr["day"].to_numpy(), r, b)


def log_trials(idea, versions, window, bot="A"):
    """Append one row per version to results/research_bots/TRIALS.csv (bot, idea, version, data_window, date)."""
    new = not TRIALS.exists()
    with open(TRIALS, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["bot", "idea", "version", "data_window", "date"])
        for v in versions:
            w.writerow([bot, idea, v, window, dt.date.today().isoformat()])
