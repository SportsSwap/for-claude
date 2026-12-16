"""R4-C data (DECLARATION.md): 1-hour base bars for Binance coins (UTC days) and Nasdaq-100 (18:00-17:00 New York
sessions), and 4h / 8h bars built from them.

A base frame has: o, h, l, c, v, day (date ordinal of the day / session label), slot (hour index inside the day:
UTC hour for crypto, hours since 18:00 NY for NQ), t (UTC hour start, epoch hours). 4h bars group slot // 4 and 8h bars
slot // 8 inside each day, so NQ's last bars are 14-17 (3h) and 10-17 (7h) as declared.
"""
import datetime as dt
import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

COINS = ("BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT", "ADAUSDT", "DOGEUSDT", "LTCUSDT")
LAST_DAY = dt.date(2025, 12, 31)          # user, 2026-12-16: all of 2026 kept unseen
END_UTC = pd.Timestamp("2026-01-01", tz="UTC")
NY = "America/New_York"
EPOCH_ORD = 719163          # date(1970, 1, 1).toordinal()


# ------------------------------------------------------------------ Binance
def read_kline_zip(raw: bytes) -> pd.DataFrame:
    """One Binance kline zip -> ts (UTC), open, high, low, close, volume. Handles ms and us timestamps, and a header."""
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name = z.namelist()[0]
        txt = z.read(name)
    d = pd.read_csv(io.BytesIO(txt), header=None, usecols=range(6),
                    names=["t", "open", "high", "low", "close", "volume"])
    d = d[pd.to_numeric(d["t"], errors="coerce").notna()]
    t = d["t"].astype(np.int64).to_numpy()
    unit = np.where(t > 10 ** 14, 1000, 1)               # microseconds from 2025 on
    out = pd.DataFrame({"ts": pd.to_datetime(t // unit, unit="ms", utc=True)})
    for k in ("open", "high", "low", "close", "volume"):
        out[k] = d[k].astype(float).to_numpy()
    return out


def load_coin(raw_dir: Path, sym: str) -> pd.DataFrame:
    frames = [read_kline_zip(f.read_bytes()) for f in sorted((Path(raw_dir) / sym).glob("*.zip"))]
    m = pd.concat(frames, ignore_index=True)
    m = m[m.ts < END_UTC].drop_duplicates("ts").sort_values("ts").reset_index(drop=True)
    return m


def crypto_base(m: pd.DataFrame) -> pd.DataFrame:
    """Hourly klines -> base frame (day = UTC date ordinal, slot = UTC hour)."""
    hrs = ((m["ts"] - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(hours=1)).to_numpy(np.int64)
    return pd.DataFrame({"o": m["open"].to_numpy(float), "h": m["high"].to_numpy(float),
                         "l": m["low"].to_numpy(float), "c": m["close"].to_numpy(float),
                         "v": m["volume"].to_numpy(float), "day": hrs // 24 + EPOCH_ORD, "slot": hrs % 24, "t": hrs})


# ------------------------------------------------------------------ Nasdaq-100 (Dukascopy minutes)
def nq_base(m: pd.DataFrame) -> pd.DataFrame:
    """1-minute bars (ts_event UTC, open..close, volume) -> 1h base bars on 18:00-17:00 NY sessions (weekdays),
    labelled by the session's end date; slot = hours since 18:00 NY (0..22)."""
    ts = pd.to_datetime(m["ts_event"], utc=True)
    utc_min = ((ts - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(minutes=1)).to_numpy(np.int64)
    loc = ts.dt.tz_convert(NY).dt.tz_localize(None).to_numpy() + np.timedelta64(6, "h")
    dayn = loc.astype("datetime64[D]")
    smin = ((loc - dayn) // np.timedelta64(1, "m")).astype(np.int64)
    sess = dayn.astype(np.int64) + EPOCH_ORD
    wd = (dayn.astype(np.int64) + 3) % 7
    keep = (smin < 1380) & (wd < 5) & (sess <= LAST_DAY.toordinal())
    slot = smin // 60
    df = pd.DataFrame({"day": sess[keep], "slot": slot[keep], "o": m["open"].to_numpy(float)[keep],
                       "h": m["high"].to_numpy(float)[keep], "l": m["low"].to_numpy(float)[keep],
                       "c": m["close"].to_numpy(float)[keep], "v": m["volume"].to_numpy(float)[keep],
                       "t": ((utc_min - (smin - slot * 60)) // 60)[keep]})
    df = df.sort_values(["day", "slot", "t"], kind="stable")
    b = df.groupby(["day", "slot"], sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"),
                                                  v=("v", "sum"), t=("t", "first")).reset_index()
    return b[["o", "h", "l", "c", "v", "day", "slot", "t"]]


# ------------------------------------------------------------------ bigger bars
def tf_bars(b: pd.DataFrame, hours: int) -> pd.DataFrame:
    """Base frame -> bars of `hours` (4 or 8) grouped by (day, slot // hours): o, h, l, c, v, day, first_b, last_b."""
    day = b["day"].to_numpy()
    key = b["slot"].to_numpy() // hours
    brk = np.r_[True, (day[1:] != day[:-1]) | (key[1:] != key[:-1])]
    first = np.flatnonzero(brk)
    last = np.r_[first[1:] - 1, len(b) - 1]
    h, l, v = (b[x].to_numpy(float) for x in ("h", "l", "v"))
    return pd.DataFrame({"o": b["o"].to_numpy(float)[first], "h": np.maximum.reduceat(h, first),
                         "l": np.minimum.reduceat(l, first), "c": b["c"].to_numpy(float)[last],
                         "v": np.add.reduceat(v, first), "day": day[first], "first_b": first, "last_b": last})
