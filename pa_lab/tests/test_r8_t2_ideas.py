"""Round 8 tester t2: idea builders (clock alignment, noise area logic) and the random-walk no-edge check."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "round8" / "t2"))
import lab_checks as lc  # noqa: E402
import r8t2_data as D  # noqa: E402
import r8t2_engine as E  # noqa: E402
import r8t2_ideas as I  # noqa: E402
import r8t2_stats as S  # noqa: E402


@pytest.fixture(scope="module")
def rw():
    m = lc.random_walk_bars(260, seed=3, start="2019-01-07", session="24h", price0=1500.0, sigma=0.0003)
    m = m[(m.ts_event.dt.tz_convert(D.NY).dt.hour != 17)].reset_index(drop=True)
    return D.build_grid(m)


def slot(i):
    return np.asarray(i) % D.W


def test_i6_clock_alignment(rw):
    vs = I.i6_versions(rw, families=("B",))
    v, sp = next((v, s) for v, s in vs if v["name"] == "B|E2|X1=03:00|MonThu|S=none")
    assert set(slot(sp["a"])) == {5} and set(slot(sp["x"])) == {539}
    assert (sp["a"] // D.W == sp["x"] // D.W).all()
    v, sp = next((v, s) for v, s in vs if v["name"] == "B|E0|X4=08:20|all|S=none")
    assert set(slot(sp["a"])) == {1169} and set(slot(sp["x"])) == {859}
    assert ((sp["x"] // D.W) - (sp["a"] // D.W) == 1).all()


def test_i7_and_i10_alignment(rw):
    v, sp = next((v, s) for v, s in I.i7_versions(rw) if v["name"] == "r0.0|E2|X1|S=none")
    assert set(slot(sp["a"])) == {540} and set(slot(sp["x"])) == {1169} and (sp["side"] == -1).all()
    v, sp = next((v, s) for v, s in I.i10_versions(rw) if v["name"] == "K|05:45|T2_16:00")
    assert set(slot(sp["a"])) == {ny := D.ny_slot("06:00")} and set(slot(sp["b"])) == {ny + 179}


def test_i8_london_range_end_moves_with_dst(rw):
    v, sp = next((v, s) for v, s in I.i8_versions(rw) if v["name"] == "S1|B|touch|stopB|none|19:00")
    days = rw["days"][sp["a"] // D.W]
    s = slot(sp["a"])
    # range B ends 06:00 London = 01:00 NY normally (slot 420), 02:00 NY when the US is on summer time and the UK
    # is not yet (slot 480)
    sh = ((days >= np.datetime64("2019-03-11")) & (days <= np.datetime64("2019-03-29"))) | \
        ((days >= np.datetime64("2019-10-28")) & (days <= np.datetime64("2019-11-01")))
    assert set(s[~sh]) == {420} and set(s[sh]) == {480}


def test_noise_area_long_then_inside_exit():
    nd, K = 30, len(I.TAUS)
    ia = np.arange(nd) * 600
    C = np.full(nd * 600 + 600, 100.0)
    P = np.full((nd, K), 100.0)
    P[-1, 0] = 101.0          # 08:30 check above the band -> long
    P[-1, 1] = 101.0          # 09:00 still above
    P[-1, 2] = 100.0          # 09:30 back inside -> E1 exit
    U = np.full((nd, K), 100.5); Lo = np.full((nd, K), 99.5)
    ok = np.zeros(nd, bool); ok[-1] = True
    tT = np.full(nd, 300)
    sd, ei, ep, xi, xp = I._noise(C, ia, P, U, Lo, tT, ok, False, True)
    assert list(sd) == [1] and ep[0] == 101 and xp[0] == 100 and xi[0] - ia[-1] == 90
    sd, ei, ep, xi, xp = I._noise(C, ia, P, U, Lo, tT, ok, False, False)     # E2: held to 13:00
    assert list(sd) == [1] and xi[0] - ia[-1] == 300
    P[-1, 3] = 99.0           # 10:00 below the lower band: flip short (both) / flat (long only)
    sd, *_ = I._noise(C, ia, P, U, Lo, tT, ok, False, False)
    assert list(sd) == [1, -1]
    sd, *_ = I._noise(C, ia, P, U, Lo, tT, ok, True, False)
    assert list(sd) == [1]


def test_i11_events_and_direction(rw):
    d = np.arange(20, 200, 10)
    vs = I.i11_versions(rw, events=d)
    v, sp = next((v, s) for v, s in vs if v["name"] == "E5|c0.0|X2|S=P0")
    assert set(slot(sp["a"])) == {D.ny_slot("08:34")}
    p0 = rw["C"][sp["a"] - 5]
    assert np.all(np.sign(rw["C"][sp["a"]] - p0) == sp["side"])
    assert np.allclose(sp["sabs_l"], p0)


def test_random_walk_no_edge_all_ideas():
    """Every simulator on driftless random walks: gross mean per trade near zero (pooled t within +/-3)."""
    rows = []
    for seed in (11, 12):
        m = lc.random_walk_bars(180, seed=seed, start="2018-01-08", session="24h", price0=1500.0, sigma=0.0003)
        m = m[(m.ts_event.dt.tz_convert(D.NY).dt.hour != 17)].reset_index(drop=True)
        G = D.build_grid(m)
        items = I.i6_versions(G) + I.i7_versions(G) + I.i8_versions(G) + I.i10_versions(G) + \
            I.i11_versions(G, events=np.arange(25, 170, 7))
        for (v, _), t in zip(items, S.run_versions(G, items)):
            if len(t["ep"]) > 20:
                g = E.gross(t) / t["ep"] * 1e4
                rows.append((v["idea"], g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))))
        for v, t in I.i9_versions(G):
            if len(t["ep"]) > 20:
                g = E.gross(t) / t["ep"] * 1e4
                rows.append((9, g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))))
    tv = np.array([r[1] for r in rows])
    assert len(tv) > 100
    assert abs(np.mean(tv)) < 1.0 and np.mean(np.abs(tv) > 3) < 0.05


def test_slot_shuffle_grid_keeps_shape_and_levels(rw):
    import r8t2_report as R
    G2 = R.slot_shuffle_grid(rw, np.random.default_rng(5))
    assert G2["C"].shape == rw["C"].shape and np.all(G2["C"] > 0)
    assert np.all(G2["H"] >= np.maximum(G2["O"], G2["C"]) - 1e-9) and np.all(G2["L"] <= np.minimum(G2["O"], G2["C"]) + 1e-9)
    assert G2["C"][0] == rw["C"][0] and not np.allclose(G2["C"], rw["C"])
    assert not np.isnan(G2["atr_prev"][20:]).any()
