"""R3-S1 signal rules (the six DECLARATION.md files) on hand-made feature arrays, filters, and no look-ahead."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "s1_pullbacks"))
import s1_signals as S  # noqa: E402
import s1_bars as B  # noqa: E402

N = 12


def feats(**kw):
    """Neutral features for N bars (nothing fires), overridden by kw."""
    f = {k: np.full(N, 100.0) for k in ("o", "h", "l", "c", "e10", "e20", "e30", "e50", "hao", "hac")}
    f["h"] = f["h"] + 1; f["l"] = f["l"] - 1
    f.update({"atr": np.ones(N), "adx": np.full(N, 10.0), "pdi": np.full(N, 20.0), "mdi": np.full(N, 20.0),
              "K": np.full(N, 50.0), "D": np.full(N, 50.0), "cci": np.zeros(N)})
    for k, v in kw.items():
        f[k] = np.asarray(v, float)
    return f


def arr(base, **at):
    a = np.full(N, float(base))
    for i, v in at.items():
        a[int(i[1:])] = v
    return a


def test_holy_grail_needs_adx_plus_di_and_the_arrival_bar():
    # EMA20 at 99.5; bar 5 arrives (low 99 <= 99.5, bar 4 low 99.6 > EMA); ADX 35, +DI > -DI
    low = arr(99.6, i5=99.0, i8=99.0)
    f = feats(l=low, e20=np.full(N, 99.5), adx=np.full(N, 35.0), pdi=np.full(N, 30.0), mdi=np.full(N, 10.0))
    s = S.raw_signals("holy_grail", f, A=False)
    assert s[5] == 1 and s[8] == 1 and s[4] == 0 and s[6] == 0
    # first touch only: bar 8 is the second touch in the same ADX>30 run
    assert list(np.flatnonzero(S.raw_signals("holy_grail", f, A=True))) == [5]
    # run broken at bar 7 -> bar 8 is the first touch of a new run
    f2 = dict(f); f2["adx"] = arr(35, i7=20)
    assert list(np.flatnonzero(S.raw_signals("holy_grail", f2, A=True))) == [5, 8]
    # -DI above +DI: no long
    f3 = dict(f); f3["pdi"], f3["mdi"] = f["mdi"], f["pdi"]
    assert (S.raw_signals("holy_grail", f3, A=False) >= 0).all()


def test_holy_grail_short_mirror():
    high = arr(100.4, i6=101.0)
    f = feats(h=high, e20=np.full(N, 100.5), adx=np.full(N, 35.0), pdi=np.full(N, 10.0), mdi=np.full(N, 30.0))
    assert list(np.flatnonzero(S.raw_signals("holy_grail", f, A=False))) == [6]
    assert S.raw_signals("holy_grail", f, A=False)[6] == -1


def test_dna_heikin_ashi_trigger_with_dip_and_trend():
    # trend up (10 > 30); HA turns bullish at bar 6; dip into the 10 EMA at bar 4; close 6 above the EMA10
    hao = arr(100, i6=100); hac = arr(99, i6=101)
    low = arr(100.5, i4=99.5)
    f = feats(e10=np.full(N, 100.0), e30=np.full(N, 98.0), hao=hao, hac=hac, l=low, c=arr(100.5))
    assert S.raw_signals("dna_ema_ha", f, A=False)[6] == 1
    assert S.raw_signals("dna_ema_ha", f, A=True)[6] == 0        # A on: dip must be on the trigger bar
    f2 = dict(f); f2["l"] = arr(100.5, i6=99.9)
    assert S.raw_signals("dna_ema_ha", f2, A=True)[6] == 1
    f3 = dict(f); f3["e30"] = np.full(N, 101.0)                  # 10 below 30: no long
    assert S.raw_signals("dna_ema_ha", f3, A=False)[6] == 0


def test_dna_cci_cross_back_above_minus_100():
    cci = arr(0, i4=-150, i5=-120, i6=-90)
    f = feats(e10=np.full(N, 100.0), e30=np.full(N, 98.0), cci=cci, l=arr(100.5, i6=99.8), c=arr(100.5))
    s = S.raw_signals("dna_cci", f, A=True)
    assert list(np.flatnonzero(s)) == [6] and s[6] == 1


def test_chew_engulfing_and_touch_counts():
    o = arr(100, i6=100.0, i7=99.0); c = arr(100, i6=99.5, i7=101.0)      # bar 6 red, bar 7 green engulfs it
    low = arr(101, i7=98.5)
    f = feats(o=o, c=c, l=low, e50=np.full(N, 99.0), h=arr(102))
    assert S.raw_signals("chew_50ema", f, A=False)[7] == 1                # touch on bar 7
    assert S.raw_signals("chew_50ema", f, A=True)[7] == 0                 # needs two touches in bars 3..7
    f2 = dict(f); f2["l"] = arr(101, i4=98.9, i7=98.5)
    assert S.raw_signals("chew_50ema", f2, A=True)[7] == 1
    f3 = dict(f); f3["c"] = arr(100, i6=99.5, i7=99.9)                    # close below the prior open: no engulf
    assert S.raw_signals("chew_50ema", f3, A=False)[7] == 0


def test_anti_hook_with_rising_d():
    K = arr(60, i5=70, i6=60, i7=65)
    D = np.linspace(40, 62, N)
    f = feats(K=K, D=D)
    s = S.raw_signals("raschke_anti", f, A=False)
    assert s[7] == 1
    assert S.raw_signals("raschke_anti", f, A=True)[7] == 0     # K[6] = 60 above D[6] = 52: did not reach %D
    f1 = dict(f); f1["K"] = arr(60, i5=70, i6=50, i7=55)
    assert S.raw_signals("raschke_anti", f1, A=True)[7] == 1
    f2 = dict(f); f2["D"] = D[::-1].copy()
    assert S.raw_signals("raschke_anti", f2, A=False)[7] == 0


def test_irb_shape_and_trend():
    o = arr(100, i6=99.2); c = arr(100, i6=99.4); h = arr(101, i6=100.5); low = arr(99, i6=99.0)
    e20 = np.linspace(95, 101, N)
    f = feats(o=o, c=c, h=h, l=low, e20=e20, atr=np.full(N, 1.0))
    s = S.raw_signals("hoffman_irb", f, A=False)
    assert s[6] == 1                                         # (100.5-99.4)/1.5 = 0.73 >= 0.45
    assert S.raw_signals("hoffman_irb", f, A=True)[6] == 1  # slope over 5 bars = 2.7 >= 0.5 ATR
    f2 = dict(f); f2["atr"] = np.full(N, 10.0)
    assert S.raw_signals("hoffman_irb", f2, A=True)[6] == 0


def test_filters_bias_session_and_warmup():
    side = np.array([1, -1, 1, -1, 1, 0])
    bias = np.array([1, 1, -1, -1, 0, 1])
    tod = np.array([600, 600, 600, 960, 1000, 600])
    out = S.apply_filters(side, bias, tod, htf_on=True, sess_on=False, warmup=0)
    assert list(out) == [1, 0, 0, -1, 0, 0]
    out = S.apply_filters(side, bias, tod, htf_on=False, sess_on=True, warmup=0)
    assert list(out) == [1, -1, 1, -1, 0, 0]
    out = S.apply_filters(side, bias, tod, htf_on=False, sess_on=False, warmup=2)
    assert list(out) == [0, 0, 1, -1, 1, 0]


def test_no_lookahead_signals_on_a_prefix_equal_signals_on_the_whole():
    rng = np.random.default_rng(1)
    idx = pd.date_range("2024-01-08 18:00", periods=6 * 1440, freq="1min", tz="America/New_York")
    p = 15000 + np.cumsum(rng.normal(0, 2, len(idx)))
    m = pd.DataFrame({"ts_event": idx.tz_convert("UTC"), "open": p, "high": p + rng.random(len(p)) * 3,
                      "low": p - rng.random(len(p)) * 3, "close": p + rng.normal(0, 0.5, len(p))})
    m["high"] = m[["open", "high", "close"]].max(axis=1); m["low"] = m[["open", "low", "close"]].min(axis=1)
    b = B.base_bars(m)
    cut = len(b) * 2 // 3
    full = S.Market(b, tfs=(15, 60))
    part = S.Market(b.iloc[:cut].reset_index(drop=True), tfs=(15, 60))
    for tf in (15, 60):
        nb = len(part.tf[tf]["bars"])
        for idea in S.IDEAS:
            for A in (False, True):
                a = full.signals(idea, tf, A, True, False, warmup=20)
                z = part.signals(idea, tf, A, True, False, warmup=20)
                # the last bar of the prefix may be cut short, so compare all earlier bars
                assert np.array_equal(a["side"][: nb - 1], z["side"][: nb - 1]), (idea, tf, A)
