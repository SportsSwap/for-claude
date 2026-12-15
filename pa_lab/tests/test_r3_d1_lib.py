"""Tests for R3-D1's shared run/metrics helpers (scripts/research_bots/round3/d1_dip/d1lib.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round3" / "d1_dip"))
import d1lib as dl  # noqa: E402
import d1ideas as ide  # noqa: E402


def test_metrics_window_cost_and_sharpe():
    tr = pd.DataFrame({"i_in": [0, 2, 5], "i_out": [1, 3, 6], "side": 1, "units": [1.0, 1.0, 1.0],
                       "px_in": [100.0, 100.0, 100.0], "sum_px_in": [100.0, 100.0, 100.0], "px_out": [101.0, 99.0, 102.0],
                       "pts": [1.0, -1.0, 2.0], "atr": [2.0, 2.0, 2.0], "how": "time"})
    mask = np.array([False, False, True, True, True, True, True])         # window = days 2..6
    m = dl.metrics(tr, mask, pct_cost=0.0002)
    assert m["trades"] == 2
    assert m["sum_pct"] == pytest.approx((-1 - 0.02) + (2 - 0.02))
    daily = np.array([0, -1.02, 0, 0, 1.98])
    assert m["sharpe"] == pytest.approx(daily.mean() / daily.std(ddof=1) * np.sqrt(252))
    assert m["avg_R_gross"] == pytest.approx(0.25)
    m2 = dl.metrics(tr, mask, pts_cost=1.0)
    assert m2["sum_pct"] == pytest.approx(-2 + 1)


def test_random_walk_daily_has_no_drift_and_valid_bars():
    d = dl.random_walk_daily(3000, seed=1)
    assert (d.high >= d[["open", "close"]].max(axis=1)).all() and (d.low <= d[["open", "close"]].min(axis=1)).all()
    r = np.diff(d.close.to_numpy())
    assert abs(r.mean()) < 4 * r.std() / np.sqrt(len(r))


def test_eval_versions_on_random_walk_shows_no_edge():
    ws = []
    for seed in range(6):
        d = dl.random_walk_daily(6000, seed=seed)
        F = ide.features(d)
        vs = ide.versions("ibs")[::9] + ide.versions("double7")[::9]
        res = dl.eval_versions(F, vs, np.ones(len(d), bool), pct_cost=0.0)
        ws.append((res.avg_R_gross * res.trades).sum() / res.trades.sum())
    assert abs(np.mean(ws)) < 0.03
