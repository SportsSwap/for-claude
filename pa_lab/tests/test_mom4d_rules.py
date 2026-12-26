"""M11 KAMA system, M12 52-week-high anchor, M13 quality momentum: hand checks of every formula, no look-ahead
(results/research_bots/momentum4/DECLARATION.md, addendum "mom4d")."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "momentum4"))
import mom4d_rules as R  # noqa: E402


def walk(n, seed=0, drift=0.0, sig=0.012):
    rng = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(drift + sig * rng.standard_normal(n)))
    o = np.r_[100.0, c[:-1]]
    h = np.maximum(o, c) * (1 + 0.004 * rng.random(n)); l = np.minimum(o, c) * (1 - 0.004 * rng.random(n))
    return o, h, l, c


def test_scaled_rounds_half_up():
    assert [R.scaled(21, .5), R.scaled(63, .5), R.scaled(252, 2), R.scaled(2, .5), R.scaled(200, .5)] == [11, 32, 504, 1, 100]


# ---------------------------------------------------------------- KAMA
def test_kama_straight_line_and_hand_step():
    c = np.arange(1.0, 30.0)                      # efficiency ratio 1 -> smoothing (2/3)^2
    k = R.kama(c, 10, 2, 30)
    assert np.isnan(k[:10]).all() and k[10] == c[10]
    a = (2 / 3) ** 2
    assert k[11] == pytest.approx(c[10] + a * (c[11] - c[10]))
    # zig-zag of equal steps: net change over an even window is 0 -> slowest smoothing (2/31)^2
    z = np.array([10.0, 11.0] * 10)
    kz = R.kama(z, 10, 2, 30)
    assert kz[11] == pytest.approx(kz[10] + (2 / 31) ** 2 * (z[11] - kz[10]))


def test_kama_flat_price_has_zero_ratio():
    k = R.kama(np.full(40, 5.0), 10, 2, 30)
    assert np.all(k[10:] == 5.0)


def test_atr_is_wilder():
    h = np.array([3.0, 5, 6, 9]); l = np.array([1.0, 2, 4, 5]); c = np.array([2.0, 4, 5, 8])
    # true ranges 2, 3, 2, 4
    a = R.atr(h, l, c, 2)
    assert np.isnan(a[0]) and a[1] == 2.5 and a[2] == 2.25 and a[3] == 3.125


# ---------------------------------------------------------------- M11 state machine
def st(k, f, c=None, a=None, ls=True, mult=6.0):
    k = np.array(k, float)
    f = np.full(len(k), float(f)) if np.isscalar(f) else np.array(f, float)
    c = k.copy() if c is None else np.array(c, float)
    a = np.full(len(k), 1e9) if a is None else np.array(a, float)
    return R.kama_state(k, f, c, a, ls, mult).tolist()


def test_m11_long_only_after_more_than_filter_above_low():
    assert st([10, 9, 10, 10.1, 12, 11, 10.9], 1.0) == [0, 0, 0, 1, 1, 1, -1]


def test_m11_long_only_goes_flat_and_can_come_back():
    assert st([10, 9, 10.1, 12, 10.9, 10, 11.1], 1.0, ls=False) == [0, 0, 1, 1, 0, 0, 1]


def test_m11_stop_uses_signal_bar_atr_and_restarts_extremes():
    k = [10, 9, 10.1, 10.2, 10.2, 10.2, 11.3]
    c = [10, 9, 100, 95, 93.9, 200, 200]
    a = [1, 1, 1, 50, 50, 50, 50]                 # stop = 100 - 6 x 1 = 94: bar 3 (95) holds, bar 4 (93.9) out
    # after the stop the extremes restart at 10.2; 11.3 > 10.2 + 1 is a new long signal
    assert st(k, 1.0, c, a) == [0, 0, 1, 1, 0, 0, 1]
    assert st(k, 1.0, c, a, mult=0.0) == [0, 0, 1, 1, 1, 1, 1]       # stop off


def test_m11_short_stop_mirror_and_long_only_has_no_short_stop():
    k = [10, 11, 9.9, 9.9, 9.9]
    c = [10, 11, 100, 106, 106.1]
    a = [1] * 5
    assert st(k, 1.0, c, a) == [0, 0, -1, -1, 0]
    assert st(k, 1.0, c, a, ls=False) == [0] * 5


def test_m11_nan_filter_waits():
    n = float("nan")
    assert st([n, 10, 5, 9], [n, n, 1.0, 1.0]) == [0, 0, 0, 1]       # extremes start at the first ready bar (5)


def test_m11_weight_filter_is_half_the_population_stdev_of_kama_changes():
    _, h, l, c = walk(300, 3)
    k = R.kama(c, 10, 2, 30)
    d = np.diff(k)
    f = R.kama_filter(k, 20, 0.5)
    t = 120
    assert f[t] == pytest.approx(0.5 * np.std(d[t - 20:t]))
    assert np.isnan(f[29]) and not np.isnan(f[30])


# ---------------------------------------------------------------- M12
def test_m12_hand_values():
    c = np.r_[np.linspace(100, 200, 260), 180.0, 150.0]
    w = R.m12_weight(c, 1.0)
    assert np.all(w[:252] == 0) and w[259] == pytest.approx(1.0)              # at the high: full weight
    # 180 / 200 = 0.90 -> 0.5 + 0.5 x (0.10 / 0.15); both signs up
    assert w[260] == pytest.approx(0.5 + 0.5 * (0.10 / 0.15))
    # 150: still above its close 252 bars ago (103.5) but below SMA200 -> signs cancel -> 0
    assert c[261] < c[62:262].mean() and w[261] == 0
    assert R.m12_weight(c, 1.0, anchor=False)[260] == 1.0


def test_m12_never_negative():
    _, _, _, c = walk(1500, 5, drift=-0.001)
    assert R.m12_weight(c, 0.5).min() >= 0


# ---------------------------------------------------------------- quadratic fit, rank
@pytest.mark.parametrize("n", [11, 21, 252])
def test_quad_coef_equals_polyfit(n):
    _, _, _, c = walk(700, 7)
    y = np.log(c)
    q = R.quad_coef(y, n)
    assert np.isnan(q[:n - 1]).all()
    for t in (n - 1, 300, 699):
        ref = np.polyfit(np.arange(n) - (n - 1) / 2, y[t - n + 1:t + 1], 2)[0]
        assert q[t] == pytest.approx(ref, rel=1e-6, abs=1e-14)


def test_quad_coef_of_exact_parabola_and_long_series_drift():
    t = np.arange(20000.0)
    assert R.quad_coef(3e-6 * t ** 2 + 0.01 * t, 504)[-1] == pytest.approx(3e-6, rel=1e-4)


def test_rank_counts_previous_values_only():
    x = np.array([5.0, 1, 3, 3, 9, 0])
    r = R.pct_rank_prev(x, 3)
    assert np.isnan(r[:3]).all() and r[3] == pytest.approx(2 / 3) and r[4] == 1.0 and r[5] == 0.0


def test_zscore_pop():
    x = np.array([1.0, 2, 3, 4])
    z = R.zscore(x, 4)
    assert np.isnan(z[:3]).all() and z[3] == pytest.approx((4 - 2.5) / np.std(x))


# ---------------------------------------------------------------- M13
def test_m13_equals_slow_reference():
    _, _, _, c = walk(1500, 11, drift=0.0003)
    s = 0.5
    n63, n252, n756, n21 = 32, 126, 378, 11
    w = R.m13_weight(c, s, ls=True)
    y = np.log(c)
    fit = lambda n, t: np.polyfit(np.arange(n) - (n - 1) / 2, y[t - n + 1:t + 1], 2)[0]
    for t in (700, 903, 1100, 1322, 1499):
        base = (np.sign(c[t] / c[t - n63] - 1) + np.sign(c[t] / c[t - n252] - 1)) / 2
        r = np.diff(c[t - n252:t + 1])
        idd = np.sign(c[t] / c[t - n252] - 1) * ((r < 0).mean() - (r > 0).mean())
        qs = np.array([fit(n252, u) for u in range(t - n756 + 1, t + 1)])
        z = (qs[-1] - qs.mean()) / qs.std()
        cv = np.array([fit(n21, u) for u in range(t - n252, t + 1)])
        rk = (cv[:-1] <= cv[-1]).mean()
        ref = base * np.clip(1 - 3 * idd, .5, 1.5) * np.clip(1 + .25 * z, .5, 1.5)
        if (base > 0 and rk >= .8) or (base < 0 and rk <= .2):
            ref *= .5
        assert w[t] == pytest.approx(ref, rel=1e-6, abs=1e-12)
    assert np.all(w[:n252 + n756 - 2] == 0)


def test_m13_parts_can_be_switched_off():
    _, _, _, c = walk(1500, 12)
    b = R.m13_weight(c, 0.5, ls=True, use_id=False, use_z=False, use_cvx=False)
    assert set(np.unique(b)) <= {-1.0, 0.0, 1.0}


# ---------------------------------------------------------------- no look-ahead
@pytest.mark.parametrize("rule,ls", [("M11", True), ("M11", False), ("M12", False), ("M13", True)])
@pytest.mark.parametrize("scale", [0.5, 1.0])
def test_no_lookahead(rule, ls, scale):
    o, h, l, c = walk(1700, 21)
    full = R.weight(rule, h, l, c, scale, ls)
    for cut in (1300, 1555):
        part = R.weight(rule, h[:cut], l[:cut], c[:cut], scale, ls)
        assert np.allclose(full[:cut], part, atol=1e-12)
    h2, l2, c2 = h.copy(), l.copy(), c.copy()
    for a in (h2, l2, c2):
        a[1600:] *= 3.0
    assert np.allclose(R.weight(rule, h2, l2, c2, scale, ls)[:1600], full[:1600], atol=1e-12)
