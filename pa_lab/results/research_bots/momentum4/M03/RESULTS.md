# M03 t-stat trend (Baltas & Kosowski) on MNQ - RESULTS (2026-12-26)

Rules and grid as in ../DECLARATION.md (main text + mom4e addenda, written before any run). Dukascopy Nasdaq-100
minutes, 3 Dec 2012 - 31 Dec 2025. 2026 was not used in any number. Tester: mom4e.

## In plain words
- The idea: draw a straight line through the last 126 and 252 days of prices. If the slope is clearly up (t-stat over 2)
  be long, clearly down be short, otherwise stay out. Size by volatility: calm market 2 MNQ, wild market 1 or 0.
- 12 versions were run (daily / 4-hour x half, normal, double lookback x long only / long and short).
- **The pick** (chosen on 2013-Sep 2021 only): **daily bars, half lookbacks (63 and 126 days), long only.**
  Real MNQ costs: Sharpe **0.75 / 1.04 / 0.59** (p1 / p2 / p3), whole span 0.78.
  **About $2,500 a year** holding 0, 1 or 2 MNQ (0.89 on average). Worst drop $5,500, worst month -$3,700.
- **It does not beat simply holding 1 MNQ** (whole span 0.78 vs 0.90; $2,500 vs $3,400 a year), **nor #54** (0.84,
  $2,400 a year). Its plus is about half the worst drop of holding ($5,500 vs $11,800), because it was
  flat for almost all of 2022. #54 has nearly the same drop ($5,900).
- Without its best 1% of days (34 days) it makes only $100 a year, so nearly all the profit sits in a few big days.
- Only 18 holds in 13 years (median 157 days). That is far longer than your usual 2 weeks, and too few to prove much.
- The choice of pick was very close: the three daily long-only versions score 0.771, 0.759, 0.761 (half / normal / double).
- Verdict: **"PASSED all but luck test"**. A slow way of being long the Nasdaq with smaller drops, not a proven edge.
  Script: candidate.pine (labelled with this).

## Pass bar (read as in the DECLARATION's clarification, which was written after the first grids existed)
| Check | Result | |
|---|---|---|
| First screen: p1 robust Sharpe >= 0.3 at real cost | 0.77 | PASS |
| Old-years gate: as sent, long only, Yahoo ^NDX 1993-2012 at 0.02% | Sharpe 0.63 (holding 0.49) | PASS |
| Sharpe >= 0.5 in both p2 and p3 (real cost) | 1.04 and 0.59 | PASS |
| Positive at 0.02% cost | 0.76 / 1.04 / 0.59 | PASS |
| Slot-shuffle luck test <= 0.05 (1,000 draws) | single p 0.65; best of its 12 p 0.99; best of this tester's 36 p 1.00 | FAIL |
| Bonferroni t-test (x 186 versions of all 15 rules) | daily t 2.82, p 0.005 -> 0.90 (x 12: 0.06) | FAIL |
| Deflated Sharpe (needs 0.95) | 0.69 with 186 trials; 0.15 with all 288,540 lab trials | FAIL |
| Beats holding MNQ: higher whole-span Sharpe | 0.78 vs 0.90 | FAIL |
| ... and not worse in p2 and p3 | p2 1.04 vs 0.53 (better), p3 0.59 vs 0.94 (worse) | FAIL |
| Beats #54 (whole span) | 0.78 vs 0.84 (p1 0.86, p2 0.74, p3 1.00) | FAIL |
| Random walk shows no edge | see below | PASS |

There are no limit orders, targets or stops (market orders at the next bar's open only), so the TradingView way of
counting fills and the strict lab way give the same result.

## All 12 versions (versions.csv)
| Version | Sharpe p1 / p2 / p3 | whole | p1 with neighbours | $ a year | worst drop | size changes in p1 | in a trade | first exposure |
|---|---|---|---|---|---|---|---|---|
| **daily x0.5 long only** | 0.75 / 1.04 / 0.59 | 0.78 | 0.77 | $2,500 | $5,500 | 55 | 69% | 2012-12-04 |
| daily x0.5 long+short | 0.64 / 0.39 / -0.04 | 0.52 | 0.70 | $1,600 | $9,300 | 65 | 76% | 2012-12-04 |
| daily x1 long only | 0.79 / 1.02 / 0.77 | 0.81 | 0.76 | $2,900 | $6,300 | 35 | 76% | 2012-12-03 |
| daily x1 long+short | 0.76 / 0.50 / 0.77 | 0.70 | 0.71 | $2,700 | $8,400 | 37 | 83% | 2012-12-03 |
| daily x2 long only | 0.73 / 0.52 / 1.00 | 0.73 | 0.76 | $2,800 | $10,100 | 36 | 82% | 2012-12-03 |
| daily x2 long+short | 0.73 / 0.03 / 1.00 | 0.63 | 0.75 | $2,500 | $12,200 | 36 | 86% | 2012-12-03 |
| 4h x0.5 long only | 0.62 / 0.90 / 0.05 | 0.61 | 0.59 | $1,300 | $6,500 | 198 | 54% | 2013-07-08 |
| 4h x0.5 long+short | 0.09 / 0.40 / -0.09 | 0.13 | 0.19 | $790 | $9,500 | 313 | 75% | 2013-07-08 |
| 4h x1 long only | 0.56 / 0.61 / 0.80 | 0.60 | 0.65 | $1,700 | $5,200 | 102 | 59% | 2013-07-08 |
| 4h x1 long+short | 0.29 / -0.15 / 0.38 | 0.20 | 0.35 | $760 | $7,000 | 143 | 75% | 2013-07-08 |
| 4h x2 long only | 0.76 / 0.49 / 0.45 | 0.67 | 0.66 | $1,700 | $6,400 | 59 | 64% | 2013-08-06 |
| 4h x2 long+short | 0.66 / -0.06 / 0.23 | 0.44 | 0.48 | $1,300 | $9,200 | 69 | 74% | 2013-08-06 |

Positive at real cost: p1 12, p2 10, p3 10, all three 8 of 12 (all three at 0.02%: 8). Over the whole span long only beats long and short at every setting; the shorts lost money in all 6 long-and-short versions.
The 4-hour versions have no warm-up history (first exposure Jul-Aug 2013) and are hit by the missing overnight prices of
2015-early 2018 (about 4 candles a day instead of 6, so their lookbacks and volatility are off in those years).
As sent (daily, normal lookbacks, long and short): 0.76 / 0.50 / 0.77, whole 0.70, $2,700 a year, worst drop $8,400;
buys $37,500, sells -$2,000.

## The pick at each cost
| Cost a round trip | p1 / p2 / p3 | whole | $ a year | worst drop |
|---|---|---|---|---|
| Real MNQ (1.12 pts) | 0.75 / 1.04 / 0.59 | 0.78 | $2,500 | $5,500 |
| 2 x real | 0.75 / 1.04 / 0.59 | 0.77 | $2,400 | $5,500 |
| Bad fills (+2 ticks a side) | 0.75 / 1.04 / 0.59 | 0.77 | $2,400 | $5,500 |
| 0.005% | 0.76 / 1.04 / 0.59 | 0.78 | $2,500 | $5,500 |
| 0.02% (stress) | 0.76 / 1.04 / 0.59 | 0.78 | $2,500 | $5,500 |
| NNQ view (2.25 pts, $0.20) | 0.75 / 1.04 / 0.59 | 0.77 | $240 | $550 |
| no cost | 0.76 / 1.04 / 0.59 | 0.78 | $2,500 | $5,500 |

| | Sharpe p1 / p2 / p3 | whole | $ a year | worst month | worst drop |
|---|---|---|---|---|---|
| M03 pick (0-2 MNQ) | 0.75 / 1.04 / 0.59 | 0.78 | $2,500 | -$3,700 | $5,500 |
| Buy and hold 1 MNQ | 1.05 / 0.53 / 0.94 | 0.90 | $3,400 | -$4,000 | $11,800 |
| #54 momentum cross (1 MNQ) | 0.86 / 0.74 / 1.00 | 0.84 | $2,400 | -$1,900 | $5,900 |
| M03 pick, 5 x finer sizing (per MNQ, report only) | 0.60 / 0.72 / 0.42 | 0.60 | $2,000 | -$3,200 | $7,600 |

Finer sizing is worse (0.60), so part of the 1-MNQ result comes from how the exposure happens to round. That is a warning, not a plus.

- In a trade 69% of days. 18 holds (win rate 67%), median 157 days, longest 645. 5.0 size changes a year.
- Longest losing streak: 3 holds, 3 months. Without the best 1% of days: Sharpe 0.09 / 0.87 / 0.29.
- Buys $32,100; no sells (long only). Daily P&L correlation with holding 0.64, with #54 0.46.
- Sharpe on points instead of %: 0.60 / 0.94 / 0.59, whole 0.64.

| Year | Sharpe | $ (0-2 MNQ) | Hold 1 MNQ | #54 |
|---|---|---|---|---|
| 2012 | 0.00 | $0 | -$20 | $0 |
| 2013 | 2.48 | $2,200 | $1,300 | $650 |
| 2014 | 0.49 | $780 | $1,400 | $720 |
| 2015 | -0.66 | -$1,100 | $720 | -$600 |
| 2016 | -0.22 | -$290 | $470 | -$370 |
| 2017 | 2.34 | $5,200 | $3,100 | $680 |
| 2018 | 0.04 | -$180 | -$120 | -$320 |
| 2019 | 1.08 | $2,500 | $4,800 | $3,200 |
| 2020 | 1.04 | $4,700 | $8,300 | $8,100 |
| 2021 | 0.82 | $4,400 | $6,900 | $4,600 |
| 2022 | -1.92 | -$3,700 | -$10,800 | -$4,100 |
| 2023 | 1.81 | $6,500 | $11,700 | $9,200 |
| 2024 | 0.90 | $5,000 | $8,400 | $5,200 |
| 2025 | 0.85 | $6,100 | $8,400 | $4,500 |

## What the |t| > 2 rule does
Using only the direction of the line (no threshold) at the same settings: Sharpe 0.50 / 0.77 / 0.89, whole 0.58,
$2,100 a year. The threshold holds less on 160 days (it left out $2,300, which were winners) and more on
198 days (it added $6,900: a weak down-slope no longer cancels a clear up-slope). So it does not remove
losers; its gain comes from staying long more often in a rising market.

## Luck tests
- Slot shuffle (1,000 draws; 4-hour moves swapped within the year and time slot, daily bars rebuilt): real 0.78, shuffled median
  0.84, 95% 1.11. **Single p 0.65, best-of-12 p 0.99, best-of-36 p 1.00.** The shuffle keeps each year's rise, so
  this asks whether the timing adds anything beyond being long in rising years.
- Day-shift placebo (2,000 draws, same positions moved to other dates): median 0.69, single p 0.37, best-of-12 p 0.64.
- Trade-order reshuffle (10,000), by month: median worst drop $5,900, 5-95% $4,100-$9,500, worst $16,400. By hold
  (only 18 of them): median $990. Plan for a drop of $6,000-$10,000, not $5,500.
- 100 random walks, no drift: mean Sharpe of the 12 versions -0.01 (range -0.05 to 0.02, standard error of one version about 0.03). With a 15% a year drift: 0.40 (buy and hold there 0.76; the 6 long-only versions 0.55). The simulator invents no edge: with no drift there is
  nothing, and a rising market alone already gives a long-only version a good part of the real result.

## Placing it from Sydney
The daily bar closes at 09:00 Sydney (Nov to early Mar), 08:00 (a few weeks in Mar and Oct) or 07:00 (Apr-Sep). The order fills at the 18:00
New York open, one hour later (10:00 / 09:00 / 08:00). About 5 orders a year, so by hand is easy.

## Script against lab
- candidate.pine was not compiled (no Pine compiler here). Its formulas were copied into a bar-by-bar Python replica
  (mom4e_pine.py), which gives the same contracts as the lab on 100% of days.
- The script reads its numbers from NQ1! by default (history from about 1999): the replica then gives 100% the same contracts.
  With only MNQ1!'s own history (from May 2019) it is the same as the lab on 93% of days since then and 100% since Oct 2021 (first value 2019-10-28).
- The lab's CFD day ends about 16:15 New York, futures at 17:00; no overnight prices in the lab for most of 2015-early 2018.

## Files
versions.csv, report.json, luck.json, random_walk.json, pinecheck.json, candidate.pine. Code: scripts/research_bots/momentum4/mom4e_*.py.
Tests: tests/test_mom4e_tstat.py. TRIALS.csv: 37 rows, bot "mom4e" (36 grid versions of M03 / M02 / M06 + the no-threshold run).
The deflated Sharpe here uses the spread of all 36 versions (0.23); the M02 / M06 main tester used the spread of his 18 (0.10).
