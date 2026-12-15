"""Fetch Yahoo daily series for R3-D1 into data/yahoo/<T>.csv, cut at 2026-11-06 BEFORE saving (holdout never kept).

    python -I scripts/research_bots/round3/d1_dip/fetch.py ^NDX ^GSPC ^VIX ^VXN ^VIX3M
"""
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts" / "paper_strategies"))
import fetch_yahoo as fy  # noqa: E402

LAST = pd.Timestamp("2026-11-06")

if __name__ == "__main__":
    fy.OUT.mkdir(parents=True, exist_ok=True)
    for t in sys.argv[1:]:
        try:
            df = fy.get(t)
        except Exception as e:  # noqa: BLE001
            print(t, "FAILED", type(e).__name__, e, flush=True)
            continue
        df = df[pd.to_datetime(df["date"]) <= LAST]
        df.to_csv(fy.OUT / f"{t}.csv", index=False)
        print(t, len(df), df.date.iloc[0], df.date.iloc[-1], flush=True)
        time.sleep(2)
