"""R7-T3 data: Dukascopy minutes (cut at 31 Dec 2025 before anything else) as flat New York minute arrays with a
trading-day table (RTH 09:30-15:59 daily bars, 16:00-to-16:00 bars, ATR14), clock-time lookups, Yahoo series.

Minutes are read through round-5 r5m_data.load_minutes (parquet already cut at 1 Jan 2026 00:00 NY, inside the logged
LAB_UNLOCK=final_test unlock). Any DataFrame in that format (ts_event UTC, open, high, low, close, volume) works, so
the random-walk check runs through exactly the same code.
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
for p in (HERE, LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "round5" / "mnq"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import r7t3_cal as cal  # noqa: E402
import d2lib  # noqa: E402

NY = "America/New_York"
TICK = 0.25
CUT = pd.Timestamp("2026-01-01 05:00", tz="UTC")
LAST_DAY = np.datetime64("2025-12-31")
SCR = Path(os.environ.get("R7T3_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/r7t3"))
YAHOO = LAB / "data" / "yahoo"
MARKETS = {"ES": {"sym": "USA500IDXUSD", "usd_pt": 5.0, "cost": 0.75, "name": "MES", "nano_cost": 2.0, "nano_usd": 0.5},
           "NQ": {"sym": "USATECHIDXUSD", "usd_pt": 2.0, "cost": 1.12, "name": "MNQ", "nano_cost": 2.25,
                  "nano_usd": 0.2}}
RTH0, RTH1, HALF1 = 570, 959, 779          # 09:30 first bar, 15:59 last bar, 12:59 last bar on half days


class Mkt:
    """Flat minute arrays (t = New York local minutes since 1970) and a table of trading days."""

    def __init__(self, m, key="NQ", name=None):
        self.key = key
        self.name = name or key
        ts = pd.to_datetime(m["ts_event"], utc=True)
        keep = (ts < CUT).to_numpy()
        loc = ts[keep].dt.tz_convert(NY).dt.tz_localize(None).to_numpy().astype("datetime64[m]").astype(np.int64)
        order = np.argsort(loc, kind="stable")
        self.t = loc[order]
        o, h, l, c = (np.round(m[x].to_numpy(float)[keep][order] / TICK) * TICK for x in ("open", "high", "low", "close"))
        self.o, self.c = o, c
        self.h = np.maximum.reduce([h, o, c]); self.l = np.minimum.reduce([l, o, c])
        vol = m["volume"].to_numpy(float)[keep][order] if "volume" in m else np.ones(len(o))
        self.v = np.where(vol > 0, vol, 1.0)
        dayn = self.t // 1440
        mod = self.t % 1440
        rth = (mod >= RTH0) & (mod <= RTH1)
        ud, cnt = np.unique(dayn[rth], return_counts=True)
        udd = ud.astype("datetime64[D]")
        okcal = np.isin(udd, cal.nyse_days(str(udd[0]), str(min(udd[-1], LAST_DAY))))
        sel = (cnt >= 60) & okcal & (udd <= LAST_DAY)
        self.dn = ud[sel]                                    # day number (days since 1970)
        self.dates = self.dn.astype("datetime64[D]")
        self.half = np.isin(self.dates, cal.half_days(2012, 2026))
        endmod = np.where(self.half, HALF1, RTH1)
        # first RTH bar and last bar at/before the day's close
        self.rth_first = np.searchsorted(self.t, self.dn * 1440 + RTH0, side="left")
        self.rth_last = np.searchsorted(self.t, self.dn * 1440 + endmod, side="right") - 1
        n = len(self.dn)
        O = self.o[self.rth_first]; C = self.c[self.rth_last]
        H = np.empty(n); L = np.empty(n); XH = np.empty(n); XL = np.empty(n); XO = np.empty(n)
        cmh = self.h; cml = self.l
        for j in range(n):
            a, b = self.rth_first[j], self.rth_last[j]
            H[j] = cmh[a:b + 1].max(); L[j] = cml[a:b + 1].min()
            p = self.rth_last[j - 1] + 1 if j > 0 else a
            XO[j] = self.o[p]; XH[j] = cmh[p:b + 1].max(); XL[j] = cml[p:b + 1].min()
        self.dO, self.dH, self.dL, self.dC = O, H, L, C
        self.xO, self.xH, self.xL = XO, XH, XL
        self.atr = d2lib.atr(H, L, C, 14)                    # complete at each day's close
        self.atr_prev = np.r_[np.nan, self.atr[:-1]]
        self.prev_close = np.r_[np.nan, C[:-1]]
        self.ords = self.dates.astype("datetime64[D]").astype(object)
        self.ord = np.array([d.toordinal() for d in self.ords], np.int64)

    # ---------------------------------------------------------------- clock lookups
    def before(self, di, hhmm, within=10):
        """Index of the last bar strictly before hh:mm on trading day di (its close = 'the price at hh:mm'), or -1."""
        di = np.asarray(di)
        tgt = self.dn[di] * 1440 + (hhmm // 100) * 60 + hhmm % 100
        i = np.searchsorted(self.t, tgt, side="left") - 1
        ok = (i >= 0) & (self.t[np.maximum(i, 0)] >= tgt - within)
        return np.where(ok, i, -1)

    def at(self, di, hhmm, within=10):
        """Index of the first bar at/after hh:mm on day di (within `within` minutes), or -1."""
        di = np.asarray(di)
        tgt = self.dn[di] * 1440 + (hhmm // 100) * 60 + hhmm % 100
        i = np.searchsorted(self.t, tgt, side="left")
        i2 = np.minimum(i, len(self.t) - 1)
        ok = (i < len(self.t)) & (self.t[i2] < tgt + within)
        return np.where(ok, i2, -1)

    def price_before(self, di, hhmm):
        i = self.before(di, hhmm)
        return np.where(i >= 0, self.c[np.maximum(i, 0)], np.nan), i

    def day_of_index(self, i):
        """Trading-day index whose close bar is the first at/after minute index i."""
        return np.minimum(np.searchsorted(self.rth_last, i, side="left"), len(self.dn) - 1)


def load_market(key, use_cache=True):
    """Mkt for 'ES' or 'NQ' from the cut parquet (the read is logged under LAB_UNLOCK=final_test)."""
    import r5m_data
    m = r5m_data.load_minutes(MARKETS[key]["sym"])
    return Mkt(m, key, MARKETS[key]["name"])


# ------------------------------------------------------------------ Yahoo
def yahoo(ticker, col="close", start="1990-01-01"):
    d = pd.read_csv(YAHOO / f"{ticker}.csv")
    d["date"] = pd.to_datetime(d["date"]).values.astype("datetime64[D]")
    d = d[(d.date >= np.datetime64(start)) & (d.date <= LAST_DAY)].dropna(subset=[col])
    return pd.Series(d[col].to_numpy(float), index=d.date.values)


def align(series, dates, limit=4):
    """A daily series on `dates` (exact day, else the last value within `limit` days)."""
    s = series[~series.index.duplicated()].sort_index()
    idx = pd.DatetimeIndex(np.asarray(dates, "datetime64[D]"))
    if limit == 0:
        return s.reindex(idx).to_numpy(float)
    out = s.reindex(s.index.union(idx)).ffill(limit=limit).reindex(idx)
    return out.to_numpy(float)


def bond_index(dates):
    """IEF adjusted close where it exists (from 30 Jul 2002), else the synthetic 10-year par bond from ^TNX, joined."""
    dates = np.asarray(dates, "datetime64[D]")
    ief = align(yahoo("IEF", "adjclose"), dates)
    syn = d2lib.synthetic_bond_index(dates, end=str(LAST_DAY))
    first = np.flatnonzero(np.isfinite(ief))
    if len(first) == 0:
        return syn
    f = first[0]
    out = ief.copy()
    if f > 0:
        out[:f] = syn[:f] * ief[f] / syn[f]
    return out


def signal_legs(dates):
    """(stocks, bonds) total-return indices on `dates`: SPY adjusted close and bond_index."""
    return align(yahoo("SPY", "adjclose"), dates), bond_index(dates)


def vix_prev(dates):
    v = align(yahoo("^VIX"), dates)
    return np.r_[np.nan, v[:-1]]
