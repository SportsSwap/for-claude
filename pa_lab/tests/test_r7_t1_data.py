"""Tests for R7-T1's data helpers (scripts/research_bots/round7/t1/r7t1_data.py): sessions from minutes (half-days
included), "price at T" / "open at T" look-ups, the >5-day gap flag, bar -> session mapping, indicators."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round7" / "t1"))
import r7t1_data as rd  # noqa: E402


def minutes(local_days, start="04:00", end="20:00"):
    """Synthetic minutes on NY dates (wall clock), price = minute counter; returns UTC ns + OHLC."""
    rows = []
    for d, last in local_days:
        t = pd.date_range(f"{d} {start}", f"{d} {last or end}", freq="1min", inclusive="left")
        rows.append(t)
    loc = pd.DatetimeIndex(np.concatenate([r.values for r in rows]))
    ts = loc.tz_localize("America/New_York").tz_convert("UTC").as_unit("ns").asi8
    px = 100 + np.arange(len(ts)) * 0.25
    return ts, px, px + 0.25, px - 0.25, px + 0.25


def test_sessions_full_and_half_days_and_lookups():
    ts, o, h, l, c = minutes([("2024-07-02", None), ("2024-07-03", "13:00"), ("2024-07-05", None)])
    P = rd.build_path(ts, o, h, l, c)
    S = rd.sessions(P)
    assert [str(x.date()) for x in S.date] == ["2024-07-02", "2024-07-03", "2024-07-05"]
    assert S.half.tolist() == [False, True, False]
    # the close of the 15:59 bar is the session close; on the half-day the 12:59 bar
    ci = S.ci.to_numpy()
    loc = P["loc"]
    assert (loc[ci] % 1440).tolist() == [959, 779, 959]
    # price at 08:25 = close of the 08:24 bar; open at 09:30 = the 09:30 bar
    T = rd.wall(pd.DatetimeIndex(["2024-07-05"]), 8, 25)
    j = rd.at_before(P, T)[0]
    assert loc[j] % 1440 == 8 * 60 + 24
    j2 = rd.at_open(P, rd.wall(pd.DatetimeIndex(["2024-07-05"]), 9, 30))[0]
    assert loc[j2] % 1440 == 570 and j2 == S.oi.iloc[2]
    # no bar near 03:00 on 2024-07-05 (data starts 04:00) -> -1
    assert rd.at_before(P, rd.wall(pd.DatetimeIndex(["2024-07-05"]), 3, 0))[0] == -1


def test_gap_flag_and_sess_of_bar():
    ts, o, h, l, c = minutes([("2013-02-20", None), ("2013-02-21", None), ("2013-05-23", None)])
    P = rd.build_path(ts, o, h, l, c)
    g = np.flatnonzero(P["gap"])
    assert len(g) == 1 and pd.Timestamp(P["loc"][g[0]] * 60, unit="s").date().isoformat() == "2013-05-23"
    S = rd.sessions(P); S["lab"] = True
    M = rd.Market(P, S)
    # bars after session 0's close up to session 1's close belong to session 1
    assert M.sess_of_bar(np.array([M.ci[0], M.ci[0] + 1, M.ci[1], M.ci[1] + 5])).tolist() == [0, 1, 1, 2]


def test_indicators():
    c = np.array([10, 11, 12, 11, 13, 12, 14.0])
    h, l = c + 1, c - 1
    a = rd.atr(h, l, c, 3)
    assert np.isnan(a[:2]).all() and np.isclose(a[3], np.mean([2, 2, 2]))
    assert np.isclose(rd.ibs(np.array([2.0]), np.array([0.0]), np.array([0.5]))[0], 0.25)
    r = rd.rsi_wilder(np.array([1, 2, 3, 4, 5.0]), 2)
    assert r[-1] == 100.0
