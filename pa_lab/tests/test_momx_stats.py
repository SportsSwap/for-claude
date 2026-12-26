"""Momentum threshold cross: pick by the robust neighbour score, period Sharpe, dollars, deflated Sharpe."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "momentum_cross"))
import momx_stats as S  # noqa: E402


def test_versions_grid_is_the_declared_144():
    V = S.versions()
    assert len(V) == 144 and len({S.vname(v) for v in V}) == 144
    assert {v["tf"] for v in V} == {15, 60, 240, 1380} and {v["k"] for v in V} == {10, 20, 50}
    assert {v["z"] for v in V} == {0.5, 1.0, 1.5} and {v["dir"] for v in V} == {"LS", "L"}
    assert {v["exit"] for v in V} == {"opp", "fade"}


def test_robust_pick_averages_neighbours_within_direction_and_exit_and_needs_30_trades():
    V = S.versions()
    rows = []
    P = (60, 20, 1.0)
    for v in V:
        sh = 0.0
        if v["dir"] == "LS" and v["exit"] == "opp":
            ix = (v["tf"], v["k"], v["z"])
            one_step = sum(a != b for a, b in zip(ix, P)) == 1 and (
                abs(S.TFS.index(v["tf"]) - S.TFS.index(60)) + abs(S.KS.index(v["k"]) - 1) + abs(S.ZS.index(v["z"]) - 1)) == 1
            sh = 1.2 if ix == P else (1.0 if one_step else 0.0)
        if v["dir"] == "L" and v["exit"] == "fade" and (v["tf"], v["k"], v["z"]) == (15, 10, 0.5):
            sh = 3.0                                                         # lone spike in a corner, neighbours 0
        rows.append({**v, "name": S.vname(v), "sh_p1": sh, "n_p1": 100})
    pick, sc = S.robust_pick(rows)
    assert pick["name"] == S.vname({"tf": 60, "k": 20, "z": 1.0, "dir": "LS", "exit": "opp"})
    # neighbours: tf 15/240, k 10/50, z 0.5/1.5 (all 1.0) -> (1.2 + 6) / 7
    assert sc[pick["name"]] == pytest.approx((1.2 + 6.0) / 7)
    assert len(S.neighbours(rows, pick)) == 6
    for r in rows:
        if r["name"] == pick["name"]:
            r["n_p1"] = 29
    pick2, _ = S.robust_pick(rows)
    assert pick2["name"] != pick["name"]


def test_period_sharpes_split_on_the_declared_dates_and_stop_at_2025():
    days = np.array([dt.date(2021, 9, 30).toordinal(), dt.date(2021, 10, 1).toordinal(),
                     dt.date(2024, 8, 1).toordinal(), dt.date(2025, 12, 31).toordinal()])
    b = {n: (s, e) for n, s, e in S.bounds()}
    assert b["p1"][1] == days[1] and b["p2"][1] == days[2] and b["p3"][1] == dt.date(2026, 1, 1).toordinal()


def test_dollar_report_basics():
    T = {"side": np.array([1, -1, 1]), "entry": np.array([100.0, 110.0, 105.0]), "exit": np.array([110.0, 105.0, 104.0]),
         "t_entry": pd.to_datetime(["2020-01-02", "2020-02-03", "2021-03-01"], utc=True).as_unit("ns").asi8,
         "t_exit": pd.to_datetime(["2020-01-03", "2020-02-05", "2021-03-02"], utc=True).as_unit("ns").asi8}
    days = np.array([dt.date(2020, 1, 3).toordinal(), dt.date(2020, 2, 5).toordinal(), dt.date(2021, 3, 2).toordinal()])
    dpnl = np.array([10 - 1.12, 5 - 1.12, -1 - 1.12])
    R = S.dollars(T, days, dpnl, cost_pts=1.12, usd=2.0)
    assert R["trades"] == 3
    assert R["usd_total"] == pytest.approx(2 * (10 + 5 - 1 - 3 * 1.12))
    assert R["buys_n"] == 2 and R["sells_usd"] == pytest.approx(2 * (5 - 1.12))
    assert R["longest_losing_streak"] == 1
    assert R["per_year"][2020] == pytest.approx(2 * (15 - 2 * 1.12))
    assert R["usd_wo_best1pct"] == pytest.approx(2 * (5 - 1 - 2 * 1.12))
    assert R["hold_median_h"] == pytest.approx(24.0)


def test_deflated_sharpe_falls_with_more_trials():
    rng = np.random.default_rng(0)
    x = rng.normal(0.05, 1, 3000)
    a = S.deflated_sharpe(x, 10, 0.5)["dsr"]
    b = S.deflated_sharpe(x, 100000, 0.5)["dsr"]
    assert a > b
