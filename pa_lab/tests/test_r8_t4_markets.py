"""R8-T4 gold / ASX: market tables (gold day 18:00-16:59 New York, ASX day ending at the 16:29 SPI close, clock
lookups in any zone with daylight saving, > 120 h holes), the idea 17 fade, idea 20 settle momentum, idea 21 London
window short, idea 19 calendar plans, the entry-day stop of hold_trades, and random-walk runs with no edge."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round8" / "t4"))
sys.path.insert(0, str(LAB / "scripts"))
import lab_checks as lc  # noqa: E402
import r8t4_core as K  # noqa: E402
import r8t4_gx as G  # noqa: E402
import r8t4_mk as M  # noqa: E402


def local(k, i):
    return pd.Timestamp(int(k.t[i]) * 60 * 10 ** 9, tz="UTC").tz_convert(k.tz)


def gold_rw(n=15, seed=1, start="2015-03-02"):
    return M.LMkt(lc.random_walk_bars(n, seed=seed, start=start, session="24h", price0=1200.0), "GOLD")


def test_gold_day_boundaries():
    k = gold_rw()
    assert str(k.dates[0]) == "2015-03-02" and len(k) == 15
    for j in range(len(k)):
        assert local(k, k.rth_last[j]).strftime("%H:%M") == "16:59"
        assert local(k, k.rth_last[j]).date() == pd.Timestamp(k.dates[j]).date()
    # Tuesday's day starts with Monday's 17:00 bar; Monday 9 Mar starts with Friday's 17:00 bar
    j = int(np.flatnonzero(k.dates == np.datetime64("2015-03-10"))[0])
    assert local(k, k.rth_first[j]).strftime("%Y-%m-%d %H:%M") == "2015-03-09 17:00"
    j = int(np.flatnonzero(k.dates == np.datetime64("2015-03-09"))[0])
    assert local(k, k.rth_first[j]).strftime("%Y-%m-%d %H:%M") == "2015-03-06 17:00"
    assert np.isclose(k.dC[j], k.c[k.rth_last[j]]) and np.isclose(k.xO[j], k.o[k.rth_first[j]])
    assert np.allclose(np.round(k.c / 0.1) * 0.1, k.c)            # MGC tick


def test_clock_lookup_with_daylight_saving():
    k = gold_rw(30, start="2015-03-02")
    # 27 Mar 2015: London on GMT, New York on EDT -> London 10:00 = 06:00 NY; 31 Mar: London BST -> 05:00 NY
    for day, ny in (("2015-03-27", "05:59"), ("2015-03-31", "04:59")):
        j = int(np.flatnonzero(k.dates == np.datetime64(day))[0])
        i = k.before([j], 1000, tz="Europe/London")[0]
        assert local(k, i).strftime("%H:%M") == ny
    j = int(np.flatnonzero(k.dates == np.datetime64("2015-03-31"))[0])
    assert local(k, k.before([j], 1410)[0]).strftime("%H:%M") == "14:09"
    assert local(k, k.at([j], 1400)[0]).strftime("%H:%M") == "14:00"


def test_asx_hole_closes_daily_hold():
    m = lc.random_walk_bars(20, seed=3, start="2016-01-04", session="24h", price0=5000.0)
    ts = pd.to_datetime(m.ts_event)
    cut = (ts > pd.Timestamp("2016-01-12 06:00", tz="UTC")) & (ts < pd.Timestamp("2016-01-19 00:00", tz="UTC"))
    k = M.LMkt(m[~cut].reset_index(drop=True), "ASX")
    assert k.hole_before.sum() == 1
    h = int(np.flatnonzero(k.hole_before)[0])
    D = k.daily()
    tr, _ = K.hold_trades(D, np.array([h - 3]), np.array([1]), 5, None)
    assert tr.dX.iloc[0] == h - 1 and tr.how.iloc[0] == 3
    for j in range(len(k)):
        assert local(k, k.rth_last[j]).strftime("%H:%M") in ("16:29", "17:00") or k.hole_before[min(j + 1, len(k) - 1)]


def test_hold_entry_day_stop():
    dates = np.arange(np.datetime64("2015-01-05"), np.datetime64("2015-02-20"))[:30]
    c = np.full(30, 100.0)
    D = K.Daily(dates, c, c + 1, c - 1, c, atr=np.full(30, 2.0))
    tr, _ = K.hold_trades(D, np.array([5]), np.array([1]), 5, 1.0, ep=np.array([100.0]),
                          ph=np.array([100.5]), pl=np.array([97.5]))
    assert tr.dX.iloc[0] == 5 and tr.xp.iloc[0] == 98.0 and tr.how.iloc[0] == 1
    tr, _ = K.hold_trades(D, np.array([5]), np.array([1]), 5, 1.0, ep=np.array([100.0]),
                          ph=np.array([100.5]), pl=np.array([99.5]))
    assert tr.dX.iloc[0] == 10 and tr.how.iloc[0] == 0


def test_sigma_prior_uses_only_earlier_eligible_days():
    x = np.arange(30, dtype=float)
    el = np.ones(30, bool); el[25] = False
    s = G.sigma_prior(x, el, n=5)
    assert np.isnan(s[4]) and np.isclose(s[5], np.std(x[0:5], ddof=1))
    assert np.isclose(s[27], np.std(x[[21, 22, 23, 24, 26]], ddof=1))


def test_gold_fade_rules():
    k = gold_rw(40, seed=7)
    for prm in ({"E": 30, "c": 0.0, "X": "17:00"}, {"E": 60, "c": 0.5, "X": "next03:00"}):
        tr, m, base = G.gold17_alldays(k, prm, None)
        assert len(tr) > 5
        for _, r in tr.iterrows():
            j = int(r.dE)
            i10 = k.before([j], 1410)[0]; iE = k.before([j], G.add_min(1400, prm["E"]))[0]
            mv = k.c[iE] / k.c[i10] - 1
            assert r.side == -np.sign(mv) and r.ep == k.c[iE]
            i0 = k.at([j], 1400)[0]
            hi, lo = k.h[i0:iE + 1].max(), k.l[i0:iE + 1].min()
            if r.how == 0:
                want = k.before([j], 1700)[0] if prm["X"] == "17:00" else k.before([j + 1], 300)[0]
                assert r.xp == k.c[want]
                if r.side < 0:
                    assert k.h[iE + 1:want + 1].max() < hi + 0.5 * (hi - lo)
            else:
                assert r.how == 1
                assert np.isclose(abs(r.xp - (hi + 0.5 * (hi - lo) if r.side < 0 else lo - 0.5 * (hi - lo))), 0) \
                    or (r.side < 0 and r.xp > hi) or (r.side > 0 and r.xp < lo)


def test_rba_fade_skips_thin_window():
    m = lc.random_walk_bars(30, seed=11, start="2016-02-01", session="24h", price0=5000.0)
    k = M.LMkt(m, "ASX")
    tr, _, base = G.rba17_alldays(k, "R", {"E": 15, "c": 0.0, "X": "16:25"}, None)
    assert len(tr) >= 20
    j = 10
    t0 = M.utc_minutes(k.dates[[j]], 1500, "Australia/Sydney")[0]
    t1 = M.utc_minutes(k.dates[[j]], 1600, "Australia/Sydney")[0]
    keep = ~((k.t >= t0) & (k.t < t1))
    mm = m.copy()
    tsu = pd.DatetimeIndex(pd.to_datetime(mm.ts_event, utc=True)).as_unit("ns").asi8 // 60_000_000_000
    k2 = M.LMkt(mm[~((tsu >= t0) & (tsu < t1))].reset_index(drop=True), "ASX")
    tr2, _, base2 = G.rba17_alldays(k2, "R", {"E": 15, "c": 0.0, "X": "16:25"}, None)
    assert base[j] and not base2[j] and j not in set(tr2.dE.astype(int))
    for _, r in tr.iterrows():
        jj = int(r.dE)
        assert local(k, k.before([jj], 1430)[0]).strftime("%H:%M") == "14:29"
        assert r.ep == k.c[k.before([jj], 1445)[0]]


def test_i20_follows_rest_of_day_move():
    k = gold_rw(40, seed=4)
    tr = G.i20_trades(k, 0.0)
    assert len(tr) >= 35
    for _, r in tr.iterrows():
        j = int(r.dE)
        s = k.c[k.before([j], 1300)[0]] / k.c[k.before([j - 1], 1330)[0]] - 1
        assert r.side == np.sign(s) and r.ep == k.c[k.before([j], 1300)[0]] and r.xp == k.c[k.before([j], 1330)[0]]
    assert len(G.i20_trades(k, 1.5)) < len(tr)


def test_i21_london_windows():
    k = gold_rw(30, seed=5, start="2015-03-02")
    tr = G.i21_trades(k, {"win": "both", "exit": "+5"})
    assert (tr.side == -1).all() and len(tr) == 2 * len(k)
    am = tr.iloc[::2]
    for _, r in am.head(5).iterrows():
        j = int(r.dE)
        assert r.ep == k.c[k.before([j], 1000, tz="Europe/London")[0]]
        assert r.xp == k.c[k.before([j], 1035, tz="Europe/London")[0]]
    assert G.placebo_starts() == [700, 730, 800, 830, 900, 1100, 1130, 1200, 1230, 1300, 1330, 1530, 1600]
    pr = G.placebo_pairs()
    assert len(pr) == 136 and (700, 730) not in pr and (700, 800) in pr


def test_i19_plans():
    dates = np.array(pd.bdate_range("2015-01-01", "2015-04-30").values.astype("datetime64[D]"))
    a, side, H = G.i19_plan("a", {"hold": "last2", "clock": "close"}, dates)
    assert H == 2 and (side == 1).all()
    assert [str(dates[x + H]) for x in a] == ["2015-01-30", "2015-02-27", "2015-03-31", "2015-04-30"]
    assert str(dates[a[0]]) == "2015-01-28"
    a, side, H = G.i19_plan("a", {"hold": "last2+first1", "clock": "close"}, dates)
    assert H == 3 and str(dates[a[0] + H]) == "2015-02-02" and len(a) == 3
    fest = {"all": np.array(["2015-02-19", "2015-12-25"], "datetime64[D]"), "asian": np.array(["2015-02-19"], "datetime64[D]")}
    a, side, H = G.i19_plan("b", {"start": -2, "fest": "all"}, dates, fest)
    assert H == 4 and [str(dates[x]) for x in a] == ["2015-02-17"]
    og = (np.array(["2015-01-27", "2015-02-23"], "datetime64[D]"), np.array([2, 3]))
    a, side, H = G.i19_plan("c", {"months": "active"}, dates, None, og)
    assert H == 5 and (side == -1).all() and [str(dates[x + H]) for x in a] == ["2015-01-27"]


def test_random_walk_gold_rules_show_no_edge():
    ts = {"17": [], "20": [], "21": []}
    for seed in range(6):
        k = gold_rw(160, seed=50 + seed, start="2014-01-06")
        tr, _, _ = G.gold17_alldays(k, {"E": 30, "c": 0.0, "X": "17:00"}, None)
        tr20 = G.i20_trades(k, 0.0)
        tr21 = G.i21_trades(k, {"win": "both", "exit": "start"})
        for key, t in (("17", tr), ("20", tr20), ("21", tr21)):
            r = t.side * (t.xp / t.ep - 1)
            ts[key].append(r.mean() / (r.std(ddof=1) / np.sqrt(len(r))))
    for key, v in ts.items():
        assert abs(np.mean(v)) < 1.2, (key, v)
