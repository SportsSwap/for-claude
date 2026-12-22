"""Tests for R7-T1's close-to-next-day order engine (scripts/research_bots/round7/t1/r7t1_engine.py): market entries
at a bar close, resting limit entries (traded through), resting stops (touch / gap open), targets (traded through,
touch variant), time exits at a bar close or open, the >5-day data-gap exit, one position at a time, shorts, ticks,
and no edge on a random walk."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round7" / "t1"))
import r7t1_engine as en  # noqa: E402

NAN = np.nan


def path(rows, gaps=()):
    a = np.array(rows, float)
    g = np.zeros(len(a), bool)
    g[list(gaps)] = True
    return {"po": a[:, 0].copy(), "ph": a[:, 1].copy(), "pl": a[:, 2].copy(), "pc": a[:, 3].copy(), "gap": g}


def req(**kw):
    base = dict(sig=0, side=1, kind=0, a=0, b=0, L=NAN, sd=NAN, tabs=NAN, toff=NAN, x=1, xo=False)
    base.update(kw)
    return base


def run(P, reqs, touch=False, tick=0.25):
    R = en.requests(reqs)
    return en.simulate(P, R, touch=touch, tick=tick)


FLAT = [(100, 100.5, 99.5, 100)] * 2


# ------------------------------------------------------------------ market entry, time exits
def test_market_entry_at_bar_close_and_time_exit_at_close():
    P = path([(100, 101, 99, 100), (100, 102, 99.5, 101), (101, 103, 100, 102.5)])
    tr = run(P, [req(a=0, x=2)])
    t = tr.iloc[0]
    assert (t.i_in, t.px_in, t.i_out, t.px_out, t.how) == (0, 100, 2, 102.5, "time")
    assert t.pts == 2.5 and t.kin == "market" and t.kout == "market"


def test_time_exit_at_bar_open():
    P = path([(100, 101, 99, 100), (100, 102, 99.5, 101), (101.75, 103, 100, 102.5)])
    tr = run(P, [req(a=0, x=2, xo=True)])
    t = tr.iloc[0]
    assert t.i_out == 2 and t.px_out == 101.75 and t.how == "time"


def test_invalid_exit_before_entry_is_skipped():
    P = path([(100, 101, 99, 100), (100, 102, 99.5, 101)])
    assert len(run(P, [req(a=1, x=1)])) == 0


# ------------------------------------------------------------------ stops
def test_stop_fills_on_touch_at_stop():
    P = path([(100, 101, 99, 100), (100, 100.5, 98, 99), (99, 104, 98.5, 103)])
    tr = run(P, [req(a=0, x=2, sd=2.0)])              # stop 98, bar 1 low 98 touches
    t = tr.iloc[0]
    assert (t.how, t.px_out, t.i_out, t.kout) == ("stop", 98, 1, "stop")


def test_stop_gapped_through_fills_at_open():
    P = path([(100, 101, 99, 100), (96, 97, 95, 96.5), (99, 104, 98.5, 103)])
    t = run(P, [req(a=0, x=2, sd=2.0)]).iloc[0]
    assert t.how == "stop" and t.px_out == 96


# ------------------------------------------------------------------ targets
def test_target_needs_trade_through_touch_variant_fills():
    P = path([(100, 101, 99, 100), (100, 102, 99.5, 101), (101, 101.5, 100.5, 101)])
    t = run(P, [req(a=0, x=2, toff=2.0)]).iloc[0]   # target 102, bar 1 high exactly 102
    assert t.how == "time" and t.px_out == 101
    t2 = run(P, [req(a=0, x=2, toff=2.0)], touch=True).iloc[0]
    assert t2.how == "target" and t2.px_out == 102 and t2.kout == "limit"


def test_target_through_and_gap_above_fills_at_open():
    P = path([(100, 101, 99, 100), (100, 102.5, 99.5, 101), (101, 101.5, 100.5, 101)])
    assert run(P, [req(a=0, x=2, toff=2.0)]).iloc[0].px_out == 102
    P2 = path([(100, 101, 99, 100), (103, 104, 102.5, 103.5), (101, 101.5, 100.5, 101)])
    t = run(P2, [req(a=0, x=2, toff=2.0)]).iloc[0]
    assert t.how == "target" and t.px_out == 103


def test_absolute_target_level():
    P = path([(100, 101, 99, 100), (100, 105, 99.5, 101), (101, 101.5, 100.5, 101)])
    t = run(P, [req(a=0, x=2, tabs=104.0)]).iloc[0]
    assert t.px_out == 104 and t.how == "target"


def test_same_bar_stop_and_target_is_stop():
    P = path([(100, 101, 99, 100), (100, 103, 97, 101), (101, 101.5, 100.5, 101)])
    t = run(P, [req(a=0, x=2, toff=2.0, sd=2.0)]).iloc[0]
    assert t.how == "stop" and t.px_out == 98


# ------------------------------------------------------------------ limit entries
def test_limit_entry_only_when_traded_through():
    P = path([(100, 101, 99, 100), (100, 100.5, 98, 99), (99, 100, 97, 98), (98, 99, 97.5, 98.5)])
    assert len(run(P, [req(kind=1, a=1, b=2, L=97.0, x=3)])) == 0     # low touches 97 only
    t = run(P, [req(kind=1, a=1, b=2, L=97.0, x=3)], touch=True).iloc[0]
    assert (t.i_in, t.px_in, t.kin, t.px_out) == (2, 97, "limit", 98.5)


def test_limit_entry_at_open_when_gapping_below():
    P = path([(100, 101, 99, 100), (96, 99, 95.5, 98), (98, 99, 97.5, 98.5)])
    t = run(P, [req(kind=1, a=1, b=1, L=97.0, x=2)]).iloc[0]
    assert t.px_in == 96 and t.i_in == 1 and t.px_out == 98.5


def test_limit_fill_bar_reaching_stop_is_stopped_and_target_not_checked_in_fill_bar():
    P = path([(100, 101, 99, 100), (99, 100, 94, 98), (98, 99, 97.5, 98.5)])
    t = run(P, [req(kind=1, a=1, b=1, L=97.0, x=2, sd=2.0)]).iloc[0]    # fill 97, stop 95, low 94
    assert t.how == "stop" and t.px_out == 95 and t.i_out == 1
    P2 = path([(100, 101, 99, 100), (99, 103, 96.5, 98), (97.75, 98, 97.5, 97.75)])
    t2 = run(P2, [req(kind=1, a=1, b=1, L=97.0, x=2, toff=1.0)]).iloc[0]  # target 98 reached in fill bar: ignored
    assert t2.how == "time" and t2.px_out == 97.75


def test_unfilled_limit_is_reported_in_fill_flags():
    P = path([(100, 101, 99, 100), (100, 100.5, 99.5, 100), (100, 100.5, 99.5, 100)])
    R = en.requests([req(kind=1, a=1, b=1, L=97.0, x=2)])
    tr = en.simulate(P, R)
    assert len(tr) == 0 and en.LAST_FILLED.tolist() == [False]


# ------------------------------------------------------------------ data gap
def test_gap_longer_than_five_days_closes_before_gap():
    P = path([(100, 101, 99, 100), (100, 102, 99.5, 101), (130, 131, 129, 130)], gaps=[2])
    t = run(P, [req(a=0, x=2)]).iloc[0]
    assert t.how == "gap" and t.i_out == 1 and t.px_out == 101


def test_gap_cancels_pending_limit():
    P = path([(100, 101, 99, 100), (100, 102, 99.5, 101), (90, 91, 89, 90), (90, 91, 89, 90)], gaps=[2])
    assert len(run(P, [req(kind=1, a=1, b=3, L=97.0, x=3)])) == 0


# ------------------------------------------------------------------ one position at a time, shorts, ticks
def test_overlapping_requests_skipped_and_close_handover_allowed():
    P = path([(100, 101, 99, 100)] * 6)
    tr = run(P, [req(sig=0, a=0, x=3), req(sig=1, a=1, x=4), req(sig=3, a=3, x=5)])
    assert tr.sig.tolist() == [0, 3]


def test_short_mirror_stop_and_target():
    P = path([(100, 101, 99, 100), (100, 101, 97.5, 98), (98, 99, 97, 98)])
    t = run(P, [req(side=-1, a=0, x=2, toff=2.0, sd=3.0)]).iloc[0]   # target 98 traded through (low 97.5)
    assert t.how == "target" and t.px_out == 98 and t.pts == 2.0
    P2 = path([(100, 101, 99, 100), (100, 103, 99.5, 102), (98, 99, 97, 98)])
    t2 = run(P2, [req(side=-1, a=0, x=2, sd=3.0)]).iloc[0]
    assert t2.how == "stop" and t2.px_out == 103 and t2.pts == -3.0


def test_short_limit_entry_above():
    P = path([(100, 101, 99, 100), (100, 102.5, 99.5, 101), (101, 101.5, 100, 100.5)])
    t = run(P, [req(side=-1, kind=1, a=1, b=1, L=102.0, x=2)]).iloc[0]
    assert t.px_in == 102 and t.pts == 1.5


def test_tick_rounding_of_levels():
    P = path([(100, 101, 99, 100), (100, 100.5, 97.6, 99), (99, 103, 98.5, 102)])
    t = run(P, [req(kind=1, a=1, b=1, L=97.9, x=2, sd=0.33)]).iloc[0]   # buy limit 97.9 -> 97.75; stop -> 97.25
    assert t.px_in == 97.75
    P2 = path([(100, 101, 99, 100), (100, 100.5, 97.6, 99), (99, 103, 97.2, 102)])
    t2 = run(P2, [req(kind=1, a=1, b=1, L=97.9, x=2, sd=0.33)]).iloc[0]
    assert t2.how == "stop" and t2.px_out == 97.25


# ------------------------------------------------------------------ costs
def test_costs_and_bad_fills_count_market_and_stop_sides_only():
    import pandas as pd
    tr = pd.DataFrame({"pts": [2.0, 2.0, 2.0], "kin": ["market", "limit", "limit"],
                       "kout": ["market", "limit", "stop"], "px_in": [100.0] * 3})
    np.testing.assert_allclose(en.net_points(tr, 1.12), [0.88] * 3)
    np.testing.assert_allclose(en.net_points(tr, 1.12, bad_ticks=2, tick=0.25), [-0.12, 0.88, 0.38])
    np.testing.assert_allclose(en.net_points(tr, 0.0, pct=0.0002), [1.98] * 3)


# ------------------------------------------------------------------ random walk: no edge
def tick_walk(n, seed):
    rng = np.random.default_rng(seed)
    pc = 10000 + np.cumsum(rng.choice([-0.25, 0.25], n))
    po = np.r_[10000.0, pc[:-1]]
    return {"po": po, "ph": np.maximum(po, pc), "pl": np.minimum(po, pc), "pc": pc, "gap": np.zeros(n, bool)}


@pytest.mark.parametrize("mode", ["time", "stop_target", "limit"])
def test_random_walk_shows_no_edge(mode):
    tot = []
    for seed in range(6):
        P = tick_walk(400_000, seed)
        rng = np.random.default_rng(100 + seed)
        starts = np.sort(rng.choice(np.arange(10, 399_000, 1000), 300, replace=False))
        rs = []
        for s in starts:
            side = int(rng.choice([-1, 1]))
            if mode == "time":
                rs.append(req(sig=int(s), side=side, a=int(s), x=int(s) + 400))
            elif mode == "stop_target":
                rs.append(req(sig=int(s), side=side, a=int(s), x=int(s) + 600, sd=4.0, toff=4.0))
            else:
                L = P["pc"][s] - side * 2.0
                rs.append(req(sig=int(s), side=side, kind=1, a=int(s) + 1, b=int(s) + 300, L=L, x=int(s) + 600))
        tr = run(P, rs)
        tot.append(tr.pts.to_numpy())
    x = np.concatenate(tot)
    assert len(x) > 500
    assert abs(x.mean()) < 3 * x.std(ddof=1) / np.sqrt(len(x))
