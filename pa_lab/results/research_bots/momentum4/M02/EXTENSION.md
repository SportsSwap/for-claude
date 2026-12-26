# M02 Breakout (Carver): extension grid (2026-12-26)

Report only, next to the main results (../RESULTS.md, by another tester). Same data, costs, sizing (0-2 MNQ) and
periods. 12 versions: daily / 4-hour x lookback scale 0.5 / 1 / 2 x long only / long and short. The grid uses all five lookbacks (as sent) x 0.5 / 1 / 2. The main pick (slow set 80 / 160 / 320) is not in it.

## In plain words
- Extension pick (2013-Sep 2021 only, version + neighbours): **M02 1D x2 L** (L = long only, LS = long and short): Sharpe 0.77 / 0.92 / 0.27, whole 0.74,
  $3,200 a year, worst drop $11,600.
- Main pick for comparison (M02_1D_lb80-160-320_L): 0.74 / 0.69 / 0.50, whole 0.70, $3,100 a year, worst drop $10,200.
- Holding 1 MNQ: 1.05 / 0.53 / 0.94, whole 0.90, $3,400 a year, worst drop $11,800. #54: whole 0.84.
- The extension does not help: its pick is weak in Aug 2024-Dec 2025 (0.27) and has a bigger worst drop ($11,600).
- Caution on the main pick: its Aug 2024-Dec 2025 Sharpe (0.505) only just clears the 0.50 bar, and with a 600-day warm-up it is 0.39, under the bar.
- The 4-hour versions are weaker than the daily ones on average, trade far more often, and start later (no warm-up history).

## All 12 versions (extension.csv)
| Version | Sharpe p1 / p2 / p3 | whole | p1 with neighbours | $ a year | worst drop | size changes in p1 | in a trade | first exposure |
|---|---|---|---|---|---|---|---|---|
| daily x0.5 long only | 0.57 / 1.03 / 0.11 | 0.61 | 0.59 | $2,400 | $9,400 | 266 | 69% | 2012-12-03 |
| daily x0.5 long+short | 0.42 / 0.61 / 0.04 | 0.42 | 0.50 | $2,100 | $10,200 | 300 | 76% | 2012-12-03 |
| daily x1 long only | 0.62 / 1.11 / 0.52 | 0.71 | 0.65 | $3,100 | $8,400 | 148 | 74% | 2012-12-03 |
| daily x1 long+short | 0.57 / 0.58 / 0.61 | 0.58 | 0.59 | $2,800 | $8,400 | 160 | 79% | 2012-12-03 |
| **daily x2 long only** | 0.77 / 0.92 / 0.27 | 0.74 | 0.70 | $3,200 | $11,600 | 82 | 80% | 2012-12-03 |
| daily x2 long+short | 0.77 / 0.37 / 0.27 | 0.63 | 0.67 | $2,700 | $11,600 | 82 | 82% | 2012-12-03 |
| 4h x0.5 long only | 0.45 / 0.78 / 0.59 | 0.54 | 0.51 | $1,800 | $6,000 | 1198 | 63% | 2013-05-28 |
| 4h x0.5 long+short | -0.06 / 0.09 / -0.16 | -0.04 | 0.06 | $270 | $9,400 | 1673 | 85% | 2013-05-28 |
| 4h x1 long only | 0.57 / 0.70 / 0.05 | 0.53 | 0.55 | $1,500 | $7,600 | 616 | 64% | 2013-05-28 |
| 4h x1 long+short | 0.17 / 0.06 / -0.01 | 0.12 | 0.16 | $600 | $10,800 | 801 | 79% | 2013-05-28 |
| 4h x2 long only | 0.63 / 1.19 / 0.26 | 0.71 | 0.60 | $2,500 | $9,400 | 294 | 66% | 2013-05-28 |
| 4h x2 long+short | 0.36 / 0.57 / 0.38 | 0.42 | 0.27 | $2,100 | $10,500 | 363 | 74% | 2013-05-28 |

Positive at real cost: p1 11, p2 12, p3 10, all three 10 of 12 (all three at 0.02%: 10).

## Luck tests on the extension pick
- Slot shuffle (1,000 draws): real 0.74, shuffled median 0.77; single p 0.59, best-of-12 p 0.83, best-of-36 p 1.00.
- Day-shift placebo (2,000): single p 0.56, best-of-12 p 0.73.
- t-test x 186: p 1.00. Deflated Sharpe 0.64 (186 trials), 0.12 (all lab trials).
- 100 random walks, no drift: mean Sharpe of the 12 versions -0.00 (range -0.02 to 0.05, standard error of one version about 0.03). With a 15% a year drift: 0.34 (buy and hold there 0.76; the 6 long-only versions 0.46).
- Without the best 1% of days: 0.34 / 0.29 / -0.34; -$400 a year.
- 5 x finer sizing (per MNQ): 0.77 / 0.82 / 0.66, whole 0.77, $3,300 a year.

## Script
candidate.pine uses the MAIN pick as its defaults; the settings above are inputs. Not compiled. A bar-by-bar Python replica of its formulas
gives the lab's contracts on 100% of days with the lab's history, 99.6% since Oct 2021 with history from 1999
(like NQ1!), and 93.9% with history from May 2019 (like MNQ1!), because the scaling averages over all past bars.
The script therefore reads its numbers from CME_MINI:NQ1! by default on an MNQ chart (History symbol = Auto).
