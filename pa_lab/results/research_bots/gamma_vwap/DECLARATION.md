# VWAP vs gamma flip (Instagram reel, "Lesson 44: Range Trap") - DECLARATION

Written 2 Jan 2027 (Sydney), after reading the papers (RESEARCH_NOTES.md) and BEFORE any rule was run. Only the gamma
file's yearly counts were looked at. Later changes only as dated addenda below.
The user: see if it can be made, read the papers first, build on it if possible, add it to the testing page, runnable on
futures and stocks, backtest only to the end of 2025 so 2026 on stays fresh.

## The reel, word for word (the rules)
"Above VWAP and the gamma flip, buying the range low tends to work. Below both, it becomes a trap. ... Above it, dealers
tend to sell rallies and buy dips, like a brake. Below it ... like a gas pedal. So above both, fade the range edges. Say
sellers keep hitting the range low but price won't drop. That's absorption, so buy. Stop loss under the low, target the range
high. Later, price drops below both, and moves tend to get longer and faster. Now fading is a trap. Sell VWAP pullbacks
once sellers return, target the day's low. Stop loss above both." It says "Illustrative": no results are claimed.

## Data and what stands in for what
- Nasdaq-100 minutes (Dukascopy CFD, extended grid, r7t2_core.load_ext), MNQ cost 1.12 points, $2 a point. **S&P 500 minutes
  (MES, 0.75 points, $5 a point) as second market, every pick unchanged** - the gamma is the S&P's, so it is the natural check.
- Gamma: SqueezeMetrics' daily S&P 500 GEX (estimate), May 2011 - 31 Dec 2025. Published after the close, so **day D uses
  only the last value dated before D**. It has no flip price: GEX above 0 = the S&P closed above its flip, below 0 = under it.
- Volume: the lab has an activity count per minute, not contracts. VWAP = sum(typical price x activity) / sum(activity) from
  09:30, always shown beside a plain average (TWAP). "Absorption" is a bar-level guess, because true absorption needs order flow.
- 2013 data hole, half days and missing minutes as in the intraday11 study. Flat by 16:00 (13:00 on half days). 1 contract.
- Signals on closed 5-minute bars of 09:30-16:00, filled at the next bar's open; stops on a touch or the gap open. Targets
  counted STRICT (traded through, stop first) and the TRADINGVIEW WAY (touch, O-H-L-C order). Picks on STRICT, both always
  shown, a pass needs both.

## Gamma regimes (each used as declared, never mixed)
sign: GEX > 0 / < 0. half and quarter: GEX's rank in its last 252 values (top / bottom 50%, top / bottom 25%).

## Rules and versions (81)
**A. Brake: buy the range low (the reel, part 1).** Brake regime {[sign > 0], top half, top quarter}. Range {first hour
09:30-10:30, [rolling last 60 min], rolling last 120 min} of closed bars before the signal bar. Signal from 10:30 to 15:00:
close above VWAP; the bar's low is within 10% of the range's height above the range low or below it; the bar closes back above the
range low; at least one earlier bar in the last 60 minutes also came within that 10% ("keep hitting"). Absorption {[on], off}:
the signal bar's activity is at least 1.5 x the average of the 20 bars before, and it closes in its upper half. Stop 10% of
the range below the range low (or below the signal bar's low, if lower). Exit {[range high], 60 minutes, 120 minutes}. One
trade at a time, at most 2 a day. 3 x 3 x 2 x 3 = 54. Report only: the mirror short at the range high.
**B. Gas pedal: sell the pullback to VWAP (the reel, part 2).** Gas regime {[sign < 0], bottom half, bottom quarter}. Signal
10:00-15:00: price has closed below VWAP for at least 6 bars in a row, then a bar's high reaches VWAP - 0.1 x ATR(14, 5-minute),
and it closes below VWAP and below its open ("sellers return"). Stop {[0.5], 1.0} x ATR above the higher of VWAP and the signal bar's high (no
flip price is available). Exit {[day's low so far], 60 minutes, 120 minutes}. At most 2 a day. 3 x 2 x 3 = 18.
**C. Last half hour, only after low gamma (Baltussen et al.).** At 15:30 trade in the direction of the move since yesterday's
16:00 close, out at 16:00. Gas regime {sign < 0, [bottom half], bottom quarter} = 3. (Unsplit, the lab's M15 failed.)
**D. The lab's noise area (#7, as on the testing page) only in the gas regime** {sign < 0, [bottom half], bottom quarter} = 3.
**E. The lab's early trend rule (#71, its pick) only in the gas regime** {sign < 0, [bottom half], bottom quarter} = 3.
[Brackets] = the version closest to the source. Picks per rule on p1 by the robust neighbour score.

## Controls that decide whether GAMMA does anything
For every rule: (1) the same rule on ALL days; (2) in the OPPOSITE regime (the reel says fading there is "a trap", so A must
be clearly worse there); (3) the same split by VIX's 252-day rank instead of gamma; (4) gamma labels shuffled in blocks of 20
days, 1,000 draws. **Gamma counts as useful for a rule only if it beats (1), (2), (3) and 95% of (4).**
VWAP against TWAP, and A with and without the "above VWAP" condition.

## A stand-in for TradingView, which has no gamma history
Chosen on p1 only, by how well it predicts GEX's bottom half / bottom quarter next day (balanced accuracy), from values
known before the open: VIX 252-day rank; VIX / VIX3M; VIX minus 20-day realised volatility; S&P close against its 20-day average; and the
best pair of these by a plain sum of ranks. Report its agreement per period. Every pick is re-run with the stand-in, and the
script's header shows THAT result, because that is what the script trades.

## Periods, costs, luck, labels
p1 Dec 2012 - Sep 2021 (picks), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - 31 Dec 2025. 2026 on never read. Costs: 2x, 0.005%, 0.02%, bad fills
(+2 ticks a side), NNQ view. Per year, per trade, worst month and drop, losing streak, without the best 1%, hold time, Sydney times.
Luck: Bonferroni over 81; 10,000 reshuffles; same-slot same-year shuffle of NQ, family-wise over each rule and all 81; deflated
Sharpe; random walk. Benchmarks: holding 1 MNQ, #7 and #71 unsplit. Labels as intraday11 (p1 robust >= 0.3, Sharpe >= 0.5 in p2 and p3,
positive at 0.02%, 30 trades a period, family-wise p <= 0.05).

## Scripts
1. reel/candidate.pine: the reel, both parts (A and B as sent), even if it fails. 2. best/candidate.pine: the best version the
tests support, if it differs. Pine v6, any stock or futures symbol, 5-minute chart, TradingView's real volume for VWAP. Gamma input:
"Auto" (the stand-in) or "Type today's flip price" (used for the current day only; older days use the stand-in). Flat by the
close with the safety close, Market hours block, NNQ rules, margin 0, Auto = 1 contract, title <= 120 characters with the
label and "UNTESTED - needs to be backtested".

## Addendum 2027-01-02 (tester gvB: the stand-in and rules C, D, E), written BEFORE any regime, stand-in or rule was run
Seen so far: this declaration, the published results of #7 and #71, and the count of rows with GEX below 0 per year. Plainest readings:
- **Gamma value of day D** = the last row dated before D (if that row is more than 5 calendar days old: no regime, no trade in
  any split, counted). **Rank** = share of the 251 rows before that row whose value is at or below it (252 values with itself; TradingView's
  ta.percentrank(x, 251)). Bottom half / quarter: rank < 0.5 / < 0.25; top half / quarter: >= 0.5 / >= 0.75. VIX control: VIX's close of the last
  day before D, same rank; gas = rank >= 0.5 / >= 0.75, its opposite < 0.5 / < 0.25. For the sign versions there is no natural VIX cut: VIX's cut
  is the one that flags the same share of p1 days as GEX < 0 does.
- **Stand-in.** Scored on the label a trade on day D would use (gamma's last row before D), from closes dated before D. Each input is turned into a
  252-day rank with high = gas: VIX; VIX / VIX3M; VIX minus 20-day realised volatility (sample stdev of log S&P closes x sqrt(252) x 100; its
  direction is not obvious, so the better direction on p1 is used); S&P close / its 20-day average, upside down. Pairs = the plain average of two
  ranks. 4 singles + 6 pairs = 10. For each, the cut is a fixed number that flags the same share of p1 days as gamma does, one cut
  each for half, quarter and sign. Pick = highest average of the two p1 balanced accuracies (half, quarter). Report only: how well it predicts
  the gamma row dated D itself, and the other 9 candidates in p2 and p3.
- **Days.** The lab's i11b days (full days + 13:00 half days) for Sharpe. C: no trade on half days (there is no 15:30), nor when yesterday's
  session is missing from the data, nor after the 2013 hole; signal = close of the 15:25-15:30 bar against yesterday's 16:00 close (13:00 on half days),
  buy / sell at the 15:30 open, out at the 15:59 close; no move = no trade. D: the lab's exact #7 (band 1.5, 20 days, stop at the checks, filled at the
  check's close as in the lab and its script; full days only). E: the lab's exact #71 pick (ER 0.5, trail 5). None has a target, so the strict and the TradingView
  way are the same trades; both are still printed. All three hold at most within one day and the regime is known before the open, so a split
  only keeps or removes whole days of the unsplit rule's trades.
- **Main number** = whole-span Sharpe of daily % P&L (days without a trade = 0) at real cost. **"Beats" a control means BOTH a higher Sharpe AND more
  dollars per trade.** For control (1) also more dollars a year per dollar of worst drop. (4): labels cut in 20-day blocks from a random start,
  blocks put in random order, 1,000 draws; p = share of draws with a Sharpe at least as high, needs <= 0.05. Gamma helps = yes only if all four
  hold on the version picked on p1. Also shown: p2 + p3 alone (years not used to pick); 1,000 draws of random days, same number per calendar
  year; and the best of the 3 versions against the best of 3 in each block draw.
- **Neighbours** for the robust score follow the order the regimes are written (sign, half, quarter); at least 30 p1 trades.
- **Stand-in re-run**: same picked version, labels from the stand-in, the same controls. If the stand-in is VIX's own rank, control (3) cannot be
  passed and any help is "volatility", not gamma. A script is written only if real gamma or the stand-in passes all four AND the filtered rule makes money after costs.
- **Market shuffle**: i11b_core.Shuffler (same minute, same calendar year), draw q uses numpy default_rng([1, q]), q = 0..499, NQ; gamma labels stay
  on their days. Whole-span strict Sharpe of my 9 versions saved per draw in results/research_bots/gamma_vwap/best/shuffle_draws.csv, so
  that, if tester gvA uses the same grid and seeds, the coordinator can take the maximum over all 81.
- Random walk: 4 made-up 10-year markets with the real gamma labels laid on them in order.

## Addendum gvA-1, 2 Jan 2027 (tester gvA, rules A and B, BEFORE any run of them): the open details, plainest reading
- **Bars.** 5-minute bars of 09:30-16:00; "closed bars before the signal bar" excludes the signal bar. First-hour range = the 12
  bars 09:30-10:30; rolling 60 / 120 min = the 12 / 24 bars before the signal bar, today's session only, all of them needed. So A's first possible
  signal closes 10:35 (11:35 for 120 min), B's 10:05 (6 earlier bars needed). Last signal closes 15:00; on 13:00 half days 12:00 (an hour
  before the close). VWAP / TWAP from 5-minute typical prices (H+L+C)/3, signal bar included, so a 5-minute chart can copy it.
- **A.** Range height = high - low of the range. Stop = (the lower of the range low and the signal bar's low) - 10% of the height. "Keep
  hitting" looks at the 12 bars before the signal bar, against the same range low. NOTE: for the rolling 60-minute range this is always true
  (the bar that made the low counts), as declared; also shown, report only: at least TWO earlier bars. No trade if the signal's close is already at
  or past the target. 60 / 120-minute exits = that long after the fill, no price target, the stop stays.
- **Averages** (ATR 14 Wilder, 20-bar activity) run over regular-hours bars only, yesterday's last bars count; the 20-bar average does not
  include the signal bar. "Upper half" = close at or above the bar's middle.
- **B.** The 6 bars before the signal bar each closed below their own VWAP. The day's low so far includes the signal bar.
- **One at a time, 2 a day**, counted by filled trades, per fill count (strict / TradingView way) on its own. After a stop or target a new signal
  on that same bar's close counts; after a timed exit the next signal must come from a later bar (TradingView works that way).
- **Regimes.** Rank = share of the last 252 GEX values (that day's included) at or below it. Top half > 0.50, top quarter > 0.75, bottom half
  <= 0.50, bottom quarter <= 0.25. Opposite regimes: > 0 against < 0; half against the other half; quarter against the other END quarter.
- **Control 3 (VIX).** Calm = low VIX rank = brake. Half / quarter: the same cuts. For "sign": VIX's rank is cut where it gives the same share
  of p1 days as GEX > 0 did (one number, fixed on p1).
- **Control 4.** The days' regime labels are cut in blocks of 20 trading days and the blocks put in random order, 1,000 times.
- **"Beats"** is read on two yardsticks, whole span, strict, MNQ cost: average result per trade (in % of price, so 2013 and 2025 count alike) and daily Sharpe.
  "Gamma helps: yes" needs BOTH to beat (1), (2), (3) and 95% of (4). Average points per trade with a 95% range (bootstrap by
  day) are always shown, before and after cost, and the brake-minus-gas difference too, whatever the verdicts.
- **Absorption and VWAP splits.** All signals of the "off" version are marked at the signal's close (absorption yes / no; above VWAP yes /
  no) and both groups reported. Mirror short of A (report only): every comparison turned round (close below VWAP), and once without the VWAP condition,
  because the reel's picture is above VWAP.
- **Shuffle:** each minute takes price move AND activity of a minute with the same clock time and year; gamma labels stay with their day.
- **Honesty note:** while checking file layouts I printed the last two rows (5-6 Nov 2026) of the Yahoo VIX, VIX3M and S&P daily files. Nothing
  was run on them; every loader cuts at 31 Dec 2025.

## Addendum gvA-2, 2 Jan 2027 (tester gvA, still BEFORE any run of A or B): made the same as tester gvB's addendum above
- Rank = share of the 251 rows before at or below it (ta.percentrank 251); bottom < 0.5 / < 0.25, top >= 0.5 / >= 0.75; VIX calm < 0.5 / < 0.25, gas >= 0.5 /
  >= 0.75. Gamma row older than 5 calendar days = no regime. Block order: cut from a random start. Neighbours: sign, half, quarter in that order; a pick
  needs 30 p1 trades. Market shuffle: gvB's grid and seeds ([1, q]), so the maximum over all 81 can be taken. Dollars a trade shown beside % in every control.
- Lab activity is patchy (units change by year; 2014 has a few huge single bars): the TWAP versions, which ignore it, are the check on that.

## Addendum gvA-3, 2 Jan 2027 (tester gvA, AFTER the first NQ run of A and B; report only, picks and verdicts do not change)
- The reel's trap is "below BOTH". A's declared control keeps "above VWAP" in the gas regime too, so it does not test those exact words. Added:
  buying the range low with no VWAP condition, sorted into four boxes: brake or gas x above or below VWAP (absorption off, for enough trades,
  and on), same exits, points per trade with 95% ranges. "Above both" against "below both" is the reel's own comparison.

## Addendum gvA-4, 2 Jan 2027 (tester gvA, before the run of the joined script): how A and B run in ONE script
- One position at a time over both parts, each part at most 2 trades a day. A needs a close above VWAP and B one below it, so they can never signal
  on the same bar. "As sent" = A sign / 60 min / absorption on / range high + B sign / 0.5 ATR / day's low; "lab pick" = the two p1 picks (A sign /
  60 min / absorption on / 120 min; B half / 1 ATR / 120 min). With the stand-in: brake below 0.910, gas at or above 0.910 (sign) or 0.456 (half), so
  between 0.456 and 0.910 the lab pick may use both parts on one day.
- Typed flip price (the chart's current day only, cannot be tested by the lab): A also needs the close above the flip, B below it, and B's stop goes above
  the higher of VWAP, the flip and the signal bar's high ("stop loss above both"). The stand-in is then ignored for that day.

## Addendum gvA-5, 2 Jan 2027 (the user wants to test it on any timeframe), written BEFORE any other timeframe was run
**Any-timeframe versions, report only; nothing is picked from them; the 5-minute result stays the result.**
- **Counting.** What was 12 / 24 / 6 / 20 five-minute candles becomes 12 / 24 / 6 / 20 candles of the chart (range, touches, closes below VWAP, volume, timed
  exits). Input "Count in: Minutes" (charts up to 30 minutes) keeps the 5-minute rule's 60 / 120 / 30 / 100 minutes, rounded to whole candles, at least 2. ATR
  is always the chart's own last 14 candles. The signal hours stay: A closes 10:30-15:00, B 10:00-15:00 (this cannot change 5-minute trades).
- **Day trade** (Auto: up to 30 minutes; by hand up to 1 hour): session candles, session VWAP, flat by the close. If the look-back + 1 candles do not fit between the open and
  an hour before the close, it runs over from the day before (the 12-candle range on 30 minutes; the 24-candle range on 15). "First hour" needs candles of 30 minutes or less.
- **Swing** (Auto: above 30 minutes): every candle on the chart, no hours, no forced exit at the close, look-backs across days; VWAP and "day's low" restart each week (above 30
  minutes and under a day), month (1 to 4 days) or year (above); longest hold 24 candles; still at most 2 trades a day for each part.
- **Gamma stand-in**: last VIX / S&P day dated before the New York day on which the candle CLOSES; on candles longer than a day: the last day before the candle OPENED.
- **Candles** (TradingView's help page "How bars are built"): intraday candles count from the session open (18:00 New York on MNQ1!) and the last one is cut at the session
  close (17:00), so 4 hours = 18, 22, 02, 06, 10, 14-17; 2 and 3-day candles count from the first trading day of the year and are cut at the year's end.
- **Lab table**: MNQ to 31 Dec 2025, stand-in; 1 / 3 / 5 / 15 / 30 minutes on the lab's day-session grid; 45 / 60 minutes, 2 / 3 / 4 / 6 / 8 / 12 hours, 1 / 2 / 3 days on all minutes
  18:00-17:00; weekly only has to run. As sent, lab pick, as sent with absorption off. Main count = TradingView way on the chart's own candles; stricter = minute by minute,
  stop first, target traded through. Swing profit is booked on the exit day. Open trades are closed before the 2013 data hole; no signal in the 24 candles after it.
