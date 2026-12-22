# R7-T3 common declaration (written 2026-12-22, BEFORE any market data was read for these ideas)

Tester R7-T3, round 7, SHORTLIST ideas 15-20 (events and institutional flows). Each idea folder has its own
DECLARATION.md with the exact rules and grid; this file holds what they share. Later changes only as dated addenda.

## Data (all cut at 31 Dec 2025; nothing from 2026 is read or logged)
- Dukascopy 1-minute CFDs: USA500IDXUSD (S&P 500 -> MES) and USATECHIDXUSD (Nasdaq-100 -> MNQ), Dec 2012 -
  31 Dec 2025, read through the lab's logged unlock (LAB_UNLOCK=final_test), from the round-5 parquet copy that is
  already cut at 1 Jan 2026 00:00 New York (and cut again on load). Prices rounded to the 0.25 tick.
- Yahoo daily (cut at 31 Dec 2025 on load): SPY and IEF adjusted closes (the 60/40 signal legs), ^TNX (synthetic
  10-year bond before IEF exists, gate only), SPY/QQQ OHLC (1993-2012 gate), ^VIX (reporting high/low VIX only).
- Event calendars already in the repo: data/news/fomc_history.csv (2013-2020) + the FOMC rows of
  data/news/news_calendar.csv (2021-2027), CPI and NFP rows of data/news/news_calendar.csv (sources: bls.gov CPI and
  Employment Situation archives, federalreserve.gov FOMC calendars; source pages saved in data/news/sources/).
  Press-conference meetings: Mar/Jun/Sep/Dec 2013-2018 (the meetings with projections), every meeting from Jan 2019
  (Federal Reserve announcement of 13 Jun 2018). Statement time 14:00 ET for every 2013-2025 scheduled meeting.
- Volume: Dukascopy has no real volume; no rule here uses volume except the noise area's VWAP stop, which uses
  Dukascopy tick counts as the round-5 noise area did (labelled "VWAP from CFD tick counts").

## Clock and calendar
- New York time. A bar labelled hh:mm covers hh:mm:00-hh:mm:59; "the price at hh:mm" = close of the bar before.
  "16:00 close" = close of the 15:59 bar. Daily bars = 09:30-15:59 NY built from the minutes.
- Trading days: NYSE calendar (round-3 d2lib). Half days (13:00 close): the day after Thanksgiving, 24 Dec and 3 Jul
  when they fall Mon-Thu. Intraday ideas skip half days. Daily ideas use the last bar before 13:00 as that day's close.
- Data hole 22 Feb - 22 May 2013 (DATA_HOLE_NOTE.md): any position is closed at the last close before a gap in the
  minutes longer than 5 days; trades that would start inside the hole do not exist.
- ATR14 = simple 14-day average true range of the daily bars, from completed days only (value of day t-1 used on day t
  for intraday ideas; at a close entry the ATR including that day is known and used).

## Fills (CLAUDE.md item 2)
- Entries "at the close" (or at a clock time) fill AT that bar's close. Stop entries fill at the level on a touch, or at
  the bar's open if it opens beyond the level. Protective stops fill on a touch, or at the open if gapped through.
- Targets / limits fill only if price trades one tick THROUGH the level (touch-fill variant reported).
- Inside one minute bar, a stop is assumed hit before a target. If an entry bar also reaches the trade's stop, the trade
  is assumed stopped in that bar (worst case).
- One position at a time per version.

## Costs and dollars (round 7)
- Main: real MNQ cost 1.12 Nasdaq points a round trip ($0.62/side + 1 tick/side; $2/point) and MES 0.75 S&P points
  ($5/point). Also: 0.005% and 0.02% a round trip; 2x real cost (2.24 / 1.50 pts); "bad fills" = real cost plus 2 ticks
  (0.5 pt) on every stop and market/at-the-close order fill (limit/target fills unchanged); NNQ view (0.5-pt tick:
  1 tick/side slippage = 1.0 pt plus ~$0.25/side commission at $0.20/pt -> 2.25 Nasdaq points a round trip, $0.20/pt);
  NES view (S&P points: slippage doubled 1.0 pt + commission ~1.0 pt -> 2.0 points a round trip, $0.50/pt). The NNQ/NES
  commission is an assumption (product too new for a quoted rate in the repo) and is labelled so.
- Dollars per 1 contract: per year, worst month, worst drop, longest losing streak, without the best 1% of trades,
  buys vs sells, average $ per trade, hold time.

## Periods, pick, screen, pass bar
- p1 = Dec 2012 - Sep 2021 (pick here only), p2 = Oct 2021 - Jul 2024, p3 = Aug 2024 - 31 Dec 2025. Per-year table.
- Daily Sharpe = mean / sd of the daily % pnl on every trading day of the period (zeros included) x sqrt(252);
  multi-day trades are marked at each 16:00 close.
- "Pooled" = the average of the MES and MNQ daily % pnl (a half-and-half book); trades from both are counted.
  Each idea declares whether its pick is made on MES or on the pooled book.
- Pick: the version with the best robust p1 score (own real-cost Sharpe averaged with its +/-1 grid neighbours on every
  grid axis, neighbours only inside the same family), among versions with >= 20 p1 trades (pooled count for pooled
  ideas). Report how many versions are positive in each period and in all three.
- First screen: the pick's own p1 real-cost Sharpe < 0.3 -> dead, no rescue filters.
- Holds up only if: Sharpe >= 0.5 AND profitable in both p2 and p3 at real cost, profitable at 0.02% in p2 and p3,
  the luck test p <= 0.05 (family-wise), >= 30 trades per period (pooled count where pooled; under 30 reported as
  "too few to judge"), and better risk-adjusted than holding the index (reported). Failing ONLY the luck test =
  "PASSED all but luck test" (kept, with a labelled script). Survivors also go unchanged on the confirmation markets.

## Luck tests (CLAUDE.md item 7), matched to the idea type
(a) t-test on % return per trade (net, real cost); Bonferroni allowance = the number of versions x markets of that idea,
    and a second figure with every R7-T3 version; deflated Sharpe counting ALL rows of TRIALS.csv.
(b) trade-order reshuffle Monte Carlo, 10,000, worst drop in $.
(c) market-structure null, family-wise (max over ALL versions of the idea in each draw), statistic = p2+p3 real-cost
    Sharpe of the pick (the all-period figure is reported too):
    - dated events (ideas 17, 18, 19): placebo dates = the same rules on random non-event trading days, the same number
      of days per calendar year as the real event set (no half days, no event days of any kind), 1,000 draws;
    - daily flow signals (ideas 15, 16): day-shift placebo = the whole signal / calendar moved by a random 20-60 trading
      days (same shift for every version in a draw), 1,000 draws; idea 15 also a sign-flip check;
    - intraday flow filter (idea 20): slot shuffle of the 1-minute RTH bars (lab_checks.slot_shuffle) and a day-shift
      of the flow labels, 200 draws each.
(d) a random-walk run of each simulator (lab_checks.random_walk_bars for minutes, d2lib.random_walk_daily for daily)
    must show no edge (mean trade and Sharpe near zero over many seeds).
Every version run is logged once in results/research_bots/TRIALS.csv (bot R7-T3), one write per batch.

## Pine
candidate.pine for every idea whose pick passes the first screen, titled with its lab status (< 120 characters),
following the round-6/7 BRIEF Pine rules (MNQ/MES/NQ/ES/QQQ/SPY/NNQ/NES, margin 0, Position size input, costs 0.003% +
1 tick by default with a header note to set $0.62/contract/side, History symbol input for long look-backs, daily
values from the 09:30-16:00 day, UTC dates on daily charts). Event dates are hard-coded through 2026 (CPI/NFP/FOMC
from the official calendars in data/news) with a note that the list must be extended for 2027+.
