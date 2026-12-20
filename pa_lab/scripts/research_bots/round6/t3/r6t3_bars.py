"""R6-T3 bars (results/research_bots/round6/t3/COMMON_DECLARATION.md).

Sessions 18:00-17:00 New York labelled by their end date (weekdays), 5-minute base bars, tf bars anchored at
18:00 NY, per-session cash-day values (09:30-16:00) and the spliced daily close series.
Times: `end` = nominal bar end in UTC minutes since 1970; `tod_end` = New York minute of day of that end.
"""
import datetime as dt

import numpy as np
import pandas as pd

NY = "America/New_York"
SESSION_MIN = 1380          # 18:00 -> 17:00
BASE = 5
RTH_LO, RTH_HI = 570, 960   # 09:30, 16:00


def base_bars(m, base=BASE):
    """1-minute bars (ts_event UTC, open, high, low, close[, volume]) -> base bars with o, h, l, c, v, sess (date
    ordinal of the session end), slot (base slot since 18:00), start/end (UTC minutes), tod_end, rth."""
    ts = pd.to_datetime(m["ts_event"], utc=True)
    utc_min = ((ts - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(minutes=1)).to_numpy(np.int64)
    loc = ts.dt.tz_convert(NY).dt.tz_localize(None).to_numpy() + np.timedelta64(6, "h")
    dayn = loc.astype("datetime64[D]")
    smin = ((loc - dayn) // np.timedelta64(1, "m")).astype(np.int64)        # minutes since 18:00 NY
    sess = dayn.astype(np.int64) + 719163                                     # date ordinal of the session end
    wd = (dayn.astype(np.int64) + 3) % 7                                      # 0 = Monday
    keep = (smin < SESSION_MIN) & (wd < 5)
    slot = smin // base
    vol = m["volume"].to_numpy(float) if "volume" in m else np.ones(len(m))
    df = pd.DataFrame({"sess": sess[keep], "slot": slot[keep], "o": m["open"].to_numpy(float)[keep],
                       "h": m["high"].to_numpy(float)[keep], "l": m["low"].to_numpy(float)[keep],
                       "c": m["close"].to_numpy(float)[keep], "v": vol[keep],
                       "start": (utc_min - (smin - slot * base))[keep]})
    df = df.sort_values(["sess", "slot", "start"], kind="stable")
    b = df.groupby(["sess", "slot"], sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"),
                                                   c=("c", "last"), v=("v", "sum"),
                                                   start=("start", "first")).reset_index()
    b["end"] = b["start"] + base
    st = (b["slot"] * base + 1080) % 1440
    b["tod_end"] = (st + base) % 1440
    b["rth"] = (st >= RTH_LO) & (st + base <= RTH_HI)
    return b[["sess", "slot", "o", "h", "l", "c", "v", "start", "end", "tod_end", "rth"]]


def tf_bars(b, tf, base=BASE):
    """Base bars -> tf-minute bars anchored at 18:00 NY: o, h, l, c, v, sess, end, tod_end, first_b, last_b."""
    slot = b["slot"].to_numpy()
    sess = b["sess"].to_numpy()
    key = (slot * base) // tf
    brk = np.r_[True, (sess[1:] != sess[:-1]) | (key[1:] != key[:-1])]
    first = np.flatnonzero(brk)
    last = np.r_[first[1:] - 1, len(b) - 1]
    o, h, l, c, v = (b[x].to_numpy(float) for x in ("o", "h", "l", "c", "v"))
    sess_start = b["start"].to_numpy() - slot * base
    k = key[first]
    end_off = np.minimum((k + 1) * tf, SESSION_MIN)
    return pd.DataFrame({"o": o[first], "h": np.maximum.reduceat(h, first), "l": np.minimum.reduceat(l, first),
                         "c": c[last], "v": np.add.reduceat(v, first), "sess": sess[first],
                         "end": sess_start[first] + end_off, "tod_end": (1080 + end_off) % 1440,
                         "first_b": first, "last_b": last})


def session_table(b):
    """One row per session: date, sessidx range, cash-day open/high/low/close, 09:30-09:45 range, 10:30 close,
    09:30-10:30 TWAP (NaN where the session has no such bars)."""
    sess = b["sess"].to_numpy()
    newsess = np.r_[True, sess[1:] != sess[:-1]]
    sid = np.cumsum(newsess) - 1
    ns = int(sid[-1]) + 1
    tod = b["tod_end"].to_numpy()
    rth = b["rth"].to_numpy(bool)
    o, h, l, c = (b[x].to_numpy(float) for x in ("o", "h", "l", "c"))
    out = pd.DataFrame({"sess": sess[newsess]})

    def agg(mask, vals, how):
        s = pd.Series(vals[mask]).groupby(sid[mask]).agg(how)
        a = np.full(ns, np.nan)
        a[s.index.to_numpy()] = s.to_numpy()
        return a
    out["rth_o"] = agg(rth, o, "first")
    out["rth_h"] = agg(rth, h, "max")
    out["rth_l"] = agg(rth, l, "min")
    out["rth_c"] = agg(rth, c, "last")
    orm = rth & (tod <= 585)                       # bars ending 09:35..09:45
    out["or_h"] = agg(orm, h, "max")
    out["or_l"] = agg(orm, l, "min")
    fm = rth & (tod <= 630)                        # 09:30..10:30
    out["c1030"] = agg(rth & (tod == 630), c, "last")
    out["twap1030"] = agg(fm, (h + l + c) / 3.0, "mean")
    out["n_first_hour"] = agg(fm, np.ones(len(c)), "sum")
    return out


def daily_series(st, yahoo):
    """Spliced daily close series: Yahoo closes before the first cash day (scaled to join), then the cash-day closes.
    Returns (dates as ordinals, closes, highs, lows, offset of the first CFD day) - highs/lows NaN in the Yahoo part."""
    ok = ~np.isnan(st["rth_c"].to_numpy())
    d_cfd = st["sess"].to_numpy()[ok]
    c_cfd = st["rth_c"].to_numpy()[ok]
    yd = np.array([pd.Timestamp(x).toordinal() for x in yahoo["date"]])
    yc = yahoo["close"].to_numpy(float)
    pre = yd < d_cfd[0]
    if pre.any():
        j = int(np.searchsorted(yd, d_cfd[0]))           # first Yahoo row on/after the first CFD day
        j = min(j, len(yd) - 1)
        scale = c_cfd[0] / yc[j] if abs(yd[j] - d_cfd[0]) <= 3 else c_cfd[0] / yc[pre][-1]
        dates = np.r_[yd[pre], d_cfd]
        closes = np.r_[yc[pre] * scale, c_cfd]
        off = int(pre.sum())
    else:
        dates, closes, off = d_cfd, c_cfd, 0
    hi = np.r_[np.full(off, np.nan), st["rth_h"].to_numpy()[ok]]
    lo = np.r_[np.full(off, np.nan), st["rth_l"].to_numpy()[ok]]
    return dates, closes, hi, lo, off


def prior_index(dates, sess_dates):
    """For each session date, the index of the last daily row strictly before it (-1 if none)."""
    return np.searchsorted(np.asarray(dates), np.asarray(sess_dates), side="left") - 1


def to_date(o):
    return dt.date.fromordinal(int(o))
