"""R7-T2 simulators: honest fills, timing, no look-ahead, random walk (results/research_bots/round7/t2/*/DECLARATION.md)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "round7" / "t2"))
import r7t2_core as core  # noqa: E402
import r7t2_sims as S  # noqa: E402

NAN = np.nan


def flat(nd, nb, p=100.0):
    a = np.full((nd, nb), p)
    return a.copy(), a.copy(), a.copy(), a.copy()


def setbar(arr, i, b, o, h, l, c):
    O, H, L, C = arr
    O[i, b], H[i, b], L[i, b], C[i, b] = o, h, l, c
    # later minutes flat at this close
    O[i, b + 1:], H[i, b + 1:], L[i, b + 1:], C[i, b + 1:] = c, c, c, c


def br(arr, up, lo, kind=0, start=0, last=8, xend=9, smode=0, ls=NAN, ss=NAN, sd=NAN, tmode=0, lt=NAN, st=NAN,
       rm=0.0, td=NAN, confirm=0, both=False, touch=False):
    O, H, L, C = arr
    n = O.shape[0]
    f = lambda x: np.full(n, x, float)  # noqa: E731
    return S.bracket(O, H, L, C, np.ones(n, bool), f(up), f(lo), kind, start, last, xend, smode, f(ls), f(ss), f(sd),
                     tmode, f(lt), f(st), rm, f(td), confirm, both, touch)


# ---------------------------------------------------------------- bracket: stop entries
def test_buy_stop_fills_at_level_or_gap_open_and_stops_on_touch():
    a = flat(1, 10)
    setbar(a, 0, 2, 100, 101.5, 100, 101.2)          # touches 101 -> fill 101
    setbar(a, 0, 4, 101.2, 101.2, 99.4, 99.6)        # stop 99.5 touched -> exit 99.5
    t = br(a, 101.0, 98.0, smode=0, ls=99.5, ss=102.0)
    assert len(t["side"]) == 1 and t["side"][0] == 1 and t["entry"][0] == 101.0 and t["exit"][0] == 99.5
    assert t["xbar"][0] == 4 and t["et"][0] == 1 and t["xt"][0] == 1
    b = flat(1, 10)
    setbar(b, 0, 3, 102, 102.5, 101.8, 102)          # gaps above 101 -> fill at the open 102
    t = br(b, 101.0, 98.0, smode=0, ls=99.5, ss=102.0)
    assert t["entry"][0] == 102.0 and t["exit"][0] == 102.0 and t["xbar"][0] == 9   # out at the time exit close


def test_stop_gap_through_fills_at_open_and_same_minute_stop_is_worst_case():
    a = flat(1, 10)
    setbar(a, 0, 2, 100, 101.5, 100, 101.2)
    setbar(a, 0, 5, 99.0, 99.2, 98.8, 99.0)          # opens below the 99.5 stop
    t = br(a, 101.0, 90.0, smode=0, ls=99.5, ss=110)
    assert t["exit"][0] == 99.0
    b = flat(1, 10)
    setbar(b, 0, 2, 100, 101.5, 99.0, 100)           # entry and stop in the same minute
    t = br(b, 101.0, 90.0, smode=0, ls=99.5, ss=110)
    assert t["entry"][0] == 101.0 and t["exit"][0] == 99.5 and t["xbar"][0] == 2


def test_target_needs_trade_through_unless_touch_variant():
    a = flat(1, 10)
    setbar(a, 0, 1, 100.5, 101.0, 100.5, 101.0)      # entry at 101 (touch)
    setbar(a, 0, 3, 101, 103.0, 101, 102.5)          # target 103 touched only
    t = br(a, 101.0, 90, smode=1, sd=1.0, tmode=2, rm=2.0)
    assert t["exit"][0] == C_last(a) and t["xt"][0] == 1
    t2 = br(a, 101.0, 90, smode=1, sd=1.0, tmode=2, rm=2.0, touch=True)
    assert t2["exit"][0] == 103.0 and t2["xt"][0] == 0


def C_last(a):
    return a[3][0, -1]


def test_oco_one_trade_a_day_and_both_sides_mode():
    a = flat(1, 12)
    setbar(a, 0, 1, 100, 101.2, 100, 101)           # long at 101
    setbar(a, 0, 3, 101, 101, 97.5, 97.8)            # long stop 98 (far side) hit; sell stop 98 also touched
    setbar(a, 0, 5, 97.8, 97.8, 96.0, 96.0)
    t = br(a, 101.0, 98.0, last=10, xend=11, smode=0, ls=98.0, ss=101.0)
    assert len(t["side"]) == 1
    t = br(a, 101.0, 98.0, last=10, xend=11, smode=0, ls=98.0, ss=101.0, both=True)
    assert list(t["side"]) == [1, -1]
    assert t["ebar"][1] == 4 and t["entry"][1] == 97.8      # the sell order is live from the next minute: gap fill
    assert t["exit"][1] == 96.0


def test_close_confirm_entry_at_candle_close():
    a = flat(1, 20)
    setbar(a, 0, 2, 100, 101.5, 100, 100.5)          # pokes above 101 but the 5-minute candle (0-4) closes 100.5
    setbar(a, 0, 7, 100.5, 101.6, 100.5, 101.4)      # candle 5-9 closes 101.4 -> long at 101.4 (bar 9 close)
    t = br(a, 101.0, 98.0, last=18, xend=19, smode=1, sd=2.0, confirm=5)
    assert t["entry"][0] == 101.4 and t["ebar"][0] == 9 and t["et"][0] == 1


# ---------------------------------------------------------------- bracket: limit entries (fade)
def test_sell_limit_needs_trade_through_and_targets_prior_close():
    a = flat(1, 10)
    setbar(a, 0, 1, 100, 102.0, 100, 101.9)          # touches 102 only: no fill
    t = br(a, 102.0, 98.0, kind=1, smode=0, ls=97, ss=103, tmode=1, lt=100, st=100)
    assert len(t["side"]) == 0
    t = br(a, 102.0, 98.0, kind=1, smode=0, ls=97, ss=103, tmode=1, lt=100, st=100, touch=True)
    assert len(t["side"]) == 1 and t["side"][0] == -1 and t["entry"][0] == 102.0 and t["et"][0] == 0
    b = flat(1, 10)
    setbar(b, 0, 1, 100, 102.3, 100, 102.1)          # trades through: short at 102
    setbar(b, 0, 4, 102.1, 102.1, 99.5, 99.8)        # through the 100 target
    t = br(b, 102.0, 98.0, kind=1, smode=0, ls=97, ss=103, tmode=1, lt=100, st=100)
    assert t["entry"][0] == 102.0 and t["exit"][0] == 100.0 and t["xt"][0] == 0


def test_limit_open_beyond_fills_at_open_and_wrong_side_stop_exits_at_once():
    a = flat(1, 10)
    setbar(a, 0, 0, 104.0, 104.2, 103.8, 104.0)      # opens above the sell limit and above the stop
    t = br(a, 102.0, 98.0, kind=1, smode=0, ls=97, ss=103, tmode=1, lt=100, st=100)
    assert t["entry"][0] == 104.0 and t["exit"][0] == 104.0


# ---------------------------------------------------------------- timed entries
def test_timed_close_entry_manages_from_next_bar_and_open_entry_from_same_bar():
    O, H, L, C = flat(1, 10)
    a = (O, H, L, C)
    setbar(a, 0, 2, 100, 100.5, 99.0, 100.0)
    n = 1
    t = S.timed(O, H, L, C, np.ones(n, bool), np.ones(n), np.array([2]), False, np.array([99.5]), 0.0, 9, False)
    assert t["entry"][0] == 100.0 and t["exit"][0] == 100.0        # the bar's own low is before the entry
    t = S.timed(O, H, L, C, np.ones(n, bool), np.ones(n), np.array([2]), True, np.array([99.5]), 0.0, 9, False)
    assert t["entry"][0] == 100.0 and t["exit"][0] == 99.5 and t["xbar"][0] == 2


# ---------------------------------------------------------------- noise with agreement
def test_noise_agreement_blocks_when_es_does_not_break():
    nd, nb = 1, 390
    a = flat(nd, nb); e = flat(nd, nb)
    setbar(a, 0, 29, 100, 102, 100, 102)             # NQ above its band at 10:00
    sig = np.full((nd, nb), 0.01); vw = np.full((nd, nb), 100.0)
    args = dict(vm=1.0, exit_mode=0, first_only=True)
    t0 = S.noise2(*a, vw, sig, np.array([100.0]), np.array([100.0]), e[3], sig, np.array([100.0]), np.array([100.0]),
                  np.ones(1, bool), agree=0, **args)
    t1 = S.noise2(*a, vw, sig, np.array([100.0]), np.array([100.0]), e[3], sig, np.array([100.0]), np.array([100.0]),
                  np.ones(1, bool), agree=1, **args)
    assert len(t0["side"]) == 1 and t0["entry"][0] == 102 and len(t1["side"]) == 0
    setbar(e, 0, 29, 100, 100.6, 100, 100.6)          # ES beyond half its band only
    t2 = S.noise2(*a, vw, sig, np.array([100.0]), np.array([100.0]), e[3], sig, np.array([100.0]), np.array([100.0]),
                  np.ones(1, bool), agree=2, **args)
    t1 = S.noise2(*a, vw, sig, np.array([100.0]), np.array([100.0]), e[3], sig, np.array([100.0]), np.array([100.0]),
                  np.ones(1, bool), agree=1, **args)
    assert len(t2["side"]) == 1 and len(t1["side"]) == 0


def test_noise_hold_exit_at_opposite_band_and_reverses_when_all():
    nd, nb = 1, 390
    a = flat(nd, nb)
    setbar(a, 0, 29, 100, 102, 100, 102)
    setbar(a, 0, 59, 102, 102, 98, 98.5)             # below the lower band 99 at 10:30
    sig = np.full((nd, nb), 0.01); vw = np.full((nd, nb), 100.0)
    one = np.array([100.0]); ok = np.ones(1, bool)
    t = S.noise2(*a, vw, sig, one, one, a[3], sig, one, one, ok, vm=1.0, agree=0, exit_mode=1, first_only=False)
    assert list(t["side"]) == [1, -1] and t["exit"][0] == 98.5 and t["entry"][1] == 98.5 and t["exit"][1] == 98.5
    t = S.noise2(*a, vw, sig, one, one, a[3], sig, one, one, ok, vm=1.0, agree=0, exit_mode=1, first_only=True)
    assert list(t["side"]) == [1]


# ---------------------------------------------------------------- idea-level signal builders (no look-ahead)
def grid_from(O, H, L, C, days):
    return core.C6.grid_from_arrays(np.asarray(days), O, H, L, C, np.ones_like(O))


def test_first_hour_width_uses_previous_20_days_only():
    nd = 25
    O, H, L, C = flat(nd, 390)
    for i in range(nd):
        H[i, 10] = 101.0; L[i, 20] = 99.0              # FH width 2 every day
    H[24, 10] = 104.0                                  # day 24 wide: 5 / 2 = 2.5
    g = grid_from(O, H, L, C, np.arange(nd) + 737000)
    W = S.fh_feats(g)["W"]
    assert np.isnan(W[19]) and np.isclose(W[20], 1.0) and np.isclose(W[24], 2.5)


def test_expansion_bar_slot_median_is_prior_days():
    nd = 45
    O, H, L, C = flat(nd, 390)
    for i in range(nd):
        H[i, 40] = 100.5                               # 30m bar 1 (10:00-10:29) range 0.5 every day
    H[44, 40] = 102.0
    O[44, 41:] = H[44, 41:] = L[44, 41:] = C[44, 41:] = 101.9
    g = grid_from(O, H, L, C, np.arange(nd) + 737000)
    side, ebar, stop = S.expansion_signals(g, 30, 2.0)
    assert side[44] == 1 and ebar[44] == 59 and stop[44] == 100.0
    assert (side[:44] == 0).all()


def test_open_drive_z_uses_prior_days():
    nd = 22
    O, H, L, C = flat(nd, 390)
    for i in range(nd):
        C[i, 4] = 100.5; O[i, 5:] = 100.5; H[i, 4:] = 100.5; C[i, 5:] = 100.5; L[i, 5:] = 100.5
    C[21, 4] = 102.0; H[21, 4:] = 102.0; O[21, 5:] = 102.0; C[21, 5:] = 102.0; L[21, 5:] = 102.0
    g = grid_from(O, H, L, C, np.arange(nd) + 737000)
    z, m5 = S.open_drive_z(g)
    assert np.isnan(z[19]) and np.isclose(z[20], 1.0) and np.isclose(z[21], 4.0)


# ---------------------------------------------------------------- random walk: no edge
def _t(tr):
    r = core.pct(tr, "gross")
    return r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))


def test_random_walk_no_edge_rth_ideas():
    m = core.lc.random_walk_bars(700, seed=21, session="rth")
    g = core.R5.Grid(m)
    D = core.C6.Daily(g)
    trs = {"i8a": S.i8a_trades(g, 1.3, "close", 0.75, "on"), "i8b": S.i8b_trades(g, D, 0.35, "mid", "none"),
           "i8ctl": S.i8_control(g, "close"),
           "i10": S.i10_trades(g, D, 2.0, "close", "none", 30), "i11": S.i11_trades(g, D, 1.5, "range", "none"),
           "i13": S.i13_trades(g, np.full(len(g.days), 20.0), 0.75, "pc", "off"),
           "i13m": S.i13_mirror(g, np.full(len(g.days), 20.0), 0.75)}
    for k, tr in trs.items():
        assert len(tr) > 30, k
        assert abs(_t(tr)) < 3.0, (k, _t(tr))


def test_random_walk_no_edge_two_market_ideas():
    mN = core.lc.random_walk_bars(600, seed=3, session="rth")
    mE = core.lc.random_walk_bars(600, seed=4, session="rth", price0=4000.0)
    gN, gE = core.R5.Grid(mN), core.R5.Grid(mE)
    for agree in (0, 1, 2):
        tr = S.i9_trades(gN, gE, 1.0, agree, "r5", "all")
        assert len(tr) > 30 and abs(_t(tr)) < 3.0
    for legs in ("pair", "nq"):
        tr = S.i14_trades(gN, gE, 0.5, "16:00", legs)
        assert tr["tid"].nunique() > 30
        pt = core.per_trade(tr, "gross")
        t = pt["pct"].mean() / (pt["pct"].std(ddof=1) / np.sqrt(len(pt)))
        assert abs(t) < 3.0, (legs, t)


def test_random_walk_no_edge_asia_range():
    m = core.lc.random_walk_bars(500, seed=8, session="24h")
    days = np.array(sorted({x.toordinal() for x in m.ts_event.dt.tz_convert("America/New_York").dt.date}))[1:]
    e = core.build_ext(m, days)
    g = core.rth_grid(e)
    D = core.C6.Daily(g)
    for win in ("tokyo", "asia", "prelondon"):
        for stop in ("far", "a05"):
            tr = S.i12_trades(e, D, win, "touch", stop, "none", "16:00")
            assert len(tr) > 30, (win, stop)
            assert abs(_t(tr)) < 3.0, (win, stop, _t(tr))


def test_no_lookahead_future_day_change_leaves_earlier_trades_unchanged():
    m = core.lc.random_walk_bars(260, seed=31, session="rth")
    mE = core.lc.random_walk_bars(260, seed=32, session="rth", price0=4000.0)
    g, gE = core.R5.Grid(m), core.R5.Grid(mE)

    def run(g, gE):
        D = core.C6.Daily(g)
        vol = np.full(len(g.days), 20.0)
        return [S.i8a_trades(g, 1.3, "1FH", 0.75, "on"), S.i8b_trades(g, D, 0.35, "opp", "1FH"),
                S.i10_trades(g, D, 2.0, "2R", "SMA50", 15), S.i11_trades(g, D, 1.5, "atr", "3R"),
                S.i13_trades(g, vol, 1.0, "half", "on"), S.i9_trades(g, gE, 1.0, "A1", "hold", "all"),
                S.i14_trades(g, gE, 0.5, "16:00", "pair")]

    base = run(g, gE)
    cut = g.days[200]
    o, h, l, c = (x.copy() for x in (g.o, g.h, g.l, g.c))
    o[200:] *= 1.07; h[200:] *= 1.09; l[200:] *= 1.05; c[200:] *= 1.07
    g2 = g.replaced(o, h, l, c)
    for a, b in zip(base, run(g2, gE)):
        a0 = a[a.day < cut].reset_index(drop=True); b0 = b[b.day < cut].reset_index(drop=True)
        cols = ["day", "side", "entry", "exit", "ebar", "xbar"]
        pd.testing.assert_frame_equal(a0[cols], b0[cols])


def test_open_drive_delayed_entry_uses_later_open():
    m = core.lc.random_walk_bars(120, seed=5, session="rth")
    g = core.R5.Grid(m)
    D = core.C6.Daily(g)
    a = S.i11_trades(g, D, 1.5, "atr", "3R")
    b = S.i11_trades(g, D, 1.5, "atr", "3R", ebar=6)
    assert len(a) == len(b) > 0
    i = np.searchsorted(g.days, b.day.to_numpy())
    assert np.allclose(b.entry.to_numpy(), g.o[i, 6]) and (b.ebar == 6).all()
