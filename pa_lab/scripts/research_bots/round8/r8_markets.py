"""Round 8 markets: gold (Dukascopy XAUUSD, spot gold CFD) and the ASX 200 (Dukascopy AUSIDXAUD, index CFD).

    import r8_markets as rm
    m = rm.load_minutes("GOLD")          # or "ASX": ts_event (UTC), open, high, low, close, volume
    S = rm.day_sessions(m, "ASX")        # one row per Sydney day session 09:50-16:30 (gold: COMEX 08:20-13:30 NY)
    P = rm.build_path(m, "ASX")          # arrays like round 7's build_path, local minutes in the market's zone

Same column format as scripts/noise_band_qqq.py load_minutes. Data: Dec 2012 - Dec 2025 only (the user keeps 2026
unseen): rows whose LOCAL date (New York for gold, Sydney for ASX) is in 2026 are always dropped here.
Source: vendor_input/dukascopy_r8/<M>_1m_backadjusted.parquet (scripts/fetch_dukascopy.py --markets GOLD,ASX),
else decoded straight from vendor_cache/dukascopy/<SYM>/*.bi5. Bid prices, tick volume. See round8/DATA.md.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
if str(LAB / "scripts") not in sys.path:
    sys.path.insert(0, str(LAB / "scripts"))

SRC = LAB / "vendor_input" / "dukascopy_r8"
CACHE = LAB / "vendor_cache" / "dukascopy"
LAST_LOCAL_DAY = pd.Timestamp("2025-12-31")
GAP_MIN = 5 * 1440          # lab rule: close any position before a data gap longer than 5 days
COLS = ["ts_event", "open", "high", "low", "close", "volume"]

# Costs (round 8 brief): gold on MGC ($10/pt) = 1 tick (0.10) + $0.62 commission per side;
# ASX on SPI 200 (AP, A$25/pt) = 1 tick (1 point) + A$3 per side (mini AM is A$5/pt: 2 + 6/5 = 3.2 pts a round trip).
MARKETS = {
    "GOLD": {"sym": "XAUUSD", "tz": "America/New_York", "day_session": ("08:20", "13:30"),
             "usd_per_pt": 10.0, "tick": 0.10, "rt_pts": 2 * 0.10 + 2 * 0.62 / 10.0, "name": "MGC (micro gold)"},
    "ASX": {"sym": "AUSIDXAUD", "tz": "Australia/Sydney", "day_session": ("09:50", "16:30"),
            "usd_per_pt": 25.0, "tick": 1.0, "rt_pts": 2 * 1.0 + 2 * 3.0 / 25.0, "name": "AP (SPI 200, A$)"},
}


def _clean(df: pd.DataFrame, market: str) -> pd.DataFrame:
    m = df[COLS].copy()
    m["ts_event"] = pd.to_datetime(m["ts_event"], utc=True)
    m = m[m.volume > 0]
    m["high"] = m[["open", "high", "close"]].max(axis=1)
    m["low"] = m[["open", "low", "close"]].min(axis=1)
    loc_day = m.ts_event.dt.tz_convert(MARKETS[market]["tz"]).dt.tz_localize(None).dt.normalize()
    m = m[loc_day <= LAST_LOCAL_DAY]                       # 2026 (local) stays unseen
    return m.drop_duplicates("ts_event").sort_values("ts_event").reset_index(drop=True)


def _from_cache(sym: str, cache: Path) -> pd.DataFrame:
    import datetime as dt
    import fetch_dukascopy as fd
    parts = []
    for f in sorted((cache / sym).glob("*_BID.bi5")):
        blob = f.read_bytes()
        if blob:
            parts.append(fd.decode(blob, dt.date.fromisoformat(f.name[:10])))
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=COLS)


def load_minutes(market: str, src: Path | None = None, cache: Path | None = None) -> pd.DataFrame:
    """All minutes for GOLD or ASX (UTC timestamps), Dec 2012 .. 31 Dec 2025 local, zero-volume minutes dropped."""
    sym = MARKETS[market]["sym"]                           # KeyError for an unknown market
    f = Path(src or SRC) / f"{market}_1m_backadjusted.parquet"
    raw = pd.read_parquet(f) if f.exists() else _from_cache(sym, Path(cache or CACHE))
    return _clean(raw, market)


def find_gaps(m: pd.DataFrame, min_hours: float = 24 * 5) -> pd.DataFrame:
    """Gaps between consecutive minutes longer than min_hours: columns start, end (UTC, last/first bar), hours."""
    t = pd.DatetimeIndex(m.ts_event)
    d = (t[1:] - t[:-1]) / pd.Timedelta("1h")
    k = np.flatnonzero(np.asarray(d) > min_hours)
    return pd.DataFrame({"start": t[k], "end": t[k + 1], "hours": np.asarray(d)[k]})


def _hm(s: str) -> int:
    h, mi = s.split(":")
    return int(h) * 60 + int(mi)


def day_sessions(m: pd.DataFrame, market: str, min_minutes: int = 200, hours: tuple | None = None) -> pd.DataFrame:
    """One row per local date with bars in the day session [start, end) local time (ASX 09:50-16:30 Sydney, gold
    COMEX 08:20-13:30 New York; pass hours=("HH:MM","HH:MM") to change). Columns: date, open, high, low, close,
    n (minutes), first_local, last_local (bar start times), first_i, last_i (row numbers in m). Days with fewer
    than min_minutes bars are dropped (half days and data holes - check last_local when it matters)."""
    a, b = (_hm(x) for x in (hours or MARKETS[market]["day_session"]))
    loc = m.ts_event.dt.tz_convert(MARKETS[market]["tz"]).dt.tz_localize(None)
    mod = (loc.dt.hour * 60 + loc.dt.minute).to_numpy()
    keep = (mod >= a) & (mod < b)
    idx = np.flatnonzero(keep)
    d = pd.DataFrame({"date": loc.dt.normalize().to_numpy()[idx], "i": idx, "loc": loc.to_numpy()[idx],
                      "h": m.high.to_numpy()[idx], "l": m.low.to_numpy()[idx]})
    g = d.groupby("date").agg(n=("i", "size"), first_i=("i", "min"), last_i=("i", "max"), high=("h", "max"),
                              low=("l", "min"), first_local=("loc", "min"), last_local=("loc", "max"))
    g = g[g.n >= min_minutes]
    out = pd.DataFrame({"date": g.index, "open": m.open.to_numpy()[g.first_i.to_numpy()],
                        "high": g.high.to_numpy(), "low": g.low.to_numpy(),
                        "close": m.close.to_numpy()[g.last_i.to_numpy()], "n": g.n.to_numpy(),
                        "first_local": g.first_local.to_numpy(), "last_local": g.last_local.to_numpy(),
                        "first_i": g.first_i.to_numpy(), "last_i": g.last_i.to_numpy()})
    return out.reset_index(drop=True)


def build_path(m: pd.DataFrame, market: str) -> dict:
    """Arrays like round 7's r7t1_data.build_path: ts (UTC ns), po/ph/pl/pc, loc (local wall-clock minutes since
    1970 in the market's zone), gap (True on the first bar after a gap longer than 5 days)."""
    ts = pd.DatetimeIndex(m.ts_event).as_unit("ns").asi8.astype(np.int64)
    loc = pd.DatetimeIndex(m.ts_event).tz_convert(MARKETS[market]["tz"]).tz_localize(None)
    utc_min = ts // 60_000_000_000
    return {"ts": ts, "po": m.open.to_numpy(float), "ph": m.high.to_numpy(float), "pl": m.low.to_numpy(float),
            "pc": m.close.to_numpy(float), "loc": loc.to_numpy().astype("datetime64[m]").astype(np.int64),
            "gap": np.r_[False, np.diff(utc_min) > GAP_MIN]}
