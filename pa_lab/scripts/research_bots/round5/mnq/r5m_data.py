"""R5-M data: Dukascopy minutes (cut at 31 Dec 2025 BEFORE anything else) and Yahoo daily (cut the same day).

Minutes are read through cache_loader.cached_minutes inside the lab's logged unlock (LAB_UNLOCK=final_test);
a parquet copy (already cut) is kept in the scratchpad to speed re-reads.
"""
import datetime as dt
import os
import sys
from pathlib import Path

import pandas as pd

LAB = Path(__file__).resolve().parents[4]
for p in (LAB, LAB / "scripts", LAB / "scripts" / "two_breaks" / "round2"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

LAST_DAY = dt.date(2025, 12, 31)
CUT = pd.Timestamp("2026-01-01 05:00", tz="UTC")     # 00:00 New York on 1 Jan 2026 (EST = UTC-5)
CACHE = Path(os.environ.get("R5M_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/r5m"))
YAHOO = LAB / "data" / "yahoo"


def cut_minutes(m):
    """Keep only minutes before 1 Jan 2026 00:00 New York."""
    ts = pd.to_datetime(m["ts_event"], utc=True)
    return m[ts < CUT].reset_index(drop=True)


def load_minutes(sym):
    """1-minute bars (ts_event UTC, open, high, low, close, volume) of `sym`, Dec 2012 - 31 Dec 2025."""
    f = CACHE / f"{sym}_1m_to2025.parquet"
    from lab.guard import unlock
    with unlock("final_test"):
        if f.exists():
            m = pd.read_parquet(f)
        else:
            import cache_loader
            m = cut_minutes(cache_loader.cached_minutes(sym))
            m = m[["ts_event", "open", "high", "low", "close", "volume"]]
            CACHE.mkdir(parents=True, exist_ok=True)
            m.to_parquet(f)
    m = cut_minutes(m)                                   # belt and braces
    m["ts_event"] = pd.to_datetime(m["ts_event"], utc=True)
    return m


def load_yahoo(ticker):
    """Yahoo daily OHLC (date, open, high, low, close), cut at 31 Dec 2025."""
    d = pd.read_csv(YAHOO / f"{ticker}.csv", parse_dates=["date"])
    d = d[d["date"] <= pd.Timestamp(LAST_DAY)].dropna(subset=["open", "high", "low", "close"])
    d = d[(d["open"] > 0) & (d["close"] > 0)]
    return d[["date", "open", "high", "low", "close"]].reset_index(drop=True)


if __name__ == "__main__":
    for s in sys.argv[1:]:
        m = load_minutes(s)
        print(s, len(m), m.ts_event.min(), m.ts_event.max(), flush=True)
