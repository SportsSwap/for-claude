"""R8-T4 gold / ASX market tables (results/research_bots/round8/t4/COMMON_DECLARATION.md).

LMkt works like round 7's r7t3_data.Mkt (so r7t3_ideas.minute_trades and r7t3_engine.exit_walk run on it unchanged),
but for any market zone:
- t = UTC minutes since 1970 (exact holds and data-hole checks across daylight-saving changes); clock lookups take a
  local time in any zone (New York, London, Sydney) and convert it per date.
- Trading days end at `day_end` local time: gold 17:00 New York (a gold day = 18:00 the evening before .. 16:59, dated by
  its 17:00 close), ASX 16:30 Sydney (SPI day session close; the night session belongs to the next day). Bars falling on a
  non-trading date (weekend, holiday) join the next kept day. A day is kept if its day session has >= min_bars bars.
- rth_first / rth_last = first bar of the day / its close bar (last bar before day_end); sess_n = bars inside the day
  session window; full = sess_n >= 80% of the median (round8/DATA.md rule for thin ASX days).
- hole_before[j]: a gap of more than 120 h in the minutes inside day j (the lab's > 5-day rule; ASX has three).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
D2 = LAB / "scripts" / "research_bots" / "round3" / "d2_flows"
for p in (HERE, D2, LAB, LAB / "scripts", LAB / "scripts" / "research_bots" / "round8"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import d2lib  # noqa: E402

HOLE_MIN = 5 * 1440
SPEC = {"GOLD": dict(tz="America/New_York", day_end=1020, sess=(500, 810), tick=0.10, name="MGC"),
        "ASX": dict(tz="Australia/Sydney", day_end=990, sess=(590, 990), tick=None, name="SPI AP")}


def _hm(hhmm):
    return (hhmm // 100) * 60 + hhmm % 100


def utc_minutes(dates, hhmm, tz):
    """UTC minute (since 1970) of local wall-clock time hh:mm in zone tz on each date (DST handled per date)."""
    d = pd.DatetimeIndex(np.asarray(dates, "datetime64[D]")) + pd.Timedelta(minutes=_hm(hhmm))
    u = d.tz_localize(tz, ambiguous="NaT", nonexistent="shift_forward").tz_convert("UTC").tz_localize(None)
    return np.asarray(u.values.astype("datetime64[m]").astype(np.int64))


class LMkt:
    def __init__(self, m, key, tz=None, day_end=None, sess=None, tick=None, min_bars=60, name=None):
        sp = SPEC.get(key, {})
        self.key = key
        self.name = name or sp.get("name", key)
        self.tz = tz or sp["tz"]
        self.day_end = sp["day_end"] if day_end is None else day_end
        s0, s1 = sp["sess"] if sess is None else sess
        tick = sp.get("tick") if tick is None else tick
        ts = pd.DatetimeIndex(pd.to_datetime(m["ts_event"], utc=True)).as_unit("ns")
        order = np.argsort(ts.asi8, kind="stable")
        ts = ts[order]
        self.t = (ts.asi8 // 60_000_000_000).astype(np.int64)
        loc = ts.tz_convert(self.tz).tz_localize(None)
        lmin = loc.values.astype("datetime64[m]").astype(np.int64)
        px = {x: m[x].to_numpy(float)[order] for x in ("open", "high", "low", "close")}
        if tick:
            px = {x: np.round(v / tick) * tick for x, v in px.items()}
        self.o, self.c = px["open"], px["close"]
        self.h = np.maximum.reduce([px["high"], self.o, self.c]); self.l = np.minimum.reduce([px["low"], self.o, self.c])
        ldate = lmin // 1440
        mod = lmin % 1440
        cand = ldate + (mod >= self.day_end)                       # trading-day candidate (days since 1970)
        insess = (mod >= s0) & (mod < s1)
        ud, cnt = np.unique(cand[insess], return_counts=True)
        wd = (ud + 3) % 7                                          # 0 = Monday
        keep = (cnt >= min_bars) & (wd < 5)
        self.dn = ud[keep]
        self.dates = self.dn.astype("datetime64[D]")
        self.sess_n = cnt[keep]
        self.full = self.sess_n >= 0.8 * np.median(self.sess_n)
        n = len(self.dn)
        # each bar -> first kept day on/after its candidate day (weekend / holiday bars join the next day)
        dayi = np.searchsorted(self.dn, cand, side="left")
        self.bar_day = dayi
        valid = dayi < n
        self.rth_first = np.searchsorted(dayi, np.arange(n), side="left")
        self.rth_last = np.searchsorted(dayi, np.arange(n), side="right") - 1
        # the close bar must be on the day's own date (not a weekend bar) - it is, since bars of a later candidate
        # day only join if that candidate day was not kept; those bars come before the kept day's own bars
        self.sess_first = np.full(n, -1); self.sess_last = np.full(n, -1)
        si = np.flatnonzero(insess & valid & (cand == np.where(valid, self.dn[np.minimum(dayi, n - 1)], -1)))
        sd = dayi[si]
        f = np.searchsorted(sd, np.arange(n), side="left"); l_ = np.searchsorted(sd, np.arange(n), side="right") - 1
        has = l_ >= f
        self.sess_first[has] = si[f[has]]; self.sess_last[has] = si[l_[has]]
        a, b = self.rth_first, self.rth_last
        H = np.maximum.reduceat(self.h, a) if n else np.zeros(0)
        L = np.minimum.reduceat(self.l, a) if n else np.zeros(0)
        # reduceat over [a_j, a_{j+1}) = the day's bars (bars after the last day are beyond rth_last of the last day)
        H[-1] = self.h[a[-1]:b[-1] + 1].max(); L[-1] = self.l[a[-1]:b[-1] + 1].min()
        self.xO, self.xH, self.xL, self.dC = self.o[a], H, L, self.c[b]
        sh = np.array([self.h[x:y + 1].max() if x >= 0 else np.nan for x, y in zip(self.sess_first, self.sess_last)])
        sl = np.array([self.l[x:y + 1].min() if x >= 0 else np.nan for x, y in zip(self.sess_first, self.sess_last)])
        self.sH, self.sL = sh, sl
        self.sC = np.where(self.sess_last >= 0, self.c[np.maximum(self.sess_last, 0)], np.nan)
        self.atr_day = d2lib.atr(H, L, self.dC, 14)                # 24 h day
        self.atr_sess = d2lib.atr(np.where(np.isfinite(sh), sh, H), np.where(np.isfinite(sl), sl, L), self.dC, 14)
        self.atr = self.atr_day
        self.atr_prev = np.r_[np.nan, self.atr[:-1]]
        gaps = np.flatnonzero(np.diff(self.t) > HOLE_MIN) + 1      # first bar after a > 5-day gap
        self.hole_before = np.zeros(n, bool)
        gd = dayi[gaps]
        self.hole_before[gd[gd < n]] = True
        self.half = np.zeros(n, bool)

    def __len__(self):
        return len(self.dn)

    # ---------------------------------------------------------------- clock lookups (local time, any zone)
    def _target(self, di, hhmm, tz):
        di = np.asarray(di, np.int64)
        return utc_minutes(self.dates[di], hhmm, tz or self.tz)

    def before(self, di, hhmm, within=10, tz=None):
        """Index of the last bar strictly before hh:mm (local, zone tz) on the date of day di, within `within`
        minutes; -1 if none. Its close is 'the price at hh:mm'."""
        tgt = self._target(di, hhmm, tz)
        i = np.searchsorted(self.t, tgt, side="left") - 1
        ok = (i >= 0) & (self.t[np.maximum(i, 0)] >= tgt - within)
        return np.where(ok, i, -1)

    def at(self, di, hhmm, within=10, tz=None):
        """Index of the first bar at/after hh:mm on the date of day di (within `within` minutes), or -1."""
        tgt = self._target(di, hhmm, tz)
        i = np.searchsorted(self.t, tgt, side="left")
        i2 = np.minimum(i, len(self.t) - 1)
        ok = (i < len(self.t)) & (self.t[i2] < tgt + within)
        return np.where(ok, i2, -1)

    def price_before(self, di, hhmm, within=10, tz=None):
        i = self.before(di, hhmm, within, tz)
        return np.where(i >= 0, self.c[np.maximum(i, 0)], np.nan), i

    def count_between(self, di, hh0, hh1, tz=None):
        """Bars with start time in [hh0, hh1) local on the date of day di."""
        a = np.searchsorted(self.t, self._target(di, hh0, tz), side="left")
        b = np.searchsorted(self.t, self._target(di, hh1, tz), side="left")
        return b - a

    def day_of_index(self, i):
        return np.minimum(np.searchsorted(self.rth_last, i, side="left"), len(self.dn) - 1)

    # ---------------------------------------------------------------- daily table for close-to-close holds
    def daily(self, atr="day"):
        """r8t4_core.Daily with o/h/l since the previous close; dn shifted by 10 days after each > 120 h hole so the
        daily walker closes a trade at the last close before it. atr="sess": ATR14 of the day sessions (SPI)."""
        import r8t4_core as K
        dn = self.dn + 10 * np.cumsum(self.hole_before)
        a = self.atr_day if atr == "day" else self.atr_sess
        return K.Daily(self.dates, self.xO, self.xH, self.xL, self.dC, atr=a, dn=dn)
