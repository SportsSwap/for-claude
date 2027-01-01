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
