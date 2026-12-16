"""R4-C (round 4, ideas 8-13): bars, indicators, signals (no look-ahead) and honest fills in the simulator."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round4" / "crypto4h"))
import r4c_data as D  # noqa: E402
import r4c_ind as I  # noqa: E402
import r4c_sig as S  # noqa: E402
import r4c_sim as M  # noqa: E402


# ------------------------------------------------------------------ bars
def test_nq_base_and_declared_anchoring():
    # one weekday session: 18:00 NY Monday -> 17:00 Tuesday, 23 hours of minutes
    start = pd.Timestamp("2024-03-04 18:00", tz="America/New_York")
    ts = pd.date_range(start, periods=23 * 60, freq="min").tz_convert("UTC")
    px = 100 + np.arange(len(ts)) * 0.01
    m = pd.DataFrame({"ts_event": ts, "open": px, "high": px + 1, "low": px - 1, "close": px + 0.5, "volume": 1.0})
    b = D.nq_base(m)
    assert len(b) == 23 and list(b.slot) == list(range(23))
    assert b.day.nunique() == 1 and b.day.iloc[0] == pd.Timestamp("2024-03-05").toordinal()
    t4 = D.tf_bars(b, 4)
    assert len(t4) == 6 and list(t4.last_b - t4.first_b + 1) == [4, 4, 4, 4, 4, 3]
    t8 = D.tf_bars(b, 8)
    assert list(t8.last_b - t8.first_b + 1) == [8, 8, 7]
    assert t4.o.iloc[0] == b.o.iloc[0] and t4.c.iloc[-1] == b.c.iloc[-1]
    assert t4.v.sum() == b.v.sum() == 23 * 60


def test_crypto_base_utc_anchor():
    ts = pd.date_range("2021-01-01 00:00", periods=48, freq="h", tz="UTC")
    m = pd.DataFrame({"ts": ts, "open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": 2.0})
    b = D.crypto_base(m)
    t8 = D.tf_bars(b, 8)
    assert len(t8) == 6 and list(t8.last_b) == [7, 15, 23, 31, 39, 47]
    assert (t8.v == 16).all()


# ------------------------------------------------------------------ indicators
def test_indicators_against_plain_loops():
    rng = np.random.default_rng(1)
    c = 100 + np.cumsum(rng.standard_normal(300))
    h, l = c + rng.random(300), c - rng.random(300)
    # EMA
    e = [c[0]]
    for x in c[1:]:
        e.append(e[-1] + 2 / 11 * (x - e[-1]))
    assert np.allclose(I.ema(c, 10), e)
    # RSI Wilder
    d = np.diff(c)
    up, dn = np.maximum(d, 0), np.maximum(-d, 0)
    au, ad = up[:14].mean(), dn[:14].mean()
    r = [100 - 100 / (1 + au / ad)]
    for u, w in zip(up[14:], dn[14:]):
        au = (au * 13 + u) / 14; ad = (ad * 13 + w) / 14
        r.append(100 - 100 / (1 + au / ad))
    assert np.allclose(I.rsi(c, 14)[14:], r) and np.isnan(I.rsi(c, 14)[13])
    # Bollinger uses the population st. dev.
    mid, up_, lo = I.bbands(c, 20, 2)
    assert np.isclose(up_[50], c[31:51].mean() + 2 * c[31:51].std(ddof=0))
    # Vortex
    vip, vim = I.vortex(h, l, c, 14)
    i = 100
    tr = [max(h[k] - l[k], abs(h[k] - c[k - 1]), abs(l[k] - c[k - 1])) for k in range(i - 13, i + 1)]
    assert np.isclose(vip[i], sum(abs(h[k] - l[k - 1]) for k in range(i - 13, i + 1)) / sum(tr))
    # within / cross
    x = np.array([0, 1, 0, 0, 0, 1], bool)
    assert list(I.within(x, 3)) == [False, True, True, True, False, True]
    assert list(I.cross_up(np.array([1., 2, 1, 3]), np.array([1.5, 1.5, 1.5, 1.5]))) == [False, True, False, True]


@pytest.mark.parametrize("idea", S.IDEAS)
def test_signals_do_not_look_ahead(idea):
    rng = np.random.default_rng(idea)
    n = 900
    c = 100 * np.exp(np.cumsum(rng.standard_normal(n) * 0.01 + 0.0005))
    o = np.r_[c[0], c[:-1]] * (1 + rng.standard_normal(n) * 0.002)
    h = np.maximum(o, c) * (1 + rng.random(n) * 0.01)
    l = np.minimum(o, c) * (1 - rng.random(n) * 0.01)
    v = rng.random(n) * 100
    bars = {"o": o, "h": h, "l": l, "c": c, "v": v}
    a = S.signals(idea, bars)
    cut = 600
    bars2 = {k: x.copy() for k, x in bars.items()}
    for k in bars2:
        bars2[k][cut:] = bars2[k][cut:] * 1.7 if k != "v" else 1.0
    b = S.signals(idea, bars2)
    for k in ("el", "es", "xl", "xs"):
        assert (a[k][:cut] == b[k][:cut]).all(), k
    assert np.allclose(a["atr"][:cut], b["atr"][:cut], equal_nan=True)
    assert not a["el"][:S.WARMUP].any()


# ------------------------------------------------------------------ simulator fills
def _book(rows, per_tf=1):
    a = np.array(rows, float)
    base = pd.DataFrame({"o": a[:, 0], "h": a[:, 1], "l": a[:, 2], "c": a[:, 3], "day": 738000 + np.arange(len(a))})
    last_b = np.arange(per_tf - 1, len(a), per_tf)
    return M.Book(base), last_b


def _sig(n, el=(), es=(), xl=(), xs=(), atr=1.0):
    s = {k: np.zeros(n, bool) for k in ("el", "es", "xl", "xs")}
    for k, idx in (("el", el), ("es", es), ("xl", xl), ("xs", xs)):
        s[k][list(idx)] = True
    s["atr"] = np.full(n, atr)
    return s


def test_stop_on_touch_and_gap():
    bk, lb = _book([(100, 100, 100, 100), (100, 100.5, 99.0, 99.5), (99.5, 100, 99, 99.6)])
    tr = bk.run(lb, _sig(3, el=[0]), 1.0, 0, True, 0, 0)
    assert tr[0, 4] == 99.0 and tr[0, 6] == 0          # touched the stop exactly -> filled at the stop
    bk, lb = _book([(100, 100, 100, 100), (98.0, 99.5, 97.5, 99.0), (99, 99, 99, 99)])
    tr = bk.run(lb, _sig(3, el=[0]), 1.0, 0, True, 0, 0)
    assert tr[0, 4] == 98.0                              # gapped through -> the open


def test_target_through_versus_touch_and_stop_first():
    rows = [(100, 100, 100, 100), (100, 102.0, 99.5, 101), (101, 101, 101, 101)]
    bk, lb = _book(rows)
    tr = bk.run(lb, _sig(3, el=[0]), 1.0, 2.0, False, 0.25, 0)       # target 102, needs 102.25
    assert tr[0, 6] == 3                                            # never filled, closed at the end
    tr = bk.run(lb, _sig(3, el=[0]), 1.0, 2.0, False, 0.0, 0)        # touch variant
    assert tr[0, 4] == 102.0 and tr[0, 6] == 1
    bk, lb = _book([(100, 100, 100, 100), (100, 103, 98.5, 101), (101, 101, 101, 101)])
    tr = bk.run(lb, _sig(3, el=[0]), 1.0, 2.0, False, 0.25, 0)
    assert tr[0, 4] == 99.0 and tr[0, 6] == 0                       # both in one bar -> stop first


def test_signal_exit_from_next_bar_and_flip_at_same_close():
    rows = [(100, 100, 100, 100)] * 2 + [(100, 100.4, 99.8, 100.2)] * 4
    bk, lb = _book(rows, per_tf=2)                                  # 3 signal bars of 2 base bars
    s = _sig(3, el=[0], xl=[0, 1], es=[1], xs=[])
    tr = bk.run(lb, s, 3.0, 0, True, 0, 0)
    assert tr.shape[0] == 2
    assert tr[0, 6] == 2 and tr[0, 1] == lb[1]                      # exit at bar 1's close, not bar 0's
    assert tr[1, 2] == -1 and tr[1, 0] == lb[1]                     # short entered at that same close
    tr = bk.run(lb, s, 3.0, 0, False, 0, 0)                         # exit off -> held to the end
    assert tr.shape[0] == 1 and tr[0, 6] == 3


def test_daily_marks_and_costs():
    bk, lb = _book([(100, 100, 100, 100), (100, 110, 100, 110), (110, 120, 110, 120)])
    tr = bk.run(lb, _sig(3, el=[0]), 0, 0, False, 0, 0)
    d = bk.daily(tr, 1, 0.3)
    assert np.allclose(d, [0.0, 10.0, 9.7])
    assert np.isclose(M.trade_pct(tr, 1, 0.3)[0], 19.7)
    assert np.isclose(M.trade_R(tr, 0, 1.0)[0], (20 - 1) / 2.0)     # no stop -> R unit 2 ATR
