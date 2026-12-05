"""Build and cache bars for the strategy search. Run from pa_lab with LAB_UNLOCK=final_test."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
LAB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LAB / "scripts"))
CACHE = Path("/tmp/strategy_search_cache")   # bar cache (rebuilt by bars.py)
CACHE.mkdir(exist_ok=True)

FUT_TFS = {"15m": 15, "1h": 60, "4h": 240, "1D": 0}
STOCK_TFS = {"5m": 5, "15m": 15, "1h": 60, "1D": 0}


def build(market):
    import wickless_backtest as wb
    m = wb.minutes(market)
    et = m["et"]
    out = {}
    # stock: regular hours
    hm = (et.dt.hour * 60 + et.dt.minute).to_numpy()
    k = hm - 570
    keep = (k >= 0) & (k < 390)
    s = m.loc[keep, ["open", "high", "low", "close"]].reset_index(drop=True)
    s["k"] = k[keep]
    s["day"] = et[keep].dt.date.map(lambda d: d.toordinal()).to_numpy()
    # drop short days (fewer than 300 minutes or missing the open)
    cnt = s.groupby("day")["k"].agg(["size", "min"])
    good = cnt.index[(cnt["size"] >= 300) & (cnt["min"] <= 5)]
    s = s[s["day"].isin(set(good))].reset_index(drop=True)
    for name, tf in STOCK_TFS.items():
        out[("stock", name)] = agg(s, tf)
    # futures-style 24h from 2019
    f = m[m["et"] >= pd.Timestamp("2019-01-01", tz="America/New_York")].reset_index(drop=True)
    et2 = f["et"]
    hm2 = (et2.dt.hour * 60 + et2.dt.minute).to_numpy()
    f = f[["open", "high", "low", "close"]].copy()
    f["k"] = (hm2 - 1080) % 1440
    f["day"] = (et2 + pd.Timedelta(hours=6)).dt.date.map(lambda d: d.toordinal()).to_numpy()
    cnt = f.groupby("day").size()
    f = f[f["day"].isin(set(cnt.index[cnt >= 600]))].reset_index(drop=True)
    for name, tf in FUT_TFS.items():
        out[("fut", name)] = agg(f, tf)
    for (kind, name), b in out.items():
        b.to_parquet(CACHE / f"{market}_{kind}_{name}.parquet")
        print(market, kind, name, len(b), flush=True)


def agg(s, tf):
    slot = np.zeros(len(s), dtype=np.int64) if tf == 0 else s["k"].to_numpy() // tf
    g = s.assign(slot=slot).groupby(["day", "slot"], sort=True)
    b = g.agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), k=("k", "first"), klast=("k", "last")).reset_index()
    return b


STOCK_START = 734921   # 2013-05-23: the free data has a hole from 2013-02-25 to 2013-05-22, so stock bars start after it


def load(market, kind, tf):
    b = pd.read_parquet(CACHE / f"{market}_{kind}_{tf}.parquet")
    if kind == "stock":
        b = b[b["day"] >= STOCK_START].reset_index(drop=True)
    return b


if __name__ == "__main__":
    for mk in ("NQ", "ES"):
        build(mk)
