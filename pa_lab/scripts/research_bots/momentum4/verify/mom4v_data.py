"""Verifier's own data step for M06/M07: NQ minutes -> futures-day bars, Yahoo ^NDX warm-up. Written from
DECLARATION.md only, before any tester code was opened. 2026 rows are cut before anything is computed."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "bot_a"))
TMP = Path("/tmp/claude-0/s/721108676186/scratchpad/mom4v")


def minutes():
    """NQ minutes to 31 Dec 2025 (17:00 New York is the last bar used)."""
    f = TMP / "nq_to_2025.parquet"
    if not f.exists():
        import common  # bot_a; its load_minutes opens the logged unlock itself
        common.LAST_DAY = dt.date(2025, 12, 31)
        m = common.load_minutes("USATECHIDXUSD")
        TMP.mkdir(parents=True, exist_ok=True)
        m[["ts_event", "open", "high", "low", "close"]].to_parquet(f)
    m = pd.read_parquet(f)
    ny = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    m = m.assign(ny=ny)
    m = m[m["ny"] < pd.Timestamp("2025-12-31 17:00")]
    return m.sort_values("ny", kind="stable").reset_index(drop=True)


def daily(m, start_hour=18):
    """Futures-day bars. The day that starts at start_hour New York is named after the next calendar date;
    pieces that would be named Saturday or Sunday are joined to Monday."""
    d = (m["ny"] + pd.Timedelta(hours=24 - start_hour)).dt.normalize()
    wd = d.dt.weekday
    d = d + pd.to_timedelta(np.where(wd == 5, 2, np.where(wd == 6, 1, 0)), unit="D")
    g = m.groupby(d.to_numpy())
    b = g.agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("close", "size"),
              t0=("ny", "first"), t1=("ny", "last"))
    b.index.name = "day"
    return b


def yahoo_before(day):
    """^NDX daily closes strictly before `day`, read line by line, stopping at the first line on/after it."""
    rows = []
    with open(LAB / "data" / "yahoo" / "^NDX.csv") as f:
        next(f)
        for line in f:
            p = line.split(",")
            if p[0] >= str(pd.Timestamp(day).date()):
                break
            rows.append((pd.Timestamp(p[0]), float(p[4])))
    return pd.Series(dict(rows))


def close_series(b, warm=None):
    """Warm-up closes x one constant (last Yahoo close = first NQ open), then the NQ closes."""
    y = yahoo_before(b.index[0])
    if warm:
        y = y.iloc[-warm:]
    return pd.concat([y * (b["o"].iloc[0] / y.iloc[-1]), b["c"]])
