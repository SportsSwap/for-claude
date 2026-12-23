"""r8_markets: gold (XAUUSD) and ASX 200 (AUSIDXAUD) Dukascopy minutes in the same format as load_minutes."""
import datetime as dt
import lzma
import struct
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research_bots" / "round8"))
import r8_markets as rm  # noqa: E402

COLS = ["ts_event", "open", "high", "low", "close", "volume"]


def bars(ts, px=100.0, vol=1.0):
    ts = pd.to_datetime(ts, utc=True)
    n = len(ts)
    p = np.full(n, px) + np.arange(n) * 0.1
    return pd.DataFrame({"ts_event": ts, "open": p, "high": p + 0.5, "low": p - 0.5, "close": p + 0.2,
                         "volume": np.full(n, vol)})


def write_src(tmp_path, mk, df):
    d = tmp_path / "src"
    d.mkdir(exist_ok=True)
    out = df.copy()
    out["contract"] = rm.MARKETS[mk]["sym"]
    out.to_parquet(d / f"{mk}_1m_backadjusted.parquet", index=False)
    return d


def test_market_table():
    assert rm.MARKETS["GOLD"]["sym"] == "XAUUSD" and rm.MARKETS["ASX"]["sym"] == "AUSIDXAUD"
    assert rm.MARKETS["GOLD"]["tz"] == "America/New_York" and rm.MARKETS["ASX"]["tz"] == "Australia/Sydney"


def test_round_trip_costs_in_points():
    # MGC: 1 tick 0.10 per side + $0.62/side at $10/pt ; SPI (AP): 1 point per side + A$3/side at A$25/pt
    assert rm.MARKETS["GOLD"]["rt_pts"] == pytest.approx(2 * 0.10 + 2 * 0.62 / 10)
    assert rm.MARKETS["ASX"]["rt_pts"] == pytest.approx(2 * 1.0 + 2 * 3.0 / 25)


def test_load_same_format_sorted_dedup(tmp_path):
    df = bars(["2020-01-06 15:01", "2020-01-06 15:00", "2020-01-06 15:00"])
    src = write_src(tmp_path, "GOLD", df)
    m = rm.load_minutes("GOLD", src=src)
    assert list(m.columns) == COLS
    assert str(m.ts_event.dt.tz) == "UTC"
    assert m.ts_event.is_monotonic_increasing and m.ts_event.is_unique and len(m) == 2


def test_load_drops_zero_volume_and_fixes_extremes(tmp_path):
    df = bars(["2020-01-06 15:00", "2020-01-06 15:01"])
    df.loc[0, "volume"] = 0
    df.loc[1, "high"] = df.loc[1, "close"] - 1          # high inside the body -> repaired to max(o, h, c)
    m = rm.load_minutes("GOLD", src=write_src(tmp_path, "GOLD", df))
    assert len(m) == 1
    assert m.high.iloc[0] == pytest.approx(max(m.open.iloc[0], m.close.iloc[0]))


def test_asx_cut_at_sydney_new_year(tmp_path):
    # 2025-12-31 12:59 UTC = 23:59 Sydney 31 Dec (kept); 13:00 UTC = 00:00 Sydney 1 Jan 2026 (dropped)
    df = bars(["2025-12-31 04:00", "2025-12-31 12:59", "2025-12-31 13:00", "2026-01-02 00:00"])
    m = rm.load_minutes("ASX", src=write_src(tmp_path, "ASX", df))
    assert m.ts_event.max() == pd.Timestamp("2025-12-31 12:59", tz="UTC")


def test_gold_cut_at_new_york_new_year(tmp_path):
    df = bars(["2025-12-31 21:59", "2026-01-01 04:59", "2026-01-01 05:00"])
    m = rm.load_minutes("GOLD", src=write_src(tmp_path, "GOLD", df))
    assert m.ts_event.max() == pd.Timestamp("2026-01-01 04:59", tz="UTC")


def test_load_never_returns_2026_local(tmp_path):
    for mk in ("GOLD", "ASX"):
        df = bars(pd.date_range("2025-12-30", "2026-01-03", freq="h"))
        m = rm.load_minutes(mk, src=write_src(tmp_path, mk, df))
        loc = m.ts_event.dt.tz_convert(rm.MARKETS[mk]["tz"])
        assert (loc.dt.year <= 2025).all()


def test_load_from_cache_when_no_parquet(tmp_path):
    day = dt.date(2025, 12, 29)
    recs = b"".join(struct.pack(">iiiiif", t, 8700_000, 8701_000, 8699_000, 8702_000, 2.0) for t in (0, 60, 120))
    c = tmp_path / "cache" / "AUSIDXAUD"
    c.mkdir(parents=True)
    (c / f"{day}_BID.bi5").write_bytes(lzma.compress(recs, format=lzma.FORMAT_ALONE))
    (c / "2025-12-30_BID.bi5").write_bytes(b"")                    # an empty (404) day is skipped
    m = rm.load_minutes("ASX", src=tmp_path / "nothing", cache=tmp_path / "cache")
    assert len(m) == 3 and list(m.columns) == COLS
    assert m.close.iloc[0] == pytest.approx(8701.0)


def test_unknown_market():
    with pytest.raises(KeyError):
        rm.load_minutes("FTSE")


def test_find_gaps_flags_holes_only_over_threshold():
    ts = list(pd.date_range("2020-01-06", periods=10, freq="min")) + \
         list(pd.date_range("2020-01-13", periods=5, freq="min"))                 # ~7 days missing
    g = rm.find_gaps(bars(ts), min_hours=24)
    assert len(g) == 1 and g.hours.iloc[0] > 24 * 6
    assert rm.find_gaps(bars(ts), min_hours=24 * 8).empty


def test_day_sessions_asx_sydney_window():
    # Sydney AEDT = UTC+11 in January: 09:50 Sydney = 22:50 UTC the day before, 16:29 = 05:29 UTC
    ts = pd.date_range("2020-01-05 22:40", "2020-01-06 05:40", freq="min")       # Mon 6 Jan Sydney
    s = rm.day_sessions(bars(ts), "ASX", min_minutes=10)
    assert len(s) == 1
    assert s.date.iloc[0] == pd.Timestamp("2020-01-06")
    assert s.first_local.iloc[0] == pd.Timestamp("2020-01-06 09:50")
    assert s.last_local.iloc[0] == pd.Timestamp("2020-01-06 16:29")
    assert s.n.iloc[0] == 400


def test_day_sessions_asx_winter_time():
    # AEST = UTC+10 in July: 09:50 Sydney = 23:50 UTC
    ts = pd.date_range("2020-07-05 23:40", "2020-07-06 06:40", freq="min")
    s = rm.day_sessions(bars(ts), "ASX", min_minutes=10)
    assert s.first_local.iloc[0] == pd.Timestamp("2020-07-06 09:50")


def test_day_sessions_gold_comex_window_and_ohlc():
    ts = pd.date_range("2020-01-06 13:00", "2020-01-06 19:00", freq="min")         # NY EST = UTC-5
    b = bars(ts)
    s = rm.day_sessions(b, "GOLD", min_minutes=10)
    inside = b[(b.ts_event >= "2020-01-06 13:20") & (b.ts_event < "2020-01-06 18:30")]
    assert s.n.iloc[0] == len(inside) == 310
    assert s.open.iloc[0] == inside.open.iloc[0] and s.close.iloc[0] == inside.close.iloc[-1]
    assert s.high.iloc[0] == inside.high.max() and s.low.iloc[0] == inside.low.min()


def test_day_sessions_min_minutes_drops_short_days():
    ts = pd.date_range("2020-01-06 13:20", periods=30, freq="min")
    assert rm.day_sessions(bars(ts), "GOLD", min_minutes=100).empty


def test_build_path_local_minutes_and_gap_flag():
    ts = list(pd.date_range("2020-01-06 13:20", periods=3, freq="min")) + [pd.Timestamp("2020-01-20 13:20")]
    P = rm.build_path(bars(ts), "GOLD")
    assert P["gap"].tolist() == [False, False, False, True]
    loc0 = pd.Timestamp("2020-01-06 08:20")
    assert P["loc"][0] == (loc0 - pd.Timestamp("1970-01-01")) // pd.Timedelta("1min")
    assert len(P["pc"]) == 4 and P["ts"].dtype == np.int64
