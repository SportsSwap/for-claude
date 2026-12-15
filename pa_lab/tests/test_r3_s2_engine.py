"""R3-S2 shared trade engine: honest minute-level fills and exits (scripts/research_bots/round3/s2_setups/s2_engine.py)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "s2_setups"))
import s2_engine as E  # noqa: E402

NAN = np.nan


def mins(rows):
    """rows of (o, h, l, c) -> minute arrays."""
    a = np.array(rows, float)
    return a[:, 0].copy(), a[:, 1].copy(), a[:, 2].copy(), a[:, 3].copy()


def run(rows, setups, bar_len=1, fade_l=None, fade_s=None, use_fade=False, be=False, trail=False, tstop=0,
        touch_tgt=False, touch_lim=False):
    """setups: list of dicts act, expire, etype, side, level, stop, tgt, deadline."""
    mo, mh, ml, mc = mins(rows)
    n = len(mo)
    mbar = np.arange(n) // bar_len
    bar_end = np.zeros(n, np.bool_)
    bar_end[bar_len - 1::bar_len] = True
    nb = mbar[-1] + 1
    fl = np.zeros(nb, np.bool_) if fade_l is None else np.asarray(fade_l, np.bool_)
    fs = np.zeros(nb, np.bool_) if fade_s is None else np.asarray(fade_s, np.bool_)
    g = lambda k, dflt: np.array([s.get(k, dflt) for s in setups])
    tr = E.simulate(mo, mh, ml, mc, bar_end, mbar,
                    g("act", 0).astype(np.int64), g("expire", n).astype(np.int64), g("etype", 0).astype(np.int64),
                    g("side", 1).astype(np.int64), g("level", NAN).astype(float), g("stop", NAN).astype(float),
                    g("tgt", NAN).astype(float), g("deadline", n).astype(np.int64),
                    fl, fs, use_fade, be, trail, tstop, touch_tgt, touch_lim)
    return E.trades_frame(tr)


FLAT = (100, 100.5, 99.5, 100)


def test_target_needs_to_trade_through_not_just_touch():
    rows = [FLAT, (100, 102, 99.6, 101), (101, 103, 100.5, 102.5)]
    t = run(rows, [dict(act=1, level=100, stop=98, tgt=102)])
    assert len(t) == 1 and t.exit_i[0] == 2 and t.exit_px[0] == 102 and t.reason[0] == E.R_TARGET
    t2 = run(rows, [dict(act=1, level=100, stop=98, tgt=102)], touch_tgt=True)
    assert t2.exit_i[0] == 1 and t2.exit_px[0] == 102


def test_stop_fills_on_touch_and_at_the_open_when_gapped():
    t = run([FLAT, (100, 100.2, 98, 99)], [dict(act=1, level=100, stop=98)])
    assert t.exit_px[0] == 98 and t.reason[0] == E.R_STOP
    t = run([FLAT, (97, 97.5, 96, 97)], [dict(act=1, level=100, stop=98)])
    assert t.exit_px[0] == 97


def test_short_side_mirrors():
    t = run([FLAT, (100, 100.4, 97, 97.5), (97.5, 101, 97, 100)], [dict(act=1, side=-1, level=100, stop=101, tgt=98)])
    assert t.exit_i[0] == 1 and t.exit_px[0] == 98
    t = run([FLAT, (102, 103, 101.5, 102)], [dict(act=1, side=-1, level=100, stop=101)])
    assert t.exit_px[0] == 102 and t.reason[0] == E.R_STOP


def test_stop_assumed_first_when_a_minute_reaches_both():
    t = run([FLAT, (100, 103, 97, 100)], [dict(act=1, level=100, stop=98, tgt=102)])
    assert t.exit_px[0] == 98 and t.reason[0] == E.R_STOP


def test_market_entry_is_the_close_before_act():
    t = run([FLAT, (100, 100.4, 99.6, 100), (100, 100.4, 99.6, 100)], [dict(act=1, level=100, stop=98)])
    assert t.entry_i[0] == 0 and t.entry_px[0] == 100 and t.reason[0] == E.R_END


def test_buy_stop_entry_fills_at_level_or_at_a_gapped_open_and_expires():
    rows = [FLAT, (100, 100.4, 99.6, 100), (100, 101.5, 99.8, 101), (101, 101.2, 100.8, 101)]
    t = run(rows, [dict(act=1, expire=4, etype=E.STOP_ENTRY, level=101, stop=99)])
    assert t.entry_i[0] == 2 and t.entry_px[0] == 101
    rows2 = [FLAT, (102, 102.5, 101.8, 102), (102, 102.2, 101.8, 102)]
    t = run(rows2, [dict(act=1, expire=3, etype=E.STOP_ENTRY, level=101, stop=99)])
    assert t.entry_px[0] == 102
    t = run(rows, [dict(act=1, expire=2, etype=E.STOP_ENTRY, level=101, stop=99)])
    assert len(t) == 0


def test_limit_entry_needs_price_through_with_a_touch_variant():
    rows = [FLAT, (100.5, 100.8, 100, 100.4), (100.4, 100.6, 99.8, 100.2), (100.2, 100.4, 100, 100.2)]
    t = run(rows, [dict(act=1, expire=4, etype=E.LIMIT_ENTRY, level=100, stop=98)])
    assert t.entry_i[0] == 2 and t.entry_px[0] == 100
    t = run(rows, [dict(act=1, expire=4, etype=E.LIMIT_ENTRY, level=100, stop=98)], touch_lim=True)
    assert t.entry_i[0] == 1
    rows_gap = [FLAT, (99, 99.5, 98.8, 99.2), FLAT]
    t = run(rows_gap, [dict(act=1, expire=3, etype=E.LIMIT_ENTRY, level=100, stop=98)])
    assert t.entry_px[0] == 99


def test_entry_minute_checks_stop_but_not_target():
    rows = [FLAT, (100, 104, 99.5, 101), (101, 101.2, 100.8, 101)]
    t = run(rows, [dict(act=1, expire=3, etype=E.STOP_ENTRY, level=101, stop=99, tgt=103)])
    assert t.entry_i[0] == 1 and t.reason[0] == E.R_END
    rows = [FLAT, (100, 104, 98.0, 101), FLAT]
    t = run(rows, [dict(act=1, expire=3, etype=E.STOP_ENTRY, level=101, stop=99, tgt=103)])
    assert t.exit_i[0] == 1 and t.exit_px[0] == 99 and t.reason[0] == E.R_STOP


def test_break_even_moves_stop_to_entry_from_the_next_minute():
    rows = [FLAT, (100, 102.5, 99.8, 102), (102, 102.2, 99.5, 99.6)]
    t = run(rows, [dict(act=1, level=100, stop=98)], be=True)
    assert t.exit_i[0] == 2 and t.exit_px[0] == 100 and t.reason[0] == E.R_STOP
    t = run(rows, [dict(act=1, level=100, stop=98)], be=False)
    assert t.reason[0] == E.R_END


def test_trailing_moves_at_bar_closes_by_one_risk_unit():
    # bars of 2 minutes; risk 2; best high 105 by the end of bar 1 (minute 3) -> stop 103 from minute 4
    rows = [FLAT, FLAT, (100, 104, 100, 104), (104, 105, 104, 104.5), (104.5, 104.6, 102.9, 103)]
    t = run(rows, [dict(act=2, level=100, stop=98)], bar_len=2, trail=True)
    assert t.exit_i[0] == 4 and t.exit_px[0] == 103


def test_time_stop_exits_at_the_close_of_the_nth_bar():
    rows = [FLAT] * 2 + [(100, 100.4, 99.6, 100.1)] * 6
    t = run(rows, [dict(act=2, level=100, stop=98)], bar_len=2, tstop=2)
    assert t.exit_i[0] == 5 and t.reason[0] == E.R_TIME and t.exit_px[0] == 100.1


def test_deadline_exits_at_that_minutes_close():
    rows = [FLAT] * 5
    t = run(rows, [dict(act=1, level=100, stop=98, deadline=3)])
    assert t.exit_i[0] == 3 and t.reason[0] == E.R_DEADLINE


def test_fade_exit_at_bar_close():
    rows = [FLAT] * 6
    t = run(rows, [dict(act=2, level=100, stop=98)], bar_len=2, fade_l=[False, False, True], use_fade=True)
    assert t.exit_i[0] == 5 and t.reason[0] == E.R_FADE


def test_one_position_at_a_time():
    rows = [FLAT] * 3 + [(100, 100.4, 97, 98)] + [FLAT] * 3
    t = run(rows, [dict(act=1, level=100, stop=98), dict(act=2, level=100, stop=98), dict(act=4, level=100, stop=98)])
    assert list(t.setup) == [0, 2]


def test_daily_mtm_splits_a_trade_over_days_and_charges_cost_on_entry_day():
    mc = np.array([100., 101, 102, 104, 103])
    mday = np.array([0, 0, 1, 1, 2])
    day_last = np.array([1, 3, 4])
    tr = (1, np.array([0]), np.array([100.]), np.array([3]), np.array([104.]), np.array([2.]), np.array([1]),
          np.array([0]), np.array([1]))
    pnl = E.daily_mtm(tr, mc, mday, day_last, 3, cost_pct=0.0, cost_pts=1.0)
    assert np.allclose(pnl, [1 - 1, 3, 0])
    assert np.isclose(pnl.sum(), 4 - 1)
