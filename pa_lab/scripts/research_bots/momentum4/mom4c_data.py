"""M15 data: NQ minutes Dec 2012 - 31 Dec 2025 (2026 never read) and the Yahoo ^NDX daily warm-up.

Minutes come through scripts/research_bots/bot_a/common.py load_minutes inside the lab's logged unlock (needs
LAB_UNLOCK=final_test). Its cache folder is pointed (BOTA_CACHE) at a scratch folder whose USATECHIDXUSD file is
the round-5 copy that was cut at 31 Dec 2025 before it was written, so no 2026 minute is read; the frame is cut
again at 00:00 New York 1 Jan 2026 to be sure.
"""
import datetime as dt
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
SCR = Path(os.environ.get("MOM4C_SCR", "/tmp/claude-0/s/721108676186/scratchpad/mom4c"))
NQ_TO2025 = Path("/tmp/claude-0/s/721108676186/scratchpad/r5m/USATECHIDXUSD_1m_to2025.parquet")
YAHOO_NDX = LAB / "data" / "yahoo" / "^NDX.csv"
CUT = pd.Timestamp("2026-01-01 05:00", tz="UTC")          # 00:00 New York, 1 Jan 2026


def load_nq():
    cache = SCR / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    link = cache / "USATECHIDXUSD_1m.parquet"
    if not link.exists():
        link.symlink_to(NQ_TO2025)
    os.environ["BOTA_CACHE"] = str(cache)
    sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "bot_a"))
    import common as C
    C.CACHE = cache
    m = C.load_minutes("USATECHIDXUSD")
    m["ts_event"] = pd.to_datetime(m["ts_event"], utc=True)
    m = m[m["ts_event"] < CUT].sort_values("ts_event").reset_index(drop=True)
    return m[["ts_event", "open", "high", "low", "close"]]


def read_yahoo(path=YAHOO_NDX, before=None):
    """(day ordinals, closes) of a Yahoo daily csv, read line by line; stops at the first 2026 line (never parsed)
    and keeps only days before `before` (an ordinal) if given."""
    days, cl = [], []
    with open(path) as f:
        f.readline()
        for line in f:
            if line.startswith("2026"):
                break
            p = line.rstrip("\n").split(",")
            if len(p) < 5 or p[4] in ("", "null"):
                continue
            d = dt.date.fromisoformat(p[0]).toordinal()
            if before is not None and d >= before:
                continue
            days.append(d); cl.append(float(p[4]))
    return np.array(days, np.int64), np.array(cl, float)


def warmup(D, c, path=YAHOO_NDX):
    """Yahoo closes before the first NQ daily bar, times one constant so the Yahoo close on the splice day (the first
    NQ day, or the last Yahoo day before it) equals the NQ close of that first day."""
    yd, yc = read_yahoo(path, before=int(D[0]) + 1)
    k = c[0] / yc[-1]
    msk = yd < D[0]
    return yd[msk], yc[msk] * k
