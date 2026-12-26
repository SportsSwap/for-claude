# M06 Cubic trend (Schmidhuber): extension grid (2026-12-26)

Report only, next to the main results (../RESULTS.md, by another tester). Same data, costs, sizing (0-2 MNQ) and
periods. 12 versions: daily / 4-hour x lookback scale 0.5 / 1 / 2 x long only / long and short. The three daily long-only versions here are the same as the main grid; both testers' numbers agree.

## In plain words
- Extension pick (2013-Sep 2021 only, version + neighbours): **M06 1D x2 LS** (L = long only, LS = long and short): Sharpe 0.89 / 0.87 / 0.92, whole 0.89,
  $4,400 a year, worst drop $8,700.
- Main pick for comparison (M06_1D_h32-64-128-256-512_L): 0.91 / 1.09 / 0.92, whole 0.95, $4,500 a year, worst drop $8,700.
- Holding 1 MNQ: 1.05 / 0.53 / 0.94, whole 0.90, $3,400 a year, worst drop $11,800. #54: whole 0.84.
- Allowing shorts changes almost nothing at these settings (they lost about $1,400 in 13 years), so the simpler long-only main pick stays the better choice.
- The 4-hour versions are weaker than the daily ones on average, trade far more often, and start later (no warm-up history).

## All 12 versions (extension.csv)
| Version | Sharpe p1 / p2 / p3 | whole | p1 with neighbours | $ a year | worst drop | size changes in p1 | in a trade | first exposure |
|---|---|---|---|---|---|---|---|---|
| daily x0.5 long only | 0.77 / 1.17 / 0.54 | 0.82 | 0.79 | $3,600 | $8,300 | 175 | 70% | 2012-12-03 |
| daily x0.5 long+short | 0.68 / 1.26 / 0.93 | 0.84 | 0.75 | $4,500 | $8,300 | 205 | 78% | 2012-12-03 |
| daily x1 long only | 0.80 / 1.09 / 0.63 | 0.83 | 0.83 | $4,000 | $8,500 | 108 | 76% | 2012-12-03 |
| daily x1 long+short | 0.83 / 1.03 / 0.63 | 0.85 | 0.80 | $4,400 | $8,500 | 120 | 81% | 2012-12-03 |
| daily x2 long only | 0.91 / 1.09 / 0.92 | 0.95 | 0.85 | $4,500 | $8,700 | 75 | 79% | 2012-12-03 |
| **daily x2 long+short** | 0.89 / 0.87 / 0.92 | 0.89 | 0.86 | $4,400 | $8,700 | 77 | 82% | 2012-12-03 |
| 4h x0.5 long only | 0.58 / 0.97 / 0.11 | 0.61 | 0.69 | $2,100 | $6,900 | 810 | 61% | 2013-05-28 |
| 4h x0.5 long+short | 0.26 / 0.64 / 0.08 | 0.34 | 0.38 | $2,000 | $9,100 | 1220 | 84% | 2013-05-28 |
| 4h x1 long only | 0.80 / 0.84 / 0.21 | 0.73 | 0.76 | $2,600 | $9,100 | 422 | 62% | 2013-05-28 |
| 4h x1 long+short | 0.49 / 0.72 / 0.66 | 0.57 | 0.47 | $3,000 | $8,500 | 626 | 78% | 2013-05-28 |
| 4h x2 long only | 0.89 / 1.24 / 0.31 | 0.88 | 0.84 | $3,400 | $8,300 | 266 | 63% | 2013-05-28 |
| 4h x2 long+short | 0.67 / 0.85 / 0.59 | 0.70 | 0.58 | $3,500 | $8,900 | 304 | 74% | 2013-05-28 |

Positive at real cost: p1 12, p2 12, p3 12, all three 12 of 12 (all three at 0.02%: 12).

## Luck tests on the extension pick
- Slot shuffle (1,000 draws): real 0.89, shuffled median 0.98; single p 0.74, best-of-12 p 0.90, best-of-36 p 0.97.
- Day-shift placebo (2,000): single p 0.14, best-of-12 p 0.33.
- t-test x 186: p 0.24. Deflated Sharpe 0.82 (186 trials), 0.26 (all lab trials).
- 100 random walks, no drift: mean Sharpe of the 12 versions -0.02 (range -0.04 to 0.02, standard error of one version about 0.03). With a 15% a year drift: 0.38 (buy and hold there 0.76; the 6 long-only versions 0.50).
- Without the best 1% of days: 0.49 / 0.21 / 0.21; $610 a year.
- 5 x finer sizing (per MNQ): 0.94 / 0.90 / 0.97, whole 0.93, $4,400 a year.

## Script
candidate.pine uses the MAIN pick as its defaults; the settings above are inputs. Not compiled. A bar-by-bar Python replica of its formulas
gives the lab's contracts on 100% of days with the lab's history, 96.9% since Oct 2021 with history from 1999
(like NQ1!), and 89.2% with history from May 2019 (like MNQ1!), because the scaling averages over all past bars.
The script therefore reads its numbers from CME_MINI:NQ1! by default on an MNQ chart (History symbol = Auto).
