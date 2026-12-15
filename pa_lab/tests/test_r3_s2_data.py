"""R3-S2 data helpers: session days from 18:00 New York, 18:00-aligned bars, indicators."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "s2_setups"))
import s2_data as D  # noqa: E402

NY = "America/New_York"


def minutes(start_ny, end_ny, price=100.0):
    idx = pd.date_range(start_ny, end_ny, freq="1min", tz=NY, inclusive="left")
    p = price + np.arange(len(idx)) * 0.01
    return pd.DataFrame({"ts_event": idx.tz_convert("UTC"), "open": p, "high": p + 0.5, "low": p - 0.5, "close": p})


def test_session_day_starts_at_1800_new_york_and_sunday_evening_is_monday():
    m = minutes("2024-03-10 17:00", "2024-03-11 10:00")      # Sunday 17:00 .. Monday 10:00 (DST change on Sunday)
    a = D.minute_arrays(m)
    sday = a["days"][a["mday"]]
    et = m.ts_event.dt.tz_convert(NY)
    assert (sday[et.dt.hour == 17] == dt.date(2024, 3, 10).toordinal()).all()
    assert (sday[(et.dt.hour >= 18) | (et.dt.hour < 17)] == dt.date(2024, 3, 11).toordinal()).all()
    assert a["et_mod"][0] == 17 * 60
    assert a["day_last"][0] == 59


def test_bars_are_aligned_to_1800_and_mark_their_last_minute():
    m = minutes("2024-03-11 18:00", "2024-03-12 10:30")
    a = D.minute_arrays(m)
    b = D.bars(a, 240)
    et = pd.to_datetime(m.ts_event.to_numpy()[b["first"]], utc=True).tz_convert(NY)
    assert list(et.strftime("%H:%M")) == ["18:00", "22:00", "02:00", "06:00", "10:00"]
    assert b["h"][0] == a["mh"][:240].max() and b["c"][0] == a["mc"][239] and b["o"][1] == a["mo"][240]
    assert a["mh"].shape == b["mbar"].shape and b["bar_end"][239] and not b["bar_end"][238]
    assert (b["mbar"][:240] == 0).all() and b["last"][0] == 239


def test_linreg_value_matches_polyfit_last_point():
    rng = np.random.default_rng(1)
    y = np.cumsum(rng.standard_normal(60))
    v = D.linreg(y, 20)
    k = 45
    cf = np.polyfit(np.arange(20), y[k - 19:k + 1], 1)
    assert np.isclose(v[k], cf[0] * 19 + cf[1])
    assert np.isnan(v[18]) and not np.isnan(v[19])


def test_atr_is_wilder_and_ema_seeds_like_pine():
    h = np.array([2., 3, 4, 5, 6]); l = np.array([1., 1, 2, 3, 4]); c = np.array([1.5, 2, 3, 4, 5])
    atr = D.atr(h, l, c, 3)
    tr = np.array([1, 2, 2, 2, 2.])
    assert np.isnan(atr[1]) and np.isclose(atr[2], tr[:3].mean()) and np.isclose(atr[3], (atr[2] * 2 + 2) / 3)
    e = D.ema(c, 3)
    assert np.isclose(e[2], c[:3].mean()) and np.isclose(e[3], e[2] + 0.5 * (c[3] - e[2]))
