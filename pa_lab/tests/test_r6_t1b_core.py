"""Tests for R6-T1b's daily dip engine (scripts/research_bots/round6/t1b/r6t1b_core.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round6" / "t1b"))
import r6t1b_core as rc  # noqa: E402


def flat(n, px=100.0):
    o = np.full(n, px)
    return o.copy(), o + 1, o - 1, o.copy()


def run(o, h, l, c, entry, exitc=None, H=5, k=6.0, atr=1.0, **kw):
    n = len(c)
    exitc = np.zeros(n, bool) if exitc is None else np.asarray(exitc, bool)
    return rc.simulate(o, h, l, c, np.full(n, atr), np.asarray(entry, bool), exitc, H=H, k=k, **kw)


# ------------------------------------------------------------------ simulator
def test_entry_at_close_and_time_cap():
    o, h, l, c = flat(10)
    c[5] = 104.0
    e = np.zeros(10, bool); e[2] = True
    tr = run(o, h, l, c, e, H=3)
    assert len(tr) == 1 and tr.i_in[0] == 2 and tr.i_out[0] == 5
    assert tr.px_in[0] == 100.0 and tr.px_out[0] == 104.0 and tr.how[0] == "time"


def test_close_exit_on_strength():
    o, h, l, c = flat(10)
    c[4] = 101.0
    ex = np.zeros(10, bool); ex[4] = True; ex[2] = True          # an exit on the entry day itself is ignored
    e = np.zeros(10, bool); e[2] = True
    tr = run(o, h, l, c, e, exitc=ex, H=5)
    assert tr.i_out[0] == 4 and tr.how[0] == "exit" and tr.pts[0] == pytest.approx(1.0)


def test_stop_fills_at_stop_on_touch_and_at_open_when_gapped():
    o, h, l, c = flat(10)
    e = np.zeros(10, bool); e[1] = True
    l[3] = 96.5                                     # stop 100 - 3 x 1 = 97 touched
    tr = run(o, h, l, c, e, k=3.0)
    assert tr.how[0] == "stop" and tr.px_out[0] == 97.0 and tr.i_out[0] == 3
    o2, h2, l2, c2 = flat(10)
    o2[3] = 95.0; l2[3] = 94.0; h2[3] = 99.0       # opens through the stop
    tr = run(o2, h2, l2, c2, e, k=3.0)
    assert tr.px_out[0] == 95.0


def test_failed_bounce_exit_on_second_close():
    o, h, l, c = flat(10)
    e = np.zeros(10, bool); e[2] = True
    l[2] = 99.0
    c[4] = 98.5; l[4] = 98.0                        # 2nd close after entry: below entry and below entry-day low
    tr = run(o, h, l, c, e, fb=2, k=1000.0)
    assert tr.i_out[0] == 4 and tr.how[0] == "fail" and tr.px_out[0] == 98.5


def test_failed_bounce_not_triggered_above_entry_low():
    o, h, l, c = flat(10)
    e = np.zeros(10, bool); e[2] = True
    l[2] = 98.0
    c[4] = 99.0                                     # below entry but above the entry day's low -> stays
    tr = run(o, h, l, c, e, fb=2, k=1000.0, H=5)
    assert tr.how[0] == "time" and tr.i_out[0] == 7


def test_units_at_entry_scale_points():
    o, h, l, c = flat(10)
    c[4] = 102.0
    e = np.zeros(10, bool); e[2] = True
    u = np.ones(10); u[2] = 2.0
    tr = run(o, h, l, c, e, H=2, units=u)
    assert tr.units[0] == 2.0 and tr.pts[0] == pytest.approx(4.0) and tr.sum_px_in[0] == pytest.approx(200.0)


def test_intraday_exit_on_path_after_entry_day_only():
    # path: 3 bars per day; day i = bars 3i..3i+2 ; intraday exit on day 3 at bar 10 (middle bar), price 101.5
    n = 6
    o, h, l, c = flat(n)
    po = np.full(3 * n, 100.0); ph = po + 0.5; pl = po - 0.5
    seg = np.arange(0, 3 * n + 1, 3)
    e = np.zeros(n, bool); e[2] = True
    ix_at = np.full(n, -1); ix_px = np.full(n, np.nan)
    ix_at[2] = 7; ix_px[2] = 120.0                  # on the entry day: must be ignored
    ix_at[3] = 10; ix_px[3] = 101.5
    tr = run(o, h, l, c, e, H=5, po=po, ph=ph, pl=pl, seg=seg, ix_at=ix_at, ix_px=ix_px)
    assert tr.i_out[0] == 3 and tr.how[0] == "intraday" and tr.px_out[0] == 101.5


def test_stop_before_intraday_exit_wins():
    n = 6
    o, h, l, c = flat(n)
    po = np.full(3 * n, 100.0); ph = po + 0.5; pl = po - 0.5
    pl[9] = 90.0                                    # first bar of day 3 hits the stop (k 3 -> 97)
    seg = np.arange(0, 3 * n + 1, 3)
    e = np.zeros(n, bool); e[2] = True
    ix_at = np.full(n, -1); ix_px = np.full(n, np.nan); ix_at[3] = 10; ix_px[3] = 101.5
    tr = run(o, h, l, c, e, k=3.0, po=po, ph=ph, pl=pl, seg=seg, ix_at=ix_at, ix_px=ix_px)
    assert tr.how[0] == "stop" and tr.px_out[0] == 97.0


def test_one_position_at_a_time_and_reentry_after_close_exit():
    o, h, l, c = flat(12)
    e = np.zeros(12, bool); e[[2, 3, 5]] = True
    ex = np.zeros(12, bool); ex[[5, 7]] = True          # a trade still open at the end is not recorded
    tr = run(o, h, l, c, e, exitc=ex, H=8)
    assert list(tr.i_in) == [2, 5] and tr.i_out[0] == 5


def test_no_entry_on_last_bar_or_without_atr():
    o, h, l, c = flat(5)
    e = np.zeros(5, bool); e[4] = True
    assert len(run(o, h, l, c, e)) == 0
    e = np.zeros(5, bool); e[1] = True
    a = np.full(5, np.nan)
    assert len(rc.simulate(o, h, l, c, a, e, np.zeros(5, bool), H=3, k=6.0)) == 0


# ------------------------------------------------------------------ indicators
def test_rel_volume_uses_prior_days_only():
    v = np.r_[np.full(20, 100.0), 300.0]
    rv = rc.rel_volume(v, 20)
    assert np.isnan(rv[19]) and rv[20] == pytest.approx(3.0)


def test_wvf_formula_and_spike():
    c = np.r_[np.linspace(100, 110, 60), 100.0]
    l = c - 1.0
    w = rc.wvf(c, l, 22)
    assert w[-1] == pytest.approx((110 - 99.0) / 110 * 100)
    sp = rc.wvf_spike(w)
    assert sp[-1] and not sp[40]


def test_wvf_spike_bollinger_uses_population_std():
    w = np.r_[np.full(55, 1.0), 1.0]
    w[-20:-1] = [1, 2] * 9 + [1]
    up = rc.wvf_upper(w, 20, 2.0)
    s = w[-20:]
    assert up[-1] == pytest.approx(s.mean() + 2.0 * s.std(ddof=0))


def test_fade_is_first_non_spike_after_spikes():
    sp = np.array([0, 1, 1, 0, 0, 1, 0], bool)
    assert list(rc.fade(sp)) == [False, False, False, True, False, False, True]


def test_lower_band():
    h = np.arange(1.0, 31.0) + 1.0; l = h - 2.0
    lb = rc.lower_band(h, l, 5, 20, 2.5)
    assert lb[29] == pytest.approx(h[25:30].max() - 2.5 * 2.0) and np.isnan(lb[18])


def test_cash_band_excludes_today():
    o = np.full(25, 100.0); c = o.copy()
    c[:24] = [101.0, 99.0] * 12          # |m| = 0.01 every day
    c[24] = 90.0
    m, band = rc.cash_move_band(o, c, 20)
    assert m[24] == pytest.approx(-0.1) and band[24] == pytest.approx(0.01) and np.isnan(band[19])


def test_month_window_positions():
    cal = pd.bdate_range("2024-01-01", "2024-03-31")
    dates = cal[::1]
    w = rc.month_window(dates, cal, w1=2, w2=1)
    d = pd.DatetimeIndex(dates)
    sel = set(d[w].strftime("%m-%d"))
    assert {"01-01", "01-30", "01-31", "02-01", "02-28", "02-29", "03-01"} <= sel
    assert "01-02" not in sel and "01-29" not in sel


def test_prior_pct_rank_excludes_today():
    x = np.r_[np.arange(1.0, 253.0), 1000.0]
    q = rc.prior_quantile(x, 252, 0.8)
    assert q[-1] == pytest.approx(np.quantile(np.arange(1.0, 253.0), 0.8)) and np.isnan(q[250])


def test_mfi_matches_round4():
    rng = np.random.default_rng(3)
    c = 100 + np.cumsum(rng.standard_normal(50)); h = c + 1; l = c - 1; v = rng.uniform(1, 2, 50)
    m = rc.mfi(h, l, c, v, 2)
    tp = (h + l + c) / 3; mf = tp * v
    i = 30
    pos = sum(mf[j] for j in (i - 1, i) if tp[j] > tp[j - 1]); neg = sum(mf[j] for j in (i - 1, i) if tp[j] < tp[j - 1])
    assert m[i] == pytest.approx(100 * pos / (pos + neg))
