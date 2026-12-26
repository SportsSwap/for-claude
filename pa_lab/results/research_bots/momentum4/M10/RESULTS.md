# M10 Trend Intensity (Pee 2002) on MNQ - RESULTS (2026-12-26, tester mom4b)

Rules, grid and costs as in ../DECLARATION.md (main text, the "all 15 rules" addendum, the mom4b addendum and the
pass-bar clarification). NQ/MNQ only. Data: Dukascopy Nasdaq-100 minutes 3 Dec 2012 - 31 Dec 2025 (2026 never read),
Yahoo ^NDX daily before Dec 2012 for the daily warm-up only.

## In plain words
- The rule: measure how much of the time, over the last 30 bars, price sat above its 60-bar average (weighted by how
  far). That is the Trend Intensity Index (0-100). Buy above 80, sell below 50. Sized by volatility (0, 1 or 2 MNQ).
- **Lab pick: daily bars, lookback scale 2 (120-day average, 60-day window), long only.**
- Real MNQ costs. **Sharpe 0.72 (Dec 2012-Sep 2021), 0.84 (Oct 2021-Jul 2024), 0.15 (Aug 2024-Dec 2025).**
  **About $2,300 a year on 1-2 MNQ**, worst drop about $10,400, worst month -$3,450. In the market 78% of days.
- Slow: only 8 holds in 13 years (median 16 months). It sat out most of the 2022 fall (-$4,900 vs -$10,800 for
  holding) but missed the 2025 recovery (out Apr - Jul 2025, -$1,300 for the year vs +$8,400 holding).
- Holding 1 MNQ did better: Sharpe 0.90 vs 0.67 over the whole span, $3,400 vs $2,300 a year, similar worst drop.
  The lab's #54 pick is also better (0.84, drop $5,900).
- **Luck tests fail clearly.** Shuffled markets (700 draws): median 0.84 vs the real 0.67 (single p 0.90, family-wise
  1.00) - the rule does BETTER on shuffled years. Day-shift placebo p 0.60. Random walk with Nasdaq's drift: 0.70.
- **Label: NEAR-MISS - failed p3 Sharpe (0.15, needs 0.5) and the luck tests.** Script: candidate.pine.

## Pass bar (CLAUDE.md item 8, read as in the 2026-12-26 clarification)
| Check | Result | |
|---|---|---|
| First screen: p1 robust Sharpe >= 0.3 (real cost) | 0.62 | PASS |
| Old-years gate (Yahoo ^NDX 1993 - Nov 2012, as-sent daily, 0.02%) | Sharpe 0.51 (holding 0.48), +181% | PASS (alive) |
| Sharpe >= 0.5 in p2 and in p3 | p2 0.84, p3 0.15 | FAIL (p3) |
| Positive in p2 and p3 | 0.84 and 0.15 | PASS |
| Positive at 0.02% cost | 0.72 / 0.83 / 0.14 | PASS |
| Slot shuffle p <= 0.05 (700 draws, family-wise over the 30 mom4b versions) | single 0.90, family-wise 1.00 | FAIL |
| Day-shift placebo (1,000 draws) | single 0.60, family-wise 0.97 | FAIL |
| Bonferroni t-test (n = 186) | daily % t 2.44, p 0.015 -> 1; per hold (8) p 0.03 -> 1 | FAIL |
| Deflated Sharpe | 0.001 (all 288,534 lab trials); 0.21 (n = 186) | FAIL |
| Random walk shows no edge | no drift: mean 0.05 (gross 0.06); with Nasdaq drift: 0.70 | PASS (no edge from the code) |
| Beats holding MNQ (reported beside the label) | whole span 0.67 vs 0.90; p2 0.84 vs 0.53; p3 0.15 vs 0.94 | NO |

Fills: only market orders at the next open (no stops, limits or targets), so the TradingView way of counting fills and
the strict lab way are the same.

## All 12 versions (real MNQ cost, sizing B = 1; versions.csv)
| version | robust p1 | p1 | p2 | p3 | whole | 0.02% p1/p2/p3 | $ a year | p1 changes | holds | in market |
|---|---|---|---|---|---|---|---|---|---|---|
| M10_1D_s0.5_L | 0.46 | 0.41 | 0.07 | 0.90 | 0.39 | 0.41/0.07/0.89 | 1,432 | 120 | 40 | 66% |
| M10_1D_s0.5_LS | 0.13 | -0.06 | -0.48 | 0.50 | -0.10 | -0.06/-0.48/0.49 | -186 | 178 | 76 | 88% |
| M10_1D_s1_L | 0.55 | 0.52 | 0.07 | 0.74 | 0.46 | 0.52/0.07/0.73 | 1,717 | 107 | 23 | 71% |
| M10_1D_s1_LS | 0.29 | 0.33 | -0.03 | 0.34 | 0.25 | 0.33/-0.03/0.34 | 1,312 | 123 | 38 | 86% |
| M10_1D_s2_L | 0.62 | 0.72 | 0.84 | 0.15 | 0.67 | 0.72/0.83/0.14 | 2,297 | 85 | 8 | 78% |
| M10_1D_s2_LS | 0.46 | 0.60 | 0.65 | -0.30 | 0.52 | 0.60/0.65/-0.31 | 1,969 | 103 | 17 | 92% |
| M10_4h_s0.5_L | 0.42 | 0.34 | -0.09 | 0.68 | 0.28 | 0.34/-0.11/0.65 | 796 | 378 | 223 | 59% |
| M10_4h_s0.5_LS | -0.20 | -0.44 | -0.41 | -0.33 | -0.42 | -0.44/-0.43/-0.36 | -1,613 | 727 | 436 | 93% |
| M10_4h_s1_L | 0.49 | 0.50 | 0.70 | 0.15 | 0.50 | 0.50/0.69/0.13 | 1,479 | 202 | 108 | 60% |
| M10_4h_s1_LS | -0.04 | 0.05 | 0.10 | 0.02 | 0.06 | 0.05/0.09/0.00 | 627 | 357 | 202 | 90% |
| M10_4h_s2_L | 0.57 | 0.64 | 0.33 | 0.54 | 0.56 | 0.64/0.33/0.53 | 1,790 | 122 | 50 | 64% |
| M10_4h_s2_LS | 0.17 | 0.29 | 0.01 | 0.30 | 0.22 | 0.29/0.00/0.29 | 1,230 | 191 | 95 | 89% |
- Positive: p1 10, p2 8, p3 10, all three 7 of 12. None has Sharpe >= 0.5 in both p2 and p3.
- Long-and-short versions are worse than long only over the whole span at every bar size and scale (shorts lose).
- As sent (daily, scale 1, long only): 0.52 / 0.07 / 0.74, $1,717 a year. The pick's neighbour beats it in p2 and
  loses in p3: the later periods swap between scales, so no scale is clearly right.
- 4h versions start only in late May 2013 (no 4h warm-up, then the 2013 data hole).

## The pick in dollars (1-2 MNQ, real cost, Dec 2012 - Dec 2025, daily mark to market)
- Total $30,042: p1 $17,592, p2 $10,479, p3 $1,970. **$2,297 a year.** Worst drop $10,370, worst month -$3,453.
- 8 holds (all buys, 6 winners), average $3,755 a hold, best $8,660, worst -$1,286, longest losing streak 1 hold.
  Median hold 472 days (25%-75%: 139-764, longest 896). 102 contract changes (7.8 a year; 85 in p1). In the market
  78% of days; average 1.3 MNQ when in; 2 MNQ on 27% of days.
- Without the best 1% of holds (1): $21,381. Without the best 1% of days (34): -$1,324.
- Trade-order reshuffle (10,000): 8 holds, range $1,286 - $1,314 (meaningless with 8 holds). Month order: worst
  drop median $7,885, 5%-95% $5,299 - $12,766 (real order $7,874).
- Per year ($): 2013 1,730; 2014 1,642; 2015 -668; 2016 -1,356; 2017 5,571; 2018 -943; 2019 1,931; 2020 5,894;
  2021 6,826; 2022 -4,935; 2023 8,274; 2024 7,415; 2025 -1,310. Holding 1 MNQ: 1,321; 1,363; 721; 465; 3,063; -117;
  4,812; 8,279; 6,918; -10,769; 11,730; 8,420; 8,432.
- Held days vs flat days: Nasdaq rose 0.064% a day when held, 0.108% when flat (no timing skill).

## Costs and sizing (Sharpe p1 / p2 / p3, $ a year)
- Real 0.72 / 0.84 / 0.15 $2,297; 2x cost 0.72 / 0.83 / 0.15 $2,288; bad fills same; 0.005% 0.72 / 0.84 / 0.15;
  0.02% 0.72 / 0.83 / 0.14 $2,294; no cost 0.73 / 0.84 / 0.15. NNQ view: $229 a year on 0-2 NNQ.
- Finer sizing (report only, 5 MNQ per 1.0 exposure, per contract): 0.81 / 1.07 / 0.18, $2,651 a year per contract.

## Benchmarks (same days, real cost)
- Buy and hold 1 MNQ: 1.05 / 0.53 / 0.94, whole 0.90, $3,411 a year, worst drop $11,768.
- #54 (momentum cross, 4h k50 z0.5 long): 0.86 / 0.74 / 1.00, whole 0.84, $2,409 a year, worst drop $5,948.
- M10 correlation with buy and hold (daily): 0.72.

## How to place it from Sydney
Daily bar = the 18:00-17:00 New York futures day. Decision at the 17:00 New York close = 09:00 Sydney (early Nov -
early Mar), 07:00 (Apr - Sep), 08:00 in the shoulder weeks; the order fills at the 18:00 New York open = 10:00 / 08:00 /
09:00 Sydney. About 8 changes a year: a morning check after the close (or a TradingView alert) is enough.

## Data notes
Hole 22 Feb - 22 May 2013: positions closed at the last close before it, flat on the first bar after it. The lab's
daily close is the last CFD minute (about 16:15 New York in some years). Warm-up before Dec 2012 is the Yahoo
Nasdaq-100 index, spliced by one constant. Files: versions.csv, pick_report.json, pick_episodes.csv, luck.json.
Code: scripts/research_bots/momentum4/mom4b_rules.py, mom4b_sim.py, mom4b_run.py; tests tests/test_mom4b_rules.py.
