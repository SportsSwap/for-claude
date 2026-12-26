"""Intraday momentum threshold cross (results/research_bots/momentum_intraday/DECLARATION.md + addendum 2026-12-26):
1/5/15-minute bars, S1 New York day session (flat at 16:00), F1 daily-momentum filter from the previous completed day,
LS shorts only on F1 down-days, unfiltered exits, costs, no look-ahead, shuffle rebuild, random walk shows no edge."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_B = Path(__file__).resolve().parents[1] / "scripts" / "research_bots"
for _p in (_B / "momentum_cross", _B / "momentum_intraday"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import momx_data as XD  # noqa: E402
import momi_data as D  # noqa: E402
import momi_engine as E  # noqa: E402
import momi_stats as S  # noqa: E402

NY = "America/New_York"


def minutes(start_ny, end_ny, seed=0, vol=5e-4, drift=0.0):
    loc = pd.date_range(start_ny, end_ny, freq="1min", inclusive="left")
    loc = loc[loc.hour != 17]
    loc = loc[~((loc.day_of_week == 5) | ((loc.day_of_week == 4) & (loc.hour >= 17))
                | ((loc.day_of_week == 6) & (loc.hour < 18)))]
    ts = loc.tz_localize(NY).tz_convert("UTC")
    rng = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(rng.normal(drift, vol, len(ts))))
    o = np.r_[c[0], c[:-1]]
    return pd.DataFrame({"ts_event": ts, "open": o, "high": np.maximum(o, c) + 0.01, "low": np.minimum(o, c) - 0.01,
                         "close": c, "volume": 1.0})


def ny(t_ns):
    return pd.to_datetime(np.asarray(t_ns, np.int64), unit="ns", utc=True).tz_convert(NY)


@pytest.fixture(scope="module")
def G():
    return D.build_all(minutes("2025-01-05 18:00", "2025-03-28 17:00", seed=4))


# ------------------------------------------------------------------ grid
def test_versions_are_the_declared_162():
    V = S.versions()
    assert len(V) == 162 and len({S.vname(v) for v in V}) == 162
    for tf in (1, 5, 15):
        assert sum(v["tf"] == tf for v in V) == 54
    assert {v["k"] for v in V} == {10, 20, 50} and {v["z"] for v in V} == {1.0, 1.5, 2.0}
    assert {v["sess"] for v in V} == {"S1", "S2"}
    assert {(v["filt"], v["dir"]) for v in V} == {("F0", "L"), ("F1", "L"), ("F1", "LS")}


# ------------------------------------------------------------------ bars
def test_5m_and_15m_bars_from_1m_equal_the_parent_builder():
    m = minutes("2025-06-01 18:00", "2025-06-06 17:00", seed=1)
    b1 = D.bars_1m(m)
    assert len(b1) == len(m)
    for tf in (5, 15):
        a = XD.bars_from_minutes(m, tf).reset_index(drop=True)
        b = D.bars_from_1m(b1, tf).reset_index(drop=True)
        for col in ("day", "slot", "o", "h", "l", "c", "t_close"):
            np.testing.assert_allclose(a[col].to_numpy(float), b[col].to_numpy(float))
        li = D.last_index(b1, tf)
        np.testing.assert_allclose(b1["c"].to_numpy()[li], b["c"].to_numpy())


# ------------------------------------------------------------------ session S1
@pytest.mark.parametrize("tf", [1, 5, 15])
def test_s1_entry_window_and_the_1600_flat_bar(G, tf):
    T = G[tf]
    st = ny(T["t_close"]) - pd.Timedelta(minutes=tf)       # bar start (bars are complete here)
    en = ny(T["t_close"])
    mins_st = st.hour * 60 + st.minute
    mins_en = en.hour * 60 + en.minute
    e = T["entry_s1"]
    assert e.any()
    assert (mins_st[e] >= 570).all() and (mins_en[e] <= 955).all() and (mins_en[e] > 570).all()
    # every bar starting 09:30 or later and closing by 15:55 is allowed
    want = (mins_st >= 570) & (mins_en <= 955) & (mins_st < 960)
    np.testing.assert_array_equal(e, want)
    f = T["flat_s1"]
    assert set(mins_en[f]) == {960}                          # 16:00 close
    assert f.sum() == len(np.unique(T["day"][(mins_st >= 570) & (mins_st < 960)]))


def test_s1_flat_at_the_last_bar_before_1600_on_a_short_day():
    m = minutes("2025-01-05 18:00", "2025-01-10 17:00", seed=2)
    loc = m.ts_event.dt.tz_convert(NY)
    short = (loc.dt.date == pd.Timestamp("2025-01-08").date()) & (loc.dt.hour >= 13) & (loc.dt.hour < 17)
    G = D.build_all(m[~short].reset_index(drop=True))
    for tf in (1, 5, 15):
        T = G[tf]
        en = ny(T["t_close"])
        fl = en[T["flat_s1"]]
        d8 = fl[fl.date == pd.Timestamp("2025-01-08").date()]
        assert len(d8) == 1 and d8[0].strftime("%H:%M") == "13:00"


@pytest.mark.parametrize("tf", [1, 5, 15])
def test_s1_positions_only_in_new_york_hours_and_closed_at_1600(G, tf):
    T = G[tf]
    closed_at_1600 = 0
    for k, z in ((10, 1.0), (20, 1.0)):
        v = {"tf": tf, "k": k, "z": z, "sess": "S1", "filt": "F0", "dir": "L"}
        r = E.run_version(G, v)
        pos = r["pos"]
        assert (pos[~T["in_s1"]] == 0).all()
        assert (pos[T["flat_s1"]] == 0).all()                # flat after the 16:00 close
        tr = r["trades"]
        assert len(tr["side"]) > 0
        assert T["entry_s1"][tr["entry_i"]].all()
        assert (T["day"][tr["entry_i"]] == T["day"][tr["exit_i"]]).all()   # never overnight
        xe = ny(T["t_close"][tr["exit_i"]])
        assert ((xe.hour * 60 + xe.minute) <= 960).all()
        closed_at_1600 += int((tr["why"] == 5).sum())
        assert (xe[tr["why"] == 5].strftime("%H:%M") == "16:00").all()
    assert closed_at_1600 > 0


def test_s2_holds_overnight(G):
    v = {"tf": 15, "k": 10, "z": 1.0, "sess": "S2", "filt": "F0", "dir": "L"}
    r = E.run_version(G, v)
    tr = r["trades"]
    assert (G[15]["day"][tr["entry_i"]] != G[15]["day"][tr["exit_i"]]).any()
    assert not (tr["why"] == 5).any()


# ------------------------------------------------------------------ F1 filter
def test_f1_uses_only_the_previous_completed_day():
    m = minutes("2025-01-05 18:00", "2025-03-28 17:00", seed=6)
    G = D.build_all(m)
    dc = G["dc"]
    dm = dc[20:] / dc[:-20] - 1
    for tf in (1, 5, 15):
        T = G[tf]
        di = T["di"]
        prev = di - 1
        ok = prev >= 20
        val = np.full(len(di), np.nan)
        val[ok] = dm[prev[ok] - 20]
        np.testing.assert_array_equal(T["up"], np.nan_to_num(val, nan=0.0) > 0)
        np.testing.assert_array_equal(T["dn"], np.nan_to_num(val, nan=0.0) < 0)
        assert not (T["up"] | T["dn"])[~ok].any()
    # changing every price of one day leaves that day's F1 flags unchanged (and changes the next day's)
    d = int(np.unique(G[1]["day"])[40])
    m2 = m.copy()
    loc = (m2.ts_event.dt.tz_convert(NY).dt.tz_localize(None) + pd.Timedelta(hours=6)).to_numpy()
    msk = loc.astype("datetime64[D]").astype(np.int64) + 719163 == d
    assert msk.sum() > 1000
    f = 2.0 if dm[40 - 20] < 0 else 0.5                                      # flips the sign of day 40's momentum
    for col in ("open", "high", "low", "close"):
        m2.loc[msk, col] = m2.loc[msk, col] * f
    G2 = D.build_all(m2)
    for tf in (1, 5, 15):
        same = G[tf]["day"] == d
        np.testing.assert_array_equal(G[tf]["up"][same], G2[tf]["up"][same])
    nxt = G[15]["day"] > d
    assert (G[15]["up"][nxt] != G2[15]["up"][nxt]).any()


@pytest.mark.parametrize("tf", [1, 5, 15])
def test_f1_long_entries_only_on_up_days_and_ls_shorts_only_on_down_days(G, tf):
    T = G[tf]
    assert T["up"].any() and T["dn"].any()
    n_short = 0
    for sess in ("S1", "S2"):
        vL = {"tf": tf, "k": 10, "z": 1.0, "sess": sess, "filt": "F1", "dir": "L"}
        tr = E.run_version(G, vL)["trades"]
        assert (tr["side"] == 1).all() and T["up"][tr["entry_i"]].all()
        vS = {**vL, "dir": "LS"}
        tr = E.run_version(G, vS)["trades"]
        lo, sh = tr["side"] == 1, tr["side"] == -1
        assert T["up"][tr["entry_i"][lo]].all()
        assert T["dn"][tr["entry_i"][sh]].all()
        n_short += int(sh.sum())
        # the LS long trades are exactly the F1-L trades only if no short blocks them; at least all longs are on up days
    assert n_short > 0


def test_exits_are_not_filtered_and_a_reversal_needs_the_new_side_allowed():
    n = 16
    M = np.array([0, 0, 0, 2, 2, 1, -0.5, -0.5, -0.5, -2, -2, -1, 3, 3, 3, 3], float)
    th = np.ones(n)
    c = 100 + np.arange(n, dtype=float)
    z = np.zeros(n, bool)
    long_ok = np.ones(n, bool)
    short_ok = z.copy()                                                     # no shorts allowed (up days)
    r = E.sim(c, c, c, c, M, th, True, long_ok, short_ok, z, z, 0.0, np.zeros(n), 1)
    assert r["pos"][3] == 1 and r["pos"][9] == 0 and r["trades"]["exit_i"][0] == 9   # cross below closes, no short
    short_ok[9] = True
    r = E.sim(c, c, c, c, M, th, True, long_ok, short_ok, z, z, 0.0, np.zeros(n), 1)
    assert r["pos"][9] == -1                                                # reversal when shorts allowed
    long_ok[:] = False
    long_ok[3] = True
    r = E.sim(c, c, c, c, M, th, True, long_ok, short_ok, z, z, 0.0, np.zeros(n), 1)
    assert r["pos"][9] == -1 and r["pos"][12] == 0                          # cross above closes the short, no long


def test_flat_bar_closes_and_blocks_entry_and_gap_closes():
    n = 16
    M = np.array([0, 0, 0, 2, 2, 1, -0.5, -0.5, -0.5, -2, -2, -1, 3, 3, 3, 3], float)
    th = np.ones(n)
    c = 100 + np.arange(n, dtype=float)
    z = np.zeros(n, bool)
    ok = np.ones(n, bool)
    flat = z.copy(); flat[5] = True; flat[12] = True
    r = E.sim(c, c, c, c, M, th, False, ok, ok, flat, z, 0.0, np.zeros(n), 1)
    tr = r["trades"]
    assert tr["exit_i"][0] == 5 and tr["why"][0] == 5 and r["pos"][12] == 0
    gap = z.copy(); gap[4] = True
    r = E.sim(c, c, c, c, M, th, False, ok, ok, z, gap, 0.0, np.zeros(n), 1)
    assert r["trades"]["exit_i"][0] == 4 and r["trades"]["why"][0] == 3


def test_costs_one_round_trip_per_position_and_pnl_adds_up(G):
    v = {"tf": 5, "k": 10, "z": 1.0, "sess": "S2", "filt": "F1", "dir": "LS"}
    r = E.run_version(G, v)
    T = r["trades"]
    cost = 1.12
    net_trades = (T["side"] * (T["exit"] - T["entry"]) - cost).sum()
    net_bars = (r["pnl"] - r["sides"] * cost / 2).sum()
    assert r["sides"].sum() == 2 * len(T["side"])
    assert net_bars == pytest.approx(net_trades)


def test_atr_stop_fills_on_touch_or_at_the_open_if_gapped():
    n = 10
    M = np.array([0, 0, 2, 2, 2, 2, 2, 2, 2, 2], float); th = np.ones(n)
    c = np.full(n, 100.0); o = c.copy(); h = c + 1; l = c - 1
    atr = np.full(n, 2.0)                                                    # stop = 100 - 1.5 x 2 = 97
    l[5] = 97.0
    ok = np.ones(n, bool); z = np.zeros(n, bool)
    r = E.sim(o, h, l, c, M, th, False, ok, ok, z, z, 1.5, atr, 1)
    assert r["trades"]["exit_i"][0] == 5 and r["trades"]["exit"][0] == 97.0 and r["trades"]["why"][0] == 2
    o2, l2 = o.copy(), c - 1; o2[5] = 95.0; l2[5] = 94.0
    r2 = E.sim(o2, h, l2, c, M, th, False, ok, ok, z, z, 1.5, atr, 1)
    assert r2["trades"]["exit"][0] == 95.0


def test_no_look_ahead_future_prices_do_not_change_the_past():
    m = minutes("2025-01-05 18:00", "2025-02-28 17:00", seed=8)
    cut = len(m) * 2 // 3
    m2 = m.copy()
    m2.loc[cut:, ["open", "high", "low", "close"]] *= 1.3
    Ga, Gb = D.build_all(m), D.build_all(m2)
    tcut = m.ts_event.iloc[cut].value
    for v in S.versions()[::7]:
        a, b = E.run_version(Ga, v), E.run_version(Gb, v)
        T = Ga[v["tf"]]
        keep = T["t_close"] <= tcut                          # bars that end before the first changed minute
        np.testing.assert_array_equal(a["pos"][keep], b["pos"][keep])


def test_cutoff_blocks_entries_after_1500(G):
    v = {"tf": 5, "k": 10, "z": 1.0, "sess": "S1", "filt": "F0", "dir": "L"}
    r = E.run_version(G, v, cutoff=True)
    en = ny(G[5]["t_close"][r["trades"]["entry_i"]])
    assert len(en) > 0 and ((en.hour * 60 + en.minute) <= 900).all()


# ------------------------------------------------------------------ grid runner, shuffle
def test_run_grid_matches_run_version(G):
    V = [v for v in S.versions() if v["k"] == 10 and v["z"] == 1.0]
    res = E.run_grid(G, versions=V, cost_pts=1.12)
    for v in V:
        r = E.run_version(G, v)
        net = E.trade_net(r, G[v["tf"]]["c"], cost_pts=1.12)
        assert res[S.vname(v)]["n"] == len(net)
        assert res[S.vname(v)]["pts"] == pytest.approx(float(net.sum()))


def test_shuffled_closes_rebuild_every_timeframe_and_the_daily_close(G):
    rng = np.random.default_rng(3)
    co = E.shuffled_closes(G, rng)
    c1 = co[1]
    assert c1[0] == G[1]["c"][0] and not np.allclose(c1, G[1]["c"])
    for tf in (5, 15):
        np.testing.assert_allclose(co[tf], c1[G[tf]["last1"]])
    np.testing.assert_allclose(co["D"], c1[G["dlast"]])
    up, dn = E.f1_from_daily(co["D"], G[5]["di"])
    assert up.shape == G[5]["up"].shape


# ------------------------------------------------------------------ random walk
def mirror(m, p0):
    """The same random walk upside down (log moves negated): just as likely as the original path."""
    out = m.copy()
    out["open"], out["close"] = p0 ** 2 / m["open"], p0 ** 2 / m["close"]
    out["high"], out["low"] = p0 ** 2 / m["low"], p0 ** 2 / m["high"]
    return out


def test_random_walk_shows_no_edge():
    """The whole 162-version grid on driftless random walks at zero cost must show no edge. Each path is run with its
    mirror image, so the path's own drift (which long-only versions follow) cancels out."""
    pair_means, tstats, pos = [], [], []
    for seed in range(3):
        m = D.lc.random_walk_bars(400, seed=seed, session="24h", price0=5000.0)
        both = []
        for mm in (m, mirror(m, 5000.0)):
            res = E.run_grid(D.build_all(mm), cost_pts=0.0)
            sh = np.array([v["sharpe_all"] for v in res.values()])
            both.append(sh)
            tstats += [v["t_pts"] for v in res.values() if np.isfinite(v["t_pts"])]
        avg = (both[0] + both[1]) / 2
        pair_means.append(avg.mean())
        pos.append((avg > 0).mean())
    assert abs(np.mean(pair_means)) < 0.15
    assert 0.25 < np.mean(pos) < 0.75
    assert np.mean(np.abs(tstats) > 3.5) < 0.03


def test_fast_shuffle_statistic_equals_the_full_grid(G):
    res = E.run_grid(G, cost_pts=1.12)
    fast = E.grid_sharpe_all(G, cost_pts=1.12)
    for nm, r in res.items():
        assert fast[nm] == pytest.approx(r["sharpe_all"], rel=1e-9, abs=1e-12)
    rng = np.random.default_rng(11)
    co = E.shuffled_closes(G, rng)
    f1 = E.f1_all(G, co["D"])
    res = E.run_grid(G, cost_pts=1.12, close_only=co, f1=f1)
    fast = E.grid_sharpe_all(G, cost_pts=1.12, close_only=co, f1=f1)
    for nm, r in res.items():
        assert fast[nm] == pytest.approx(r["sharpe_all"], rel=1e-9, abs=1e-12)


def test_filter_split_is_made_at_entry_time_not_with_hindsight():
    """A base trade counts as removed by a filter if the filter blocked its ENTRY bar, even if the filtered version
    joined the move later (no hindsight)."""
    tr = {"entry_i": np.array([3, 12]), "exit_i": np.array([9, 15]), "side": np.array([1, 1])}
    net = np.array([10.0, -4.0])
    allowed = np.zeros(16, bool); allowed[12] = True; allowed[5] = True      # filter would only join trade 1 at bar 5
    out = E.split_at_entry(allowed, tr, net, usd=2.0)
    assert out["kept"]["trades"] == 1 and out["kept"]["avg_pts"] == -4.0
    assert out["removed"]["trades"] == 1 and out["removed"]["avg_pts"] == 10.0 and out["removed"]["usd_total"] == 20.0
