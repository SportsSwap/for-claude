"""Verifier's own data code for the momentum-cross study (independent of momx_*).

NQ minutes via bot_a.common.load_minutes (logged unlock), cut BEFORE 1 Jan 2026 00:00 New York and cached cut.
Bars: tf-minute buckets of New York wall-clock time anchored at `anchor_h` (DST handled by using local time);
minutes in the 17:00 New York hour (futures halt) are dropped unless keep_halt=True.
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB / "scripts"))
sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "bot_a"))

NY = "America/New_York"
CUT = pd.Timestamp("2026-01-01 05:00", tz="UTC")   # 00:00 NY 1 Jan 2026
SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/momxv")
CUTFILE = SCR / "NQ_1m_to2025.parquet"


def load_nq():
    if CUTFILE.exists():
        from lab.guard import unlock
        with unlock("final_test"):
            m = pd.read_parquet(CUTFILE)
    else:
        import common  # bot_a common: reads inside unlock("final_test")
        m = common.load_minutes("USATECHIDXUSD")
        m["ts_event"] = pd.to_datetime(m["ts_event"], utc=True)
        m = m[m["ts_event"] < CUT].sort_values("ts_event").reset_index(drop=True)
        SCR.mkdir(parents=True, exist_ok=True)
        m.to_parquet(CUTFILE)
    m["ts_event"] = pd.to_datetime(m["ts_event"], utc=True)
    assert m["ts_event"].max() < CUT
    return m.reset_index(drop=True)


def make_bars(m, tf=240, anchor_h=18, keep_halt=False):
    """DataFrame: t_open (UTC first minute), t_close (UTC last minute + 1 min), o h l c, sday (session day ordinal,
    session = 18:00-17:00 NY, labelled by the date it ends), bucket id."""
    ts = pd.DatetimeIndex(m["ts_event"]).as_unit("ns")
    loc = ts.tz_convert(NY).tz_localize(None)
    locm = (loc.to_numpy().astype("datetime64[m]").astype(np.int64))   # local wall-clock minutes since epoch
    hour = loc.hour.to_numpy()
    keep = np.ones(len(m), bool) if keep_halt else (hour != 17)
    locm = locm[keep]
    o, h, l, c = (m[x].to_numpy(float)[keep] for x in ("open", "high", "low", "close"))
    t = ts.as_unit("ns").asi8[keep]
    bucket = (locm - anchor_h * 60) // tf
    st = np.r_[0, np.flatnonzero(np.diff(bucket) != 0) + 1]
    en = np.r_[st[1:], len(bucket)] - 1
    # session day: local time + 6h -> date (18:00 NY starts the next date's session)
    sday = ((locm[en] + 6 * 60) // 1440) + 719163
    b = pd.DataFrame({"t_open": t[st], "t_close": t[en] + 60 * 10 ** 9,
                      "o": o[st], "h": np.maximum.reduceat(h, st), "l": np.minimum.reduceat(l, st), "c": c[en],
                      "sday": sday, "bucket": bucket[st], "nmin": en - st + 1})
    return b
