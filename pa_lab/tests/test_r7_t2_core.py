"""R7-T2 core: extended grid, joint slot shuffle, cost accounting (results/research_bots/round7/t2/COMMON_DECLARATION.md)."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "round7" / "t2"))
import r7t2_core as core  # noqa: E402

NY = "America/New_York"


def minutes(start_local, n, price=100.0, step=0.0):
    ts = pd.date_range(start_local, periods=n, freq="1min", tz=NY).tz_convert("UTC")
    p = price + step * np.arange(n)
    return pd.DataFrame({"ts_event": ts, "open": p, "high": p + 0.5, "low": p - 0.5, "close": p, "volume": 1.0})


def test_ext_grid_layout_monday_uses_sunday_evening_and_rth_part_matches():
    # Friday RTH, then Sunday 18:00 - Monday 16:00
    fri = minutes("2024-03-08 09:30", 390, 100.0)
    sun = minutes("2024-03-10 18:00", 1320, 200.0, 0.01)        # spans the DST switch? 10 Mar 2024 is DST day
    m = pd.concat([fri, sun], ignore_index=True)
    days = np.array([dt.date(2024, 3, 8).toordinal(), dt.date(2024, 3, 11).toordinal()])
    e = core.build_ext(m, days)
    assert e["c"].shape == (2, core.EXT)
    # Friday has no evening minutes in the data: they are filled flat from the first real price (bfill on row 0)
    assert e["present"][0, :core.RTH0].sum() == 0 and e["present"][0, core.RTH0:].all()
    assert np.isclose(e["c"][0, core.RTH0], 100.0)
    # Monday column 0 = Sunday 18:00 New York
    assert np.isclose(e["o"][1, 0], 200.0)
    g = core.rth_grid(e)
    assert g.c.shape == (2, 390)
    assert np.isclose(g.o[1, 0], e["o"][1, core.RTH0])
    assert np.isclose(g.prev[1], 100.0)


def test_ext_grid_leading_gap_filled_with_prior_close():
    d1 = minutes("2024-03-05 09:30", 390, 100.0)
    d2 = minutes("2024-03-05 20:00", 60, 105.0)                 # evening before 6 Mar starts at 20:00 only
    d2b = minutes("2024-03-06 09:30", 390, 106.0)
    m = pd.concat([d1, d2, d2b], ignore_index=True)
    days = np.array([dt.date(2024, 3, 5).toordinal(), dt.date(2024, 3, 6).toordinal()])
    e = core.build_ext(m, days)
    assert np.isclose(e["c"][1, 0], 100.0) and np.isclose(e["c"][1, 119], 100.0)   # 18:00-19:59 flat at prior close
    assert np.isclose(e["o"][1, 120], 105.0)
    assert not e["present"][1, 119] and e["present"][1, 120]


def test_joint_index_single_market_matches_lab_slot_shuffle():
    rng0 = np.random.default_rng(5)
    n, K = 30, 20
    c = 100 * np.exp(np.cumsum(rng0.normal(0, 0.001, n * K)))
    o = np.r_[100, c[:-1]] * np.exp(rng0.normal(0, 0.0002, n * K))
    h = np.maximum(o, c) * 1.0005
    l = np.minimum(o, c) * 0.9995
    day = np.repeat(np.arange(n), K); k = np.tile(np.arange(K), n)
    ref = core.lc.slot_shuffle(o, h, l, c, day, k, 1, np.random.default_rng(9))
    idx = core.joint_index(day, k, 1, np.random.default_rng(9))
    got = core.apply_index(o, h, l, c, idx, day, 1)
    for a, b in zip(ref, got):
        assert np.allclose(a, b)


def test_joint_index_same_source_for_both_markets():
    rng0 = np.random.default_rng(1)
    n, K = 10, 8
    day = np.repeat(np.arange(n), K); k = np.tile(np.arange(K), n)
    idx = core.joint_index(day, k, 1, rng0)
    assert (k[idx[1:]] == k[1:]).all()                           # same slot
    c1 = np.exp(np.cumsum(rng0.normal(0, 0.01, n * K))); c2 = c1 ** 1.5
    a = core.apply_index(c1, c1, c1, c1, idx, day, 1)[3]
    b = core.apply_index(c2, c2, c2, c2, idx, day, 1)[3]
    assert np.allclose(np.log(b / b[0]), 1.5 * np.log(a / a[0]))  # the link survives


def test_costs_main_x2_bad_and_pair_rows():
    tr = core.frame(day=[10, 10, 11], side=[1, -1, 1], entry=[100.0, 50.0, 200.0], exit=[104.0, 49.0, 199.0],
                    ebar=[0, 0, 5], xbar=[10, 10, 9], risk=[2.0, 1.0, 2.0], et=[1, 1, 0], xt=[1, 0, 0],
                    qty=[1, 2, 1], upt=[2.0, 5.0, 2.0], cpt=[1.12, 0.75, 1.12], ref=[200.0, 200.0, 400.0],
                    tid=[0, 0, 1], mkt=["NQ", "ES", "NQ"])
    u = core.usd(tr, "main")
    assert np.allclose(u, [(4 - 1.12) * 2, 2 * (1 - 0.75) * 5, (-1 - 1.12) * 2])
    assert np.allclose(core.usd(tr, "x2"), [(4 - 2.24) * 2, 2 * (1 - 1.5) * 5, (-1 - 2.24) * 2])
    # bad fills: +0.5 pt per stop/market side (et/xt == 1)
    assert np.allclose(core.usd(tr, "bad"), [(4 - 1.12 - 1.0) * 2, 2 * (1 - 0.75 - 0.5) * 5, (-1 - 1.12) * 2])
    p = core.pct(tr, "main")
    assert np.allclose(p, u / tr["ref"].to_numpy() * 100)
    per = core.per_trade(tr, "main")
    assert len(per) == 2 and np.isclose(per["usd"].iloc[0], u[0] + u[1])
    days = np.array([10, 11, 12])
    d = core.daily(tr, days, "main")
    assert np.isclose(d[0], p[0] + p[1]) and np.isclose(d[2], 0)


def test_dollar_report_fields():
    tr = core.frame(day=[core.d(2020, 1, 2), core.d(2020, 2, 3), core.d(2021, 1, 4)], side=[1, -1, 1],
                    entry=[100.0, 100.0, 100.0], exit=[110.0, 105.0, 103.0], risk=1.0, mkt="NQ")
    days = np.array([core.d(2020, 1, 2), core.d(2020, 2, 3), core.d(2021, 1, 4)])
    rep = core.dollar_report(tr, days, "main")
    assert rep["trades"] == 3
    assert rep["per_year"][2020] == round((10 - 1.12) * 2 + (-5 - 1.12) * 2)
    assert rep["longest_losing_streak"] == 1
    assert rep["sells"]["trades"] == 1
    assert "avg_usd_per_trade" in rep


def test_session_grid_other_timezone_and_min_share():
    a = minutes("2024-03-05 09:00", 120, 50.0).assign(ts_event=lambda d: d.ts_event)  # New York clock, reused below
    tk = pd.date_range("2024-03-05 09:00", periods=360, freq="1min", tz="Asia/Tokyo").tz_convert("UTC")
    m = pd.DataFrame({"ts_event": tk, "open": 10.0, "high": 11.0, "low": 9.0, "close": 10.5, "volume": 1.0})
    m = m[~((m.ts_event.dt.tz_convert("Asia/Tokyo").dt.hour == 11) & (m.ts_event.dt.tz_convert("Asia/Tokyo").dt.minute >= 30) |
            (m.ts_event.dt.tz_convert("Asia/Tokyo").dt.hour == 12) & (m.ts_event.dt.tz_convert("Asia/Tokyo").dt.minute < 30))]
    g = core.session_grid(m, "Asia/Tokyo", 540, 360, min_share=0.8)
    assert g.c.shape == (1, 360) and g.days[0] == dt.date(2024, 3, 5).toordinal()
    assert core.session_grid(m, "Asia/Tokyo", 540, 360, min_share=0.9).c.shape[0] == 0
    assert len(a) == 120
