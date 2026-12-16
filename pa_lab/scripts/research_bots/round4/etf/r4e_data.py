"""R4-E data: Yahoo daily (total-return scaled, cut at 2026-11-06) and MNQ 16:00 daily bars from Dukascopy minutes."""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
YAHOO = LAB / "data" / "yahoo"
MEMBERS = YAHOO / "r4e_ndx_members"
LAST = pd.Timestamp("2025-12-31")   # user, 2026-12-16: lab stops at 31 Dec 2025
CACHE = Path(os.environ.get("R4E_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/r4e"))
sys.path.insert(0, str(HERE))
import r4e_core as rc  # noqa: E402


def yahoo(sym, adjusted=True, folder=YAHOO):
    d = pd.read_csv(Path(folder) / f"{sym}.csv", parse_dates=["date"])
    d = d[d.date <= LAST].dropna(subset=["open", "high", "low", "close"])
    d = d[(d.open > 0) & (d.close > 0)].reset_index(drop=True)
    f = (d.adjclose / d.close).to_numpy() if adjusted and "adjclose" in d else np.ones(len(d))
    out = pd.DataFrame({"date": d.date, "o": d.open * f, "h": d.high * f, "l": d.low * f, "c": d.close * f,
                        "v": d.volume.fillna(0).to_numpy(float) if "volume" in d else 0.0})
    out["h"] = out[["o", "h", "c"]].max(axis=1); out["l"] = out[["o", "l", "c"]].min(axis=1)
    return out.reset_index(drop=True)


def bars_of(df):
    b = rc.Bars(df.o, df.h, df.l, df.c, df.v if "v" in df else None)
    for a in ("os", "hs", "ls"):
        if a in df:
            setattr(b, a, df[a].to_numpy(float))
    return b


def mnq_daily():
    """16:00 NY daily bars of the Nasdaq-100 CFD: o = 09:30 open, h/l = regular hours, c = 15:59 close,
    os/hs/ls = whole span since the previous 16:00 close (overnight included). ^NDX Yahoo bars before the first
    minute day are spliced in as warm-up (flag warm=True; never traded or scored)."""
    f = CACHE / "mnq_daily.parquet"
    if not f.exists():
        sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round3" / "d1_dip"))
        import d1minute as dm
        m = dm.load_minutes("USATECHIDXUSD")            # reads inside unlock("final_test"), cut at 6 Nov 2026
        m = m[pd.to_datetime(m.ts_event, utc=True) < pd.Timestamp("2026-01-01", tz="America/New_York")]
        m = m.reset_index(drop=True)                     # lab stops at 31 Dec 2025 (user, 2026-12-16)
        d, P = dm.daily_and_path(m)
        seg = P["seg"]
        os_ = P["po"][seg[:-1]]
        hs = np.maximum.reduceat(P["ph"], seg[:-1]); ls = np.minimum.reduceat(P["pl"], seg[:-1])
        d = d.rename(columns={"open": "o", "high": "h", "low": "l", "close": "c"})
        d["os"], d["hs"], d["ls"] = os_, np.maximum(hs, d.h), np.minimum(ls, d.l)
        CACHE.mkdir(parents=True, exist_ok=True)
        d.to_parquet(f)
    d = pd.read_parquet(f)
    d = d[d.date <= LAST]
    w = yahoo("^NDX", adjusted=False)
    w = w[w.date < d.date.iloc[0]].tail(400)
    w = w.assign(os=w.o, hs=w.h, ls=w.l, warm=True)
    d = d.assign(warm=False, v=np.nan)
    return pd.concat([w[["date", "o", "h", "l", "c", "os", "hs", "ls", "v", "warm"]],
                      d[["date", "o", "h", "l", "c", "os", "hs", "ls", "v", "warm"]]], ignore_index=True)
