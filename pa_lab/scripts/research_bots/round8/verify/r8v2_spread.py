"""Verifier r8v2: measure the real Dukascopy XAUUSD bid/ask spread on a sample of days (ASK minute files are not in
the lab cache; a few are fetched into the scratch folder). Days: the 2nd Wednesday of Feb, May, Aug, Nov, 2013-2025
(never 2026). Spread per minute = ask close - bid close; reported by year and by London clock window."""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(LAB / "scripts"))
import fetch_dukascopy as fd  # noqa: E402

SCR = Path("/tmp/claude-0/s/721108676186/scratchpad/r8v2/askcache")
BIDC = LAB / "vendor_cache" / "dukascopy"


def days():
    out = []
    for y in range(2013, 2026):
        for mo in (2, 5, 8, 11):
            d = dt.date(y, mo, 8)
            while d.weekday() != 2:
                d += dt.timedelta(days=1)
            out.append(d)
    return [d for d in out if d.year <= 2025]


def main():
    fd.MIN_INTERVAL = 1.0
    fd.RETRY_WAIT = 5.0
    rows = []
    for d in days():
        ok = fd.try_fetch("XAUUSD", d, "ASK", SCR, tries=3)
        if not ok:
            print("refused", d, flush=True)
            continue
        a = fd.decode((SCR / "XAUUSD" / f"{d.isoformat()}_ASK.bi5").read_bytes(), d)
        b = fd.decode((BIDC / "XAUUSD" / f"{d.isoformat()}_BID.bi5").read_bytes(), d)
        if a.empty or b.empty:
            continue
        m = a.merge(b, on="ts_event", suffixes=("_a", "_b"))
        m = m[(m.volume_b > 0)]
        ldn = m.ts_event.dt.tz_convert("Europe/London")
        mod = ldn.dt.hour * 60 + ldn.dt.minute
        sp = (m.close_a - m.close_b).to_numpy()
        for name, lo, hi in (("asia 01:05-04:05", 65, 245), ("london/NY 04:05-19:00", 245, 1140), ("all", 0, 1440)):
            k = ((mod >= lo) & (mod < hi)).to_numpy()
            if k.any():
                rows.append({"day": d, "year": d.year, "window": name, "median": np.median(sp[k]),
                             "mean": sp[k].mean(), "p90": np.percentile(sp[k], 90), "n": int(k.sum())})
        print(d, "ok", flush=True)
    df = pd.DataFrame(rows)
    out = LAB / "results/research_bots/round8/t2/i08_london_breakout/verify_spread_sample.csv"
    df.to_csv(out, index=False)
    print(df.groupby(["year", "window"])[["median", "mean", "p90"]].mean().round(3).to_string())
    print(df.groupby("window")[["median", "mean", "p90"]].mean().round(3).to_string())


if __name__ == "__main__":
    main()
