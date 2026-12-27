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

## Addendum 2026-12-28 (lab assistant): the sender's exact code - this settles every "as sent" version
The run's signal and exit code arrived after the declaration. Where it differs from the summary above, THE CODE IS
WHAT "AS SENT" MEANS. No result had been seen by the lab assistant when this was written. Tester addenda that filled in
an open detail differently give way to this one.
Common: at most 1 trade a day; no new entry in the last 5 minutes; signals on closed bars, market fill at the next bar's
open; stops and targets are worked out from the actual fill price unless a fixed level is given; daily values are from
completed prior days. atr14 = Wilder 14-day ATR of regular-hours days (prior day's value).
- I16: 5-minute bars. Only the FIRST 5-minute close outside the 09:00-09:29 box counts; any time of day. Stop = the
  box's other side (fixed), target = 3 x (fill to stop). Box needs >= 20 of its 30 minutes. "As sent" = both sides (the
  run's source default was shorts only; the run also tried 5R, and 15-minute bars with 2R).
- M01: the same, and if the first close outside disagrees with the 09:25-09:29 bar's direction there is NO trade that day.
- I17: ALSO needs the 200-day average filter (the summary left it out): buy only if the prior close is above its 200-day
  average, sell only if below. Fill at the 09:35 open; stop 1 tick beyond the first 5-minute bar; target 10R. Grid
  becomes: SMA200 filter {[on], off} x first bar {[5m], 15m} x target {5R, [10R], none} = 12.
- I01: stop orders 1 tick beyond the 09:30-10:00 high and low, live from 10:00 to 15:00, first one filled cancels the
  other; stop 1 x range width from the fill; out at 16:00.
- I22: decided at the close of the 09:30 1-minute bar (fill 09:31): k x sigma from the 08:00 open, sigma = 20-day stdev of
  log closes. ALSO has a STOP at 1.0 sigma from the 08:00 open (the summary left it out); target = the 08:00 open;
  out at 12:00. As sent k = 0.5 (the source default 0.25 was tried first).
- I09: at 14:00 the day's return since the 09:30 open is beyond its own 250-day mean +- 1.5 stdev of OPEN-TO-CLOSE
  returns (min 120 days) - not "that time's usual move". ALSO a stop of 0.5 x atr14 from the fill (left out above).
- I10: every scheduled statement day (source default was only Mar/Jun/Sep/Dec): buy 13:55, sell 14:55, ALSO a stop of
  0.5 x atr14 (left out above).
- I18: "3-day RSI" = Wilder RSI(3) of the one-day change in the close (yesterday's value). Buy stop 1 tick above the
  09:30-10:29 high when it is below 30, sell stop 1 tick below the low when above 70; stop = 1 tick beyond the other side
  of that hour; orders live 10:30-15:30; out at 16:00.
- I11: as sent = the LAST 1 trading day and the FIRST 3 of the month, i.e. (1, 3), not (3, 3); buy at the 09:31 open, no
  stop, out at 16:00. The grid is unchanged.
- I21 Open + ATR extension: 5-minute bars, A = Wilder ATR(14) of continuous regular-hours 5-minute bars, completed bars
  only (the bar before the signal bar). First close above open + 6 A -> buy; below open - 8.5 A -> sell; any time to 15:55.
  Stop 3 A from the fill; target 0.35 x atr14 (daily) from the fill; else out at 16:00. Grid: (long, short) multiples
  {(4, 4), [(6, 8.5)], (8, 8)} x target {0.25, [0.35], 0.50} daily ATR = 9.
- I24 Early trend + efficiency ratio: 5-minute continuous regular-hours bars. Only bars closing 09:45, 09:50, 09:55 or
  10:00. BUY when SMA(16) is rising (above the bar before), close > highest high of the 8 bars before, efficiency ratio
  over 10 bars (|close - close 10 ago| / sum of |bar changes|) > 0.4, and close > open x (1 + noise), noise = the average
  |close / 09:30 open - 1| at that same bar over the 14 days before. SELL is the mirror. Initial stop 2 x ATR(14, Wilder,
  5-minute) from the fill; then a trail on closed bars: best high since entry - 3.5 ATR (only tightens; the stop applies
  from the next bar); no target; out at 16:00. Grid: ER {0.3, [0.4], 0.5} x trail {2.5, [3.5], 5.0} = 9.
Versions the run tried on 2019-2025: 95 (its own list plus 31 grid runs). Total family for the Bonferroni count =
all versions run here + 95.
Its FOMC list has 2020-11-05 and leaves out the cancelled Mar 2020 meeting; the lab uses its own checked calendar.

## Addendum 2026-12-28 (tester i11a: I16, M01, I17, I01), written BEFORE any of these rules was run on data
The sender's-code addendum above rules; this only fills in what it leaves open.
- Days: NYSE trading days Dec 2012 - 31 Dec 2025 whose 09:30 minute and last session minute exist and that have >= 95%
  of the session's minutes. Half days (13:00 close) are included, flat at the 12:59 minute's close. I16 / M01 need >= 20
  of the 30 box minutes; M01 / I17 need >= 3 of the 5 minutes 09:25-09:29. Missing days make no trade (P&L 0), counted.
- Sharpe: daily P&L in % of the entry price (the lab's usual), all days above. Dollar Sharpe is shown beside it for May
  2019 - Dec 2025, to compare with the run's claim. "Seen years" = May 2019 - Dec 2025.
- "No new entry in the last 5 minutes": the fill must come before 15:55 (12:55 on half days). So the last 5-minute signal
  bar closes 15:50, the last 15-minute one 15:45. A first close outside the box after that = no trade.
- Outside = strictly above / below the box. A bar's direction = close against open; equal = no direction = no trade in
  M01 / I17. 15-minute versions: same rules on 15-minute bars from 09:30; the 09:25-09:29 bar stays a 5-minute bar.
- Trades with a fill already beyond their stop are skipped and counted.
- I17's average: closes of completed days (16:00, 13:00 on half days). Days before the lab's data and in the holes use
  Yahoo ^NDX daily closes scaled to the lab's level at the nearest earlier common day (first lab day for the warm-up).
- I01: one trade a day; range 15m is live from 09:45, 30m from 10:00, 60m from 10:30; last minute orders are live is 14:59
  (12:54 on half days); a minute opening beyond a level fills at its open; if one minute touches both levels the side is
  the one TradingView's path (O-H-L-C or O-L-H-C) meets first, in both fill counts. STRICT: the entry minute counts as
  stopped if its range holds the stop. TRADINGVIEW WAY: only the part of the path after the entry counts.
- Minute-dependence, report only, for I16 / M01 / I17 as sent and the picks: fill one minute late (same stop, target from
  the late fill); box 5 minutes early (08:55-09:24, watching still from 09:30) and 5 minutes late (09:05-09:34, watching
  from 09:35); the 09:25 bar taken 5 minutes early (09:20) or, where it is still known in time, 5 minutes late (09:30-09:34, watching
  from 09:35; not possible for I17); 5-minute candles that start 1, 2, 3 or 4 minutes later than 09:30; +1 and +2 ticks a side
  on stop and market orders. I01: range one minute longer or shorter, orders one minute late, and the ticks.
- Filter split at decision time: the same rule WITHOUT the filter, its trades split by whether the filter agreed at the
  signal, on U, the seen years and p1 / p2 / p3 (I16 trades by the 09:25 bar; I17 by the 09:25 bar and by the average).
- Pick: highest p1 robust score (own p1 Sharpe averaged with grid neighbours one step away; I17's filter on / off is
  a grid dimension too), strict fills, main cost, at least 30 p1 trades.
- Label: every item is checked on the pick with both fill counts. Luck p = slot shuffle, family-wise over the rule's own
  versions AND over all 33 versions of these four rules; the label uses the worse. Also a single p for the as-sent version
  on U alone. Shuffle: minutes 08:55-15:59, same minute of day, same calendar year, at least 500 draws, each day's first
  gap kept; the prices before 08:55 are not needed. The coordinator can combine the four testers' draws for "all rules".
- Bonferroni count: 82 grid versions of the 11 rules + 95 = 177.
- Friday test: as sent and pick, same rule on each other weekday; one random weekday per week, 10,000 draws.

## Addendum 2026-12-28 (tester i11b: I22, I09, I21, I24) - open details, written before any price was read
Only minute time stamps had been looked at (which days have which minutes); no price, trade or result.
- Days: the lab's full regular days (round 5 list: 09:30 and 15:59 present, >= 370 minutes) PLUS the exchange's 13:00
  half days (3 Jul, day after Thanksgiving, 24 Dec) that have 09:30-13:00 data. US market holidays are left out. Half
  days end at 13:00: any open trade is closed at the 12:59 bar's close; no I09 entry on them.
- "Out at T" = the close of the last 1-minute bar that ends by T. Bars that "close 09:45" = the 09:40-09:45 bar.
- After the 2013 hole (gap > 5 days): the return and the true range across the gap are left out of every average.
- I22: P = close of the 09:30 minute; sigma = sample stdev of the last 20 log close-to-close returns (16:00 closes, today
  not included); band and stop levels are 08:00 open x (1 +- k x sigma). At or beyond the band -> trade back. If the
  fill is already at or beyond the 1.0-sigma stop or the target, no trade. No 08:00 minute in the data -> day skipped,
  counted. Report-only: decided at the 09:35 close instead (what a 5-minute chart would do); no stop; target must be
  passed by 1 tick.
- I09: sample stdev, simple returns, the last 250 completed days (min 120); move = close of the bar ending at H / 09:30
  open - 1. Report-only: no stop; the same-time-of-day stdev of 20 days (the first summary's wording), same k and H.
- I21: 5-minute bars of consecutive listed days (each day's first bar takes its true range from the prior day's last
  close). A and the stop use the ATR of the bar before the signal bar. Whichever side is reached first is the day's one
  trade. Signal bars close 09:35 to 15:55. The three multiple pairs are an ordered axis in the declared order.
- I24: 14 earlier listed days for the noise; the SMA, 8-bar high and efficiency ratio run across the night (as sent:
  continuous bars). Initial stop uses the signal bar's ATR; the trail uses each closed 5-minute bar's own ATR and the best
  high from the entry minute on. First of the four bars that qualifies is the day's trade. Report-only: noise filter
  off, efficiency filter off, SMA slope off, one at a time.
- What a filter removes: I22 = days inside the band faded the same way; I09 = days inside the band ridden the same way as
  the move; I24 = the trades that appear when one condition is dropped; I21 = the pick's trades vs entering at 4 A.
- Slot shuffle: a bar that follows 30+ missing minutes keeps its own gap in place (its gap is never handed to another
  day), as the first bar of each day does. Statistic = whole-span Sharpe, strict, main cost. 300+ draws.
- Comparison with the lab's noise area (testing page #7: band 1.5, 20 days, stop judged at the checks): same-day same-side
  share, daily P&L correlation, and whether adding 1 MNQ of the rule to 1 MNQ of #7 raises the Sharpe.

## Addendum 2026-12-28 (tester i11c: I10, I18, I11) - written before any run of these three rules
Only details the sender's code addendum leaves open; the plainest reading each time.
- Days: the trading calendar is the Yahoo ^NDX one (half days included, session end 13:00 on them). A day counts in the
  Sharpe if at least 80% of its session minutes exist. A trade needs its own window: I10 the entry and exit minutes and
  95% of the minutes between; I11 and I18 95% of the session, its first 2 and last 5 minutes. Others are skipped, counted.
- atr14 and RSI use these session highs, lows and closes (last close within 15 minutes of the end), starting Dec 2012 with
  no outside warm-up. Across a gap of more than 5 days: the true range is only high - low, and the RSI skips that change.
- I10 fills: entry = open of the 13:55 minute, exit = open of the minute X (stop: on a touch, at the open if gapped).
  Days: scheduled statement days with a 14:00 statement. 12 Dec 2012 is left out (statement came at 12:30, before the buy).
  30 Jan 2013 stays in (the lab file says 14:00; it may have been 14:15 - either way after the buy). Press conference
  days are read from the saved Fed pages: Mar/Jun/Sep/Dec to 2018, every scheduled meeting from 2019.
- I18: with the 30-minute range the orders are live 10:00-15:30. Entry minute that also touches the stop: STRICT =
  stopped; TRADINGVIEW WAY = by the open-high-low-close order. I10 and I11 have no target, so both ways give one number.
- I11: trading days counted on the calendar above, also when the data misses a day; the last bar's close is the exit.
- Report only (not versions, no picks): I10 with 5 and 10 extra ticks on the exit, without the stop, split at 14:00, and
  as a 15- or 30-minute chart would trade it (13:45 or 13:30 to 15:00); I11 entered at 09:35 / 10:00, and every single day
  of the month from -8 to +8; I18 without the stop, and the same side's breakout on days the RSI did not pick.
- Placebos: I10 = 10,000 draws of the same number of non-Fed days, same weekday and same calendar year, same buy/sell
  times and stop. I11 = 10,000 draws where each month's block of days sits at a random other place in the month, plus every
  shift of -10 to +10 trading days. Slot shuffle: 500 draws, bars drawn from the same minute and calendar year; statistic =
  whole-span Sharpe at main cost; family-wise = best version of the rule, and best of my 13.
- Bonferroni count: 82 versions declared here (6+6+12+9+9+9+6+4+3+9+9) + 95 = 177.
- Neighbours for the robust score follow the order the settings are written in the grid.

## Addendum 2026-12-28 (tester i11a), after counting minutes per day only, BEFORE any rule was run
- The day test becomes the lab's usual one: >= 370 of the 390 session minutes (>= 199 of 210 on half days), instead of
  ">= 95%". Reason: Oct 2013 - Mar 2014 days have exactly 370 minutes (a 20-minute gap in the source) and 95% is 370.5.

## Addendum 2026-12-28 (tester i11b), AFTER its first results were seen
- I21's "what the filter removes" list (4 ATR entries on days the pick never trades) was dropped: it uses the rest of the
  day, which is hindsight. The 4 ATR entry itself is shown instead.
- I24's pick (ER 0.5, trail 5) sits on the corner of the grid. Report-only, never a pick: ER 0.6 and trail 7 / no trail.
- I24's and I09's trades are re-made by a second, separately written plain-loop program as a check.

## Addendum 2026-12-28 (tester i11a), AFTER its grids and shuffles were seen: which family-wise p the label uses
- The declaration asks for family-wise luck "per rule and over all rules". i11a's first reading used its own 33 versions. The
  draws of i11b (36 versions) and i11c (13 versions) are now combined with i11a's (first 500 draws of each, maximum over
  all 82 versions, strict fills), and the label uses the worst of the three family-wise p values. This is stricter: it
  changes I17's pick from "PASSED" (p 0.012 over 33) to "PASSED all but luck test" (p about 0.09 over 82).
