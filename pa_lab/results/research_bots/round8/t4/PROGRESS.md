# R8-T4 progress (2026-12-23) - PARTIAL: gold / ASX data not ready

Gold (vendor_cache/dukascopy/XAUUSD) had ~980 of ~3,400 days and ASX (AUSIDXAUD) ~23 days when checked;
round8/DATA.md did not exist yet; round8/DATA_COVERAGE.md (02:47 UTC) showed ASX only 7 Jan - 6 Feb 2013. Per
instructions the tester did not wait. Note from DATA_COVERAGE: several 2013 ASX day sessions start at 11:00 or stop at
10:59 Sydney - check the day-session coverage before running the RBA leg (14:30-16:25 window).

## Done
- All six declarations written before any data was read (COMMON_DECLARATION.md + one per idea).
- Calendars saved: data/fred/DGS2.csv (FRED, to 31 Dec 2025), data/news/fomc_1994_2012.csv, data/news/rba_decisions.csv
  (source pages in data/news/sources/).
- Code: scripts/research_bots/round8/t4/r8t4_cal.py, r8t4_core.py, r8t4_rep.py, r8t4_run.py; tests
  tests/test_r8_t4_core.py (10 tests pass; whole tests/ folder collects in one process).
- Idea 16 US part: gate (1994-2012), 30 versions x MES/MNQ, pick, luck (placebo signs + dates), extras, Pine.
- Idea 18: 16 versions x MES/MNQ, pick, placebo dates, extras, Pine.
- Idea 17: US leg re-run (fixed round-7 rule) -> i17_cb_overshoot/us_leg.md.
- Random walk for the 16 and 18 simulators (random_walk_us.csv).

## Left to do (when round8/DATA.md shows XAUUSD and AUSIDXAUD cover Dec 2012 - Dec 2025)
1. Load with scripts/research_bots/round8/r8_markets.py; build gold (New York) and ASX (Sydney) minute tables
   (round-7 Mkt-like: clock lookups, gold 24h days ending 16:59 NY, COMEX 08:20-13:29, SPI 09:50-16:29), honour holes.
2. Idea 16 gold + SPI legs (report only, unchanged MES pick A:T=0,H=15,short=off,stop=None, plus all 30 rows logged).
3. Idea 17 gold FOMC leg (8) and RBA leg (8 + 2 report-only): pick on p1, pooled book with the US leg
   (SCR/us17.pkl), placebo dates per leg + book, extras, random walk, candidate.pine if the book passes the screen.
4. Idea 19 (12 versions: 19a month-end 6, 19b festivals 4, 19c OG-expiry short 2): GLD 2004-2012 gate, placebo dates,
   random baselines, extras.
5. Idea 20 (3 versions): slot shuffle 200 draws, random walk.
6. Idea 21 (6 versions): pre/post 20 Mar 2015 split, placebo clock windows.
7. Per-idea RESULTS.md, update SCOREBOARD.md, log every version in TRIALS.csv, candidate.pine for anything passing
   the first screen (MARKETS_GOLD_ASX.md rules), final report.
