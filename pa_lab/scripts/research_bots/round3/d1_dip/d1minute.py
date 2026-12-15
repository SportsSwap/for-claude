"""R3-D1 stage 2 data: Dukascopy minutes -> regular-hours daily bars (close = 15:59 bar close) and the minute price
path between consecutive closes (COMMON_RULES.md). Reads lab-window minutes only inside the logged unlock."""
import datetime as dt
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
NY = "America/New_York"
LAST_DAY = dt.date(2026, 11, 6)
BOTA_CACHE = Path("/tmp/claude-0/s/721108676186/scratchpad/bota")
MY_CACHE = Path(os.environ.get("D1_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/d1cache"))


def load_minutes(sym):
    """1-minute bars (ts_event UTC, open, high, low, close) up to 6 Nov 2026, read under unlock('final_test')."""
    sys.path.insert(0, str(LAB)); sys.path.insert(0, str(LAB / "scripts"))
    sys.path.insert(0, str(LAB / "scripts" / "two_breaks" / "round2"))
    from lab.guard import unlock
    with unlock("final_test"):
        f1, f2 = BOTA_CACHE / f"{sym}_1m.parquet", MY_CACHE / f"{sym}_1m.parquet"
        if f1.exists():
            m = pd.read_parquet(f1)
        elif f2.exists():
            m = pd.read_parquet(f2)
        else:
            import cache_loader
            m = cache_loader.cached_minutes(sym)[["ts_event", "open", "high", "low", "close"]]
            MY_CACHE.mkdir(parents=True, exist_ok=True)
            m.to_parquet(f2)
    ts = pd.to_datetime(m["ts_event"], utc=True)
    keep = ts < pd.Timestamp(LAST_DAY + dt.timedelta(days=1), tz=NY).tz_convert("UTC")
    m = m[keep].reset_index(drop=True)
    return m[["ts_event", "open", "high", "low", "close"]]


def daily_and_path(m, tick=0.25, min_rth=300, tz=NY, open_min=570, close_min=960, min_share=None):
    """Daily regular-hours bars (09:30-15:59 NY, >= min_rth minutes) and the path dict: ts (ns), po/ph/pl/pc of every
    minute, seg[i]..seg[i+1]-1 = the minutes after day i-1's close minute up to and including day i's close minute."""
    m = m.sort_values("ts_event", kind="stable").reset_index(drop=True)
    o, h, l, c = (m[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    if tick:
        o, h, l, c = ((x / tick).round() * tick for x in (o, h, l, c))
        h = np.maximum(h, np.maximum(o, c)); l = np.minimum(l, np.minimum(o, c))
    loc = pd.to_datetime(m["ts_event"], utc=True).dt.tz_convert(tz).dt.tz_localize(None).to_numpy()
    day = loc.astype("datetime64[D]")
    mod = ((loc - day) // np.timedelta64(1, "m")).astype(np.int64)
    rth = (mod >= open_min) & (mod < close_min)
    if min_share is not None:
        min_rth = int(np.ceil(min_share * (close_min - open_min)))
    idx = np.flatnonzero(rth)
    g = pd.DataFrame({"day": day[idx], "i": idx, "h": h[idx], "l": l[idx]}).groupby("day")
    a = g.agg(n=("i", "size"), first=("i", "min"), last=("i", "max"), high=("h", "max"), low=("l", "min"))
    a = a[a.n >= min_rth]
    first, last = a["first"].to_numpy(), a["last"].to_numpy()
    d = pd.DataFrame({"date": pd.to_datetime(a.index), "open": o[first], "high": a.high.to_numpy(), "low": a.low.to_numpy(),
                      "close": c[last]}).reset_index(drop=True)
    seg = np.r_[0, last + 1].astype(np.int64)
    P = {"ts": pd.to_datetime(m["ts_event"], utc=True).dt.tz_localize(None).to_numpy().astype("datetime64[ns]").astype(np.int64),
         "po": o, "ph": h, "pl": l, "pc": c, "seg": seg}
    return d, P


def splice(warm, d, P):
    """Put Yahoo warm-up days (dates before d's first day) in front; each warm day's path is its own daily bar."""
    w = warm[warm.date < d.date.iloc[0]].reset_index(drop=True)
    nw = len(w)
    d2 = pd.concat([w[["date", "open", "high", "low", "close"]], d], ignore_index=True)
    P2 = {"ts": np.r_[np.zeros(nw, np.int64), P["ts"]],
          "po": np.r_[w.open.to_numpy(float), P["po"]], "ph": np.r_[w.high.to_numpy(float), P["ph"]],
          "pl": np.r_[w.low.to_numpy(float), P["pl"]], "pc": np.r_[w.close.to_numpy(float), P["pc"]],
          "seg": np.r_[np.arange(nw), nw + P["seg"]].astype(np.int64)}
    return d2, P2, nw
