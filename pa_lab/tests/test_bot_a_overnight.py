"""Bot A idea 2, overnight drift at the European open (results/research_bots/bot_a/overnight_drift/DECLARATION.md)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "bot_a"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import overnight_drift as O  # noqa: E402
import lab_checks as lc  # noqa: E402

NY = "America/New_York"


def span(start, end, price, moves=None):
    """Minutes [start, end) New York at `price`; moves {"YYYY-MM-DD HH:MM": (open, close)} override single bars."""
    idx = pd.date_range(start, end, freq="1min", tz=NY, inclusive="left")
    rows = []
    for t in idx:
        o = c = price
        key = t.strftime("%Y-%m-%d %H:%M")
        if moves and key in moves:
            o, c = moves[key]
        rows.append((t.tz_convert("UTC"), o, max(o, c), min(o, c), c))
    return pd.DataFrame(rows, columns=["ts_event", "open", "high", "low", "close"])


def two_sessions_then_night(prev_close, last_close, last_1500, night):
    """Mon/Tue regular sessions, then Tue 16:00 -> Wed 05:00 night minutes; Tue's 15:00 price and close are set."""
    mon = span("2024-03-04 09:30", "2024-03-04 16:00", prev_close)
    tue = span("2024-03-05 09:30", "2024-03-05 15:00", last_1500)
    tue2 = span("2024-03-05 15:00", "2024-03-05 16:00", last_close)
    eve = span("2024-03-05 16:00", "2024-03-06 05:00", last_close, night)
    return pd.concat([mon, tue, tue2, eve], ignore_index=True)


def test_enters_at_0200_open_exits_at_0300_price():
    night = {"2024-03-06 02:00": (101.0, 101.5), "2024-03-06 02:59": (101.5, 103.0)}
    m = two_sessions_then_night(100.0, 100.0, 100.0, night)
    tr = O.trades(O.Data(m), "03:00", "always")
    t = tr[tr.day == pd.Timestamp("2024-03-06").toordinal()].iloc[0]
    assert t.side == 1 and t.entry == 101.0 and t.exit == 103.0


def test_exit_0400_uses_last_bar_before_0400():
    night = {"2024-03-06 02:00": (101.0, 101.0), "2024-03-06 03:59": (101.0, 99.0)}
    m = two_sessions_then_night(100.0, 100.0, 100.0, night)
    t = O.trades(O.Data(m), "04:00", "always").iloc[-1]
    assert t.entry == 101.0 and t.exit == 99.0


def test_conditions_use_the_previous_regular_session():
    night = {"2024-03-06 02:00": (99.0, 99.0)}
    down = two_sessions_then_night(prev_close=100.0, last_close=98.0, last_1500=99.0, night=night)
    up = two_sessions_then_night(prev_close=100.0, last_close=101.0, last_1500=102.0, night=night)
    wed = pd.Timestamp("2024-03-06").toordinal()
    has = lambda m, cond: (O.trades(O.Data(m), "03:00", cond).day == wed).any()
    assert has(down, "prior_day_down") and has(down, "prior_last_hour_down")
    assert not has(up, "prior_day_down")          # 101 > 100
    assert has(up, "prior_last_hour_down")        # 101 < 102 at 15:00: last hour down although the day was up


def test_no_entry_bar_no_trade():
    m = two_sessions_then_night(100.0, 100.0, 100.0, None)
    m = m[~m.ts_event.dt.tz_convert(NY).dt.strftime("%Y-%m-%d %H").isin(["2024-03-06 02"])]
    wed = pd.Timestamp("2024-03-06").toordinal()
    assert not (O.trades(O.Data(m), "03:00", "always").day == wed).any()


def test_random_walk_has_no_edge():
    m = lc.random_walk_bars(2500, seed=11, session="24h")
    d = O.Data(m)
    for X in O.EXITS:
        for cond in O.CONDS:
            tr = O.trades(d, X, cond)
            r = tr.exit / tr.entry - 1
            t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
            assert len(tr) > 400 and abs(t) < 3.0, (X, cond, len(tr), t)
