"""Tests for R6-T1b's day-shuffle helpers (scripts/research_bots/round6/t1b/r6t1b_shuffle.py)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round6" / "t1b"))
import r6t1b_shuffle as sh  # noqa: E402


def bars(n=50, seed=0):
    rng = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(rng.standard_normal(n) * 0.01)); o = c * np.exp(rng.standard_normal(n) * 0.003)
    return o, np.maximum(o, c) * 1.002, np.minimum(o, c) * 0.998, c


def test_identity_index_returns_same_bars():
    o, h, l, c = bars()
    out = sh.shuffle_days(o, h, l, c, 10, np.arange(len(c)))
    for a, b in zip(out, (o, h, l, c)):
        assert np.allclose(a, b)


def test_shuffled_days_keep_source_day_shape_and_leave_history():
    o, h, l, c = bars()
    idx = np.arange(len(c)); idx[20:] = 30
    o2, h2, l2, c2 = sh.shuffle_days(o, h, l, c, 20, idx)
    assert np.allclose(o2[:20], o[:20]) and np.allclose(c2[:20], c[:20])
    assert c2[25] / o2[25] == pytest.approx(c[30] / o[30])
    assert o2[25] / c2[24] == pytest.approx(o[30] / c[29])
    assert h2[25] / o2[25] == pytest.approx(h[30] / o[30])


def test_shuffle_closes_keeps_return_and_range_ratios():
    o, h, l, c = bars()
    idx = np.arange(len(c)); idx[20:] = 33
    c2, h2, l2 = sh.shuffle_closes(c, h, l, 20, idx)
    assert np.allclose(c2[:20], c[:20])
    assert c2[22] / c2[21] == pytest.approx(c[33] / c[32])
    assert h2[22] / c2[22] == pytest.approx(h[33] / c[33]) and l2[22] / c2[22] == pytest.approx(l[33] / c[33])
