"""R6-T2 simulators: fills, timing, no look-ahead, random walk (results/research_bots/round6/t2/*/DECLARATION.md)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "round6" / "t2"))
import r6t2_core as core  # noqa: E402
import r6t2_sims as S  # noqa: E402

NY = "America/New_York"


def day(date, base, bars=None):
    """390 flat minutes at base; bars = {k: (o, h, l, c)} overrides minute k (later minutes flat at its close)."""
    idx = pd.date_range(f"{date} 09:30", periods=390, freq="1min", tz=NY)
    rows, p = [], base
    for k, t in enumerate(idx):
        if bars and k in bars:
            o, h, l, c = bars[k]
            p = c
        else:
            o = h = l = c = p
        rows.append((t.tz_convert("UTC"), o, h, l, c, 10.0))
    return pd.DataFrame(rows, columns=["ts_event", "open", "high", "low", "close", "volume"])


def grid(days):
    return core.R5.Grid(pd.concat(days, ignore_index=True))


def dates(n, start="2024-03-04"):
    return [x.date().isoformat() for x in pd.bdate_range(start, periods=n)]


# ---------------------------------------------------------------- core indicators
def test_rsi_matches_wilder_definition():
    x = np.array([1, 2, 3, 2, 3, 4, 5, 4, 3, 4], float)
    r = core.rsi(x, 3)
    ch = np.diff(x)
    up, dn = np.mean(np.maximum(ch[:3], 0)), np.mean(np.maximum(-ch[:3], 0))
    for c in ch[3:5]:
        up = up + (max(c, 0) - up) / 3
        dn = dn + (max(-c, 0) - dn) / 3
    assert abs(r[5] - (100 - 100 / (1 + up / dn))) < 1e-9
    assert np.isnan(r[2])


def test_daily_features_are_from_prior_days_only():
    ds = dates(6)
    g = grid([day(ds[0], 100, {0: (100, 102, 98, 100)}), day(ds[1], 100, {0: (100, 101, 99, 100)}),
              day(ds[2], 100, {0: (100, 100.5, 99.5, 100)}), day(ds[3], 100, {0: (100, 100.2, 99.8, 100)}),
              day(ds[4], 100, {0: (100, 110, 90, 100)}), day(ds[5], 100)])
    D = core.Daily(g)
    assert D.f["nr4"][3] and not D.f["nr4"][4]
    assert D.p["nr4"][4] and not D.p["nr4"][5]          # known the day AFTER
    assert D.f["tri"][3] and D.p["tri"][4]


# ---------------------------------------------------------------- idea 13
def test_noise_first_only_blocks_second_entry_and_day_mask():
    ds = dates(3)
    base = [day(ds[0], 100), day(ds[1], 100)]
    b = {29: (100, 103, 100, 103), 59: (103, 103, 99, 99.5), 89: (99.5, 104, 99.5, 104)}
    g = grid(base + [day(ds[2], 100, b)])
    sig = np.full(g.c.shape, 0.01)
    all_ = S.noise_trades(g, sig, 1.0, "check")
    first = S.noise_trades(g, sig, 1.0, "check", first_only=True)
    assert len(all_) >= 2 and len(first) == 1
    assert first.entry[0] == 103 and first.exit[0] == 99.5
    none = S.noise_trades(g, sig, 1.0, "check", day_mask=np.array([True, True, False]))
    assert len(none) == 0


# ---------------------------------------------------------------- idea 14
def test_pullback_streak_entry_at_close_of_completing_bar():
    ds = dates(3)
    # signal long at 10:00 (bar 29 close 103); the 5m bar 30-34 closes down (103 -> 102.5): S1 enters at 102.5
    b = {29: (100, 103, 100, 103), 30: (103, 103, 102.5, 102.6), 34: (102.6, 102.6, 102.5, 102.5)}
    g = grid([day(ds[0], 100), day(ds[1], 100), day(ds[2], 100, b)])
    sig = np.full(g.c.shape, 0.01)
    a5 = np.ones(3)
    tr = S.pullback_trades(g, sig, a5, "S1", 30, False, False, vm=1.0)
    assert len(tr) == 1 and tr.entry[0] == 102.5 and tr.ebar[0] == 34


def test_pullback_limit_needs_trade_through_and_skip_rule():
    ds = dates(3)
    # limit at 103 - 0.5 * 2 = 102: a low of exactly 102 is a touch, not a fill -> skipped (W 30, skip)
    b = {29: (100, 103, 100, 103), 40: (103, 103, 102, 102.5)}
    g = grid([day(ds[0], 100), day(ds[1], 100), day(ds[2], 100, b)])
    sig = np.full(g.c.shape, 0.01)
    a5 = np.full(3, 2.0)
    assert len(S.pullback_trades(g, sig, a5, "K05", 30, False, False, vm=1.0)) == 0
    t = S.pullback_trades(g, sig, a5, "K05", 30, False, False, touch=True, vm=1.0)
    assert len(t) == 1 and t.entry[0] == 102
    m = S.pullback_trades(g, sig, a5, "K05", 30, True, False, vm=1.0)    # market at W: bar 59 close
    assert len(m) == 1 and m.ebar[0] == 59 and m.entry[0] == 102.5


# ---------------------------------------------------------------- idea 15
def test_fade_short_above_band_target_through_only():
    ds = dates(3)
    b = {29: (100, 103, 100, 103), 60: (103, 103, 100, 100.5)}     # low exactly the 09:30 open (target T1)
    g = grid([day(ds[0], 100), day(ds[1], 100), day(ds[2], 100, b)])
    sig = np.full(g.c.shape, 0.01)
    a30 = np.full(3, 5.0); atr = np.full(3, 2.0); reg = np.ones(3, bool)
    tr = S.fade_trades(g, sig, a30, atr, reg, "T1", "S1", "12:00")
    assert len(tr) == 1 and tr.side[0] == -1 and tr.entry[0] == 103
    assert tr.exit[0] == 100.5 and tr.xbar[0] == 389                # touch only -> held to 16:00
    tt = S.fade_trades(g, sig, a30, atr, reg, "T1", "S1", "12:00", touch=True)
    assert tt.exit[0] == 100


# ---------------------------------------------------------------- idea 16
def test_gap_fade_and_go():
    ds = dates(2)
    # prior close 100, open 104 (gap +4, ATR 4 -> G = 1); 09:35 close 103.5 (> 102, not half filled): short
    b = {0: (104, 104.5, 103.5, 104), 4: (104, 104, 103.5, 103.5), 50: (103.5, 103.5, 99.0, 99.5)}
    g = grid([day(ds[0], 100), day(ds[1], 100, b)])
    atr = np.array([np.nan, 4.0])
    st = np.array([False, True])
    tr = S.gap_fade_trades(g, atr, 0.5, st, "09:35", "full", "OR", "12:00")
    assert len(tr) == 1 and tr.side[0] == -1 and tr.entry[0] == 103.5 and tr.exit[0] == 100.0
    go = S.gap_go_trades(g, atr, 0.5, np.array([False, False]), 2, "16:00")
    assert len(go) == 0


# ---------------------------------------------------------------- idea 17
def test_pinball_buy_stop_and_overnight_hold():
    ds = dates(3)
    b1 = {0: (100, 101, 99, 100), 70: (100.5, 101.5, 100.5, 101.5), 389: (102, 102, 102, 102)}
    b2 = {0: (103, 103, 103, 103), 29: (103, 104, 103, 104)}
    g = grid([day(ds[0], 100), day(ds[1], 100, b1), day(ds[2], 102, b2)])
    setup = np.array([0, 1, 0])
    out = S._pinball(g.o, g.h, g.l, g.c, setup, 60, np.full(3, 10.0), False, 2, False)
    tr = S.frame(out, g.days)
    assert len(tr) == 1 and tr.entry[0] == 101.25            # range high 101 + 1 tick
    assert tr.xday[0] == g.days[2] and tr.exit[0] == 104       # winning at 16:00 -> out at the next day's 10:00
    out1 = S._pinball(g.o, g.h, g.l, g.c, setup, 60, np.full(3, 10.0), False, 1, False)
    assert S.frame(out1, g.days).exit[0] == 102


def test_pinball_setup_uses_prior_close():
    ds = dates(30)
    days = [day(x, 100 + (i % 3)) for i, x in enumerate(ds)]
    g = grid(days)
    D = core.Daily(g)
    s = S.pinball_setup(D, "LBR1", "30/70", "none")
    x = D.f["lbr1"]
    j = int(np.flatnonzero(np.isfinite(x) & ((x < 30) | (x > 70)))[0])
    assert s[j] == 0 or j == 0 or s[j + 1] != 0


# ---------------------------------------------------------------- idea 18
def test_orb15_close_confirm_and_cutoff():
    ds = dates(2)
    b = {0: (100, 101, 99, 100), 17: (100, 101.5, 100, 101.2), 19: (101.2, 101.6, 101.2, 101.5)}
    g = grid([day(ds[0], 100), day(ds[1], 100, b)])
    hc, he, he_ends = core.tf_ema(g, 60, 50)
    v = np.ones(2, bool)
    tr = S.orb15_trades(g, v, hc, he, he_ends, 1, "11:30", "first", "none")
    assert len(tr) == 1 and tr.entry[0] == 101.5 and tr.ebar[0] == 19    # entry at the 5m CLOSE (09:50)
    # target 1R = 101.5 + 2.5 = 104 never reached -> out at 15:55
    assert tr.xbar[0] == 384


def test_crabel_both_sides_in_one_minute_is_a_loss():
    ds = dates(12)
    days = [day(x, 100, {0: (100, 101, 99, 100)}) for x in ds[:11]]
    days.append(day(ds[11], 100, {5: (100, 102, 98, 100)}))
    g = grid(days)
    D = core.Daily(g)
    v = np.ones(len(ds), bool)
    tr = S.crabel_trades(g, D, v, 1.0, "close")
    last = tr[tr.day == g.days[-1]]
    assert len(last) == 1 and last.exit.iloc[0] < last.entry.iloc[0]


# ---------------------------------------------------------------- idea 19
def test_leg1_ibs_entry_at_close_and_sma5_exit():
    ds = dates(10)
    days = [day(x, 100) for x in ds[:6]]
    days.append(day(ds[6], 100, {0: (100, 100, 95, 95), 389: (95.2, 95.2, 95.2, 95.2)}))   # IBS ~0.04
    days.append(day(ds[7], 99, {0: (99, 99, 99, 99)}))
    days += [day(x, 99) for x in ds[8:]]
    g = grid(days)
    D = core.Daily(g)
    D.f["atr14"] = np.full(len(ds), 1.0)
    tr, legs = S.leg1_trades(g, D)
    assert len(tr) >= 1 and tr.entry[0] == 95.2 and tr.day[0] == g.days[6]
    assert tr.exit[0] == 99 and tr.xday[0] == g.days[7]          # 99 > SMA5 of (100,100,100,95.2,99)


# ---------------------------------------------------------------- random walk: no edge
def test_random_walk_no_edge_any_simulator():
    m = core.lc.random_walk_bars(500, seed=7, session="rth")
    g = core.R5.Grid(m)
    D = core.Daily(g)
    sig = S.noise_sigma(g, 14)
    a5 = core.block_range_mean(g, 5); a30 = core.block_range_mean(g, 30)
    hc, he, ends = core.tf_ema(g, 60, 50)
    trs = [S.noise_trades(g, sig, 1.0, "check"), S.pullback_trades(g, sig, a5, "S2", 60, True, False),
           S.fade_trades(g, sig, a30, D.p["atr14"], np.ones(len(g.days), bool), "T1", "S1", "14:30"),
           S.gap_fade_trades(g, D.p["atr14"], 0.25, np.ones(len(g.days), bool), "09:35", "full", "GAP", "16:00"),
           S.pinball_trades(g, D, "LBR1", "30/70", "none", "60", False, 3),
           S.orb15_trades(g, np.ones(len(g.days), bool), hc, he, ends, 2, "15:00", "rearm", "none"),
           S.crabel_trades(g, D, np.ones(len(g.days), bool), 1.0, "close")]
    for tr in trs:
        assert len(tr) > 30
        r = core.trade_pct(tr)
        t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
        assert abs(t) < 3.0, t


def test_random_walk_no_edge_dip_and_addon():
    m = core.lc.random_walk_bars(800, seed=11, session="rth")
    g = core.R5.Grid(m)
    D = core.Daily(g)
    leg1, legs = S.leg1_trades(g, D)
    c15, e15, _ = core.tf_ema(g, 15, 50)
    sig = S.noise_sigma(g, 20)
    ctl = S.addon_trades(g, legs, sig, c15, e15, 2, "L1", "NB1.0", control=True)
    for tr in (leg1, ctl):
        assert len(tr) > 30
        r = core.trade_pct(tr)
        assert abs(r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))) < 3.0
    add = S.addon_trades(g, legs, sig, c15, e15, 2, "L2", "CH")
    assert set(add.day) <= set(g.days[[i for (i0, xj, xp, sb) in legs for i in range(i0 + 1, xj + 1)]])
    assert (add.side == 1).all()
