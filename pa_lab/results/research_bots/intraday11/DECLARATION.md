# 11 intraday rules on MNQ (from the intraday research run) - DECLARATION

Written 2026-12-28 (Sydney), BEFORE any market data was loaded for these rules. Later changes only as dated addenda.
The user: "Send to Trading bot" (the run's results, asked for as: intraday strategies that always close within the
session, code usable on any stock or futures). Request: full lab tests on MNQ to end of 2025, every trade flat by
16:00 New York, best settings for each, every one on the testing page with its Pine code, marked pass or fail.
The run chose these 11 out of ~95 versions on MNQ May 2019 - Dec 2025 (third-party data). Its numbers are unverified.

## What is and is not a clean test here
- The run SAW May 2019 - Dec 2025, so those years are not independent evidence for the rules (they were selected on
  them). **The clean test is Dec 2012 - Apr 2019 ("U", the years the run never used): every rule's AS-SENT version is
  reported on U first, and the report says plainly whether it made money there.**
- The lab's usual periods still apply for picks and labels: p1 Dec 2012 - Sep 2021 (picks here only), p2 Oct 2021 -
  Jul 2024, p3 Aug 2024 - 31 Dec 2025. 2026 is never read (the user's own test).

## Data, clock, fills
- Nasdaq-100 Dukascopy minutes (extended grid 18:00-16:00 New York of round 7 T2, r7t2_core.load_ext). The 2015-2018
  missing overnight minutes are 16:15-02:00, so 08:00 and 09:00-09:30 exist; days missing a needed window are skipped
  and counted. 2013 data hole: no trades. Half days: flat at the early close.
- Signals on closed bars, filled at the NEXT bar's open (as sent). Resting stop entries fill on a touch, or at the
  open if price gaps through. Every position is closed at the last bar's close by 16:00. One trade a day per rule
  unless the rule says otherwise. 1 MNQ.
- Two fill counts for every version: STRICT (targets only if traded THROUGH; stop first when one bar holds stop and
  target) and TRADINGVIEW WAY (targets on a touch; O-H-L-C / O-L-H-C order by which end the open is nearer), both on
  1-minute bars. Picks are made on STRICT; both are always shown; a label of pass needs both to pass, and any rule that
  passes only the TradingView way is said so plainly.

## The rules as sent, and the settings grid (picked per rule on p1 by the robust neighbour score)
As-sent setting in [brackets].
- I16 Pre-open box breakout: box = high/low of 09:00-09:30. First bar after 09:30 that CLOSES outside -> trade that
  way. Stop at the other side of the box. Bars {[5m], 15m} x target {2R, [3R], 5R} = 6.
- M01 = I16 only when the 09:25-09:30 bar points the same way as the break. Same grid = 6.
- I17 5-minute opening range + 09:25 agree: the first bar's direction (09:30-09:35) if the 09:25-09:30 bar agrees;
  enter at the next open; stop beyond that first bar. First bar {[5m], 15m} x target {5R, [10R], none} = 6.
- I01 Friday opening-range breakout: Fridays only, stop orders at the high and low of 09:30-10:00, stop 1 x the range
  width from the entry. Range {15m, [30m], 60m} x stop {0.5, [1.0], 1.5} x width = 9. The same rule on Mon, Tue, Wed and
  Thu is reported beside it: if Friday is not special, the weekday was picked by luck.
- I22 08:00-open reversion: at 09:30, if price is k daily standard deviations (20 prior days, close to close) from the
  08:00 open, trade back toward it; target the 08:00 open; out by T. k {0.25, [0.5], 0.75} x T {11:00, [12:00], 13:00} = 9.
- I09 Abnormal-day momentum: at time H, if the move since the open is beyond k standard deviations of that time's
  usual move (20 prior days), ride it to the close. H {13:00, [14:00], 15:00} x k {1.0, [1.5], 2.0} = 9.
- I10 Fed day long: buy 13:55, sell at X on FOMC statement days. Days {[all], press conference} x X {14:25, [14:55],
  15:55} = 6.
- I18 Momentum Pinball: 3-day RSI of daily changes yesterday below lo -> buy stop at the first-hour high; above hi ->
  sell stop at the first-hour low, live after 10:30; flat by 16:00. {20/80, [30/70]} x first range {30m, [60m]} = 4.
  (Round 6 tested a cousin that could hold a night: near-miss, testing page #37.)
- I11 Turn of the month, day session only: long 09:31 to 16:00 on the last a and first b trading days of the month:
  (a, b) {(1, 3), (2, 2), [(3, 3)]} = 3.
- I24 Early trend + efficiency ratio, and I21 Open + ATR extension: the summary leaves details open. The sender was
  asked for the exact code; their rules and grids are added below as an addendum BEFORE they are run.
- MIX (report only): 1 MNQ each of M01 + I24 + I01 + I22 + I21 + I10, as sent and with the lab's picks.

## Costs
Real MNQ 1.12 points a round trip main ($2 a point). Also 2x, 0.005%, 0.02%, bad fills (+2 ticks a side on stop and
market orders), the sender's cost (~2 points) and the NNQ view.

## Reports per rule
U, p1, p2, p3 and whole-span Sharpe (daily P&L, days without a trade = 0) and dollars; $ a trade, trades a year, hold
time, worst month, worst drop, longest losing streak, without the best 1% of trades, buys vs sells, per-year table; what
each filter removes, split at decision time; versions positive in each period; Sydney placing. Benchmarks: holding 1
MNQ, long every 09:30-16:00 session, and #54 only.

## Luck tests
Bonferroni t-test over ALL versions run here PLUS the ~95 the run tried; 10,000 trade-order reshuffles; slot shuffle
(same minute-of-day slot, same calendar year; 200-500 draws; family-wise per rule and over all rules); for calendar
rules (I01, I10, I11) placebo weekdays / dates; deflated Sharpe over all lab trials; a random walk with no edge.

## Pass bar and labels (as momentum4's clarification)
Pass = p1 robust >= 0.3, Sharpe >= 0.5 in BOTH p2 and p3, positive at 0.02% cost, family-wise luck p <= 0.05, and at
least 30 trades in each period. "PASSED all but luck test" / "NEAR-MISS - failed X" / "FAILED - X" (first screen, or
lost over the whole span). A rule that lost money on U as sent says so in its label line and card, whatever its label.

## Scripts
candidate.pine for every rule, even failures: Pine v6, any stock or futures symbol, 1- to 5-minute chart as needed,
signals on closed bars, flat by the session close, Market hours input per MARKETS_GOLD_ASX.md, NNQ History symbol where
a long lookback needs it, margin 0, Position size Auto = 1 contract, on-chart message when there are no trades, title
<= 120 characters with the label and "UNTESTED - needs to be backtested".
