"""R8-T1 swing family helpers (scripts/research_bots/round8/t1/r8t1_swing.py): local session builders (gold 24h day
18:00-17:00 dated by its end, COMEX day, ASX SPI day), the 70% minute rule, and swing requests (entry at a session
close, exit at the first later close meeting the rule, capped)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round8" / "t1"))
import r8t1_swing as sw  # noqa: E402


def local_path(start, end):
    loc = pd.date_range(start, end, freq="1min", inclusive="left")
    m = loc.to_numpy().astype("datetime64[m]").astype(np.int64)
    n = len(m)
    p = 100 + np.arange(n) * 0.001
    return {"loc": m, "po": p, "ph": p + 0.05, "pl": p - 0.05, "pc": p + 0.01, "gap": np.zeros(n, bool)}


def test_gold24_session_runs_18_to_17_and_is_dated_by_its_end():
    P = local_path("2024-03-03 18:00", "2024-03-06 17:00")          # Sunday 18:00 .. Wednesday 17:00
    S, _ = sw.sessions_local(P, "gold24")
    assert list(S.date.dt.strftime("%Y-%m-%d")) == ["2024-03-04", "2024-03-05", "2024-03-06"]
    loc = pd.to_datetime(P["loc"][S.oi.to_numpy()] * 60, unit="s")
    lc_ = pd.to_datetime(P["loc"][S.ci.to_numpy()] * 60, unit="s")
    assert all(loc.strftime("%H:%M") == "18:00") and all(lc_.strftime("%H:%M") == "16:59")
    assert S.close.iloc[0] == P["pc"][S.ci.iloc[0]]


def test_asx_and_comex_windows_and_70pct_rule():
    P = local_path("2024-03-04 00:00", "2024-03-06 00:00")
    S, _ = sw.sessions_local(P, "asx")
    lo = pd.to_datetime(P["loc"][S.oi.to_numpy()] * 60, unit="s").strftime("%H:%M")
    hi = pd.to_datetime(P["loc"][S.ci.to_numpy()] * 60, unit="s").strftime("%H:%M")
    assert len(S) == 2 and all(lo == "09:50") and all(hi == "16:29")
    C, _ = sw.sessions_local(P, "comex")
    assert all(pd.to_datetime(P["loc"][C.ci.to_numpy()] * 60, unit="s").strftime("%H:%M") == "13:29")
    # remove half of one ASX day -> dropped
    keep = ~((P["loc"] >= P["loc"][S.oi.iloc[0]]) & (P["loc"] < P["loc"][S.oi.iloc[0]] + 250))
    P2 = {k: v[keep] for k, v in P.items()}
    S2, dropped = sw.sessions_local(P2, "asx")
    assert len(S2) == 1 and dropped == 1


def test_swing_requests_exit_at_first_rule_close_capped():
    class M:
        pass
    M.lab = np.ones(8, bool); M.ci = np.arange(8) * 10 + 9
    sig = np.array([1, 0, 0, 0, 0, 0, 0, 0], bool)
    ok = np.array([0, 0, 0, 1, 0, 0, 0, 0], bool)
    R, sz = sw.swing_requests(M, sig, ok, 10)
    assert R["a"].tolist() == [9] and R["x"].tolist() == [39] and sz.tolist() == [1.0]
    R2, _ = sw.swing_requests(M, sig, np.zeros(8, bool), 2)
    assert R2["x"].tolist() == [29]
