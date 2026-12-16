"""R3-S1 luck-test helpers: array robust score (= lab_checks.robust), slot-shuffled base bars, shuffle statistics."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "s1_pullbacks"))
import lab_checks as lc  # noqa: E402
import s1_luck as L  # noqa: E402
import s1_bars as B  # noqa: E402


def test_robust_nd_equals_lab_checks_robust():
    rng = np.random.default_rng(0)
    a = rng.normal(size=(3, 2, 4, 2))
    ref = lc.robust({ix: a[ix] for ix in np.ndindex(a.shape)})
    out = L.robust_nd(a)
    assert all(np.isclose(out[ix], ref[ix]) for ix in np.ndindex(a.shape))


def test_shuffled_base_keeps_slots_days_and_first_gaps_and_moves_prices():
    m = lc.random_walk_bars(30, seed=2, start="2020-01-06", session="24h", price0=8000.0)
    b = B.base_bars(m)
    s = L.shuffled_base(b, np.random.default_rng(1), tick=0.25)
    assert len(s) == len(b) and (s.slot.to_numpy() == b.slot.to_numpy()).all()
    assert (s.sess.to_numpy() == b.sess.to_numpy()).all()
    assert not np.allclose(s.c.to_numpy(), b.c.to_numpy())
    assert (s.h >= s[["o", "c"]].max(axis=1)).all() and (s.l <= s[["o", "c"]].min(axis=1)).all()
    assert np.allclose((s[["o", "h", "l", "c"]].to_numpy() / 0.25) % 1, 0)
    again = L.shuffled_base(b, np.random.default_rng(1), tick=0.25)
    assert np.array_equal(again.c.to_numpy(), s.c.to_numpy())


def test_shuffle_stats_take_family_max_and_repick():
    # two ideas x 2 tf x full factorial of the other dims would be big; use the real layout helper on a tiny grid
    g = pd.DataFrame({"idea": ["a"] * 4 + ["b"] * 4, "tf": [0, 0, 1, 1] * 2, "A": [0, 1, 0, 1] * 2,
                      "p1_sh_real": [0.1, 0.5, 0.2, 0.0, 0.9, 0.1, 0.1, 0.1], "p1_trades": [50] * 7 + [10],
                      "p23_sh_real": [1.0, 0.3, -0.2, 2.0, 0.4, 0.0, 0.0, 3.0]})
    st = L.shuffle_stats(g, dims=("tf", "A"), sizes=(2, 2))
    assert st["max_all"] == 3.0
    assert st["max_eligible"] == 2.0
    # idea a robust: (0,0): mean(.1,.5,.2)=.267, (0,1): mean(.5,.1,0)=.2, (1,0): mean(.2,.1,0)=.1, (1,1): .233
    assert st["repick_a"] == 1.0
    # idea b: (0,0): mean(.9,.1,.1)=.367 best -> 0.4
    assert st["repick_b"] == 0.4 and st["repick_max"] == 1.0


def test_deflated_sharpe_matches_round2_code():
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "two_breaks" / "round2"))
    import tb2
    for args in ((1.2, 2000, 1000, 0.5, -0.3, 6.0), (0.4, 800, 50, 0.3, 0.0, 3.0)):
        assert np.allclose(L.deflated_sharpe(*args), tb2.deflated_sharpe(*args))
