"""Daily prices from Yahoo Finance's chart endpoint into data/yahoo/<TICKER>.csv (not committed; re-downloadable).

    python scripts/paper_strategies/fetch_yahoo.py SPY QQQ ...
"""
import sys, time, json, datetime as dt
from pathlib import Path
import requests, pandas as pd
OUT = Path(__file__).resolve().parents[2] / "data" / "yahoo"
URL = "https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=0&period2={p2}&interval=1d&events=div%2Csplit"


def get(t):
    r = requests.get(URL.format(t=t, p2=int(time.time())), headers={"User-Agent": "pa-lab/0.1 (research backtest)"}, timeout=30)
    r.raise_for_status()
    d = r.json()["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    df = pd.DataFrame({"date": pd.to_datetime(d["timestamp"], unit="s").normalize(), "open": q["open"], "high": q["high"],
                       "low": q["low"], "close": q["close"], "adjclose": d["indicators"]["adjclose"][0]["adjclose"],
                       "volume": q["volume"]})
    df["date"] = (pd.to_datetime(d["timestamp"], unit="s", utc=True).tz_convert(d["meta"]["exchangeTimezoneName"])).date
    return df.dropna(subset=["close"]).drop_duplicates("date", keep="last")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for t in sys.argv[1:]:
        df = get(t)
        df.to_csv(OUT / f"{t}.csv", index=False)
        print(t, len(df), df.date.iloc[0], df.date.iloc[-1], flush=True)
        time.sleep(1.5)
