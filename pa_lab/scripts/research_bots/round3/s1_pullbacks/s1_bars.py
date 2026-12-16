"""R3-S1 bars (COMMON_DECLARATION.md): sessions 18:00-17:00 New York labelled by their end date, 15-minute base
bars, and 15m..4h / daily bars anchored at 18:00 NY with the last bar of a session cut at 17:00.

Times: `end` = nominal bar end in absolute UTC minutes since 1970; `tod_end` = New York minute of day of that end.
"""
import numpy as np
import pandas as pd

NY = "America/New_York"
SESSION_MIN = 1380          # 18:00 -> 17:00
DAILY = SESSION_MIN         # bar size meaning "one bar per session"
BASE = 15


def base_bars(m):
    """1-minute bars (ts_event UTC, open, high, low, close) -> 15-minute base bars with
    o, h, l, c, sess (session end date ordinal), slot (15-min slot since 18:00), start/end (UTC minutes),
    tod_end (NY minute of day), rth (bar lies inside 09:30-16:00 NY)."""
    ts = pd.to_datetime(m["ts_event"], utc=True)
    utc_min = ((ts - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(minutes=1)).to_numpy(np.int64)
    loc = ts.dt.tz_convert(NY).dt.tz_localize(None).to_numpy() + np.timedelta64(6, "h")
    dayn = loc.astype("datetime64[D]")
    smin = ((loc - dayn) // np.timedelta64(1, "m")).astype(np.int64)        # minutes since 18:00 NY
    sess = dayn.astype(np.int64) + 719163                                     # date ordinal of the session's end
    wd = (dayn.astype(np.int64) + 3) % 7                                      # 0 = Monday
    keep = (smin < SESSION_MIN) & (wd < 5)
    slot = smin // BASE
    df = pd.DataFrame({"sess": sess[keep], "slot": slot[keep], "o": m["open"].to_numpy(float)[keep],
                       "h": m["high"].to_numpy(float)[keep], "l": m["low"].to_numpy(float)[keep],
                       "c": m["close"].to_numpy(float)[keep],
                       "start": (utc_min - (smin - slot * BASE))[keep]})
    df = df.sort_values(["sess", "slot", "start"], kind="stable")
    b = df.groupby(["sess", "slot"], sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"),
                                                   c=("c", "last"), start=("start", "first")).reset_index()
    b["end"] = b["start"] + BASE
    st = (b["slot"] * BASE + 1080) % 1440
    b["tod_end"] = (st + BASE) % 1440
    b["rth"] = (st >= 570) & (st + BASE <= 960)
    return b[["sess", "slot", "o", "h", "l", "c", "start", "end", "tod_end", "rth"]]


def tf_bars(b, tf):
    """Base bars -> tf-minute bars (tf divides into the 18:00 anchor; DAILY = one per session):
    o, h, l, c, sess, end (nominal, UTC minutes), tod_end, first_b, last_b (base bar index range)."""
    slot = b["slot"].to_numpy()
    sess = b["sess"].to_numpy()
    key = (slot * BASE) // tf
    brk = np.r_[True, (sess[1:] != sess[:-1]) | (key[1:] != key[:-1])]
    first = np.flatnonzero(brk)
    last = np.r_[first[1:] - 1, len(b) - 1]
    o, h, l, c = (b[x].to_numpy(float) for x in ("o", "h", "l", "c"))
    sess_start = b["start"].to_numpy() - slot * BASE
    k = key[first]
    end_off = np.minimum((k + 1) * tf, SESSION_MIN)
    out = pd.DataFrame({"o": o[first], "h": np.maximum.reduceat(h, first), "l": np.minimum.reduceat(l, first),
                        "c": c[last], "sess": sess[first], "end": sess_start[first] + end_off,
                        "tod_end": (1080 + end_off) % 1440, "first_b": first, "last_b": last})
    return out


def htf_index(lo, hi):
    """For each bar of `lo`, the index of the last bar of `hi` whose nominal end <= the lo bar's end (-1 if none)."""
    return np.searchsorted(hi["end"].to_numpy(), lo["end"].to_numpy(), side="right") - 1
