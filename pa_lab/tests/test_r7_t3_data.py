"""R7-T3 data builder on synthetic minutes: trading-day table, half-day close, clock lookups, 16:00-to-16:00 bars."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts" / "research_bots" / "round7" / "t3"))
import r7t3_data as D  # noqa: E402

NY = "America/New_York"


def mins(start, end):
    idx = pd.date_range(start, end, freq="1min", tz=NY, inclusive="left")
    p = 100.0 + np.arange(len(idx)) * 0.25
    return pd.DataFrame({"ts_event": idx.tz_convert("UTC"), "open": p, "high": p + 0.5, "low": p - 0.5, "close": p,
                         "volume": np.ones(len(idx))})


def test_days_lookups_and_half_day():
    m = pd.concat([mins("2019-11-27 00:00", "2019-11-28 00:00"),      # Wednesday before Thanksgiving
                   mins("2019-11-29 00:00", "2019-11-30 00:00"),      # half day
                   mins("2019-12-02 00:00", "2019-12-03 00:00")])
    k = D.Mkt(m, "NQ")
    assert list(k.dates.astype(str)) == ["2019-11-27", "2019-11-29", "2019-12-02"]
    assert list(k.half) == [False, True, False]
    # close bar: 15:59 normally, 12:59 on the half day
    assert (k.t[k.rth_last] % 1440).tolist() == [959, 779, 959]
    i = k.before(np.array([0]), 1430)[0]
    assert k.t[i] % 1440 == 14 * 60 + 29
    j = k.at(np.array([2]), 930)[0]
    assert k.t[j] % 1440 == 570 and j == k.rth_first[2]
    # 16:00-to-16:00 bar of day 1 starts right after day 0's close bar
    assert k.xO[1] == k.o[k.rth_last[0] + 1]
    assert k.dC[0] == k.c[k.rth_last[0]]
    assert k.day_of_index(k.rth_last[0] + 1) == 1
