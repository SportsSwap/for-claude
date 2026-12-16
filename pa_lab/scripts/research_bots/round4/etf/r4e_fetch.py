"""R4-E: Yahoo daily into data/yahoo/<T>.csv, cut at 2026-11-06 (nothing later is kept). Retries on 429.

    python -I scripts/research_bots/round4/etf/r4e_fetch.py IWM GLD XLP
"""
import sys, time
from pathlib import Path
import pandas as pd
import requests

LAB = Path(__file__).resolve().parents[4]
OUT = LAB / "data" / "yahoo"
LAST = "2025-12-31"   # user, 2026-12-16
HOSTS = ["query2", "query1"]
URL = "https://{h}.finance.yahoo.com/v8/finance/chart/{t}?period1=0&period2={p2}&interval=1d&events=div%2Csplit"


def get(t, tries=6):
    for k in range(tries):
        h = HOSTS[k % 2]
        r = requests.get(URL.format(h=h, t=t, p2=int(time.time())),
                         headers={"User-Agent": "Mozilla/5.0 (research backtest)"}, timeout=30)
        if r.status_code == 429:
            time.sleep(5 * (k + 1)); continue
        r.raise_for_status()
        d = r.json()["chart"]["result"][0]
        q = d["indicators"]["quote"][0]
        df = pd.DataFrame({"open": q["open"], "high": q["high"], "low": q["low"], "close": q["close"],
                           "adjclose": d["indicators"]["adjclose"][0]["adjclose"], "volume": q["volume"]})
        df.insert(0, "date", (pd.to_datetime(d["timestamp"], unit="s", utc=True)
                              .tz_convert(d["meta"]["exchangeTimezoneName"])).date)
        df = df.dropna(subset=["close"]).drop_duplicates("date", keep="last")
        return df[pd.to_datetime(df.date) <= pd.Timestamp(LAST)]
    raise RuntimeError(f"{t}: still rate limited")


if __name__ == "__main__":
    dest = Path(sys.argv[1]) if sys.argv[1].startswith("--out=") is False else None
    args = sys.argv[1:]
    out = OUT
    if args and args[0].startswith("--out="):
        out = Path(args[0][6:]); args = args[1:]
    out.mkdir(parents=True, exist_ok=True)
    for t in args:
        try:
            df = get(t)
        except Exception as e:  # keep going on one bad ticker
            print(t, "FAILED", e, flush=True); continue
        df.to_csv(out / f"{t}.csv", index=False)
        print(t, len(df), df.date.iloc[0], df.date.iloc[-1], flush=True)
        time.sleep(1.5)
