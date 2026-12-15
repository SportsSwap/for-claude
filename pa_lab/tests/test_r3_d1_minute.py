"""Tests for R3-D1's minute -> daily bars and price path (scripts/research_bots/round3/d1_dip/d1minute.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "round3" / "d1_dip")); sys.path.insert(0, str(ROOT / "scripts"))
import lab_checks as lc  # noqa: E402
import d1minute as mn  # noqa: E402
import dipcore as dc  # noqa: E402

NY = "America/New_York"


@pytest.fixture(scope="module")
def mins():
    m = lc.random_walk_bars(6, seed=4, start="2020-03-02", session="24h")
    return m[["ts_event", "open", "high", "low", "close"]]


def test_daily_bars_are_regular_hours(mins):
    d, P = mn.daily_and_path(mins, tick=None)
    et = mins.ts_event.dt.tz_convert(NY)
    mod = et.dt.hour * 60 + et.dt.minute
    day1 = et.dt.date == pd.Timestamp("2020-03-03").date()
    r = mins[day1 & (mod >= 570) & (mod < 960)]
    row = d[d.date == pd.Timestamp("2020-03-03")].iloc[0]
    assert row.open == pytest.approx(r.open.iloc[0]) and row.close == pytest.approx(r.close.iloc[-1])
    assert row.high == pytest.approx(r.high.max()) and row.low == pytest.approx(r.low.min())


def test_path_of_a_day_runs_from_after_prior_close_to_its_close(mins):
    d, P = mn.daily_and_path(mins, tick=None)
    i = int(np.flatnonzero(d.date == pd.Timestamp("2020-03-04"))[0])
    a, b = P["seg"][i], P["seg"][i + 1]
    et = pd.to_datetime(P["ts"][a:b], utc=True).tz_convert(NY)
    assert (et[0].hour, et[0].minute, et[0].day) == (16, 0, 3)
    assert (et[-1].hour, et[-1].minute, et[-1].day) == (15, 59, 4)
    assert P["pc"][b - 1] == pytest.approx(d.close.iloc[i])


def test_short_days_dropped_and_tick_rounding():
    m = lc.random_walk_bars(3, seed=5, start="2020-03-02", session="24h")[["ts_event", "open", "high", "low", "close"]]
    et = m.ts_event.dt.tz_convert(NY)
    mod = et.dt.hour * 60 + et.dt.minute
    cut = (et.dt.date == pd.Timestamp("2020-03-03").date()) & (mod >= 780) & (mod < 960)     # 13:00 close day
    d, P = mn.daily_and_path(m[~cut].reset_index(drop=True), tick=0.25)
    assert pd.Timestamp("2020-03-03") not in set(d.date)
    assert np.allclose(d.close / 0.25, np.round(d.close / 0.25))


def test_splice_warmup_keeps_path_aligned(mins):
    d, P = mn.daily_and_path(mins, tick=None)
    warm = pd.DataFrame({"date": pd.bdate_range("2020-02-24", periods=5), "open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5})
    d2, P2, nw = mn.splice(warm, d, P)
    assert nw == 5
    assert len(d2) == len(d) + 5 and len(P2["seg"]) == len(d2) + 1
    assert P2["seg"][1] - P2["seg"][0] == 1 and P2["po"][0] == 1.0
    j = 5 + 2
    np.testing.assert_allclose(P2["po"][P2["seg"][j]:P2["seg"][j + 1]], P["po"][P["seg"][2]:P["seg"][3]])


def test_minute_path_random_walk_no_edge():
    m = lc.random_walk_bars(400, seed=8, start="2015-01-05", session="24h")[["ts_event", "open", "high", "low", "close"]]
    d, P = mn.daily_and_path(m, tick=None)
    c = d.close.to_numpy(); a = dc.atr(d.high, d.low, c, 14)
    ent = dc.ibs(d.high, d.low, c) < 0.3
    rs = []
    for H, k, R in ((1, 6, 0), (3, 2, 0), (10, 1, 2), (10, 2, 1)):
        t = dc.simulate(d.open, d.high, d.low, c, a, ent, np.zeros(len(c), bool), H=H, k=k, R=R,
                        po=P["po"], ph=P["ph"], pl=P["pl"], seg=P["seg"])
        rs.append(t.pts.to_numpy() / t.atr.to_numpy())
    r = np.concatenate(rs)
    assert abs(r.mean()) < 3 * r.std() / np.sqrt(len(r))


def test_other_market_session_uses_its_own_timezone():
    m = lc.random_walk_bars(4, seed=6, start="2020-03-02", session="24h")[["ts_event", "open", "high", "low", "close"]]
    d, P = mn.daily_and_path(m, tick=None, tz="Europe/Berlin", open_min=540, close_min=1050, min_share=0.8)
    loc = m.ts_event.dt.tz_convert("Europe/Berlin")
    mod = loc.dt.hour * 60 + loc.dt.minute
    r = m[(loc.dt.date == pd.Timestamp("2020-03-03").date()) & (mod >= 540) & (mod < 1050)]
    row = d[d.date == pd.Timestamp("2020-03-03")].iloc[0]
    assert row.open == pytest.approx(r.open.iloc[0]) and row.close == pytest.approx(r.close.iloc[-1])
