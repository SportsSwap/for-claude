"""R3-S1 bars: 18:00-New-York-anchored sessions, 15m base bars, 15m..4h bars, completed higher-timeframe lookup."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "s1_pullbacks"))
import s1_bars as B  # noqa: E402

NY = "America/New_York"


def mins(start_ny, end_ny, price=None):
    """1-minute bars [start, end) given in New York time; price rises 0.25 a minute unless fixed."""
    idx = pd.date_range(start_ny, end_ny, freq="1min", tz=NY, inclusive="left")
    p = np.arange(len(idx)) * 0.25 + 100.0 if price is None else np.full(len(idx), float(price))
    return pd.DataFrame({"ts_event": idx.tz_convert("UTC"), "open": p, "high": p + 0.5, "low": p - 0.5, "close": p})


def test_session_is_labelled_by_its_end_date_and_17h_hour_is_dropped():
    # Monday 2024-01-08 18:00 NY -> Tuesday 17:00 belongs to the Tuesday session; 17:00-17:59 is dropped
    m = mins("2024-01-08 16:00", "2024-01-09 18:00")
    b = B.base_bars(m)
    assert set(b["sess"]) == {dt.date(2024, 1, 8).toordinal(), dt.date(2024, 1, 9).toordinal()}
    tue = b[b.sess == dt.date(2024, 1, 9).toordinal()]
    assert len(tue) == 92 and tue.slot.min() == 0 and tue.slot.max() == 91
    assert not ((b.tod_end > 1020) & (b.tod_end < 1080)).any()          # nothing ends 17:15-17:45


def test_base_bar_ohlc_and_flags():
    m = mins("2024-01-08 18:00", "2024-01-09 17:00")
    b = B.base_bars(m)
    first = b.iloc[0]
    assert first.o == 100.0 and first.c == 100.0 + 14 * 0.25 and first.h == 100.0 + 14 * 0.25 + 0.5
    assert first.l == 99.5 and first.tod_end == 18 * 60 + 15
    # 09:30-09:45 bar is inside the cash session, 09:15-09:30 is not
    rth = dict(zip(b.tod_end, b.rth))
    assert rth[585] and not rth[570] and rth[960] and not rth[975]


def test_tf_bars_anchor_at_18h_and_cut_the_last_bar_at_17h():
    m = mins("2024-01-08 18:00", "2024-01-09 17:00")
    b = B.base_bars(m)
    h4 = B.tf_bars(b, 240)
    assert list(h4.tod_end) == [22 * 60, 2 * 60, 6 * 60, 10 * 60, 14 * 60, 17 * 60]
    h1 = B.tf_bars(b, 60)
    assert len(h1) == 23 and h1.iloc[0].o == 100.0 and h1.iloc[0].c == 100.0 + 59 * 0.25
    assert h1.iloc[0].last_b == 3 and h1.iloc[1].first_b == 4
    m45 = B.tf_bars(b, 45)
    assert m45.iloc[0].tod_end == 18 * 60 + 45 and m45.iloc[-1].tod_end == 17 * 60    # 16:30-17:00 partial
    # nominal end is absolute UTC minutes: 19:00 EST = 00:00 UTC on 9 Jan
    assert h1.iloc[0].end == int(pd.Timestamp("2024-01-09 00:00", tz="UTC").value // 60_000_000_000)


def test_anchor_follows_new_york_time_across_daylight_saving():
    m = pd.concat([mins("2024-03-07 18:00", "2024-03-08 17:00"), mins("2024-03-10 18:00", "2024-03-11 17:00")])
    h1 = B.tf_bars(B.base_bars(m), 60)
    assert (h1.tod_end.iloc[[0, 23]] == 19 * 60).all()
    gap = h1.end.iloc[23] - h1.end.iloc[0]
    assert gap == 3 * 1440 - 60          # 18:00 EDT is one hour earlier in UTC than 18:00 EST


def test_htf_index_uses_only_completed_higher_bars():
    m = mins("2024-01-08 18:00", "2024-01-10 17:00")
    b = B.base_bars(m)
    m45, h4 = B.tf_bars(b, 45), B.tf_bars(b, 240)
    ix = B.htf_index(m45, h4)
    # first 45m bars (end 18:45 .. 21:45) have no completed 4h bar yet
    assert (ix[:5] == -1).all()
    # 45m bar ending 22:30 sees the 4h bar ending 22:00
    j = int(np.flatnonzero(m45.tod_end.to_numpy() == 22 * 60 + 30)[0])
    assert h4.tod_end.iloc[ix[j]] == 22 * 60 and h4.end.iloc[ix[j]] <= m45.end.iloc[j]
    d = B.tf_bars(b, B.DAILY)
    ixd = B.htf_index(h4, d)
    assert (ixd[:5] == -1).all() and (ixd[5:11] == 0).all()   # the 14-17h bar ends with the session
