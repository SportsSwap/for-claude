"""R8-T3 ideas 12-15: rule pieces (event calendar, EOFY dates, stretch gate with no look-ahead, noise-area state
machine, idea-12 signal spec) and random-walk runs of every simulator that must show no edge."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB / "scripts" / "research_bots" / "round8" / "t3"))
import r8t3_data as D  # noqa: E402
import r8t3_i12 as I12  # noqa: E402
import r8t3_i13 as I13  # noqa: E402
import r8t3_i14 as I14  # noqa: E402
import r8t3_i15 as I15  # noqa: E402
import r8t3_stats as S  # noqa: E402


def cal(start, end):
    d = pd.bdate_range(start, end)
    return pd.DataFrame({"date": d, "close": np.arange(len(d), dtype=float) + 100})


def test_event_days_third_friday_and_msci():
    ev, kd = I15.event_days(cal("2025-01-01", "2025-12-31"))
    sp = ev[kd == "SP"].astype(str).tolist()
    ms = ev[kd == "MSCI"].astype(str).tolist()
    assert sp == ["2025-03-21", "2025-06-20", "2025-09-19", "2025-12-19"]
    assert ms == ["2025-02-28", "2025-05-30", "2025-08-29", "2025-11-28"]


def test_eofy_dates():
    out = I15.eofy_dates(cal("2025-06-01", "2025-07-31"), 3, 10)
    y, a, b = out[0]
    assert str(a.date()) == "2025-06-26" and str(b.date()) == "2025-07-14"


def test_stretch_gate_uses_closes_before_the_day():
    v = pd.DataFrame({"date": pd.bdate_range("2020-01-01", periods=30), "close": [10.0] * 29 + [100.0]})
    dates = v.date.to_numpy().astype("datetime64[D]")
    gate, fb = I13.stretch_gate(dates, v, v)
    assert not gate[29]                     # the jump on day 29 is not known on day 29
    nxt = np.array([dates[-1] + np.timedelta64(1, "D")])
    g2, _ = I13.stretch_gate(nxt, v, v)
    assert g2[0]


class FakePx(I14.Px):
    def __init__(self, prices, prev):
        nd = prices.shape[0]
        self.C = np.full((nd, D.NS), np.nan)
        self.prevC = prev
        self.dates = np.datetime64("2020-01-01") + np.arange(nd).astype("timedelta64[D]")
        self.valid = {T: np.ones(nd, bool) for T in I14.TS + ["16:30"]}
        self.C[:, :] = prices


def test_noise_area_long_then_exit_inside():
    nd = 30
    base = np.full((nd, D.NS), 100.0)
    # quiet days: price wiggles 0.1% after the anchor; last day: rises 1% by 10:30 and stays, then falls back at 12:00
    rng = np.random.default_rng(0)
    for d in range(nd - 1):
        base[d, D.slot("10:10"):] = 100 * (1 + rng.choice([-0.001, 0.001], D.NS - D.slot("10:10")))
    last = base[-1]
    last[D.slot("10:10") - 1] = 100.0
    last[D.slot("10:10"):] = 101.0
    last[D.slot("12:00") - 1:] = 100.0
    px = FakePx(base, np.full(nd, 100.0))
    t = I14.noise_trades(px, 1.0, 14, "16:25", 0)
    t = t[t.day == nd - 1]
    assert len(t) == 1 and t.side.iloc[0] == 1 and t.ep.iloc[0] == 101.0 and t.xp.iloc[0] == 100.0


def test_random_walk_no_edge_all_ideas():
    import r8t3_rw as RW
    g, es, nq = RW.worlds(7, n_days=700)
    F = I12.features(g, es, nq)
    sh = []
    for v in I12.versions():
        t = I12.run_version(v, F, g)
        sh.append(S.period_row(t, g.dates, "gross")["sh_all"])
    for mod in (I13, I14, I15):
        for name, t in mod.rw_runs(g, es):
            sh.append(S.period_row(t, g.dates, "gross")["sh_all"])
    sh = np.asarray(sh)
    assert len(sh) == 175 + 27 + 22 + 6
    assert abs(np.nanmean(sh)) < 0.35 and np.nanmean(np.abs(sh) > 1.5) < 0.1


def test_i12_spec_signals_only_on_gap_downs():
    g, es, nq = __import__("r8t3_rw").worlds(8, n_days=400)
    F = I12.features(g, es, nq)
    v = [x for x in I12.versions() if x["name"] == "D3 U0|G0.5|E1|X1|Snone"][0]
    sp = I12.spec(v, F, g)
    assert len(sp["day"]) > 5
    assert np.all(F["g14"][sp["day"]] <= -0.5) and np.all(F["valid"][sp["day"]])
