"""Tests for R6-T1b data helpers (scripts/research_bots/round6/t1b/r6t1b_data.py) on small synthetic inputs."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round6" / "t1b"))
import r6t1b_data as rd  # noqa: E402


def write_csv(folder, sym, dates, close):
    pd.DataFrame({"date": dates, "open": close, "high": close, "low": close, "close": close, "adjclose": close,
                  "volume": 1.0}).to_csv(folder / f"{sym}.csv", index=False)


def test_prior_close_is_strictly_before_and_first_name_wins(tmp_path, monkeypatch):
    monkeypatch.setattr(rd, "YAHOO", tmp_path)
    write_csv(tmp_path, "A", ["2020-01-03", "2020-01-06", "2020-01-07"], [10.0, 11.0, 12.0])
    write_csv(tmp_path, "B", ["2020-01-01", "2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07"],
              [1.0, 2.0, 3.0, 4.0, 5.0])
    got = rd.prior_close(pd.to_datetime(["2020-01-03", "2020-01-06", "2020-01-07", "2020-01-08"]), ("A", "B"))
    # 01-03: A has nothing before -> B's 01-02 close; 01-06 -> A's 01-03; 01-08 -> A's 01-07
    assert list(got) == [2.0, 10.0, 11.0, 12.0]


def test_prior_close_ignores_days_after_last(tmp_path, monkeypatch):
    monkeypatch.setattr(rd, "YAHOO", tmp_path)
    write_csv(tmp_path, "A", ["2025-12-30", "2025-12-31", "2026-01-02"], [1.0, 2.0, 99.0])
    got = rd.prior_close(pd.to_datetime(["2026-01-05"]), ("A",))
    assert got[0] == 2.0


def test_align_does_not_carry_forward():
    df = pd.DataFrame({"date": pd.to_datetime(["2020-01-02", "2020-01-06"]), "x": [1.0, 2.0]})
    got = rd.align(pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"]), df, ["x"])["x"]
    assert got[0] == 1.0 and np.isnan(got[1]) and got[2] == 2.0


def test_cut_drops_days_after_2025_and_their_path():
    d = pd.DataFrame({"date": pd.to_datetime(["2025-12-30", "2025-12-31", "2026-01-02"]), "close": [1.0, 2.0, 3.0]})
    P = {"ts": np.arange(9), "po": np.arange(9.0), "ph": np.arange(9.0), "pl": np.arange(9.0), "pc": np.arange(9.0),
         "seg": np.array([0, 3, 6, 9])}
    d2, P2, nw = rd._cut(d, P, 0)
    assert len(d2) == 2 and list(P2["seg"]) == [0, 3, 6] and len(P2["po"]) == 6 and P2["po"].max() == 5.0


def _minutes(day, closes_by_min):
    """ts (UTC ns) and closes of NY minutes {minute_of_day: close} on `day`."""
    mods = sorted(closes_by_min)
    loc = pd.Timestamp(day) + pd.to_timedelta(mods, unit="m")
    ts = loc.tz_localize(rd.NY).tz_convert("UTC").tz_localize(None).as_unit("ns").asi8
    return ts, np.array([closes_by_min[m] for m in mods], float)


def test_noise_exit_first_check_above_prior_close_and_twap():
    # day 0 closes at 100; day 1: RTH minutes 09:30..; prices low early, above 100 and above TWAP at the 10:30 check
    mins1 = {m: 99.0 for m in range(570, 960)}
    for m in range(615, 960):
        mins1[m] = 101.0
    ts0, c0 = _minutes("2024-03-04", {959: 100.0})
    ts1, c1 = _minutes("2024-03-05", mins1)
    ts = np.r_[ts0, ts1]; pc = np.r_[c0, c1]
    P = {"ts": ts, "po": pc, "ph": pc, "pl": pc, "pc": pc, "seg": np.array([0, 1, len(pc)])}
    d = pd.DataFrame({"date": pd.to_datetime(["2024-03-04", "2024-03-05"]), "close": [100.0, 101.0]})
    ix_at, ix_px = rd.noise_exit(d, P, 0)
    # 09:59 bar (10:00 check): 99 < 100 -> no; 10:29 bar (10:30 check): 101 > 100 and > TWAP -> yes
    assert ix_at[0] == -1
    assert ix_at[1] == 1 + (629 - 570) and ix_px[1] == 101.0


def test_noise_exit_none_when_never_above_prior_close():
    ts0, c0 = _minutes("2024-03-04", {959: 100.0})
    ts1, c1 = _minutes("2024-03-05", {m: 99.0 for m in range(570, 960)})
    pc = np.r_[c0, c1]
    P = {"ts": np.r_[ts0, ts1], "po": pc, "ph": pc, "pl": pc, "pc": pc, "seg": np.array([0, 1, len(pc)])}
    d = pd.DataFrame({"date": pd.to_datetime(["2024-03-04", "2024-03-05"]), "close": [100.0, 99.0]})
    ix_at, _ = rd.noise_exit(d, P, 0)
    assert (ix_at == -1).all()
