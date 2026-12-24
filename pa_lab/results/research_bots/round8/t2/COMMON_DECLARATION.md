# R8-T2 common declaration (written 2026-12-24 06:10 UTC, BEFORE any gold price data was read)

Tester r8t2 (name in TRIALS.csv: `r8t2`), round 8, SHORTLIST items 6-11 ("gold sessions"). Every idea folder has its
own DECLARATION.md with the exact rules and grid. What they share is below. Later changes only as dated addenda.
Rulebook: CLAUDE.md, round8/COMMON_RULES_TESTERS.md (all rounds, round-8 additions override), round8/BRIEF.md,
round8/DATA.md, MARKETS_GOLD_ASX.md, round7/BRIEF.md, round6/BRIEF.md.

## Data (everything cut at 31 Dec 2025; nothing from 2026 is read or logged)
- Gold: Dukascopy XAUUSD 1-minute bid candles (spot gold CFD) via scripts/research_bots/round8/r8_markets.py
  (`load_minutes("GOLD")`; New York local dates, 2026 dropped there), 2 Dec 2012 - 31 Dec 2025. It stands in for
  COMEX MGC / GC / 1OZ (moves, not levels: spot sits below the futures by the carry). Prices rounded to the 0.10 tick.
- Event calendar (idea 11): NFP and CPI rows of data/news/news_calendar.csv (verified against the BLS release
  archives; the source pages are saved in data/news/sources/bls_empsit_archive.htm and bls_cpi_archive.htm, 08:30 NY).
  The calendar was opened (dates only) before this declaration; no market data was.
- Yahoo GC=F daily (data/yahoo/GC=F.csv, from Aug 2000): see "Daily gate" below.

## The gold clock
- All times are New York (America/New_York) unless a rule says London (Europe/London); both converted from
  Dukascopy UTC with real daylight-saving rules (New York and London change clocks on different dates).
- "Gold day" d = 18:00 New York of the previous evening to 17:00 New York, labelled by the date it ends (the CME /
  OANDA daily candle). Minutes are laid on a fixed grid per gold day (offset 0 = 18:00 NY the evening before, 1439 =
  17:59); missing minutes are filled flat at the last close and marked as not real. Gold days = weekdays with bars.
- A bar labelled hh:mm covers hh:mm:00-hh:mm:59. "The price at hh:mm" = the close of the bar before hh:mm. "The hh:mm
  bar close" = the close of the bar labelled hh:mm. Entries at a clock time fill at that close; if that bar is
  missing, at the close of the first real bar within the next 5 minutes, else no trade.
- COMEX day session 08:20-13:30 NY: open O = open of the 08:20 bar, settle = close of the 13:29 bar.
- ATR14 = simple average of the last 14 completed gold days' true range (24h gold days, 18:00-17:00): a value used
  on gold day d only uses days before d.
- Holiday / thin-data rule: a trade is skipped if the minutes it needs (signal window and holding window) are less
  than 80% real (this stands for the known US/UK holiday calendar). Skipped days are counted per year.
- Data holes: any position is closed at the last close before a gap in the minutes longer than 5 days (gold has none
  per DATA_COVERAGE.md; the engine still checks).

## Fills (CLAUDE.md item 2) - two fill models, the pick is made on the strict one
- STRICT (picks): entries at a bar close fill at that close. Stop orders (entries and protective stops) fill at the
  level on a touch, or at the bar's open if it opens beyond the level. Targets and limit entries fill only if price
  trades one tick (0.10) THROUGH the level. Inside one bar a stop is assumed hit before a target. On the bar a stop
  entry fills, only the protective stop is checked (worst case); if a bar touches both sides of an OCO pair, the side
  nearer the bar's open fills first.
- TRADINGVIEW WAY (reported beside every pick, never used to pick): limits and targets fill on a touch, and a bar
  that reaches both levels is walked open -> high -> low -> close if the open is nearer the high, else open -> low ->
  high -> close (TradingView's broker emulator), entry bars included. Where the two disagree it is said plainly.

## Costs and dollars (1 contract)
- Main: MGC ($10/point) 0.324 points a round trip ($0.62/side + 1 tick 0.10/side) = $3.24.
- Also: 0.005% and 0.02% of price a round trip; 2x real cost (0.648 pts); "bad fills" = real cost + 2 ticks (0.20 pts)
  on every stop and market / at-the-close fill (limit and target fills unchanged); GC view ($100/pt, assumed 0.23 pts
  a round trip = 1 tick + $1.50/side); 1OZ ($1/pt) is MGC divided by 10 before commissions (not reported separately).
  NNQ/NES views do not apply to gold (stated, not run).
- Dollars per 1 MGC: per year, worst month, worst drop, longest losing streak, without the best 1% of trades, buys vs
  sells, average $ a trade, median hold time, per-year table. GC dollars = MGC points x $100.

## Periods, Sharpe, pick, screen, pass bar
- p1 = Dec 2012 - Sep 2021 (pick here only), p2 = Oct 2021 - Jul 2024, p3 = Aug 2024 - 31 Dec 2025. Per-year tables.
- Daily Sharpe = mean / sd of daily % pnl over every gold day of the period (zeros included) x sqrt(252). A trade's
  net % (net points / entry price) is booked on the gold day it exits.
- Pick: the version with the best robust p1 score (own real-cost p1 Sharpe averaged with its +/-1 neighbours on every
  grid axis, neighbours only inside the same family of the idea), among versions with >= 30 p1 trades. Mirror rows
  and "reported only" rows are run and counted but never picked. Report how many versions are positive per period.
- First screen: the pick's robust p1 score at real cost < 0.3 -> DEAD (no rescue filters, no new versions).
- Holds up only if: real-cost Sharpe >= 0.5 in p1, p2 and p3; profitable in p2 and p3 at real cost and at 0.02%;
  luck p <= 0.05 family-wise; >= 30 trades per period ("too few to judge" otherwise); long-only gold rules also
  compared with holding gold (Sharpe). Failing ONLY the luck test = "PASSED all but luck test" (kept, labelled script).

## Luck tests (CLAUDE.md item 7), for every pick that passes the first screen
(a) t-test on net % per trade; Bonferroni allowance = all versions of the idea (and a second figure with every r8t2
    version); deflated Sharpe counting all rows of results/research_bots/TRIALS.csv.
(b) 10,000 trade-order reshuffles: worst drop in $ (median, 5-95% range, worst).
(c) market-structure null, family-wise (max over ALL versions of the idea that the null applies to, in each draw);
    statistic = the p2+p3 real-cost Sharpe of the pick (the all-period figure is reported too):
    - intraday breakout / momentum rules (ideas 8, 9, 10): slot shuffle (lab_checks.slot_shuffle) of the gold-day
      minute grid, done year by year so each year keeps its own volatility, 200 draws;
    - signal-conditioned clock trades (ideas 6-conditional, 7 with a gate): day-shift placebo = the signal series moved
      by a random 20-60 gold days (same shift for every version in a draw), 1,000 draws;
    - unconditional clock windows (idea 6 baseline, idea 7 no-gate rows): placebo clock windows = every version moved
      by the same shift of 6:00, 6:30, ... 18:00 hours (25 shifts; minimum possible p = 1/26 = 0.038);
    - dated events (idea 11): placebo dates = the same rules on random non-event gold days, the same number per
      calendar year, 1,000 draws.
(d) random walk: lab_checks.random_walk_bars (24h, no drift) run through the same grid builder and every simulator;
    the mean trade and Sharpe must be near zero over many seeds (pytest + a reported run). Mandatory for idea 10.

## Daily gate (Yahoo GC=F from 2000)
None of the six rules can be written on daily bars: each needs clock times inside the gold day (13:30 settle, 18:00
reopen, 03:00 London open, the Asian and London ranges, 08:30 releases). So the daily gate is SKIPPED for all six,
for that reason. GC=F daily is used only for context (gold's buy-and-hold Sharpe 2000-2012 vs 2013-2025).

## Logging, Pine, files
- Every version run (incl. mirrors and reported-only rows) is logged once in results/research_bots/TRIALS.csv (bot
  `r8t2`), one append per batch, short rows.
- candidate.pine for every idea whose pick passes the first screen: Pine v6, title <= 120 characters with its lab
  status, MARKETS_GOLD_ASX.md Market block (Auto = COMEX gold on GC/MGC/1OZ/XAUUSD/GLD) + Volatility index Auto,
  margin 0, Position size Auto = 1 contract on futures, New York / London clock inputs, `na(x) or x != y` (never
  `x != na`), header with the lab result and data range (to 31 Dec 2025).
- Code: scripts/research_bots/round8/t2/r8t2_*.py; tests tests/test_r8_t2_*.py (test first; random-walk test
  included); results here; PROGRESS.md for resuming.

## Addendum 2026-12-24 07:05 UTC (still before any gold price data was read)
- Prices are NOT rounded to the 0.10 tick after all. The random-walk run of the simulators (tests/test_r8_t2_ideas.py)
  showed that rounding the bars to 0.10 creates fake stop touches: tight-stop breakouts lost ~0.6 bp a trade on a
  driftless random walk (t about -3); without rounding they show no edge. The feed's own precision is kept; the
  "one tick through" rule for targets and limits still uses 0.10.
