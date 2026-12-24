"""Round 8 tester t2: gold-day grid, clocks (New York / London daylight saving), ATR, coverage."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round8" / "t2"))
import r8t2_data as D  # noqa: E402


def minutes(start_ny, end_ny, price=100.0, step=0.0):
    loc = pd.date_range(start_ny, end_ny, freq="1min", inclusive="left")
    loc = loc[(loc.hour != 17)]                       # the daily break 17:00-17:59 has no bars
    ts = loc.tz_localize(D.NY).tz_convert("UTC")
    c = price + step * np.arange(len(ts))
    return pd.DataFrame({"ts_event": ts, "open": c, "high": c + 0.2, "low": c - 0.2, "close": c, "volume": 1})


def test_labels_and_slots():
    m = minutes("2025-02-10 18:00", "2025-02-12 17:00")
    G = D.build_grid(m)
    assert list(G["days"].astype(str)) == ["2025-02-11", "2025-02-12"]
    assert D.ny_slot("18:00") == 0 and D.ny_slot("03:00") == 540 and D.ny_slot("13:29") == 1169
    i = D.clock_idx(G, "18:30")
    t = pd.Timestamp("2025-02-10 18:30").tz_localize(D.NY).tz_convert("UTC")
    k = np.flatnonzero(m.ts_event == t)[0]
    assert G["C"][i[0]] == round(m.close[k] * 10) / 10
    assert not G["valid"][i[0] - 30 + 1410]            # 17:30 of day 0 is the break (filled, not real)


def test_london_clock_follows_both_dst_rules():
    m = minutes("2025-02-11 18:00", "2025-02-12 17:00")
    m = pd.concat([m, minutes("2025-03-11 18:00", "2025-03-12 17:00"), minutes("2025-07-14 18:00", "2025-07-15 17:00")])
    G = D.build_grid(m.reset_index(drop=True))
    i = D.clock_idx(G, "08:00", D.LDN) - np.arange(G["nd"]) * D.W
    # Feb: London 08:00 = 03:00 NY (slot 540); 12 Mar (US summer time, UK not yet): 04:00 NY (600); Jul: 03:00 NY
    assert list(i) == [540, 600, 540]


def test_fill_flat_and_coverage_and_real_at():
    m = minutes("2025-02-10 18:00", "2025-02-11 17:00", step=0.1)
    drop = (m.ts_event >= pd.Timestamp("2025-02-11 08:00", tz=D.NY)) & (m.ts_event < pd.Timestamp("2025-02-11 08:10", tz=D.NY))
    G = D.build_grid(m[~drop].reset_index(drop=True))
    i = D.clock_idx(G, "08:05")[0]
    assert not G["valid"][i] and G["C"][i] == G["C"][D.clock_idx(G, "07:59")[0]]
    assert G["O"][i] == G["H"][i] == G["L"][i] == G["C"][i]
    assert np.isclose(D.frac_real(G, np.array([i - 5]), np.array([i + 14]))[0], 10 / 20)
    assert D.real_at(G, [i])[0] == -1 or D.real_at(G, [i])[0] == i + 5
    assert D.real_at(G, [D.clock_idx(G, "08:08")[0]])[0] == D.clock_idx(G, "08:10")[0]


def test_atr_uses_only_earlier_days():
    parts = []
    for k, d in enumerate(pd.bdate_range("2025-01-06", periods=20)):
        prev = d - pd.Timedelta(days=1 if d.day_of_week else 3)
        x = minutes(f"{prev.date()} 18:00", f"{d.date()} 17:00", price=100.0)
        x["high"] = 100.0 + k + 1.0
        x["low"] = 100.0
        parts.append(x)
    G = D.build_grid(pd.concat(parts).reset_index(drop=True))
    assert np.isnan(G["atr_prev"][13]) and np.isclose(G["atr_prev"][14], np.mean(np.arange(1, 15) + 0.0))


def test_comex_fields():
    m = minutes("2025-02-10 18:00", "2025-02-11 17:00", step=0.01)
    G = D.build_grid(m)
    c = D.comex(G)
    assert c["i1"][0] - c["i0"][0] == 309 and np.isclose(c["cov"][0], 1.0)
    assert c["S"][0] == G["C"][c["i1"][0]] and c["H"][0] >= c["S"][0]
