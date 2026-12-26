"""M15 data helpers: the Yahoo warm-up reader never parses 2026 and the splice is one constant."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "research_bots" / "momentum4"))
import mom4c_data as Dm  # noqa: E402


def test_yahoo_reader_stops_at_2026_and_splice_scales(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("date,open,high,low,close,adjclose,volume\n2012-11-29,1,1,1,10,10,1\n2012-11-30,1,1,1,20,20,1\n"
                 "2012-12-03,1,1,1,40,40,1\n2026-01-02,1,1,1,BROKEN\n")
    d, c = Dm.read_yahoo(p)
    assert len(d) == 3 and c[-1] == 40.0
    D = np.array([d[2], d[2] + 1]); cq = np.array([400.0, 410.0])
    wd, wc = Dm.warmup(D, cq, p)
    assert list(wd) == list(d[:2]) and np.allclose(wc, [100.0, 200.0])
