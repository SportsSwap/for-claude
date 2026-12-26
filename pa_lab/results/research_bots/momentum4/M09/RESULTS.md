# M09 Clenow regression momentum on MNQ - RESULTS (2026-12-26, tester mom4b)

Rules, grid and costs as in ../DECLARATION.md (main text, the "all 15 rules" addendum, the mom4b addendum and the
pass-bar clarification). NQ/MNQ only. Data: Dukascopy Nasdaq-100 minutes 3 Dec 2012 - 31 Dec 2025 (2026 never read),
Yahoo ^NDX daily before Dec 2012 for the daily warm-up only.

## In plain words
- The rule: fit a straight line to the log price over the last 90 bars. Score = the line's yearly growth x how well
  the line fits (R^2). Buy when the score is positive, price is above its 100-bar average and no bar in the last 90
  moved more than 4 standard deviations. Sell when price drops under the average or the score turns negative.
  Smaller size when the fit is loose. Sized by volatility (0, 1 or 2 MNQ).
- **Lab pick: 4-hour bars, lookback scale 2 (180-bar line, 200-bar average), long only.** Its robust p1 score (0.54)
  only just beat daily scale 2 (0.53).
- Real MNQ costs. **Sharpe 0.52 (Dec 2012-Sep 2021), 0.63 (Oct 2021-Jul 2024), 0.49 (Aug 2024-Dec 2025).**
  **About $1,400 a year on 1-2 MNQ**, worst drop about $5,900, worst month -$2,100. In the market 41% of days.
- It earns well under half of holding 1 MNQ ($3,400 a year) with about half the worst drop ($11,800). Whole-span
  Sharpe 0.54 vs 0.90 for holding and 0.84 for the lab's #54 pick, which also has the same worst drop ($5,900) and
  earns more ($2,400). So it is weaker than #54 on every count.
- **Luck tests fail clearly.** Shuffled markets (700 draws): median 0.52 vs the real 0.54 (single p 0.47, family-wise
  1.00). Day-shift placebo p 0.50. A random walk with Nasdaq's drift gives this version 0.52 on average.
- The 4-sigma move filter does not pick out losers: split at entry time, the entries it blocks made +$15,900 in the
  version without it; with or without the filter the rule earns about $1,380 a year.
- **Label: NEAR-MISS - failed p3 Sharpe (0.49, needs 0.5) and the luck tests.** Script: candidate.pine.

## Pass bar (CLAUDE.md item 8, read as in the 2026-12-26 clarification)
| Check | Result | |
|---|---|---|
| First screen: p1 robust Sharpe >= 0.3 (real cost) | 0.54 | PASS |
| Old-years gate (Yahoo ^NDX 1993 - Nov 2012, as-sent daily, 0.02%) | Sharpe 0.38 (holding 0.48), +112% | PASS (alive) |
| Sharpe >= 0.5 in p2 and in p3 | p2 0.63, p3 0.49 | FAIL (p3, just) |
| Positive in p2 and p3 | 0.63 and 0.49 | PASS |
| Positive at 0.02% cost | 0.52 / 0.63 / 0.48 | PASS |
| Slot shuffle p <= 0.05 (700 draws, family-wise over the 30 mom4b versions) | single 0.47, family-wise 1.00 | FAIL |
| Day-shift placebo (1,000 draws) | single 0.50, family-wise 1.00 | FAIL |
| Bonferroni t-test (n = 186) | daily % t 1.95, p 0.05 -> 1; per hold (72) p 0.08 -> 1 | FAIL |
| Deflated Sharpe | 0.0002 (all 288,534 lab trials); 0.10 (n = 186) | FAIL |
| Random walk shows no edge | no drift: mean 0.02 (gross 0.05); with Nasdaq drift: 0.52 | PASS (no edge from the code) |
| Beats holding MNQ (reported beside the label) | whole span 0.54 vs 0.90; p2 0.63 vs 0.53; p3 0.49 vs 0.94 | NO |

Fills: only market orders at the next open (no stops, limits or targets), so the TradingView way of counting fills and
the strict lab way are the same.

## All 12 versions (real MNQ cost, sizing B = 1; versions.csv)
| version | robust p1 | p1 | p2 | p3 | whole | 0.02% p1/p2/p3 | $ a year | p1 changes | holds | in market |
|---|---|---|---|---|---|---|---|---|---|---|
| M09_1D_s0.5_L | 0.38 | 0.49 | 0.14 | 0.83 | 0.46 | 0.49/0.14/0.83 | 1,378 | 160 | 61 | 54% |
| M09_1D_s0.5_LS | 0.13 | 0.19 | -0.05 | 0.38 | 0.16 | 0.19/-0.05/0.38 | 840 | 196 | 89 | 64% |
| M09_1D_s1_L | 0.52 | 0.27 | 0.60 | 0.12 | 0.31 | 0.27/0.59/0.12 | 888 | 113 | 48 | 59% |
| M09_1D_s1_LS | 0.34 | 0.07 | 0.17 | 0.09 | 0.10 | 0.07/0.17/0.08 | 533 | 131 | 68 | 67% |
| M09_1D_s2_L | 0.53 | 0.79 | 0.50 | 0.34 | 0.69 | 0.79/0.49/0.34 | 1,728 | 71 | 8 | 59% |
| M09_1D_s2_LS | 0.41 | 0.75 | 0.46 | 0.34 | 0.64 | 0.75/0.45/0.34 | 1,851 | 73 | 12 | 64% |
| M09_4h_s0.5_L | 0.46 | 0.36 | 0.20 | -0.11 | 0.26 | 0.36/0.17/-0.14 | 365 | 442 | 258 | 45% |
| M09_4h_s0.5_LS | -0.19 | -0.56 | -0.19 | -0.93 | -0.52 | -0.56/-0.22/-0.96 | -1,500 | 749 | 477 | 67% |
| M09_4h_s1_L | 0.48 | 0.56 | 1.11 | -0.34 | 0.56 | 0.56/1.09/-0.36 | 1,030 | 220 | 126 | 42% |
| M09_4h_s1_LS | -0.03 | 0.18 | 0.71 | -0.81 | 0.19 | 0.18/0.70/-0.84 | 598 | 337 | 208 | 57% |
| M09_4h_s2_L | 0.54 | 0.52 | 0.63 | 0.49 | 0.54 | 0.52/0.63/0.48 | 1,385 | 154 | 72 | 41% |
| M09_4h_s2_LS | 0.24 | 0.31 | 0.24 | 0.50 | 0.31 | 0.31/0.23/0.49 | 1,144 | 188 | 96 | 48% |
- Positive: p1 11, p2 10, p3 8, all three 7 of 12. None has Sharpe >= 0.5 in both p2 and p3.
- Long-and-short versions are worse than long only over the whole span at every bar size and scale; the fast 4h
  versions (scale 0.5) lose money long-short (-0.52 whole span).
- As sent (daily, scale 1, long only): 0.27 / 0.60 / 0.12, $888 a year.
- 4h versions start only in late May 2013 (no 4h warm-up, then the 2013 data hole).

## The pick in dollars (1-2 MNQ, real cost, Dec 2012 - Dec 2025, daily mark to market)
- Total $18,119: p1 $8,818, p2 $5,856, p3 $3,446. **$1,385 a year.** Worst drop $5,904, worst month -$2,105.
- 72 holds (all buys), win rate 33%, average $252 a hold, best $4,895, worst -$1,530, **longest losing streak 16
  holds**. Median hold 10 days (25%-75%: 1.7-36 days, longest 165). 202 contract changes (15 a year; 154 in p1).
  In the market 41% of days; average 1.3 MNQ when in.
- Without the best 1% of holds (1): $13,224. Without the best 1% of days (34): -$7,761 - the result rests on a few
  big days.
- Trade-order reshuffle (10,000, $ per hold): worst drop median $3,006, 5%-95% $1,974 - $4,839, worst $8,003
  (real order $3,057). Month order: median $4,622, 5%-95% $3,063 - $7,508.
- Per year ($): 2013 -150; 2014 234; 2015 -464; 2016 -980; 2017 3,832; 2018 -410; 2019 2,439; 2020 5,573; 2021 -816;
  2022 -1,643; 2023 4,095; 2024 3,790; 2025 2,619. Holding 1 MNQ: 1,321; 1,363; 721; 465; 3,063; -117; 4,812; 8,279;
  6,918; -10,769; 11,730; 8,420; 8,432.
- Held days vs flat days: Nasdaq rose 0.071% a day when held, 0.075% when flat (no timing skill).

## Filter check (CLAUDE.md item 6): the 4-sigma move filter, trades split at ENTRY time (no hindsight)
- Without the filter: 0.53 / 0.49 / 0.36, whole 0.50, $1,382 a year (vs 0.52 / 0.63 / 0.49, $1,385 with it).
- Holds of the no-filter version whose entry the filter would NOT block: 50, +$2,203, win 24%.
- Holds whose entry the filter WOULD block: 87, +$15,876, average +$182, win 31%.
- So the filter removes no losers; it mostly delays entries until the big move leaves the window. Its effect on the
  result is small and partly luck (it helps p2/p3, not p1).

## Costs and sizing (Sharpe p1 / p2 / p3, $ a year)
- Real 0.52 / 0.63 / 0.49 $1,385; 2x cost 0.51 / 0.63 / 0.49 $1,368; bad fills same; 0.005% 0.53 / 0.63 / 0.49;
  0.02% 0.52 / 0.63 / 0.48 $1,373; no cost 0.53 / 0.64 / 0.49 $1,403. NNQ view: $137 a year on 0-2 NNQ.
- Finer sizing (report only, 5 MNQ per 1.0 exposure, per contract): 0.59 / 0.81 / 0.79, $1,790 a year per contract,
  worst drop $4,296 (with finer sizing p3 would clear 0.5; the main 0-2 contract sizing does not).

## Benchmarks (same days, real cost)
- Buy and hold 1 MNQ: 1.05 / 0.53 / 0.94, whole 0.90, $3,411 a year, worst drop $11,768.
- #54 (momentum cross, 4h k50 z0.5 long): 0.86 / 0.74 / 1.00, whole 0.84, $2,409 a year, worst drop $5,948.
- M09 correlation with buy and hold (daily): 0.43.

## How to place it from Sydney
4-hour candles from 18:00 New York close at about 14:00, 18:00, 22:00, 02:00, 06:00, 09:00 Sydney (Nov - Mar) and
12:00, 16:00, 20:00, 00:00, 04:00, 07:00 (Apr - Sep); orders fill at the next candle's open. About 15 changes a year,
roughly half while you sleep: a TradingView alert to a broker, or the next candle you are awake for (not tested).

## Data notes
Dukascopy has no overnight minutes (16:15 - 02:00 New York) for most of 2015, all of 2016-2017 and early 2018
(momentum_cross/VERIFY.md): about 4 candles a day there instead of 6, so 180 bars spanned ~45 days instead of ~30,
and the bars differ from a TradingView MNQ1! chart. The pick's weak years 2015-2016 sit in this stretch. Hole
22 Feb - 22 May 2013: positions closed before it; the return across it is left out of the 4-sigma check. Files:
versions.csv, pick_report.json, pick_episodes.csv, luck.json. Code: scripts/research_bots/momentum4/mom4b_*.py.
