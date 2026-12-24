"""R8-T1 stage 2 (swing family, ideas 3-5) on gold / ASX / US minutes: session rules (ASX 80% + last-bar rule, the
16:25 decision window), exit indices, the H1 (next gold day 02:59) and relay (10:09 Sydney) bars, the book pooling,
breadth sizes, and a random-walk run of the swing builders that must show no edge."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round8" / "t1"))
import r8t1_core as co  # noqa: E402
import r8t1_stage2 as s2  # noqa: E402
import r8t1_swing as sw  # noqa: E402


def local_path(start, end, step=0.001):
    loc = pd.date_range(start, end, freq="1min", inclusive="left")
    m = loc.to_numpy().astype("datetime64[m]").astype(np.int64)
    n = len(m)
    p = 100 + np.arange(n) * step
    return {"loc": m, "po": p, "ph": p + 0.05, "pl": p - 0.05, "pc": p + 0.01, "gap": np.zeros(n, bool),
            "ts": (m * 60_000_000_000).astype(np.int64)}


def cut(P, keep):
    return {k: v[keep] for k, v in P.items()}


def hm(P, i):
    return pd.to_datetime(P["loc"][np.asarray(i)] * 60, unit="s").strftime("%H:%M")


def test_asx_80pct_and_last_bar_rule():
    P = local_path("2024-03-04 00:00", "2024-03-07 00:00")          # Mon..Wed
    S, _ = sw.sessions_local(P, "asx")
    assert len(S) == 3
    loc = P["loc"]
    o = loc[S.oi.to_numpy()]
    # day 1: remove 90 of 400 minutes (310 < 320) -> dropped under the ASX 80% rule (it would pass 70%)
    k1 = ~((loc >= o[0] + 60) & (loc < o[0] + 150))
    # day 2: ends at 15:29 (340 of 400 minutes, enough for 80%) -> dropped by the last-bar rule alone
    k2 = ~((loc >= o[1] + 340) & (loc < o[1] + 400))
    P2 = cut(P, k1 & k2)
    S2, dropped = sw.sessions_local(P2, "asx")
    assert list(S2.date.dt.day) == [6] and dropped == 2
    assert sw.LAST_DROP.sum() == 2
    # gold 24h keeps the declared 70% rule: removing 25% of a day keeps it
    G = local_path("2024-03-03 18:00", "2024-03-06 17:00")
    g0 = G["loc"][0]
    G2 = cut(G, ~((G["loc"] >= g0 + 100) & (G["loc"] < g0 + 100 + 345)))
    SG, _ = sw.sessions_local(G2, "gold24")
    assert len(SG) == 3


def test_asx1625_window_ends_at_the_1624_bar():
    P = local_path("2024-03-04 00:00", "2024-03-06 00:00")
    S, _ = sw.sessions_local(P, "asx1625")
    assert list(hm(P, S.oi)) == ["09:50", "09:50"] and list(hm(P, S.ci)) == ["16:24", "16:24"]
    assert S.close.iloc[0] == P["pc"][S.ci.iloc[0]]


def test_exit_index_matches_the_loop():
    rng = np.random.default_rng(3)
    for _ in range(20):
        ok = rng.random(60) < 0.2
        u = s2.exit_index(ok, 10)
        assert all(u[t] == co.swing_exit(ok, t, 10) for t in range(60))


def test_h1_exit_is_next_gold_days_0259_bar():
    P = local_path("2024-03-07 18:00", "2024-03-12 17:00")          # Thu 18:00 .. Tue 17:00 (weekend has bars too)
    wk = pd.to_datetime(P["loc"] * 60, unit="s").day_of_week
    P = cut(P, ~((wk == 5) | ((wk == 4) & (pd.to_datetime(P["loc"] * 60, unit="s").hour >= 17))
                 | ((wk == 6) & (pd.to_datetime(P["loc"] * 60, unit="s").hour < 18))))
    S, _ = sw.sessions_local(P, "gold24")
    dates = list(S.date.dt.strftime("%Y-%m-%d"))
    assert dates == ["2024-03-08", "2024-03-11", "2024-03-12"]
    x = s2.bar_on_next_session(P, S.date, S.ci.to_numpy(), 3, 0)
    stamp = pd.to_datetime(P["loc"][x[0]] * 60, unit="s")
    assert stamp.strftime("%Y-%m-%d %H:%M") == "2024-03-11 02:59"            # Friday entry -> Monday 02:59
    assert x[-1] == -1                                                       # no next session


def test_relay_bar_is_1009_of_first_asx_session_after_the_us_friday():
    P = local_path("2024-03-08 00:00", "2024-03-13 00:00")
    S, _ = sw.sessions_local(P, "asx")
    i, j = s2.relay_bars(P, S, pd.DatetimeIndex(["2024-03-08"]))
    assert S.date.iloc[i[0]].strftime("%Y-%m-%d") == "2024-03-11"
    assert hm(P, [j[0]])[0] == "10:09"


def test_book_pool_is_equal_weight_on_union_of_dates():
    a = pd.Series([1.0, 2.0], index=pd.to_datetime(["2024-01-02", "2024-01-03"]))
    b = pd.Series([3.0], index=pd.to_datetime(["2024-01-04"]))
    x = s2.pool({"A": [a], "B": [b, b]})
    assert list(x.to_numpy()) == [0.5, 1.0, 3.0]


def test_breadth_sizes():
    wk = pd.to_datetime(["2024-01-01", "2024-01-08"])
    flags = {"NQ": pd.Series([True, True], index=wk), "ES": pd.Series([True, False], index=wk),
             "GOLD": pd.Series([True, False], index=wk), "ASX": pd.Series([False, False], index=wk)}
    B = s2.breadth(flags)
    assert list(B.to_numpy()) == [3, 1]
    assert list(s2.breadth_size(B.to_numpy(), "Z3")) == [2.0, 1.0]
    assert list(s2.breadth_size(np.array([2, 1]), "Z2")) == [2.0, 1.0]
    assert list(s2.breadth_size(np.array([4, 4]), "Z0")) == [1.0, 1.0]


def test_swing_rules_show_no_edge_on_random_walk_minutes():
    out = []
    for seed in (11, 12, 13):
        M = co.rd.synthetic_market(n_days=900, seed=seed, warm=120)
        M.tick = 0.25
        F = sw.features(M)
        with np.errstate(invalid="ignore"):
            dip = (F["ibs"] < 0.2) & np.isfinite(F["atr14"])
        for ok, sd in ((F["c"] > F["pdh"], None), (F["c"] > F["sma5"], 2.5 * F["atr14"]),
                       (np.zeros(M.n, bool), None)):
            tab = s2.close_table(M, ok, 10, sd)
            t = s2.sim(M, tab, dip, np.ones(M.n))
            out.append(t.pts.to_numpy() / F["atr14"][t.sig.to_numpy()])
        t = s2.sim(M, s2.close_table(M, F["c"] > F["sma5"], 10), F["wflush"], np.ones(M.n))
        out.append(t.pts.to_numpy() / F["atr14"][t.sig.to_numpy()])
    R = np.concatenate(out)
    tstat = R.mean() / (R.std(ddof=1) / np.sqrt(len(R)))
    assert len(R) > 500 and abs(tstat) < 3, (R.mean(), tstat)


def test_breadth_counts_only_weeks_closed_by_the_legs_entry():
    wk = pd.to_datetime(["2024-01-01", "2024-01-08"])
    # week closes (UTC ns, any unit): ASX 1, US 10, gold 11 in both weeks; flushes: all four in week 1
    tabs = {"ASX": pd.DataFrame({"flush": [True, False], "t": [1, 1]}, index=wk),
            "NQ": pd.DataFrame({"flush": [True, True], "t": [10, 10]}, index=wk),
            "ES": pd.DataFrame({"flush": [True, False], "t": [10, 10]}, index=wk),
            "GOLD": pd.DataFrame({"flush": [True, False], "t": [11, 11]}, index=wk)}
    weeks = pd.DatetimeIndex(["2024-01-01", "2024-01-01", "2024-01-08", "2024-01-15"])
    assert list(s2.breadth_at_entry(weeks, np.array([1, 1, 1, 1]), tabs)) == [1, 1, 0, 0]       # ASX leg
    assert list(s2.breadth_at_entry(weeks, np.array([10, 10, 10, 10]), tabs)) == [3, 3, 1, 0]   # US legs
    assert list(s2.breadth_at_entry(weeks, np.array([11, 11, 11, 11]), tabs)) == [4, 4, 1, 0]   # gold leg


def test_close_utc_of_ny_minutes():
    P = {"loc": (pd.to_datetime(["2024-01-05 15:59", "2024-07-05 15:59"]).to_numpy().astype("datetime64[m]")
                 .astype(np.int64))}
    u = s2.close_utc(P, np.array([0, 1]), "America/New_York")
    assert list(pd.to_datetime(u, utc=True).strftime("%H:%M")) == ["20:59", "19:59"]
