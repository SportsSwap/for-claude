"""Tests for R7-T1's idea builders (scripts/research_bots/round7/t1/r7t1_ideas.py): declared grid sizes, the
neighbour rule, NYSE holiday events, and a random-walk run of every idea's versions showing no edge."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round7" / "t1"))
import r7t1_data as rd  # noqa: E402
import r7t1_engine as en  # noqa: E402
import r7t1_ideas as ri  # noqa: E402


def test_grid_sizes_match_declarations():
    sizes = {i: len(ri.versions(i)) for i in ri.IDEAS}
    assert sizes == {"weak_close_night": 448, "dip_limit_day": 600, "close_pressure_fade": 36, "last_hour_fade": 12,
                     "weak_mornings": 18, "pre_holiday": 6, "fear_night": 8}
    for i in ri.IDEAS:
        names = [p["name"] for p in ri.versions(i)]
        assert ri.MAIN[i] in names and len(set(names)) == len(names)


def test_neighbours_respect_categories_and_exit_groups():
    vs = ri.versions("weak_close_night")
    by = {p["name"]: p for p in vs}
    p = by["T=T2|E=E1|X=X4|S=S0|G=G0"]
    assert ri.neighbours_ok(p, by["T=T2|E=E1|X=X3|S=S0|G=G0"])
    assert not ri.neighbours_ok(p, by["T=T2|E=E1|X=X5|S=S0|G=G0"])      # time exit vs limit exit group
    assert not ri.neighbours_ok(p, by["T=T3|E=E1|X=X4|S=S0|G=G0"])      # trigger is categorical
    assert ri.neighbours_ok(p, by["T=T2|E=E2|X=X4|S=S0|G=G0"])
    vals = np.arange(len(vs), dtype=float)
    sc = ri.robust_scores(vs, vals)
    assert np.isfinite(sc).all()


def test_holiday_events_2024():
    dates = pd.bdate_range("2024-01-02", "2024-12-31")
    hol = set(ri.nyse_holidays(2024, 2024))
    dates = pd.DatetimeIndex([d for d in dates if d not in hol])
    ev = ri.holiday_events(dates)
    got = {d.strftime("%m-%d") for d, e in zip(dates, ev) if e}
    for need in ("01-12", "02-16", "03-28", "05-24", "06-18", "07-02", "07-03", "08-30", "11-27", "12-23", "12-24",
                 "12-31"):
        assert need in got, need
    assert "11-29" not in got and "07-05" not in got


@pytest.fixture(scope="module")
def synth():
    return [rd.synthetic_market(700, seed=s, warm=230) for s in range(1, 17)]


def test_random_walk_every_idea_shows_no_edge(synth):
    """Each idea on 16 independent random-walk markets: per market, the mean over (sampled) versions of the gross
    return per trade less the walk's own realised drift over the bars held (a long-only rule on one walk otherwise
    just shows that walk's trend). The 16 market means are independent: |t| across them must be < 3.5.
    VIX/VXN come from Yahoo dates (unrelated to the walk)."""
    for idea in ri.IDEAS:
        vs = ri.versions(idea)[::max(1, len(ri.versions(idea)) // 40)]
        per = []
        for M in synth:
            ctx = ri.Ctx(M)
            mu = np.log(M.P["pc"][-1] / M.P["pc"][0]) / len(M.P["pc"])
            xs = []
            for p in vs:
                tab, sig = ri.build(ctx, p)
                tr = en.simulate(M.P, ri.to_requests(tab, sig, M.lab))
                if len(tr) < 3:
                    continue
                held = (tr.i_out - tr.i_in).to_numpy()
                x = (tr.pts.to_numpy() / tr.px_in.to_numpy() - tr.side.to_numpy() * mu * held) * 1e4
                xs.append(x.mean())
            if xs:
                per.append(np.mean(xs))
        a = np.array(per)
        assert len(a) >= 10, idea
        t = a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))
        assert abs(t) < 3.5, (idea, t, a.mean())
