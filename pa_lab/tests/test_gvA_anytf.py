"""Any-timeframe engine of the gamma reel script (gvA_anytf), on made-up candles only: no market data is read."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "gamma_vwap"))
import gvA_anytf as Y  # noqa: E402


def o(y, m, d):
    return dt.date(y, m, d).toordinal()


def minutes(days, off):
    """Flat made-up minutes at the given offsets from 18:00 of each trading day."""
    n = len(off); mi = {"day": np.repeat(np.asarray(days), n), "off": np.tile(np.asarray(off), len(days))}
    mi["t"] = mi["day"] * 1440 + mi["off"] - 360
    p = 100 + np.sin(np.arange(len(mi["t"])) / 50)
    return {**mi, "o": p, "h": p + .1, "l": p - .1, "c": p, "v": np.ones(len(p))}


@pytest.mark.parametrize("tf,starts", [(240, [18, 22, 2, 6, 10, 14]), (360, [18, 0, 6, 12]), (480, [18, 2, 10]), (720, [18, 6]), (180, [18, 21, 0, 3, 6, 9, 12, 15])])
def test_hour_candles_count_from_1800_and_are_cut_at_1700(tf, starts):
    c = Y.swing_candles(minutes([o(2025, 3, 4)], range(1380)), tf)
    assert len(c["o"]) == len(starts)
    off = np.arange(0, 1380, tf); assert [(x // 60 + 18) % 24 for x in off] == starts
    assert (c["e"] - c["s"])[:-1].tolist() == [tf] * (len(starts) - 1) and (c["e"] - c["s"])[-1] == 1380 - tf * (len(starts) - 1)


def test_closing_day_is_the_calendar_day_of_the_last_minute():
    c = Y.swing_candles(minutes([o(2025, 3, 4)], range(1380)), 360)
    assert c["closeday"].tolist() == [o(2025, 3, 3)] + [o(2025, 3, 4)] * 3        # the 18:00-00:00 candle still belongs to Monday


def test_multi_day_candles_restart_each_year():
    d = [o(2024, 12, 26), o(2024, 12, 27), o(2024, 12, 30), o(2025, 1, 2), o(2025, 1, 3), o(2025, 1, 6)]
    c = Y.swing_candles(minutes(d, range(600, 660)), 2880)
    assert c["day0"].tolist() == [d[0], d[2], d[3], d[5]] and c["day"].tolist() == [d[1], d[2], d[4], d[5]]


def test_weeks_and_periods():
    d = np.array([o(2025, 2, 28), o(2025, 3, 3), o(2025, 3, 7), o(2025, 3, 10)])      # Fri, Mon, Fri, Mon
    w = Y.period(d, "week"); assert w[0] < w[1] == w[2] < w[3]
    assert Y.period(d, "month").tolist() == [202502, 202503, 202503, 202503]


def test_hole_splits_candles():
    d = [o(2013, 2, 21), o(2013, 2, 22), o(2013, 5, 23), o(2013, 5, 24)]
    for tf in (1440, 4320):
        c = Y.swing_candles(minutes(d, range(600)), tf)
        g = np.flatnonzero(c["gapbefore"]); assert len(g) == 1 and c["day0"][g[0]] == d[2]


def made_up(n=4000, seed=1):
    r = np.random.default_rng(seed); c = 100 + np.cumsum(r.normal(0, .2, n)); op = np.r_[100, c[:-1]] + r.normal(0, .05, n)
    day = o(2024, 1, 1) + np.arange(n) // 23
    return {"o": op, "c": c, "h": np.maximum(op, c) + .1, "l": np.minimum(op, c) - .1, "v": r.integers(1, 9, n).astype(float), "day": day, "gapbefore": np.zeros(n, bool)}


def test_features_and_signals_never_look_ahead():
    c = made_up(); k = 2500; per = Y.period(c["day"], "week"); ok = np.ones(4000, bool)
    d = {q: (v.copy()) for q, v in c.items()}
    for q in "ohlc":
        d[q][k:] *= 1.5
    d["v"][k:] *= 9
    f, g = Y.features(c, per), Y.features(d, per)
    for q in f:
        np.testing.assert_array_equal(f[q][:k], g[q][:k])
    a, b = Y.signals(c, f, ok, ok, False, .5), Y.signals(d, g, ok, ok, False, .5)
    assert a["a"][:k].any() and a["b"][:k].any()
    for q in a:
        np.testing.assert_array_equal(a[q][:k], b[q][:k])


def walk(O, H, L, C, stop, tgt, ha, strict=False, flat=None, side="a"):
    O, H, L, C = (np.asarray(x, float) for x in (O, H, L, C)); n = len(O); s = np.arange(n)
    sig = np.zeros(n, bool); sig[0] = True; no = np.zeros(n, bool); full = np.full(n, 0.)
    return Y._walk(O, H, L, C, s, s + 1, strict, O, H, L, C, sig if side == "a" else no, sig if side == "b" else no, full + stop, full + stop, full + tgt, full + tgt,
                   ha, ha, np.zeros(n, np.int64), no if flat is None else np.asarray(flat), 2)[0]


def test_walk_entry_next_open_and_exits():
    r = walk([9, 10, 10, 10], [9, 11, 13, 10], [9, 9.5, 9.5, 10], [9, 10, 10, 10], 8, 12, 0)
    assert (r[2], r[3], r[4], r[7]) == (10, 12, 2, 2)
    r = walk([9, 10, 7, 10], [9, 11, 8, 10], [9, 9.5, 6, 10], [9, 10, 7, 10], 8, 12, 0)
    assert (r[3], r[7]) == (7, 1)                                                                 # gap through the stop: the open
    r = walk([9, 10, 10, 10, 10], [11] * 5, [9] * 5, [9, 10, 10.2, 10.4, 10], 8, 12, 2)
    assert (r[3], r[4], r[7]) == (10.2, 2, 3)                                                     # two candles held, out at the close
    r = walk([9, 10, 10, 10, 10], [11] * 5, [9] * 5, [9, 10, 10.2, 10.4, 10], 8, 20, -3)
    assert (r[4], r[7]) == (3, 3)                                                                 # target on and longest hold
    r = walk([9, 10, 10, 10], [11] * 4, [9] * 4, [9, 10.1, 10, 10], 8, 12, 0, flat=[False, True, False, False])
    assert (r[3], r[4]) == (10.1, 1)


def test_walk_touch_counts_only_in_the_tradingview_way():
    a = [9, 10, 10], [9, 12, 10], [9, 9.5, 10], [9, 10, 10]
    assert walk(*a, 8, 12, 0)[7] == 2 and walk(*a, 8, 12, 0, strict=True)[7] == 3
    b = [9, 10, 10], [9, 12.5, 10], [9, 7.5, 10], [9, 10, 10]                                     # both in one candle, open equally near
    assert walk(*b, 8, 12, 0, strict=True)[7] == 1
    assert walk([11, 10, 10], [11, 12, 10], [11, 7.5, 10], [11, 9, 10], 12, 8, 0, side="b")[7] == 1                 # open nearer the high: the stop first
