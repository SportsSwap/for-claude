"""Preliminary 2-breaks run on the days downloaded so far (final run follows once the download is complete)."""
import sys
from pathlib import Path
import pandas as pd
ROOT = Path("/home/user/for-claude/pa_lab")
sys.path[:0] = [str(ROOT), str(ROOT / "scripts"), str(ROOT / "scripts" / "two_breaks"), str(Path(__file__).resolve().parent)]
import two_breaks as tb, fetch_dukascopy as fd
from cache_loader import cached_minutes
from lab import guard
tb.OUT = ROOT / "results" / "two_breaks" / "preliminary"; tb.OUT.mkdir(parents=True, exist_ok=True)
_cache = {}
def minutes(market):
    if market not in _cache:
        m = cached_minutes(fd.INSTR[market])
        for c in ("open", "high", "low", "close"):
            m[c] = (m[c] / 0.25).round() * 0.25
        m["et"] = m["ts_event"].dt.tz_convert("America/New_York")
        m = m[(m.et >= pd.Timestamp("2013-01-01", tz="America/New_York")) & (m.et < pd.Timestamp("2026-11-07", tz="America/New_York"))]
        _cache[market] = m.reset_index(drop=True)
    return _cache[market]
tb.minutes = minutes
with guard.unlock("final_test"):
    if "test" in sys.argv:
        tb.familywise(int(sys.argv[-1]))
    else:
        tb.main()
