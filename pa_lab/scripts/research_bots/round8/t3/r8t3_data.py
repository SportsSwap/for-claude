"""R8-T3 data: the ASX Sydney day-session grid, US (ES/NQ) RTH days and clock prices, Yahoo daily, caches.

AsxGrid(m): one row per Sydney date whose 09:50-16:30 day session has >= min_minutes bars; 400 one-minute slots
(09:50 .. 16:29). Missing minutes inside the session are forward-filled flat at the last close (none before the
session's first bar). P("hh:mm") = the price at hh:mm = close of slot hh:mm-1. dC = P(16:30). prevC = previous row's
dC unless a hole (> 120 h with no minutes at all) lies between. atr(n) = mean of the n PRIOR day true ranges.
full(a, b) = share of minutes in [a, b) with a real bar (the 80% rule).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
for p in (HERE, HERE.parent, LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "round5" / "mnq"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

SYD = "Australia/Sydney"
NY = "America/New_York"
SLOT0 = 9 * 60 + 50
NS = 400
HOLE_MIN = 120 * 60
SCR = Path(os.environ.get("R8T3_SCR", "/tmp/claude-0/s/721108676186/scratchpad/r8t3"))


def hm(s: str) -> int:
    a, b = s.split(":")
    return int(a) * 60 + int(b)


def slot(s: str) -> int:
    return hm(s) - SLOT0


class AsxGrid:
    def __init__(self, m: pd.DataFrame, min_minutes: int = 200):
        ts = pd.DatetimeIndex(pd.to_datetime(m.ts_event, utc=True)).as_unit("ns")
        loc = ts.tz_convert(SYD).tz_localize(None)
        mod = (loc.hour * 60 + loc.minute).to_numpy()
        keep = (mod >= SLOT0) & (mod < SLOT0 + NS)
        dates = loc.normalize().to_numpy().astype("datetime64[D]")
        dd = dates[keep]
        ud, cnt = np.unique(dd, return_counts=True)
        ok = ud[cnt >= min_minutes]
        row = np.searchsorted(ok, dd)
        rowc = np.minimum(row, len(ok) - 1)
        inn = (row < len(ok)) & (ok[rowc] == dd) if len(ok) else np.zeros(len(dd), bool)
        r, j = row[inn], (mod[keep] - SLOT0)[inn]
        nd = len(ok)
        self.dates = ok
        o = np.full((nd, NS), np.nan); h = o.copy(); lo = o.copy(); c = o.copy()
        src = np.flatnonzero(keep)[inn]
        o[r, j] = m.open.to_numpy(float)[src]; h[r, j] = m.high.to_numpy(float)[src]
        lo[r, j] = m.low.to_numpy(float)[src]; c[r, j] = m.close.to_numpy(float)[src]
        self.real = ~np.isnan(c)
        # forward fill inside each day (flat bars at the last close)
        idx = np.where(self.real, np.arange(NS)[None, :], -1)
        idx = np.maximum.accumulate(idx, axis=1)
        has = idx >= 0
        ii = np.where(has, idx, 0)
        cf = np.take_along_axis(c, ii, 1); cf[~has] = np.nan
        self.C = cf
        self.O = np.where(self.real, o, cf)
        self.H = np.where(self.real, h, cf)
        self.L = np.where(self.real, lo, cf)
        self.n = self.real.sum(1)
        self.dH = np.nanmax(self.H, 1)
        self.dL = np.nanmin(self.L, 1)
        self.dC = self.C[:, NS - 1]
        # holes: a gap > 120 h between minutes ending inside (previous day, this day]
        tmin = ts.asi8 // 60_000_000_000
        gi = np.flatnonzero(np.diff(tmin) > HOLE_MIN)
        gap_end_local = loc[gi + 1].normalize().to_numpy().astype("datetime64[D]")
        hb = np.zeros(nd, bool)
        if len(gi):
            k = np.searchsorted(ok, gap_end_local)          # first day on/after the end of the gap
            k = k[k < nd]
            hb[k] = True
        self.hole_before = hb
        self.prevC = np.r_[np.nan, self.dC[:-1]]
        self.prevC[hb] = np.nan
        self.year = self.dates.astype("datetime64[Y]").astype(int) + 1970
        self._atr = {}

    def __len__(self):
        return len(self.dates)

    def P(self, s: str) -> np.ndarray:
        """Price at hh:mm for every day (nan if the session had not started)."""
        return self.C[:, slot(s) - 1].copy()

    def full(self, a: str, b: str) -> np.ndarray:
        return self.real[:, slot(a):slot(b)].mean(1)

    def tr(self):
        pc = np.where(np.isnan(self.prevC), self.dC * np.nan, self.prevC)
        hi = np.where(np.isnan(pc), self.dH, np.maximum(self.dH, pc))
        lw = np.where(np.isnan(pc), self.dL, np.minimum(self.dL, pc))
        return hi - lw

    def atr(self, n: int) -> np.ndarray:
        if n not in self._atr:
            t = self.tr()
            cs = np.r_[0.0, np.cumsum(t)]
            a = np.full(len(t), np.nan)
            a[n:] = (cs[n:-1] - cs[:-n - 1]) / n
            self._atr[n] = a
        return self._atr[n]

    def utc_min(self, s: str, day_shift: int = 0) -> np.ndarray:
        """UTC minute number (since 1970) of Sydney clock time s on each row's date (+ day_shift calendar days)."""
        loc = pd.DatetimeIndex(self.dates + np.timedelta64(day_shift, "D")) + pd.Timedelta(minutes=hm(s))
        return pd.DatetimeIndex(loc).tz_localize(SYD).tz_convert("UTC").as_unit("ns").asi8 // 60_000_000_000


# ---------------------------------------------------------------- US side
class UsMinutes:
    """ES/NQ minutes: clock prices at UTC minutes and RTH day table (New York 09:30-16:00)."""

    def __init__(self, m: pd.DataFrame, min_minutes: int = 200):
        ts = pd.DatetimeIndex(pd.to_datetime(m.ts_event, utc=True)).as_unit("ns")
        self.tmin = ts.asi8 // 60_000_000_000
        self.c = m.close.to_numpy(float)
        loc = ts.tz_convert(NY).tz_localize(None)
        mod = (loc.hour * 60 + loc.minute).to_numpy()
        rth = (mod >= 570) & (mod < 960)
        d = pd.DataFrame({"date": loc.normalize()[rth], "h": m.high.to_numpy(float)[rth],
                          "l": m.low.to_numpy(float)[rth], "c": self.c[rth], "t": self.tmin[rth]})
        g = d.groupby("date").agg(n=("c", "size"), H=("h", "max"), L=("l", "min"), C=("c", "last"),
                                  tlast=("t", "max"))
        g = g[g.n >= min_minutes]
        self.dates = g.index.to_numpy().astype("datetime64[D]")
        self.H, self.L, self.C = g.H.to_numpy(), g.L.to_numpy(), g.C.to_numpy()
        pc = np.r_[np.nan, self.C[:-1]]
        gapd = np.r_[np.inf, np.diff(self.dates.astype(np.int64))]
        pc[gapd > 5] = np.nan                                  # previous close across a data hole is unknown
        self.prevC = pc
        rng = self.H - self.L
        self.ibs = np.where(rng > 0, (self.C - self.L) / np.where(rng > 0, rng, 1.0), 0.5)
        self.down = self.C < self.prevC
        self.up = self.C > self.prevC

    def price_at(self, target_min: np.ndarray, max_stale: int = 360) -> np.ndarray:
        """Close of the last minute bar that ENDS at or before each UTC minute (bar t covers [t, t+1))."""
        k = np.searchsorted(self.tmin, np.asarray(target_min) - 1, side="right") - 1
        out = np.where(k >= 0, self.c[np.maximum(k, 0)], np.nan)
        stale = np.asarray(target_min) - self.tmin[np.maximum(k, 0)]
        out[(k < 0) | (stale > max_stale)] = np.nan
        return out


def us_day_before(asx_dates, us_dates) -> np.ndarray:
    """Row in us_dates of the New York session the day before each ASX date (Monday -> Friday), -1 if missing."""
    a = np.asarray(asx_dates, "datetime64[D]")
    wd = (a.astype(np.int64) + 3) % 7                          # Monday = 0
    tgt = a - np.where(wd == 0, 3, 1).astype("timedelta64[D]")
    us = np.asarray(us_dates, "datetime64[D]")
    k = np.searchsorted(us, tgt)
    kc = np.minimum(k, len(us) - 1)
    return np.where((k < len(us)) & (us[kc] == tgt), kc, -1)


# ---------------------------------------------------------------- loaders with caches
def load_asx():
    f = SCR / "asx_minutes.pkl"
    if f.exists():
        return pd.read_pickle(f)
    sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round8"))
    import r8_markets as rm
    m = rm.load_minutes("ASX")
    SCR.mkdir(parents=True, exist_ok=True)
    m.to_pickle(f)
    return m


def load_us(sym: str):
    """ES = USA500IDXUSD, NQ = USATECHIDXUSD minutes to 31 Dec 2025, read inside the logged final_test unlock."""
    import r5m_data
    m = r5m_data.load_minutes({"ES": "USA500IDXUSD", "NQ": "USATECHIDXUSD"}[sym])
    return m[pd.to_datetime(m.ts_event, utc=True) < pd.Timestamp("2026-01-01 05:00", tz="UTC")].reset_index(drop=True)


def load_yahoo(t: str) -> pd.DataFrame:
    d = pd.read_csv(LAB / "data" / "yahoo" / f"{t}.csv", parse_dates=["date"])
    d = d[d.date <= pd.Timestamp("2025-12-31")].dropna(subset=["close"])
    return d[d.close > 0].reset_index(drop=True)
