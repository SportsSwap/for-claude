"""Tests for Bot B's minute-data ideas (scripts/research_bots/bot_b/minute.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "bot_b"))
import levels as lv  # noqa: E402
import minute as mn  # noqa: E402

NAN = float("nan")


def frame(rows):
    """rows: (New York time string, open, high, low, close) -> load_minutes-style frame (UTC)."""
    ts = pd.DatetimeIndex([r[0] for r in rows]).tz_localize("America/New_York").tz_convert("UTC")
    a = np.array([r[1:] for r in rows], float)
    return pd.DataFrame({"ts_event": ts, "open": a[:, 0], "high": a[:, 1], "low": a[:, 2], "close": a[:, 3],
                         "volume": 1.0})


def minutes(day, start, end, price=100.0):
    """Flat 1-minute bars on `day` from `start` to `end` (exclusive), New York time."""
    t = pd.date_range(f"{day} {start}", f"{day} {end}", freq="1min", inclusive="left")
    return [(str(x), price, price + 0.5, price - 0.5, price) for x in t]


def test_market_kind_fills_at_the_open_of_the_placement_bar():
    o = np.array([100.0, 101.0, 102.0]); h = o + 0.5; l = o - 0.5; c = o.copy()
    L = np.full((1, 2, 5), np.nan); L[0, 0] = [1, 2, 100.0, 90.0, NAN]
    out = lv.sim_minutes(o, h, l, c, L, np.array([1]), np.array([1]), np.array([2]), 0.25)
    assert out[0, 0] == 1 and out[0, 2] == 101.0 and out[0, 3] == 1 and out[0, 4] == 102.0


def test_days_index_finds_session_bars():
    rows = minutes("2020-01-06", "07:00", "16:30") + minutes("2020-01-07", "07:00", "16:30")
    M = mn.Minutes(frame(rows))
    assert list(M.days) == [pd.Timestamp("2020-01-06").date(), pd.Timestamp("2020-01-07").date()]
    i = M.first_at(0, 480)                                  # 08:00 on day 0
    assert M.et[i] == np.datetime64("2020-01-06T08:00")
    assert M.et[M.rth_last[0]] == np.datetime64("2020-01-06T15:59")
    assert M.rth_o[0] == 100.0 and M.rth_h[0] == 100.5


def test_overnight_range_orders():
    rows = (minutes("2020-01-06", "09:30", "16:00") + minutes("2020-01-06", "18:00", "23:59")
            + minutes("2020-01-07", "00:00", "16:00"))
    rows[400] = (rows[400][0], 100, 103.0, 100, 100)        # an evening bar (Jan 6 after 18:00) sets ONH = 103
    rows[700] = (rows[700][0], 100, 100, 97.0, 100)         # a night bar sets ONL = 97
    M = mn.Minutes(frame(rows))
    od = mn.orders_on_range(M, mode="break", s=0.5, target="1R", min_bars=300)
    assert len(od) == 1
    o = od[0]
    assert M.et[o["place"]] == np.datetime64("2020-01-07T08:00")
    assert M.et[o["end"]] == np.datetime64("2020-01-07T15:59") and o["last_fill"] == o["end"]
    legs = {lg[0]: lg for lg in o["legs"]}
    assert legs[1] == (1, "stop", 103.0, 100.0, 106.0) and legs[-1] == (-1, "stop", 97.0, 100.0, 94.0)
    od = mn.orders_on_range(M, mode="fade", s=1.0, target="close", min_bars=300)
    legs = {lg[0]: lg for lg in od[0]["legs"]}
    assert legs[-1][:4] == (-1, "limit", 103.0, 109.0) and np.isnan(legs[-1][4])


def test_initial_balance_orders():
    rows = minutes("2020-01-06", "09:30", "16:00")
    rows[10] = (rows[10][0], 100, 104.0, 100, 100)          # 09:40
    rows[59] = (rows[59][0], 100, 100, 98.0, 100)           # 10:29
    rows[61] = (rows[61][0], 100, 110.0, 90.0, 100)         # 10:31, after the first hour: not in the range
    M = mn.Minutes(frame(rows))
    od = mn.orders_ib_range(M, mode="fade", s=0.5, target="2R")
    assert len(od) == 1 and M.et[od[0]["place"]] == np.datetime64("2020-01-06T10:30")
    legs = {lg[0]: lg for lg in od[0]["legs"]}
    assert legs[-1] == (-1, "limit", 104.0, 107.0, 98.0) and legs[1] == (1, "limit", 98.0, 95.0, 104.0)


def test_weekend_gap_orders():
    rows = (minutes("2020-01-09", "09:30", "16:00", 100.0) + minutes("2020-01-10", "09:30", "17:00", 100.0)
            + minutes("2020-01-12", "18:00", "18:05", 103.0) + minutes("2020-01-13", "07:00", "16:00", 103.0))
    rows = [r if i != len(minutes("2020-01-09", "09:30", "16:00", 100.0)) + 449 else (r[0], 100, 100, 100, 99.0)
            for i, r in enumerate(rows)]                    # Friday's last bar (16:59) closes at 99
    M = mn.Minutes(frame(rows))
    at = np.full(len(M.days) + 1, 2.0)
    od = mn.orders_weekend_gap(M, at, mode="fade", g=0.25, k=1.0, exit="mon08")
    assert len(od) == 1
    o = od[0]
    assert M.et[o["place"]] == np.datetime64("2020-01-12T18:01")        # the bar after the reopen bar
    assert M.et[o["end"]] == np.datetime64("2020-01-13T07:59")
    side, kind, E, S, T = o["legs"][0]
    assert (side, kind, E, S, T) == (-1, "market", 103.0, 105.0, 99.0)
    od = mn.orders_weekend_gap(M, at, mode="follow", g=0.25, k=0.5, exit="mon16")
    side, kind, E, S, T = od[0]["legs"][0]
    assert (side, E, S) == (1, 103.0, 102.0) and np.isnan(T)
    assert M.et[od[0]["end"]] == np.datetime64("2020-01-13T15:59")
    assert mn.orders_weekend_gap(M, at, mode="fade", g=3.0, k=1.0, exit="mon08") == []   # gap 4 < 3 x 2


def test_run_minutes_costs_in_points_and_dollars():
    o = np.array([100.0, 100.0, 101.0, 102.0]); h = o + 0.5; l = o - 0.5; c = o.copy()
    orders = [{"place": 1, "last_fill": 1, "end": 3, "legs": [(1, "market", 100.0, 95.0, NAN)]}]
    tr = mn.run_orders(o, h, l, c, orders, through=0.25)
    assert len(tr) == 1
    r = tr.iloc[0]
    assert r.fill == 100.0 and r.exit == 102.0
    assert r.pts_net == pytest.approx(2.0 - 1.12) and r.usd == pytest.approx(2 * (2.0 - 1.12))
    assert r.R_net == pytest.approx((2.0 - 1.12) / 5.0)
    assert r.pct_stress == pytest.approx(2.0 - 0.02) and r.pct_low == pytest.approx(2.0 - 0.005)
