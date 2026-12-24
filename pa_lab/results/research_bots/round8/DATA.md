# Round 8 data: gold and ASX 200 minutes (Dukascopy), Dec 2012 - Dec 2025 only

Written 2026-12-23 by the round 8 data agent. The coverage numbers come from
`scripts/research_bots/round8/r8_data_check.py`, which writes **DATA_COVERAGE.md** (next to this file). That report
is rebuilt automatically when the download finishes. Until then the data is partial (see "Status").

## What it is
| Lab name | Dukascopy instrument | What it stands in for | Local time used |
|---|---|---|---|
| GOLD | `XAUUSD` (spot gold CFD, US$/oz) | COMEX GC / MGC / 1OZ, OANDA:XAUUSD, GLD | America/New_York |
| ASX | `AUSIDXAUD` (Australia 200 index CFD, A$; confirmed name: files return 200) | ASX24 SPI 200 (AP/AM), ASX:XJO | Australia/Sydney |

- Bid candles only (as for NQ/ES, D39). Tick volume, not contracts. Minutes with zero volume are dropped. No rolls.
- These are CFDs, not futures. Gold spot vs GC has a carry basis (GC above spot by interest, roughly 0.3-0.5% a
  month to the front contract). The ASX CFD tracks the cash index. SPI futures trade below cash by expected
  dividends until each quarterly expiry. Levels differ, but intraday moves match closely. Never compare point
  levels with TradingView futures charts; compare moves.

## How to load (same columns as `scripts/noise_band_qqq.py load_minutes`)
```python
import sys; sys.path.insert(0, "scripts/research_bots/round8")
import r8_markets as rm
m = rm.load_minutes("GOLD")          # or "ASX": ts_event (UTC, tz-aware), open, high, low, close, volume
S = rm.day_sessions(m, "ASX")        # one row per local day session: date, open, high, low, close, n,
                                     #   first_local, last_local, first_i, last_i (row numbers in m)
P = rm.build_path(m, "GOLD")         # ts, po/ph/pl/pc, loc (local wall-clock minutes), gap (>5-day hole flag)
rm.find_gaps(m, min_hours=60)        # gaps between bars
rm.MARKETS["ASX"]["rt_pts"]          # round-trip cost in points (below)
```
- Source order: `vendor_input/dukascopy_r8/<GOLD|ASX>_1m_backadjusted.parquet` (written by the fetcher when the
  download completes). If that file is missing, the day files in `vendor_cache/dukascopy/<SYM>/` are decoded
  directly. That works on partial data, but is slow: a full load from cache takes a few minutes, so pickle it in
  your scratch dir.
- **2026 is never returned.** Rows whose LOCAL date is in 2026 are dropped: Sydney for ASX, so the cut is
  2025-12-31 13:00 UTC; New York for gold. The fetcher refuses `--end` after 2025-12-31 for GOLD/ASX (tested).
- No `LAB_UNLOCK` is needed: this data is outside the NQ/ES sealed store. The 2026 rule is enforced in code instead.
- Day sessions: ASX **09:50-16:30 Sydney** (SPI day session; the last bar is 16:29). Gold uses the COMEX main
  session **08:20-13:30 New York** (settlement 13:30). Pass `hours=("HH:MM","HH:MM")` for other windows, such as
  the gold Asian session 18:00-03:00 NY = Sydney morning/afternoon, or London 03:00-08:20 NY.
- Daylight saving is handled by the tz conversion (tested in both AEDT and AEST). Sydney and New York change
  clocks on different dates, so a fixed Sydney time is not a fixed New York time. Always anchor on the market's own zone.

## Costs to use (round 8 brief)
- Gold on MGC ($10/pt): 1 tick 0.10 + $0.62 per side = **0.324 pts ($3.24) a round trip**. 1OZ is $1/pt; GC is $100/pt.
- ASX on SPI 200 AP (A$25/pt): 1 point + A$3 per side = **2.24 pts (A$56) a round trip**. On the mini AM (A$5/pt)
  the same rule gives 3.2 pts (A$16). This is large relative to an ASX day range (~50-80 pts), so it matters.

## Quirks found so far (check DATA_COVERAGE.md for the full-period numbers)
- **ASX starts in January 2013, not December 2012.** Dukascopy answers "page not found" (404) for every AUSIDXAUD
  day before 2013-01-07, so ASX p1 effectively starts 7 Jan 2013.
- **ASX hours** (seen in 2013): day session 09:50-16:30 plus a night session from ~17:10 to ~08:00 Sydney
  (Friday night runs into Saturday morning). Breaks: 16:30-17:10 and about 08:00-09:50. It follows the SPI
  futures, not the cash market (10:00-16:00). Some UTC days arrive as split files: a Sydney day spans two UTC
  files (Sydney 11:00 = 00:00 UTC in summer), so a day is only complete when both files are cached.
- **ASX minutes are thin early on**: in Jan 2013 a day session has ~270-320 of 400 possible minutes, and 38% of
  minutes have high == low. Forward-fill missing minutes inside a session (flat at the last close), as the NQ
  `rth_grid` does.
- **Gold trades nearly 24 hours, Sunday evening to Friday 17:00 NY**, with a daily break of about 17:00-18:00 New
  York (= Sydney 08:00/09:00-10:00 depending on DST). The COMEX window gives ~310 minutes on normal days (last bar 13:29).
  US holidays (25 Dec, Thanksgiving, MLK, Presidents' Day) show as thin or short sessions (e.g. 25 Dec 2012: 30
  bars; Thanksgiving ends ~12:00-13:00) rather than missing days. Filter them in a strategy.
- **The spring-2013 hole** (22 Feb - 22 May 2013 for NQ/ES): gold has data inside it (2013-03-12 file is complete).
  ASX inside the window: see DATA_COVERAGE.md. Always respect `P["gap"]` / gaps over 5 days anyway (lab rule).
- An empty cache file means Dukascopy said 404 (no data). The data feed was overloaded during this download
  (mostly 503 "No server is available"), and 503s are retried, never cached. If DATA_COVERAGE.md lists empty
  *weekday* files inside the span, delete those files and rerun the fetcher once to confirm they are real holes.

## Status of the download (2026-12-23)
- Dukascopy's data feed refused about 9 of 10 requests today (503, also for a nonexistent path; www.dukascopy.com was
  fine), so the download runs at roughly 150-300 day files an hour instead of ~3,000. About 6,300 files were
  still missing at the start, so expect it to take many hours, longer if the feed stays overloaded.
- It runs detached and resumes from the cache: `bash scripts/research_bots/round8/fetch_gold_asx.sh` (safe to
  re-run; it says "already running" and prints cached counts). Log: scratchpad `r8_fetch.log`. Days fill in date
  order, both markets together, so the early years (p1) are complete first.
- `fetch_dukascopy.py` changes (tests in `tests/test_fetch_dukascopy_markets.py`): `--markets ASX`
  (AUSIDXAUD), the no-2026 guard for GOLD/ASX, a pause after a run of refused files (`--streak`, `--cool-down`),
  `--retry-wait`, and day-by-day ordering across markets. The NQ/ES defaults are unchanged.
- Gold already cached before this run: 881 days (most of 2013-2015, ~108 days of 2020, 11 days of July 2023).
- Faster option looked at and NOT used: Dukascopy's chart service (freeserv.dukascopy.com, JSON, 5,000 minutes per
  request) answered reliably and would need only ~2,000 requests. But it refuses requests (403) unless they carry
  a Referer header from Dukascopy's own web pages. It is the back end of their embedded chart widgets, not a
  download service, so bulk-downloading from it would mean faking that header to get around their access check.
  It was not built. (From a check on gold, 14-15 Jan 2013: same minutes as the data feed, but 10-20% of prices
  differed by about a tick and volume is 0.) Legitimate faster routes: Dukascopy's own Historical Data Export
  web page or JForex, used by the user, with CSVs dropped into vendor_input; or waiting for the data feed.

## Final coverage (2026-12-24, download complete)
- Built: `vendor_input/dukascopy_r8/GOLD_1m_backadjusted.parquet` (4,628,793 minutes, 2 Dec 2012 - 31 Dec 2025) and
  `ASX_1m_backadjusted.parquet` (3,496,187 minutes, 2 Jan 2013 - 31 Dec 2025). Every weekday file is cached; the 27 empty
  files are real 404s (holidays). Full report: DATA_COVERAGE.md.
- **Gold is clean**: ~310 days a year, ~258 full COMEX sessions a year, no gap over 5 days (Easter/Christmas ~73 h).
- **ASX has 3 gaps over 5 days** (Easter 2013 105 h is under 5 days; see the table in DATA_COVERAGE.md and treat any gap
  > 120 h as a hole: close positions before it). Christmas/Easter breaks run 90-131 h.
- **ASX quality is uneven - testers must handle it:** 379 short day sessions (< 80% of the median 382 minutes).
  2015 is the worst year (only 104 of ~307 day sessions are >= 80% full; most day half hours are "quiet" that year),
  2016-2017 have ~180 full sessions, 2013-2014 ~210, 2018-2025 ~250. Rules: skip a signal day whose session (or the
  window the rule needs) is < 80% full, report how many days were skipped per year, and show per-year results so a
  thin year cannot carry or sink a result. Christmas Eve / New Year's Eve sessions end 14:29 (early close).
- Some ASX sessions start at 10:00, 10:05 or 12:00 instead of 09:50 (e.g. 168 days at 10:05): use the first bar at or
  after the rule's time, and skip the day if the rule's bar is missing.
