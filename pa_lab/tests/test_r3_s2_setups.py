"""R3-S2 setup generators: TTM Squeeze (17), Brooks H1/H2 (18), Silver Bullet (19); no look-ahead."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "s2_setups"))
import s2_data as D  # noqa: E402
import s2_engine as E  # noqa: E402
import s2_setups as S  # noqa: E402

NY = "America/New_York"


# ------------------------------------------------------------------ TTM
def test_squeeze_fire_needs_minimum_run():
    on = np.array([0, 1, 1, 1, 0, 1, 0, 0], np.bool_)
    assert list(np.flatnonzero(S.fires(on, 1))) == [4, 6]
    assert list(np.flatnonzero(S.fires(on, 3))) == [4]
    assert list(S.run_length(on)) == [0, 1, 2, 3, 0, 1, 0, 0]


def test_ttm_fade_flags_need_two_falling_bars():
    val = np.array([1., 2, 3, 2.5, 2, 2.2, 1, 0.5])
    fl, fs = S.fade_flags(val)
    assert list(np.flatnonzero(fl)) == [4, 7]
    assert list(np.flatnonzero(fs)) == [2]     # rising twice = fading for a short


# ------------------------------------------------------------------ Brooks
def brooks_bars():
    h = list(np.arange(100, 125.0))            # 25 rising bars, bar 24 = swing high 124
    l = [x - 2 for x in h]
    h += [123, 123.5, 122, 126]; l += [120, 121, 119, 121]
    h = np.array(h); l = np.array(l)
    c = (h + l) / 2 + 0.5; o = (h + l) / 2 - 0.5     # bull bars closing in the upper half
    ema = np.linspace(90, 118, len(h))
    return o, h, l, c, ema


def test_brooks_h1_and_h2_signal_bars():
    o, h, l, c, ema = brooks_bars()
    atr = np.full(len(h), 2.0)
    s1 = S.brooks_signals(o, h, l, c, ema, atr, 1, False, 0, 0, 0.25)
    assert list(s1["bar"]) == [25] and s1["side"][0] == 1 and s1["level"][0] == 123.25
    s2 = S.brooks_signals(o, h, l, c, ema, atr, 2, False, 0, 0, 0.25)
    assert list(s2["bar"]) == [27]
    assert s2["level"][0] == 122.25 and s2["stops"][0, 0] == 118.75 and s2["stops"][0, 1] == 118.75
    assert np.isclose(s2["stops"][0, 2], 122.25 - 2.0) and s2["alt"][0] == 124
    # the EMA-touch version needs a pullback low at/below the EMA: none here
    assert len(S.brooks_signals(o, h, l, c, ema, atr, 2, True, 0, 0, 0.25)["bar"]) == 0


def test_brooks_trend_filter_blocks_falling_ema():
    o, h, l, c, ema = brooks_bars()
    atr = np.full(len(h), 2.0)
    assert len(S.brooks_signals(o, h, l, c, ema[::-1].copy(), atr, 2, False, 0, 0, 0.25)["bar"]) == 0


def test_brooks_short_side_mirrors():
    o, h, l, c, ema = brooks_bars()
    atr = np.full(len(h), 2.0)
    s = S.brooks_signals(-o, -l, -h, -c, -ema, atr, 2, False, 0, 0, 0.25)
    assert list(s["bar"]) == [27] and s["side"][0] == -1 and s["level"][0] == -122.25
    assert s["stops"][0, 0] == -118.75 and s["alt"][0] == -124


# ------------------------------------------------------------------ Silver Bullet
def day_minutes(start, end, base=100.0):
    idx = pd.date_range(start, end, freq="1min", tz=NY, inclusive="left")
    return pd.DataFrame({"ts": idx, "open": base, "high": base + 0.5, "low": base - 0.5, "close": base})


def sb_minutes(sweep=True):
    m = pd.concat([day_minutes("2024-03-04 18:00", "2024-03-05 17:00"),
                   day_minutes("2024-03-05 18:00", "2024-03-06 16:30")], ignore_index=True)
    t = m.ts.dt.strftime("%Y-%m-%d %H:%M")
    m.loc[t == "2024-03-05 11:00", "low"] = 99.0          # prior day low 99
    if sweep:
        m.loc[t == "2024-03-06 09:45", "low"] = 98.0      # sweeps PDL, overnight and London lows
    # 5m bars 10:00 (high 100.5), 10:05 up, 10:10 low 101 -> bullish gap 100.5..101
    up = (t >= "2024-03-06 10:05") & (t < "2024-03-06 10:10")
    m.loc[up, ["open", "high", "low", "close"]] = [100.5, 101.5, 100.4, 101.4]
    after = t >= "2024-03-06 10:10"
    m.loc[after, ["open", "high", "low", "close"]] = [101.5, 102.0, 101.0, 101.6]
    m.loc[t == "2024-03-06 10:30", "low"] = 100.9           # trades through the near edge (101) at 10:30
    m["ts_event"] = m.ts.dt.tz_convert("UTC")
    return m


def test_silver_bullet_first_gap_after_a_sweep():
    a = D.minute_arrays(sb_minutes(True))
    b = D.bars(a, 5)
    atr = np.full(len(b["c"]), 1.0)
    info = S.sb_day_info(a)
    for sweep in (S.SW_NONE, S.SW_PD, S.SW_ON, S.SW_LON, S.SW_ANY):
        s = S.sb_signals(a, b, atr, info, sweep, 0.0, 0, 0)
        assert len(s["act"]) == 1 and s["side"][0] == 1 and s["level"][0] == 101.0, sweep
        et = a["et_mod"][s["act"][0]]
        assert et == 10 * 60 + 15 and a["et_mod"][s["expire"][0]] == 11 * 60 and a["et_mod"][s["deadline"][0]] == 959
        assert s["stops"][0, 0] == 99.5 - 0.25                  # candle 1 low - tick
        assert s["stops"][0, 1] == 98.0 - 0.25                 # lowest low since midnight - tick
    ce = S.sb_signals(a, b, atr, info, S.SW_ANY, 0.0, 1, 0)
    assert ce["level"][0] == (100.5 + 101.0) / 2
    big = S.sb_signals(a, b, atr, info, S.SW_NONE, 0.02, 0, 0)    # gap 0.5 < 2% of price
    assert len(big["act"]) == 0


def test_silver_bullet_without_sweep_needs_none_rule():
    a = D.minute_arrays(sb_minutes(False))
    b = D.bars(a, 5)
    atr = np.full(len(b["c"]), 1.0)
    info = S.sb_day_info(a)
    assert len(S.sb_signals(a, b, atr, info, S.SW_PD, 0.0, 0, 0)["act"]) == 0
    assert len(S.sb_signals(a, b, atr, info, S.SW_NONE, 0.0, 0, 0)["act"]) == 1


def test_silver_bullet_limit_fills_through_at_1030():
    a = D.minute_arrays(sb_minutes(True))
    b = D.bars(a, 5)
    atr = np.full(len(b["c"]), 1.0)
    s = S.sb_signals(a, b, atr, S.sb_day_info(a), S.SW_ANY, 0.0, 0, 0)
    tr = E.trades_frame(E.simulate(a["mo"], a["mh"], a["ml"], a["mc"], b["bar_end"], b["mbar"], s["act"], s["expire"],
                                   s["etype"], s["side"], s["level"], s["stops"][:, 0], np.full(1, np.nan),
                                   s["deadline"], np.zeros(1, np.bool_), np.zeros(1, np.bool_), False, False, False,
                                   0, False, False))
    assert len(tr) == 1 and a["et_mod"][tr.entry_i[0]] == 630 and tr.reason[0] == E.R_DEADLINE


# ------------------------------------------------------------------ no look-ahead (all three)
def rw_minutes(days=90, seed=3):
    import lab_checks as lc
    m = lc.random_walk_bars(days, seed=seed, start="2024-01-02")
    return m


def test_setups_do_not_change_when_later_data_is_cut_off():
    m = rw_minutes()
    a_full = D.minute_arrays(m)
    cut = len(m) * 2 // 3
    a_cut = D.minute_arrays(m.iloc[:cut].reset_index(drop=True))
    for gen in (S.ttm_from_minutes, S.brooks_from_minutes, S.sb_from_minutes):
        f, c = gen(a_full), gen(a_cut)
        keep = f["act"] < cut - 2000            # setups decided well before the cut (bars and deadlines complete)
        keepc = c["act"] < cut - 2000
        assert keep.sum() > 0, gen.__name__
        for k in ("act", "side", "level"):
            assert np.allclose(f[k][keep], c[k][keepc]), (gen.__name__, k)
        assert np.allclose(f["stops"][keep], c["stops"][keepc]), gen.__name__
