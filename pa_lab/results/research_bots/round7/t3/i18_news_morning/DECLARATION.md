# Idea 18 - CPI / jobs-report morning (bracket, 09:45 follow, noise area on event days, 08:30 straddle) - DECLARATION

Declared 2026-12-22 by R7-T3 BEFORE any market data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
Merged card (SHORTLIST 18): scout_designs.md D5 (News-Morning Drive, modes A and B) + scout_papers.md D5 (noise area on
CPI / NFP / FOMC days only) + scout_social.md 7 (08:30 news straddle). All are versions of ONE idea. Who pays: CPI and
the jobs report are the biggest scheduled shocks; slow money re-hedges for hours after 08:30, so the day drifts with the
surprise (Gao, Han, Li & Zhou 2018: intraday momentum is stronger on macro-release days).

## Days
"core" = CPI and Employment Situation (NFP) release days 2013-2025 from data/news/news_calendar.csv (08:30 ET),
half days removed (e.g. 3 Jul). FOMC days from the same files for family N. The scout's "wide" set (PPI, retail sales,
GDP) is NOT built: those calendars are not in the repo; declared dropped here, before any data.

## Family A - bedtime bracket (scout designs D5 mode A)
- P0 = price(08:25). M = median of |price(08:45) - price(08:25)| over the previous 12 core days (prior days only; the
  first 12 core days only warm up).
- OCO stop orders placed at 08:25: buy stop P0 + k x M, sell stop P0 - k x M, live from the 08:25 bar until 11:00 (not
  filled by then = cancelled). The first leg filled cancels the other. Protective stop at P0. No target.
- Exit at {11:00, 16:00}. Grid k in {1.0, 1.5} x exit (2) = 4.
## Family B - 09:45 confirmation (mode B)
- At price(09:45): long if price >= prior 16:00 close + g x ATR14 AND price > the 09:30 open; short mirrored.
- Stop at the opposite 09:30-09:44 extreme. Exit {16:00, resting 2R target (R = entry - stop), through-fill}.
- Grid g in {0.25, 0.5} x exit (2) = 4.
## Family N - noise area on event days only (scout papers D5)
- The round-5 noise-area day trade unchanged (band VM 1.0, sigma over 14 prior days, checks at :00/:30 closes, exit at
  a check when price crosses max(upper band, VWAP) for longs / min(lower, VWAP) for shorts, flips allowed, flat 16:00;
  VWAP from CFD tick counts) traded ONLY on event days. Event set in {CPI+NFP, FOMC, all three} x first check in
  {10:00, 10:30}. Grid 3 x 2 = 6. The complement (the same rule on non-event days) is reported (filter check, item 6).
## Family S - 08:30 straddle (scout social 7)
- b = 0.1 x ATR14 of 5-minute bars (the 14 completed 5-minute bars before 08:30).
- Range version "pre": the 08:00-08:29 high/low; orders live from the 08:30 bar. Version "candle": the 08:30 one-minute
  bar's high/low; orders live from the 08:31 bar. Buy stop = high + b, sell stop = low - b (OCO), live until 10:00.
- Stop = the other order's level. Target in {2R, 3R, none}; time exit 10:00. Grid range (2) x target (3) = 6.
Total 20 versions per market.

## Fills on news
Families A and S enter with stop orders into the release: their MAIN run (used for the pick) is "bad fills" (real cost
+ 2 ticks on every stop and market fill); a +4-tick run is reported. Families B and N use the normal real cost for the
pick; bad fills reported.

## Markets and pick
Pooled MES + MNQ (pick = best robust pooled p1 score, neighbours inside a family). Each market reported apart.

## Luck tests
COMMON (c) placebo dates: random non-event days (no CPI/NFP/FOMC, no half days), the same count per year as the core set
(family N: the same count as its own event set), all 20 versions re-run, 1,000 draws, family-wise.

## Hold, Sydney
Family A: placed at 08:25 ET = 00:25 Sydney Nov-Mar (just before bed; with the 16:00 exit a timed close is needed or
the user closes at 07:00 Sydney), 22:25 Apr-Oct. Family S: same timing, minutes to 1.5 hours, needs an OCO bracket with
a timed exit (automation). Family B: 09:45 ET = 23:45 Sydney Apr-Oct by hand; automation Nov-Mar. Family N: automation.
