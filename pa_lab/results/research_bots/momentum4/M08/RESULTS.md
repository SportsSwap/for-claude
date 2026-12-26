# M08 New high + wide trail (Wilcox & Crittenden) on MNQ - RESULTS (2026-12-26, tester mom4b)

Rules, grid and costs as in ../DECLARATION.md (main text, the "all 15 rules" addendum, the mom4b addendum, the M08
tie-break addendum and the pass-bar clarification). NQ/MNQ only. Data: Dukascopy Nasdaq-100 minutes 3 Dec 2012 -
31 Dec 2025 (cut at 00:00 New York 1 Jan 2026; 2026 never read), Yahoo ^NDX daily before Dec 2012 for warm-up only.

## In plain words
- The rule: buy when the daily close is the highest close of the last year (252 days). Stay in until a close falls
  more than 10 x ATR(10) below the best close since you bought (a very wide stop, checked on the close; you get out
  at the next open). Size by volatility: about 1 MNQ in normal times, 2 MNQ when the market is calm.
- **Lab pick: daily bars, the as-sent lengths (252-day high, ATR 10), long only.** In p1 the three daily scales made
  exactly the same trades (a tie), so the as-sent scale was taken (tie-break addendum).
- Real MNQ costs. **Sharpe 0.90 (Dec 2012-Sep 2021), 0.25 (Oct 2021-Jul 2024), 0.86 (Aug 2024-Dec 2025).**
  **About $2,900 a year on 1-2 MNQ**, worst drop about $11,100, worst month -$4,000.
- **It is nearly buy and hold.** It was in the market 90% of days and made only 6 holds in 13 years (one ran from
  Jun 2013 to Mar 2020). Holding 1 MNQ did better: Sharpe 0.90 vs 0.77 over the whole span, $3,400 vs $2,900 a year,
  about the same worst drop ($11,800 vs $11,100). It is also below the lab's #54 pick (0.84, smaller drop $5,900).
- **Luck tests fail clearly.** Shuffled markets (700 draws) give the same rule a median Sharpe of 0.81 (real 0.77):
  single p 0.61, family-wise p 0.99. Day-shift placebo p 0.55. A random walk with Nasdaq's upward drift alone gives
  this version 0.72 on average. So the result is "being long a rising Nasdaq", not a timing edge.
- **Label: NEAR-MISS - failed p2 Sharpe (0.25, needs 0.5) and the luck tests.** Script: candidate.pine.

## Pass bar (CLAUDE.md item 8, read as in the 2026-12-26 clarification)
| Check | Result | |
|---|---|---|
| First screen: p1 robust Sharpe >= 0.3 (real cost) | 0.90 | PASS |
| Old-years gate (Yahoo ^NDX 1993 - Nov 2012, as sent, 0.02%) | Sharpe 0.62 (holding 0.48), +240% | PASS (alive) |
| Sharpe >= 0.5 in p2 and in p3 | p2 0.25, p3 0.86 | FAIL (p2) |
| Positive in p2 and p3 | 0.25 and 0.86 | PASS |
| Positive at 0.02% cost | 0.90 / 0.24 / 0.86 | PASS |
| Slot shuffle p <= 0.05 (700 draws, family-wise over the 30 mom4b versions) | single 0.61, family-wise 0.99 | FAIL |
| Day-shift placebo (1,000 draws) | single 0.55, family-wise 0.81 | FAIL |
| Bonferroni t-test (n = 186) | daily % t 2.80, p 0.005 -> 0.96; per hold (6) p 0.17 -> 1 | FAIL |
| Deflated Sharpe | 0.004 (all 288,534 lab trials); 0.32 (n = 186) | FAIL |
| Random walk shows no edge | no drift: mean 0.02 (gross 0.02); with Nasdaq drift: 0.72 | PASS (no edge from the code) |
| Beats holding MNQ (reported beside the label) | whole span 0.77 vs 0.90; p2 0.25 vs 0.53; p3 0.86 vs 0.94 | NO |

Fills: only market orders at the next open (the trail is on the close), so the TradingView way of counting fills and
the strict lab way are the same.

## All 6 versions (real MNQ cost, sizing B = 1; versions.csv)
| version | robust p1 | p1 | p2 | p3 | whole | 0.02% p1/p2/p3 | $ a year | p1 changes | holds | in market |
|---|---|---|---|---|---|---|---|---|---|---|
| M08_1D_s0.5_L | 0.90 | 0.90 | 0.40 | 0.86 | 0.80 | 0.90/0.40/0.86 | 3,074 | 87 | 6 | 91% |
| M08_1D_s1_L | 0.90 | 0.90 | 0.25 | 0.86 | 0.77 | 0.90/0.24/0.86 | 2,903 | 87 | 6 | 90% |
| M08_1D_s2_L | 0.90 | 0.90 | -0.12 | 0.86 | 0.72 | 0.90/-0.12/0.86 | 2,502 | 87 | 5 | 86% |
| M08_4h_s0.5_L | 0.74 | 0.81 | 0.77 | 0.60 | 0.78 | 0.81/0.77/0.59 | 2,514 | 97 | 33 | 77% |
| M08_4h_s1_L | 0.72 | 0.67 | 0.02 | 1.03 | 0.59 | 0.67/0.01/1.03 | 1,827 | 89 | 24 | 73% |
| M08_4h_s2_L | 0.67 | 0.67 | 0.72 | 0.67 | 0.67 | 0.67/0.71/0.67 | 2,132 | 73 | 18 | 62% |
- Positive: p1 6, p2 5, p3 6, all three 5 of 6. Two versions (4h scale 0.5 and 2) have Sharpe >= 0.5 in both p2 and
  p3, but they were not the pick (p1 decides); 4h scale 1 between them is 0.02 in p2, so it is not a stable plateau.
- The daily versions are the same in p1 because the 10 x ATR trail almost never fires (2013 data hole, Mar 2020 and
  May 2022 are the only daily exits in p1-p2). 4h versions start only in May 2013 (no 4h warm-up, then the data hole).

## The pick in dollars (1-2 MNQ, real cost, Dec 2012 - Dec 2025, daily mark to market)
- Total $37,968: p1 $22,791, p2 $4,027, p3 $11,151. **$2,903 a year.** Worst drop $11,089, worst month -$4,019.
- 6 holds (all buys, 5 winners; worst hold -$164; longest losing streak 1 hold). Median hold 465 days (25%-75%:
  120-723 days, longest 2,484). 106 contract changes (8 a year; 87 in p1), mostly 1 <-> 2 MNQ as volatility moves.
  In the market 90% of days; average 1.3 MNQ when in; 2 MNQ on 27% of days.
- Without the best 1% of holds (1 hold): $26,234. Without the best 1% of days (34 days): $1,879 - nearly all the
  money comes from a few big up days, as with holding.
- Buys vs sells: long only (sells none).
- Trade-order reshuffle (10,000): 6 holds, drawdown range trivial ($164). Month-order reshuffle: worst drop median
  $7,839, 5%-95% $5,283 - $12,603 (real order $9,460).
- Per year ($): 2013 1,637; 2014 1,642; 2015 -132; 2016 -284; 2017 5,571; 2018 -1,327; 2019 4,491; 2020 7,396;
  2021 6,826; 2022 -9,058; 2023 5,945; 2024 7,415; 2025 7,870. Holding 1 MNQ: 1,321; 1,363; 721; 465; 3,063; -117;
  4,812; 8,279; 6,918; -10,769; 11,730; 8,420; 8,432.
- Held days vs flat days: Nasdaq rose 0.069% a day on days it held and 0.111% on days it was flat (no timing skill).

## Costs and sizing (Sharpe p1 / p2 / p3, $ a year)
- Real 0.90 / 0.25 / 0.86 $2,903; 2x cost 0.90 / 0.25 / 0.86 $2,894; bad fills (+2 ticks a side) same; 0.005%
  0.91 / 0.25 / 0.86; 0.02% 0.90 / 0.24 / 0.86 $2,900; no cost 0.91 / 0.25 / 0.86. NNQ view: $289 a year on 0-2 NNQ.
- Finer sizing (report only, 5 MNQ per 1.0 exposure, per contract): 0.97 / 0.59 / 0.79, $3,076 a year per contract.

## Benchmarks (same days, real cost)
- Buy and hold 1 MNQ (flat over the 2013 hole): 1.05 / 0.53 / 0.94, whole 0.90, $3,411 a year, worst drop $11,768.
- #54 (momentum cross, 4h k50 z0.5 long, re-run with the momentum_cross code): 0.86 / 0.74 / 1.00, whole 0.84,
  $2,409 a year, worst drop $5,948 (matches its own report exactly).
- M08 correlation with buy and hold (daily): 0.82.

## How to place it from Sydney
Daily bar = the 18:00-17:00 New York futures day. Decision at the 17:00 New York close = 09:00 Sydney (early Nov -
early Mar), 07:00 (Apr - Sep), 08:00 in the shoulder weeks; the order fills at the 18:00 New York open = 10:00 / 08:00 /
09:00 Sydney. About 8 changes a year, so a morning check after the close (or a TradingView alert) is enough.

## Data notes
Dukascopy hole 22 Feb - 22 May 2013: positions closed at the last close before it, flat on the first bar after it.
The lab's daily close is the last CFD minute (about 16:15 New York in some years). Warm-up before Dec 2012 is the
Yahoo Nasdaq-100 index, spliced by one constant. Files: versions.csv, pick_report.json, pick_episodes.csv, luck.json.
Code: scripts/research_bots/momentum4/mom4b_rules.py, mom4b_sim.py, mom4b_run.py; tests tests/test_mom4b_rules.py.
