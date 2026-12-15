"""R3-D2 shared engine (results/research_bots/round3/d2_flows/COMMON_RULES.md): calendar, merging, fills, pnl."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "d2_flows"))
import d2lib as L  # noqa: E402

NAN = float("nan")


def test_nyse_calendar_knows_holidays_and_special_closures():
    days = L.nyse_days("2012-10-01", "2025-01-31")
    s = {str(x) for x in days}
    assert "2012-10-29" not in s and "2012-10-30" not in s          # hurricane Sandy
    assert "2018-12-05" not in s and "2025-01-09" not in s          # presidents' funerals
    assert "2021-12-31" in s                                        # NY on Saturday: no Friday holiday
    assert "2022-06-20" not in s and "2021-06-18" in s              # Juneteenth from 2022 only
    assert "2015-04-03" not in s                                    # Good Friday
    assert "2024-11-28" not in s and "2024-11-29" in s


def test_true_month_end():
    assert L.is_month_end(np.datetime64("2012-11-30"))
    assert not L.is_month_end(np.datetime64("2026-11-06"))
    assert L.is_month_end(np.datetime64("2021-12-31"))
    assert L.is_month_end(np.datetime64("2015-04-30"))


def test_merge_same_side_adjacent_only():
    a, b, s = L.merge(np.array([0, 3, 5, 9]), np.array([3, 5, 7, 10]), np.array([1, 1, -1, -1]))
    assert a.tolist() == [0, 5, 9] and b.tolist() == [5, 7, 10] and s.tolist() == [1, -1, -1]


def bars(o, h, l, c):
    return [np.array(x, float) for x in (o, h, l, c)]


def test_daily_engine_time_exit_and_mark_to_market():
    o, h, l, c = bars([100, 101, 103, 102], [100, 104, 105, 103], [100, 99, 101, 100], [100, 102, 104, 101])
    r = L.simulate(o, h, l, c, np.array([0]), np.array([2]), np.array([1]), np.array([NAN]), np.array([NAN]))
    assert r["exit_day"][0] == 2 and r["exit_px"][0] == 104 and r["how"][0] == 0
    assert r["pnl"] == pytest.approx([0, 2.0, (104 / 102 - 1) * 100, 0])


def test_daily_engine_stop_touch_and_gap():
    o, h, l, c = bars([100, 101, 95], [100, 101, 96], [100, 97, 94], [100, 100, 95])
    r = L.simulate(o, h, l, c, np.array([0]), np.array([2]), np.array([1]), np.array([97.0]), np.array([NAN]))
    assert r["exit_day"][0] == 1 and r["exit_px"][0] == 97 and r["how"][0] == 1        # touch fills at the stop
    r = L.simulate(o, h, l, c, np.array([0]), np.array([2]), np.array([1]), np.array([96.0]), np.array([NAN]))
    assert r["exit_day"][0] == 2 and r["exit_px"][0] == 95 and r["how"][0] == 1        # gap through: the open
    assert r["pnl"].sum() == pytest.approx(0.0 + (95 / 100 - 1) * 100, abs=1e-9)


def test_daily_engine_target_needs_trade_through_and_stop_first():
    o, h, l, c = bars([100, 100, 100], [100, 105, 106], [100, 99, 90], [100, 101, 100])
    # target 105: day 1 high only touches -> no fill; day 2 both stop and target reachable -> stop
    r = L.simulate(o, h, l, c, np.array([0]), np.array([2]), np.array([1]), np.array([95.0]), np.array([105.0]))
    assert r["how"][0] == 1 and r["exit_px"][0] == 95
    r = L.simulate(o, h, l, c, np.array([0]), np.array([2]), np.array([1]), np.array([NAN]), np.array([105.0]),
                   touch=True)
    assert r["how"][0] == 2 and r["exit_day"][0] == 1 and r["exit_px"][0] == 105


def test_daily_engine_short_side_mirrors():
    o, h, l, c = bars([100, 99, 103], [100, 100, 104], [100, 95, 99], [100, 96, 100])
    r = L.simulate(o, h, l, c, np.array([0]), np.array([2]), np.array([-1]), np.array([103.0]), np.array([96.0]))
    assert r["how"][0] == 2 and r["exit_px"][0] == 96                                   # 95 < 96: through
    r = L.simulate(o, h, l, c, np.array([0]), np.array([2]), np.array([-1]), np.array([102.0]), np.array([NAN]))
    assert r["how"][0] == 1 and r["exit_px"][0] == 103 and r["exit_day"][0] == 2        # gap above the stop


def test_minute_engine_walks_minutes_and_maps_days():
    # 3 days, each 3 minutes; day close index = last minute of each day
    mo = np.array([100, 100, 100, 100, 101, 99, 98, 97, 98], float)
    mh = mo + 0.5; ml = mo - 0.5; mc = mo.copy()
    close_idx = np.array([2, 5, 8])
    r = L.simulate_minutes(mo, mh, ml, mc, close_idx, np.array([0]), np.array([2]), np.array([1]),
                           np.array([97.0]), np.array([NAN]), thr=0.25)
    assert r["how"][0] == 1 and r["exit_day"][0] == 2 and r["exit_px"][0] == 97        # minute 7 low 96.5 touches
    r = L.simulate_minutes(mo, mh, ml, mc, close_idx, np.array([0]), np.array([2]), np.array([1]),
                           np.array([NAN]), np.array([101.25]), thr=0.25)
    assert r["how"][0] == 2 and r["exit_day"][0] == 1 and r["exit_px"][0] == 101.25    # 101.5 >= 101.25 + 0.25
    r = L.simulate_minutes(mo, mh, ml, mc, close_idx, np.array([0]), np.array([2]), np.array([1]),
                           np.array([NAN]), np.array([101.3]), thr=0.25)
    assert r["how"][0] == 0 and r["exit_px"][0] == 98                                   # only 0.2 through


def test_costs_points_and_pct():
    tr = {"entry": np.array([10000.0]), "exit_day": np.array([3])}
    p = L.cost_pnl(tr, 5, pts=1.12)
    assert p[3] == pytest.approx(1.12 / 10000 * 100) and p.sum() == p[3]
    p = L.cost_pnl(tr, 5, pct=0.02)
    assert p[3] == pytest.approx(0.02)


def test_atr_uses_completed_days():
    h = np.array([11, 12, 13, 14.0]); l = np.array([9, 10, 11, 12.0]); c = np.array([10, 11, 12, 13.0])
    a = L.atr(h, l, c, 2)
    assert np.isnan(a[0]) and a[1] == pytest.approx(2.0) and a[3] == pytest.approx(2.0)


def test_robust_pick_by_family():
    vers = [{"fam": "A", "x": 0}, {"fam": "A", "x": 1}, {"fam": "A", "x": 2}, {"fam": "B", "y": 0}]
    ix = [("A", (0,)), ("A", (1,)), ("A", (2,)), ("B", (0,))]
    sh = [0.1, 1.0, 0.1, 0.5]
    sc = L.robust_scores(ix, sh)
    assert sc[1] == pytest.approx(0.4) and sc[3] == pytest.approx(0.5)
