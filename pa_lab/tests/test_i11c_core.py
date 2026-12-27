"""Hand cases, no look-ahead, half days, dates and a random walk for the i11c rules (I10, I11, I18)."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

LAB = Path(__file__).resolve().parents[1]
for p in (LAB / "scripts", LAB / "scripts" / "research_bots" / "intraday11"):
    sys.path.insert(0, str(p))
import i11c_core as C  # noqa: E402
import lab_checks as lc  # noqa: E402


def flat(n=40, price=100.0, rng=1.0, start=dt.date(2021, 3, 1)):
    cal = np.array([x.toordinal() for x in pd.bdate_range(start, periods=n).date])
    o = np.full((n, 390), price)
    return {"cal": cal, "send": np.full(n, 390), "o": o.copy(), "h": o + rng / 2, "l": o - rng / 2, "c": o.copy(),
            "present": np.ones((n, 390), bool)}


def test_atr_and_rsi_known_before_the_day():
    a = flat(); a = C.finish(a)
    assert np.isnan(a["atr_p"][13]) and a["atr_p"][14] == pytest.approx(1.0)
    b = flat(); b["h"][30] += 50; b["c"][30, -1] += 20; b = C.finish(b)
    assert b["atr_p"][30] == pytest.approx(1.0) and b["atr_p"][31] > 4
    assert b["lbr_p"][30] == a["lbr_p"][30] or (np.isnan(b["lbr_p"][30]) and np.isnan(a["lbr_p"][30]))


def test_gap_over_five_days_does_not_enter_atr():
    a = flat()
    a["cal"][20:] += 90
    for k in "ohlc":
        a[k][20:] += 500
    a = C.finish(a)
    assert a["atr_p"][25] == pytest.approx(1.0)


def test_i10_open_to_open_and_stop():
    G = C.finish(flat())
    G["o"][30, 265] = 101.0
    G["h"][30, 265] = 101.2; G["l"][30, 265] = 100.9
    for k in "ohlc":
        G[k][30, 266:] = 103.0
    t = C.i10_trades(G, [30])
    assert (t["entry"][0], t["exit"][0], t["ebar"][0], t["xbar"][0]) == (101.0, 103.0, 265, 325)
    assert t["risk"][0] == pytest.approx(0.5)
    G["l"][30, 280] = 100.4                        # 101 - 0.5 = 100.5 touched
    t = C.i10_trades(G, [30])
    assert t["exit"][0] == pytest.approx(100.5) and t["xbar"][0] == 280 and t["hit"][0]
    G["o"][30, 280] = 99.0; G["l"][30, 280] = 98.0  # gaps through: filled at the open
    assert C.i10_trades(G, [30])["exit"][0] == 99.0
    assert C.i10_trades(G, [30], stop=0)["exit"][0] == 103.0


def test_i10_price_after_the_exit_does_not_matter():
    G = C.finish(flat())
    e = C.i10_trades(G, [30])["exit"][0]
    G["l"][30, 325:] = 1.0
    assert C.i10_trades(G, [30])["exit"][0] == e


def test_i10_skips_a_day_without_its_minutes():
    a = flat(); a["present"][30, 265] = False
    assert len(C.i10_trades(C.finish(a), [30])) == 0


def test_i11_half_day_leaves_at_1300():
    a = flat(); a["send"][30] = 210; a["present"][30, 210:] = False
    a["c"][30, 209] = 107.0; a["c"][30, 210:] = 107.0; a["c"][30, -1] = 999.0
    G = C.finish(a)
    t = C.i11_trades(G, [30, 31])
    assert t["exit"].tolist() == [107.0, 100.0] and t["xbar"].tolist() == [209, 389]
    assert t["ebar"].tolist() == [1, 1]


def test_month_positions():
    cal = np.array([x.toordinal() for x in pd.bdate_range("2021-03-01", "2021-05-28").date])
    fe, fs = C.month_pos(cal)
    i = list(cal).index(dt.date(2021, 3, 31).toordinal())
    assert fe[i] == 1 and fs[i + 1] == 1 and fs[i + 3] == 3 and fe[i - 1] == 2
    r = C.i11_rows({"cal": cal}, 1, 3)
    got = [dt.date.fromordinal(int(cal[j])).isoformat() for j in r]
    assert got[3:7] == ["2021-03-31", "2021-04-01", "2021-04-02", "2021-04-05"]


def pin(side_day=30, **kw):
    G = C.finish(flat())                            # first hour 99.5 - 100.5 -> buy 100.75, stop 99.25
    side = np.zeros(40, np.int64); side[side_day] = kw.pop("side", 1)
    return G, side


def test_i18_entry_levels_and_time_window():
    G, side = pin()
    G["h"][30, 59 + 0] = 100.5
    G["h"][30, 100] = 100.75
    t = C.i18_trades(G, side=side)
    assert t["entry"][0] == 100.75 and t["ebar"][0] == 100 and t["risk"][0] == pytest.approx(1.5)
    assert t["exit"][0] == 100.0 and t["xbar"][0] == 389
    G, side = pin(); G["h"][30, 360] = 105.0          # 15:30: orders are gone
    assert len(C.i18_trades(G, side=side)) == 0
    G, side = pin(); G["h"][30, 359] = 105.0
    assert len(C.i18_trades(G, side=side)) == 1


def test_i18_gap_through_fills_at_the_open():
    G, side = pin()
    G["o"][30, 60] = 102.0; G["h"][30, 60] = 102.5
    assert C.i18_trades(G, side=side)["entry"][0] == 102.0


def test_i18_same_minute_stop_strict_and_tradingview():
    G, side = pin()
    # open 100 is nearer the low 99.0 than the high 101.5: O-L-H-C, so the low came before the buy
    G["o"][30, 70] = 100.0; G["h"][30, 70] = 101.5; G["l"][30, 70] = 99.0; G["c"][30, 70] = 101.0
    assert C.i18_trades(G, side=side)["exit"][0] == 99.25
    t = C.i18_trades(G, side=side, tv=True)
    assert t["exit"][0] == 100.0 and t["xbar"][0] == 389
    # open nearer the high: O-H-L-C -> bought, then stopped, both ways
    G["h"][30, 70] = 100.8
    assert C.i18_trades(G, side=side, tv=True)["exit"][0] == 99.25


def test_i18_sell_side_mirror():
    G, side = pin(side=-1)
    G["l"][30, 80] = 99.0
    t = C.i18_trades(G, side=side)
    assert t["entry"][0] == 99.25 and t["side"][0] == -1
    G["h"][30, 90] = 100.8
    t = C.i18_trades(G, side=side)
    assert t["exit"][0] == 100.75 and t["xbar"][0] == 90


def test_i18_rsi_side_uses_yesterday_only():
    rng = np.random.default_rng(3)
    a = flat(60)
    walk = np.cumsum(rng.normal(0, 1, 60))[:, None]
    for k in "ohlc":
        a[k] = a[k] + walk
    G = C.finish(a)
    base = G["lbr_p"].copy()
    b = {k: v.copy() for k, v in a.items() if k in ("cal", "send", "o", "h", "l", "c", "present")}
    b["c"][40, -1] += 30
    G2 = C.finish(b)
    assert np.array_equal(base[:41], G2["lbr_p"][:41], equal_nan=True) and base[41] != G2["lbr_p"][41]


def test_fomc_list():
    o, pres = C.fomc()
    yr = pd.Series([dt.date.fromordinal(int(x)).year for x in o]).value_counts()
    assert len(o) == 103 and yr[2020] == 7 and (yr.drop(2020) == 8).all()
    s = {dt.date.fromordinal(int(x)).isoformat(): bool(p) for x, p in zip(o, pres)}
    for bad in ("2012-12-12", "2013-10-16", "2019-10-04", "2020-03-03", "2020-03-15", "2020-03-18"):
        assert bad not in s
    assert s["2018-12-19"] and not s["2018-11-08"] and s["2019-01-30"] and not s["2016-11-02"]
    assert sum(pres) == 24 + 55


def test_fomc_press_flags_match_the_saved_fed_pages():
    import html
    import re
    o, pres = C.fomc()
    mine = {dt.date.fromordinal(int(x)): bool(p) for x, p in zip(o, pres)}
    for y in range(2013, 2021):
        t = (LAB / "data" / "news" / "sources" / f"fomchistorical{y}.htm").read_text()
        flags = [("Press Conference" in p) for p in re.split(r"(?=<h5[^>]*>)", t)[1:]
                 if "Meeting" in (hd := html.unescape(re.sub(r"<[^>]+>", "", p.split("</h5>")[0])))
                 and "unscheduled" not in hd and "cancelled" not in hd]
        assert flags == [v for k, v in sorted(mine.items()) if k.year == y]


def test_shuffle_keeps_minute_year_pool_and_gaps():
    rng = np.random.default_rng(0)
    a = flat(40)
    a["c"] = a["o"] + rng.normal(0, .1, a["o"].shape)
    a["o"][:, 1:] = a["c"][:, :-1]
    a["h"] = np.maximum(a["o"], a["c"]) + .05; a["l"] = np.minimum(a["o"], a["c"]) - .05
    G = C.finish(a); S = C.shuffled(G, np.random.default_rng(1))
    r0 = np.sort(np.log(G["c"] / G["o"])[1:, 77]); r1 = np.log(S["c"] / S["o"])[1:, 77]
    assert all(np.abs(r0 - x).min() < 1e-9 for x in r1)
    g0 = G["o"][1:, 0] / G["c"][:-1, -1]; g1 = S["o"][1:, 0] / S["c"][:-1, -1]
    assert np.allclose(g0, g1)
    assert not np.allclose(S["c"], G["c"])


def test_random_walk_has_no_edge_after_costs():
    g, c = {k: [] for k in ("i10", "i11", "i18")}, {k: [] for k in ("i10", "i11", "i18")}
    for seed in range(3):
        m = lc.random_walk_bars(1000, seed=seed, start="2015-01-01", session="rth")
        cal = np.array([x.toordinal() for x in pd.bdate_range("2015-01-01", periods=1000).date])
        G = C.build(m, cal, half=set())
        for nm, t in (("i10", C.i10_trades(G, np.arange(1000))), ("i11", C.i11_trades(G, np.arange(1000))),
                      ("i18", C.i18_trades(G))):
            g[nm] += list(C.usd(t, "gross")); c[nm] += list(C.usd(t, "main"))
    for nm in g:
        x = np.array(g[nm]); t = x.mean() / x.std(ddof=1) * len(x) ** .5
        assert abs(t) < 3, (nm, t)
        assert np.mean(c[nm]) < np.mean(x)
