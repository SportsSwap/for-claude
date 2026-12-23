"""R8-T4 core: calendars (3rd-Friday expiries with the holiday rule, COMEX gold option expiry), the DGS2 surprise with no
look-ahead, the close-to-close hold engine (exit after H days, stop on touch / gap, one position at a time, data hole),
idea-16 signs, idea-18 opening fade on minutes, placebo date draws, and random-walk runs that must show no edge."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round8" / "t4"))
import r8t4_cal as C  # noqa: E402
import r8t4_core as K  # noqa: E402


def daily(n=40, start="2015-01-05", c=None):
    dates = C.nyse_days(start, "2016-12-31")[:n]
    c = np.arange(100.0, 100.0 + n) if c is None else np.asarray(c, float)
    o = np.r_[c[0], c[:-1]]
    return K.Daily(dates, o, np.maximum(o, c) + 0.5, np.minimum(o, c) - 0.5, c, atr=np.full(n, 2.0))


def test_third_friday_holiday_rule():
    q = C.opex_days("quarterly", 2025, 2025)
    assert list(q.astype(str)) == ["2025-03-21", "2025-06-20", "2025-09-19", "2025-12-19"]
    m = C.third_fridays(2014, 2014, [4])           # 18 Apr 2014 was Good Friday -> Thursday
    assert str(m[0]) == "2014-04-17"


def test_comex_og_expiry():
    e, mon = C.comex_og_expiry(2025, 2025)
    feb = e[mon == 2][0]
    assert str(feb) == "2025-01-27"                # 4 business days before 31 Jan 2025 (a Monday)
    # never a Friday, always a business day
    wd = (e.astype(int) + 3) % 7
    assert not np.any(wd == 4) and np.all(np.is_busday(e, holidays=C.HOL))


def test_yield_signal_no_lookahead():
    idx = C.nyse_days("2010-01-04", "2012-12-31")
    rng = np.random.default_rng(1)
    y = pd.Series(2 + np.cumsum(rng.normal(0, 0.03, len(idx))), index=idx)
    t = idx[400]
    s1, z1 = C.yield_signal([t], y)
    y2 = y.copy(); y2.iloc[401:] += 5.0            # change only the future
    s2, z2 = C.yield_signal([t], y2)
    assert s1[0] == s2[0] and z1[0] == z2[0]
    assert np.isclose(s1[0], y.iloc[400] - y.iloc[399])
    assert np.isclose(z1[0], s1[0] / np.std(np.diff(y.to_numpy())[149:399], ddof=1))
    assert np.isnan(C.yield_signal([idx[100]], y)[0][0])   # not enough history


def test_hold_exit_after_H_days_and_overlap():
    D = daily()
    tr, g = K.hold_trades(D, np.array([5, 7, 20]), np.array([1, 1, -1]), 5, None)
    assert list(tr.dE) == [5, 20]                  # the entry at 7 is inside the first trade
    assert list(tr.dX) == [10, 25]
    assert tr.xp.iloc[0] == D.c[10] and tr.how.iloc[0] == 0
    assert np.isclose(g[6:11].sum(), sum((D.c[j] / D.c[j - 1] - 1) * 100 for j in range(6, 11)))
    assert np.isclose(g[21:26].sum(), -sum((D.c[j] / D.c[j - 1] - 1) * 100 for j in range(21, 26)))


def test_hold_stop_touch_and_gap():
    D = daily()
    D.l[8] = D.c[5] - 6.5                           # ATR 2 x 3 = 6 below entry close 105 -> stop 99
    tr, _ = K.hold_trades(D, np.array([5]), np.array([1]), 10, 3.0)
    assert tr.dX.iloc[0] == 8 and tr.xp.iloc[0] == D.c[5] - 6.0 and tr.how.iloc[0] == 1
    D = daily()
    D.o[7] = D.c[5] - 9.0; D.l[7] = D.o[7] - 1.0
    tr, _ = K.hold_trades(D, np.array([5]), np.array([1]), 10, 3.0)
    assert tr.dX.iloc[0] == 7 and tr.xp.iloc[0] == D.o[7]


def test_hold_closes_before_data_hole():
    D = daily()
    D.dn = D.dn.copy(); D.dn[12:] += 30            # a 30-day hole after day 11
    tr, _ = K.hold_trades(D, np.array([9]), np.array([1]), 5, None)
    assert tr.dX.iloc[0] == 11 and tr.how.iloc[0] == 3


def test_i16_sides():
    z = np.array([-1.0, 0.3, 0.6, 0.0, -0.2])
    s = z / 10
    esm = np.array([-0.1, -0.1, 0.1, -0.1, -0.1])
    assert list(K.i16_side("A", {"T": 0.5, "short": "off"}, s, z, esm)) == [1, 0, 0, 0, 0]
    assert list(K.i16_side("A", {"T": 0.5, "short": "on"}, s, z, esm)) == [1, 0, -1, 0, 0]
    assert list(K.i16_side("A", {"T": 0.0, "short": "on"}, s, z, esm)) == [1, -1, -1, 0, 1]
    assert list(K.i16_side("B", {}, s, z, esm)) == [1, 0, 0, 0, 1]


def test_placebo_draw_counts():
    pool = C.nyse_days("2014-01-01", "2016-12-31")
    rng = np.random.default_rng(3)
    got = K.draw_dates(rng, pool, {2014: 8, 2015: 3, 2016: 0})
    y = got.astype("datetime64[Y]").astype(int) + 1970
    assert (y == 2014).sum() == 8 and (y == 2015).sum() == 3 and (y == 2016).sum() == 0
    assert np.all(np.isin(got, pool)) and len(np.unique(got)) == len(got)


def test_random_walk_hold_shows_no_edge():
    import d2lib
    ts = []
    for seed in range(12):
        w = d2lib.random_walk_daily(3000, seed)
        D = K.Daily(w.dates, w.o, w.h, w.l, w.c)
        rng = np.random.default_rng(100 + seed)
        a = np.sort(rng.choice(np.arange(30, 2900), 120, replace=False))
        side = np.where(rng.random(120) < 0.5, 1, -1)
        tr, g = K.hold_trades(D, a, side, 10, 3.0)
        r = tr.side * (tr.xp / tr.ep - 1)
        ts.append(r.mean() / (r.std(ddof=1) / np.sqrt(len(r))))
    assert abs(np.mean(ts)) < 1.0                  # 12 seeds: the average t is near 0


def test_i18_opening_fade_minutes():
    import lab_checks as lc
    sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round7" / "t3"))
    import r7t3_data as data
    m = lc.random_walk_bars(30, seed=5, start="2015-01-05", session="rth")
    k = data.Mkt(m, "ES", "MES")
    d = np.arange(2, len(k.dn))
    tr = K.i18_trades(k, d, {"sig": "open5", "entry": 935, "stop": "none"})
    for _, r in tr.iterrows():
        j = int(r.dE)
        i935 = k.before(np.array([j]), 935)[0]
        sig = k.c[i935] / k.o[k.rth_first[j]] - 1
        assert r.side == -np.sign(sig) and r.ep == k.c[i935]
        assert r.xp == k.c[k.before(np.array([j]), 1555)[0]]
