"""Bot A shared code: session bars, trade -> daily pnl, dollar report (scripts/research_bots/bot_a/common.py)."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "bot_a"))
import common as C  # noqa: E402

NY = "America/New_York"


def minutes(date, start, end, tz=NY, price=100.0, drop=()):
    idx = pd.date_range(f"{date} {start}", f"{date} {end}", freq="1min", tz=tz, inclusive="left")
    idx = [t for t in idx if t.strftime("%H:%M") not in drop]
    p = np.full(len(idx), price)
    return pd.DataFrame({"ts_event": pd.DatetimeIndex(idx).tz_convert("UTC"), "open": p, "high": p + 1, "low": p - 1,
                         "close": p, "volume": 1.0})


def test_session_minutes_counts_from_the_local_open_across_dst():
    # 2024-03-08 is EST (UTC-5), 2024-03-11 is EDT (UTC-4): k=0 must be 09:30 New York on both
    m = pd.concat([minutes("2024-03-08", "08:00", "17:00"), minutes("2024-03-11", "08:00", "17:00")])
    s = C.session_minutes(m, NY, 570, 960)
    assert sorted(s.day.unique()) == [dt.date(2024, 3, 8).toordinal(), dt.date(2024, 3, 11).toordinal()]
    for d, g in s.groupby("day"):
        assert g.k.min() == 0 and g.k.max() == 389 and len(g) == 390


def test_session_minutes_drops_short_days_and_late_starts():
    full = minutes("2024-03-08", "09:30", "16:00")
    short = minutes("2024-03-11", "09:30", "12:00")                    # 150 of 390 minutes
    late = minutes("2024-03-12", "09:40", "16:00")                     # first minute 10 after the open
    s = C.session_minutes(pd.concat([full, short, late]), NY, 570, 960)
    assert list(s.day.unique()) == [dt.date(2024, 3, 8).toordinal()]


def test_session_minutes_berlin_session():
    m = minutes("2024-06-03", "08:00", "18:00", tz="Europe/Berlin")
    s = C.session_minutes(m, "Europe/Berlin", 540, 1050)
    assert len(s) == 510 and s.k.min() == 0 and s.k.max() == 509


def test_agg_bars_ohlc_and_k():
    m = minutes("2024-03-08", "09:30", "16:00")
    m.loc[m.index[3], "high"] = 150.0          # minute k=3 sits in the first 15m bar
    m.loc[m.index[20], "low"] = 50.0           # k=20 in the second
    m.loc[m.index[14], "close"] = 99.0         # last minute of the first bar
    b = C.agg_bars(C.session_minutes(m, NY, 570, 960), 15)
    assert len(b) == 26
    assert b.k.tolist()[:3] == [0, 15, 30]
    assert b.h.iloc[0] == 150.0 and b.l.iloc[1] == 50.0 and b.c.iloc[0] == 99.0 and b.o.iloc[0] == 100.0


def trades(rows):
    return pd.DataFrame(rows, columns=["day", "side", "entry", "exit"])


def test_daily_pnl_percent_and_point_costs():
    tr = trades([(10, 1, 100.0, 101.0), (12, -1, 200.0, 198.0)])
    days = np.array([10, 11, 12])
    np.testing.assert_allclose(C.daily_pnl(tr, days, pct=0.0002), [0.98, 0.0, 0.98])
    np.testing.assert_allclose(C.daily_pnl(tr, days, pts=1.12), [-0.12, 0.0, 0.44])


def test_dollar_report_basics():
    # 1 contract MNQ, $2 a point, 1.12 points cost: net points = side*(exit-entry) - 1.12
    d = lambda y, m, dd: dt.date(y, m, dd).toordinal()
    tr = trades([(d(2020, 1, 2), 1, 100.0, 111.12),     # +10 pts net -> +$20
                 (d(2020, 1, 3), 1, 100.0, 96.12),      # -5 pts -> -$10
                 (d(2020, 2, 3), -1, 100.0, 101.12),   # -1.12-1.12 = -2.24 pts -> -$4.48
                 (d(2021, 3, 1), -1, 100.0, 90.0)])     # +8.88 pts -> +$17.76
    r = C.dollar_report(tr, pts_cost=1.12, usd_per_pt=2.0)
    assert r["per_year"] == pytest.approx({2020: 20 - 10 - 4.48, 2021: 17.76})
    assert r["worst_month"] == pytest.approx(-4.48)
    assert r["max_dd"] == pytest.approx(14.48)
    assert r["longest_losing_streak"] == 2
    assert r["buys"]["usd"] == pytest.approx(10.0) and r["sells"]["usd"] == pytest.approx(17.76 - 4.48)
    assert r["total"] == pytest.approx(23.28)
    assert r["without_top1pct"] == pytest.approx(23.28 - 20.0)   # 1% of 4 trades rounds up to 1 trade
