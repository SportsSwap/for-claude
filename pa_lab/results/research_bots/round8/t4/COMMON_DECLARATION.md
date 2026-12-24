# R8-T4 common declaration (written 2026-12-23, BEFORE any market price data was read for these ideas)

Tester R8-T4 ("t4"), round 8, SHORTLIST items 16-21 (events and calendar: US + gold + ASX). Each idea folder has its
own DECLARATION.md with the exact rules and grid. Shared rules below. Later changes only as dated addenda.
Rulebook: round8/COMMON_RULES_TESTERS.md (incl. round 6/7/8 additions), round6/7/8 BRIEF.md, MARKETS_GOLD_ASX.md,
round7/t3/COMMON_DECLARATION.md (whose clock, fill, cost and luck conventions are reused unchanged for NQ/ES).

## Data (everything cut at 31 Dec 2025; nothing from 2026 is read or logged)
- NQ/ES: Dukascopy 1-minute USATECHIDXUSD (-> MNQ) and USA500IDXUSD (-> MES), Dec 2012 - Dec 2025, via round-5
  r5m_data.load_minutes inside the logged LAB_UNLOCK=final_test unlock; 0.25 tick. Daily bars 09:30-15:59 NY built
  from the minutes (round-7 t3 r7t3_data.Mkt), overnight high/low/first price kept for honest stops.
- Gold: Dukascopy XAUUSD 1-minute (spot gold CFD, bid) via scripts/research_bots/round8/r8_markets.py (New York local
  dates, 2026 dropped there). Prices rounded to the 0.10 MGC tick. Gold "24h day" = 18:00-17:00 NY (close = 16:59 bar
  close); COMEX day 08:20-13:30 NY (settle = 13:29 bar close). Gold runs only once round8/DATA.md shows Dec 2012 -
  Dec 2025 coverage.
- ASX: Dukascopy AUSIDXAUD 1-minute (ASX 200 CFD) via r8_markets.py, Sydney local time; SPI day session 09:50-16:30
  (close = 16:29 bar close), "cash open" 10:10. Runs only once DATA.md shows coverage.
- Event calendars (official sources, saved under data/news/sources/):
  FOMC 2013-2025 = data/news/fomc_history.csv + FOMC rows of news_calendar.csv (round 7); FOMC 1994-2012 (old-years
  gate only) = data/news/fomc_1994_2012.csv, parsed from federalreserve.gov fomchistorical<year>.htm (scheduled
  meetings; the duplicate "September 15 2003" heading dropped; conference calls excluded); RBA decisions 2012-2025 =
  data/news/rba_decisions.csv parsed from rba.gov.au/media-releases/<year>/ ("Monetary Policy Decision"
  statements; 19 Mar 2020 marked unscheduled and excluded); decision time 14:30 Sydney (press conference 15:30 from
  Feb 2024).
- FRED DGS2 (2-year Treasury yield, daily, public) 1990 - 31 Dec 2025: data/fred/DGS2.csv (fetched 2026-12-23).
  Honest note: when saving it the last three rows (29-31 Dec 2025 yields) were printed on screen; no price data.
- Yahoo daily (cut 31 Dec 2025): ^GSPC, ^NDX (1994-2012 gate), GLD (gold gate 2004-2012; GC=F if it can be fetched),
  ^AXJO if available (ASX gate).
- Data holes: any position is closed at the last close before a gap in the minutes longer than 5 days (NQ/ES Feb-May
  2013 hole; gold/ASX holes listed in DATA.md). Trades that would start inside a hole do not exist.

## Clock, fills, costs
- "price at hh:mm" = close of the bar before hh:mm (bar hh:mm covers hh:mm:00-:59). Real time zones with DST (New
  York, London, Sydney) converted from Dukascopy UTC.
- Entries at a bar close fill at that close. Stops fill on a touch or at the bar's open if it gaps through. Targets /
  limits only if traded one tick THROUGH (touch variant reported). Inside one bar a stop is assumed hit before a target.
- Costs per round trip, 1 contract: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt), MGC 0.324 pts ($10/pt; $0.62/side +
  1 tick 0.10/side), GC view 0.23 pts ($100/pt, assumed $1.50/side + 1 tick), SPI AP 2.24 pts (A$25/pt; A$3/side +
  1 pt/side), mini SPI 3.2 pts (A$5/pt). Also: 2x cost, "bad fills" (+2 ticks a side on every stop and market /
  at-the-close fill), 0.005% and 0.02% a round trip, NNQ (2.25 Nasdaq pts, $0.20/pt) and NES (2.0 S&P pts, $0.50/pt)
  views. ASX dollars in A$.
- Dollars per 1 contract: per year, worst month, worst drop, longest losing streak, without the best 1%, buys vs
  sells, average $ a trade, hold time, per-year table.

## Periods, pick, screen, pass bar (unchanged from round 7)
- p1 Dec 2012 - Sep 2021 (pick only here), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - 31 Dec 2025.
- Daily Sharpe = mean/sd of daily % pnl on every trading day of the market (zeros included) x sqrt(252); multi-day
  trades marked at each daily close. Pooled book = average of the legs' daily % pnl on the union of days.
- Pick: best robust p1 score (own real-cost Sharpe averaged with +/-1 neighbours on every grid axis inside a family),
  among versions with >= 20 p1 trades (pooled count where pooled; event ideas with fewer use >= 10 and say so).
- First screen: pick's own p1 real-cost Sharpe < 0.3 -> dead, no rescue filters.
- Holds up only if: Sharpe >= 0.5 and profitable in p2 and p3 at real cost, profitable at 0.02% in p2 and p3, luck
  p <= 0.05 family-wise, >= 30 trades per period (fewer = "too few to judge"), and better risk-adjusted than holding
  the market. Failing ONLY the luck test = "PASSED all but luck test" (kept, labelled script).
- Daily-hold ideas (16, 19): old-years gate first on Yahoo daily (1994-2012 for US; GLD 2004-2012 for gold): if the
  declared p1 pick loses money there at realistic cost (MES 0.75 index points; gold 0.324 pts scaled to GLD as % of
  price), it dies.

## Luck tests
(a) t-test on net % per trade; Bonferroni = versions x markets of the idea, and a second figure over all R8-T4
    versions; deflated Sharpe counting all rows of TRIALS.csv. (b) 10,000 trade-order reshuffles (worst drop $).
(c) market-structure null, family-wise (max over ALL versions of the idea in each draw); statistic = p2+p3 real-cost
    Sharpe of the pick (the all-period figure also reported): dated events (16, 17, 18, 19) -> placebo dates (same
    rules on random non-event days, same count per calendar year), 1,000 draws; idea 16 also placebo SIGNS (random
    +/-1 on the true dates); intraday clock rules (20) -> slot shuffle 200 draws; fixed-clock short (21) -> placebo
    clock windows (the same rule at every other half-hour start of the London day not touching a fix).
(d) random-walk runs of each simulator (lab_checks.random_walk_bars / d2lib.random_walk_daily) must show no edge.
Every version run is logged in results/research_bots/TRIALS.csv (bot R8-T4), one append per batch.

## Pine
candidate.pine for every idea whose pick passes the first screen, titled with its lab status (< 120 characters),
following round 6/7 Pine rules and MARKETS_GOLD_ASX.md (Market hours Auto, Volatility index Auto, NNQ/NES history
symbol, margin 0, Position size, UTC dates on daily charts). Event dates hard-coded through 2026 with a note to extend.

## Addendum 2026-12-24 (before any gold / ASX result was looked at; implementation details only)
- Gold day table (r8t4_mk.LMkt): New York time; a gold day = bars from 17:00 the evening before to 16:59, dated by
  its 17:00 close; Mon-Fri days with >= 60 bars in the COMEX window 08:20-13:30 are kept (drops 25 Dec / Good Friday
  style days, ~258 a year); bars on dropped dates join the next kept day. Close = the day's last bar before 17:00.
  Prices rounded to 0.10. ATR14 of the 24 h days.
- ASX day table: Sydney time; a day = bars after the previous 16:30 to 16:29 (the night session belongs to the next
  day); days with >= 60 bars in 09:50-16:30 are kept. "Full" = day session >= 80% of the median (384) bars.
  Prices not rounded (the SPI tick is 1 point; costs already include 1 point a side). Gaps > 120 h (before 28 Dec
  2016, 28 Dec 2023, 3 Apr 2024) close any position at the last close before them.
- Clock lookups ("price at hh:mm" = close of the last bar before hh:mm, within 10 minutes unless stated) convert the
  local time in the rule's own zone (New York, London, Sydney) per date, with daylight saving.
- TradingView-way fills (CLAUDE.md 2026-12-23 note, not yet confirmed): none of ideas 16, 17, 19, 20, 21 uses a
  target or a limit, and a bar can never hit a stop and a target together, so the TradingView-way result equals
  the strict result; it is reported as the same number.
- TRIALS.csv bot name stays "R8-T4" (the name already used for this group's 123 rows).
