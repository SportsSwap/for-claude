"""Tests for R3-D1's day-shuffle null and fast daily pnl (scripts/research_bots/round3/d1_dip/d1luck.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round3" / "d1_dip"))
import d1lib as dl  # noqa: E402
import dipcore as dc  # noqa: E402
import d1ideas as ide  # noqa: E402
import d1luck as lk  # noqa: E402


def bars(n=300, seed=0):
    d = dl.random_walk_daily(n, seed=seed)
    return [d[x].to_numpy(float) for x in ("open", "high", "low", "close")]


def test_identity_shuffle_keeps_prices():
    o, h, l, c = bars()
    idx = np.arange(len(c))
    o2, h2, l2, c2 = lk.shuffle_days(o, h, l, c, 100, idx)
    for a, b in ((o, o2), (h, h2), (l, l2), (c, c2)):
        np.testing.assert_allclose(a, b, rtol=1e-12)


def test_shuffle_moves_come_from_source_days_and_past_is_untouched():
    o, h, l, c = bars()
    rng = np.random.default_rng(1)
    idx = np.arange(len(c)); idx[100:] = rng.integers(100, len(c), len(c) - 100)
    o2, h2, l2, c2 = lk.shuffle_days(o, h, l, c, 100, idx)
    np.testing.assert_allclose(c2[:100], c[:100])
    t = 150; s = idx[t]
    assert np.log(c2[t] / o2[t]) == pytest.approx(np.log(c[s] / o[s]))
    assert np.log(o2[t] / c2[t - 1]) == pytest.approx(np.log(o[s] / c[s - 1]))
    assert np.log(h2[t] / o2[t]) == pytest.approx(np.log(h[s] / o[s]))


def test_joint_source_index_uses_same_source_date_for_both_markets():
    da = pd.bdate_range("2021-01-04", periods=60); db = da.delete([10, 40])
    ia, ib = lk.joint_index([da, db], pd.Timestamp("2021-02-01"), np.random.default_rng(3))
    sa = da[ia]; sb = db[ib]
    common = set(da) & set(db)
    for t in range(len(db)):
        if db[t] >= pd.Timestamp("2021-02-01"):
            j = da.get_loc(db[t])
            assert sa[j] == sb[t] and sb[t] in common and sb[t] >= pd.Timestamp("2021-02-01")
        else:
            assert sb[t] == db[t]


def test_fast_daily_pnl_matches_slow_path():
    d = dl.random_walk_daily(1500, seed=4)
    F = ide.features(d)
    mask = np.ones(len(d), bool); mask[:300] = False
    for p in ide.versions("rsi25_tps")[::50] + ide.versions("ibs")[::80]:
        b = ide.build(F, p); b["entry"] = b["entry"] & mask
        tr = ide.run_version(F, p, built=b)
        slow = dc.book(tr, dc.net_pct(tr, pts_cost=1.12), len(d)) if len(tr) else np.zeros(len(d))
        fast = lk.daily_pnl(F, p, b, 1.12)
        np.testing.assert_allclose(fast, slow, atol=1e-12)
