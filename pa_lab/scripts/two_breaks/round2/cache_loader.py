import datetime as dt
from pathlib import Path
import pandas as pd
import fetch_dukascopy as fd
ROOT = Path("/home/user/for-claude/pa_lab")

def cached_minutes(sym):
    cache = ROOT / "vendor_cache" / "dukascopy"
    frames = []
    for f in sorted((cache / sym).glob("*_BID.bi5")):
        day = dt.date.fromisoformat(f.name[:10])
        if day > dt.date(2026, 11, 6):
            continue
        d = fd.decode(f.read_bytes(), day)
        if len(d):
            d = d[d.volume > 0]
            d["high"] = d[["open", "high", "close"]].max(axis=1); d["low"] = d[["open", "low", "close"]].min(axis=1)
            frames.append(d)
    return pd.concat(frames, ignore_index=True).drop_duplicates("ts_event").sort_values("ts_event").reset_index(drop=True)

