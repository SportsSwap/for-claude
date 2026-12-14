"""CE50 rules on small handcrafted days (results/ce50/DECLARATION.md).

Default day: range 08:30-09:29 has high 110 and low 95 (middle 102.5); filler bars are flat.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "ce50"))
import ce50  # noqa: E402

NY = "America/New_York"
RANGE = {"08:40": (100, 110, 100, 100), "09:10": (100, 100, 95, 100)}


def day_bars(date, bars, pre=100.0, post=100.0, drop=()):
    """1-minute bars 07:50-16:10 New York on `date`: flat at `pre` before 09:30 and `post` from 09:30;
    `bars` = {"HH:MM": (open, high, low, close)} overrides, `drop` = minutes left out."""
    idx = pd.date_range(f"{date} 07:50", f"{date} 16:10", freq="1min", tz=NY)
    rows = []
    for t in idx:
        hm = t.strftime("%H:%M")
        if hm in drop:
            continue
        p = pre if hm < "09:30" else post
        o, h, l, c = bars.get(hm, (p, p, p, p))
        rows.append((t.tz_convert("UTC"), float(o), float(h), float(l), float(c), 1))
    return pd.DataFrame(rows, columns=["ts_event", "open", "high", "low", "close", "volume"])


def sim1(bars, start="08:30", stop="hold", out="16:00", filt="none", **kw):
    g = ce50.Grid(day_bars("2024-03-05", bars, **kw))
    return ce50.simulate(g, start, stop, out, filt)


def one(tr):
    assert len(tr) == 1, tr
    return tr.iloc[0]


# ------------------------------------------------------------------ range and middle
def test_range_and_middle_for_each_start():
    bars = {"07:55": (100, 200, 1, 100), "08:10": (100, 120, 100, 100), **RANGE,
            "09:30": (100, 130, 90, 100)}                              # 07:55 and 09:30 are not in any range
    g = ce50.Grid(day_bars("2024-03-05", bars))
    for start, hi, lo in (("08:30", 110, 95), ("08:00", 120, 95), ("09:00", 100, 95)):
        h, l, m = ce50.range_of(g, start)
        assert (h[0], l[0], m[0]) == (hi, lo, (hi + lo) / 2)


# ------------------------------------------------------------------ direction
def test_close_above_middle_buys_at_the_0932_close():
    t = one(sim1({**RANGE, "09:32": (100, 104, 100, 104)}, post=104))
    assert (t.side, t.entry, t.stop0, t.cls) == ("long", 104, 94.75, "inside_clean")


def test_close_below_middle_sells():
    t = one(sim1({**RANGE, "09:32": (100, 100, 99, 100)}, post=100))
    assert (t.side, t.entry, t.stop0) == ("short", 100, 110.25)


def test_close_equal_to_middle_is_no_trade():
    for filt in ("none", "outside"):
        assert len(sim1({**RANGE, "09:32": (100, 103, 100, 102.5)}, filt=filt, post=102.5)) == 0


def test_signal_uses_0932_close_not_0930_or_0931():
    bars = {**RANGE, "09:30": (100, 112, 100, 112), "09:31": (112, 112, 104, 104), "09:32": (104, 104, 100, 100)}
    t = one(sim1(bars, post=100))
    assert (t.side, t.entry) == ("short", 100)


# ------------------------------------------------------------------ outside filter and classes
def test_outside_close_trades_under_both_filters():
    for filt in ("none", "outside"):
        t = one(sim1({**RANGE, "09:32": (104, 111, 104, 111)}, filt=filt, post=111))
        assert (t.side, t.cls) == ("long", "outside")


def test_close_on_the_range_high_is_inside():
    bars = {**RANGE, "09:32": (104, 110, 104, 110)}
    assert len(sim1(bars, filt="outside", post=110)) == 0
    assert one(sim1(bars, filt="none", post=110)).cls == "on_line"


def test_close_on_the_range_low_is_inside_for_sells():
    bars = {**RANGE, "09:32": (100, 100, 95, 95)}
    assert len(sim1(bars, filt="outside", post=95)) == 0
    t = one(sim1(bars, filt="none", post=95))
    assert (t.side, t.cls) == ("short", "on_line")


def test_wick_poked_out_but_closed_inside():
    bars = {**RANGE, "09:31": (104, 112, 104, 105), "09:32": (105, 106, 105, 105)}
    assert len(sim1(bars, filt="outside", post=105)) == 0
    assert one(sim1(bars, post=105)).cls == "inside_wick_poked_out"
    sell = {**RANGE, "09:30": (100, 100, 94, 99), "09:32": (99, 99, 98, 98)}
    assert one(sim1(sell, post=98)).cls == "inside_wick_poked_out"


def test_sell_below_range_low_is_outside():
    t = one(sim1({**RANGE, "09:32": (100, 100, 94, 94)}, filt="outside", post=94))
    assert (t.side, t.cls, t.stop0) == ("short", "outside", 110.25)


# ------------------------------------------------------------------ stops
def test_stop_fills_at_the_stop_on_a_touch():
    t = one(sim1({**RANGE, "09:32": (100, 104, 100, 104), "11:00": (104, 104, 94.5, 96)}, post=104))
    assert (t.exit, t.exit_time, t.how) == (94.75, "11:00", "stop")
    assert t.R == pytest.approx(-1.0)


def test_stop_fills_at_the_open_when_price_gaps_through():
    t = one(sim1({**RANGE, "09:32": (100, 104, 100, 104), "11:00": (93, 93, 92, 92.5)}, post=104))
    assert (t.exit, t.how) == (93, "stop")
    s = one(sim1({**RANGE, "09:32": (100, 100, 99, 100), "11:00": (112, 113, 111, 112)}, post=100))
    assert (s.side, s.exit) == ("short", 112)


def test_a_dip_inside_the_signal_candle_does_not_stop_the_trade():
    t = one(sim1({**RANGE, "09:31": (100, 100, 90, 100), "09:32": (100, 104, 100, 104)}, post=104))
    assert t.how == "time"


# ------------------------------------------------------------------ trailing
LONG = {**RANGE, "09:32": (100, 104, 100, 104)}


def test_trail_moves_stop_under_a_confirmed_15min_swing_low():
    bars = {**LONG, "09:40": (104, 104, 101, 104), "09:50": (104, 104, 99, 104),     # bin 1 low 99 < 101 and < 104
            "10:20": (104, 104, 98.5, 104)}
    t = one(sim1(bars, stop="trail", post=104))
    assert (t.exit, t.exit_time, t.how) == (98.75, "10:20", "stop")
    assert one(sim1(bars, stop="hold", post=104)).how == "time"


def test_trail_waits_for_the_next_15min_bar_to_close():
    # bin1 (low 99) is not a swing because bin2 dips to 98.5 at 10:14; bin2 is the swing, known at 10:29's close
    bars = {**LONG, "09:40": (104, 104, 101, 104), "09:50": (104, 104, 99, 104), "10:14": (104, 104, 98.5, 104),
            "10:20": (104, 104, 98.6, 104), "10:40": (104, 104, 98.3, 104), "10:50": (104, 104, 98.0, 104)}
    t = one(sim1(bars, stop="trail", post=104))
    assert (t.exit, t.exit_time) == (98.25, "10:50")


def test_trail_only_tightens():
    # stop 98.75 from the bin-1 swing; a later swing low at 98.9 (stop 98.65) must not loosen it
    bars = {**LONG, "09:40": (104, 104, 101, 104), "09:50": (104, 104, 99, 104), "10:20": (104, 104, 100, 104),
            "10:35": (104, 104, 98.9, 104), "11:10": (104, 104, 98.7, 104)}
    t = one(sim1(bars, stop="trail", post=104))
    assert (t.exit, t.exit_time) == (98.75, "11:10")


def test_trail_for_sells_uses_swing_highs():
    bars = {**RANGE, "09:32": (100, 100, 99, 100), "09:40": (100, 103, 100, 100), "09:50": (100, 105, 100, 100),
            "10:20": (100, 105.5, 100, 100)}
    t = one(sim1(bars, stop="trail", post=100))
    assert (t.side, t.exit, t.exit_time) == ("short", 105.25, "10:20")


# ------------------------------------------------------------------ time exit
def test_exit_at_the_close_of_the_chosen_minute():
    bars = {**LONG, "14:59": (104, 104, 104, 105), "15:00": (104, 104, 104, 106), "15:30": (104, 104, 104, 107),
            "16:00": (104, 104, 104, 108), "16:01": (104, 104, 104, 109)}
    for out, px in (("15:00", 106), ("15:30", 107), ("16:00", 108)):
        t = one(sim1(bars, out=out, post=104))
        assert (t.exit, t.exit_time, t.how) == (px, out, "time")


def test_missing_exit_minute_uses_the_last_close_before_it():
    bars = {**LONG, "15:59": (104, 104, 104, 105)}
    t = one(sim1(bars, out="16:00", post=104, drop=("16:00",)))
    assert (t.exit, t.exit_time) == (105, "15:59")


# ------------------------------------------------------------------ days
def test_no_trade_without_the_0932_bar_or_without_range_bars():
    assert len(sim1(LONG, post=104, drop=("09:32",))) == 0
    no_range = tuple(f"{h:02d}:{m:02d}" for h in (8, 9) for m in range(60) if "08:30" <= f"{h:02d}:{m:02d}" < "09:30")
    assert len(sim1(LONG, post=104, drop=no_range)) == 0


def test_one_trade_a_day():
    d1 = day_bars("2024-03-05", {**LONG, "10:00": (104, 104, 90, 104)}, post=104)   # stopped out, then back
    d2 = day_bars("2024-03-06", {**RANGE, "09:32": (100, 100, 99, 100)}, post=100)
    g = ce50.Grid(pd.concat([d1, d2], ignore_index=True))
    tr = ce50.simulate(g, "08:30", "hold", "16:00", "none")
    assert list(tr["date"]) == ["2024-03-05", "2024-03-06"]
    assert list(tr["side"]) == ["long", "short"]


def test_costs_in_pnl_and_daily_series():
    d1 = day_bars("2024-03-05", LONG, post=104)                       # flat after entry: gross 0
    d2 = day_bars("2024-03-06", {**RANGE, "09:32": (100, 102.5, 100, 102.5)}, post=102.5)   # no trade
    g = ce50.Grid(pd.concat([d1, d2], ignore_index=True))
    tr, pnl = ce50.run_version(g, {"start": "08:30", "stop": "hold", "out": "16:00", "filter": "none"}, 0.00005)
    assert tr["pnl_pct"].iloc[0] == pytest.approx(-0.005)
    assert tr["R_net"].iloc[0] == pytest.approx(-0.00005 * 104 / 9.25)
    assert list(pnl) == pytest.approx([-0.005, 0.0])
