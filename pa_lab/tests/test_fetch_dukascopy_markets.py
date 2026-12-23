"""fetch_dukascopy market list: ASX (AUSIDXAUD) added for round 8; gold/ASX downloads never reach 2026."""
import datetime as dt
import lzma
import struct

import pytest

import fetch_dukascopy as fd


def test_asx_maps_to_australia_200_cfd():
    assert fd.resolve_markets("ASX") == {"ASX": "AUSIDXAUD"}


def test_gold_and_asx_together_keep_order():
    assert fd.resolve_markets("GOLD,ASX") == {"GOLD": "XAUUSD", "ASX": "AUSIDXAUD"}


def test_default_markets_unchanged():
    assert fd.resolve_markets("NQ,ES") == {"NQ": "USATECHIDXUSD", "ES": "USA500IDXUSD"}


def test_unknown_market_is_refused():
    with pytest.raises(SystemExit):
        fd.resolve_markets("FTSE")


@pytest.mark.parametrize("mk", ["GOLD", "ASX"])
def test_gold_asx_end_after_2025_is_refused(mk):
    with pytest.raises(SystemExit):
        fd.check_end(fd.resolve_markets(mk), "2026-01-02")
    fd.check_end(fd.resolve_markets(mk), "2025-12-31")      # allowed


def test_us_markets_end_not_limited():
    fd.check_end(fd.resolve_markets("NQ,ES"), "2026-11-06")


def test_main_refuses_asx_2026_before_any_request(tmp_path, monkeypatch):
    called = []
    monkeypatch.setattr(fd, "try_fetch", lambda *a, **k: called.append(a) or True)
    with pytest.raises(SystemExit):
        fd.main(["--out", str(tmp_path / "o"), "--cache", str(tmp_path / "c"), "--markets", "ASX",
                 "--start", "2025-12-30", "--end", "2026-01-05"])
    assert called == []


def test_main_builds_asx_parquet_from_cache(tmp_path):
    import pandas as pd
    day = dt.date(2025, 12, 29)                       # a Monday: ASX day session is ~23:50-05:30 UTC (AEDT)
    recs = b"".join(struct.pack(">iiiiif", t, 8700_000, 8701_000, 8699_000, 8702_000, 3.0) for t in (0, 60))
    (tmp_path / "c" / "AUSIDXAUD").mkdir(parents=True)
    (tmp_path / "c" / "AUSIDXAUD" / f"{day}_BID.bi5").write_bytes(lzma.compress(recs, format=lzma.FORMAT_ALONE))
    assert fd.main(["--out", str(tmp_path / "o"), "--cache", str(tmp_path / "c"), "--markets", "ASX",
                    "--start", str(day), "--end", str(day)]) == 0
    df = pd.read_parquet(tmp_path / "o" / "ASX_1m_backadjusted.parquet")
    assert len(df) == 2 and (df.contract == "AUSIDXAUD").all()
    assert str(df.ts_event.iloc[1]) == "2025-12-29 00:01:00+00:00"
    assert df.close.iloc[0] == pytest.approx(8701.0)


def test_refusal_streak_cools_down_instead_of_hammering(tmp_path, monkeypatch):
    """When the server refuses several files in a row (503 'no server available'), the pass pauses COOL_DOWN
    seconds instead of moving on to the next file at once."""
    calls, sleeps = [], []

    def fake_try(sym, day, side, cache, tries=2):
        calls.append(day)
        if len(calls) <= fd.STREAK:
            return False
        p = cache / sym / f"{day.isoformat()}_{side}.bi5"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"")
        return True

    monkeypatch.setattr(fd, "try_fetch", fake_try)
    monkeypatch.setattr(fd.time, "sleep", lambda s: sleeps.append(s))
    with pytest.raises(ValueError):           # every day empty -> nothing to concatenate; download part is done
        fd.main(["--out", str(tmp_path / "o"), "--cache", str(tmp_path / "c"), "--markets", "ASX",
                 "--start", "2025-12-01", "--end", "2025-12-12"])
    assert fd.COOL_DOWN in sleeps
    assert len(calls) == 11 + fd.STREAK          # 11 weekdays+Sundays, the refused ones retried next pass


def test_markets_fill_day_by_day_and_backoff_options(tmp_path, monkeypatch):
    """--markets GOLD,ASX asks for both markets day by day (so both fill evenly), and --retry-wait / --streak /
    --cool-down set the back-off."""
    calls, sleeps = [], []

    def fake_try(sym, day, side, cache, tries=2):
        calls.append((sym, day))
        p = cache / sym / f"{day.isoformat()}_{side}.bi5"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"")
        return True

    for g in ("RETRY_WAIT", "STREAK", "COOL_DOWN"):
        monkeypatch.setattr(fd, g, getattr(fd, g))       # restored after the test
    monkeypatch.setattr(fd, "try_fetch", fake_try)
    monkeypatch.setattr(fd.time, "sleep", lambda s: sleeps.append(s))
    with pytest.raises(ValueError):
        fd.main(["--out", str(tmp_path / "o"), "--cache", str(tmp_path / "c"), "--markets", "GOLD,ASX",
                 "--start", "2025-12-01", "--end", "2025-12-02", "--retry-wait", "2", "--streak", "40",
                 "--cool-down", "120"])
    assert [s for s, _ in calls] == ["XAUUSD", "AUSIDXAUD", "XAUUSD", "AUSIDXAUD"]
    assert (fd.RETRY_WAIT, fd.STREAK, fd.COOL_DOWN) == (2.0, 40, 120.0)


def test_try_fetch_waits_retry_wait_after_a_refusal(tmp_path, monkeypatch):
    class R:
        status_code = 503
        content = b""

    class S:
        def get(self, *a, **k):
            return R()

    sleeps = []
    monkeypatch.setattr(fd, "_session", lambda: S())
    monkeypatch.setattr(fd.time, "sleep", lambda s: sleeps.append(s))
    monkeypatch.setattr(fd, "RETRY_WAIT", 1.5)
    assert fd.try_fetch("AUSIDXAUD", dt.date(2025, 12, 1), "BID", tmp_path, tries=2) is False
    assert sleeps.count(1.5) == 2
