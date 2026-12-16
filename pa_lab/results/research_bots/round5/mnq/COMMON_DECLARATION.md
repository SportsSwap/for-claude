# R5-M common declaration (written 2026-12-16, before any market data was read for these ideas)

Tester R5-M. Ideas 1, 2, 3, 6 (MNQ only), 7. Each idea has its own DECLARATION.md; this file holds what is shared.

## Data
- Nasdaq-100: Dukascopy USATECHIDXUSD minutes via cache_loader.cached_minutes, read inside lab.guard.unlock("final_test")
  (logged), CUT at 31 Dec 2025 (New York) before any computation. S&P 500: USA500IDXUSD the same way (second market).
- Regular hours 09:30-16:00 New York. Days are kept if they have >= 370 of 390 minutes, the 09:30 minute is present
  and the last minute (15:59) is present; missing minutes inside a day are flat at the last close.
- Yahoo ^NDX (1985-2025) and ^GSPC daily, cut at 31 Dec 2025, for the daily ideas (3, 6): long history and the
  old-years gate 1986-2012.
- VWAP: the CFD has no real volume; Dukascopy tick counts are used as volume (as the lab's QQQ noise band did).

## Periods
p1 = Dec 2012 - Sep 2021 (the ONLY period used to pick), p2 = Oct 2021 - Jul 2024, p3 = Aug 2024 - 31 Dec 2025.
Nothing in 2026 is read. Per-year results also shown. Daily ideas: old-years gate 1986-2012 on Yahoo (must not lose
money there at real cost, else dead).

## Costs (per MNQ contract, $2 per Nasdaq point, tick 0.25 pt = $0.50)
- MAIN: $1.50/side commission + 1 tick/side slippage = $4.00 a round trip = 2.00 index points.
- Lab cost: 1.12 points a round trip. Stress: 2x main = 4.00 points. Also 0.005% and 0.02% of price a round trip.
- S&P (MES, $5/pt, tick 0.25 = $1.25): $3.00 + $2.50 = $5.50 = 1.10 points a round trip (main); 2x = 2.20.
- Sized (vol-target / N-based) versions: cost charged on traded notional at the same % of price as 2.00 points.

## Fills (CLAUDE.md item 2)
Entries at a bar's close happen at that close. Resting stops fill on a touch, or at the bar's open if price gaps
through. Targets fill only if price trades THROUGH the level (a touch-only variant is reported for the pick).
Same-bar ambiguity (stop and target both inside one bar) is resolved as the stop first. Higher-timeframe values only
from completed bars.

## Sharpe and dollars
Sharpe = daily pnl in % of price (sum of trades closed that day, 0 on no-trade days), annualised sqrt(252), at
MAIN cost. Dollars per 1 contract (fixed size): per year, worst month, worst drop, longest losing streak, without the
best 1% of trades, buys vs sells, compared with holding 1 MNQ contract (buy and hold, rolled, no cost).

## Pick and pass bar
Every declared version is run; pick = best robust score on p1 (own p1 Sharpe at main cost averaged with its +/-1
grid neighbours, lab_checks.robust). First screen: pick's p1 Sharpe < 0.3 at main cost -> dead (no rescue filters);
the full report is still written. "Holds up" (CLAUDE.md 8): Sharpe >= 0.5 and positive in p2 and p3, positive at the
0.02% cost and 2x cost, luck test p <= 0.05. Failing ONLY the luck test -> kept as "passed all but luck test" with a
labelled candidate.pine.

## Luck tests (CLAUDE.md 7, matched to the strategy)
(a) t-test on R per trade, Bonferroni over all versions of the idea; (b) trade-order reshuffle Monte Carlo (10,000);
(c) intraday ideas (1, 2, 7): the lab's slot-shuffle market null (lab_checks.slot_shuffle on regular-hours
minutes), family-wise max over every version of the idea, statistic = whole-window (Dec 2012-Dec 2025) Sharpe at main
cost; daily ideas (3, 6): a day-shift placebo (the position series is shifted in time by a random 63..N-63 days,
circularly, against the real returns; family-wise max over all versions); (d) a random-walk run of each simulator
must show no edge (pytest). Deflated Sharpe counts ALL rows in results/research_bots/TRIALS.csv.
Every version is logged to TRIALS.csv (bot R5-M) in one append.
