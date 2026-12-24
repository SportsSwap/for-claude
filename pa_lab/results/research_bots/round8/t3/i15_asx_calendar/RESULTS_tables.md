# Idea 15 - ASX calendar sweep (R8-T3, run 2026-12-24)

Cheap check, few trades expected. Main cost SPI AP 2.24 pts. Clock market orders only (strict = TradingView).

## 15a - index event day short into the close

Event days 2013-2025: 104 (52 S&P/ASX quarterly, 52 MSCI rule-of-thumb); in the Dukascopy grid: 100.

Event days skipped by the thin-data rule (15:10-16:12 < 80% full) or missing prices: 4 (+ 4 not in the grid at all).

| name | n_p1 | n_p2 | n_p3 | sh_p1 | sh_p2 | sh_p3 | sh_all | bp_p1 | bp_p2 | bp_p3 | win | A$_AP_total | mini_bp_all | bp20_bp_all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15a short event day 15:10 -> 16:12 | 63 | 21 | 12 | 0.55 | 0.38 | -0.16 | 0.46 | 7.02 | 3.76 | -1.11 | 0.49 | 8,237.50 | 3.78 | 6.83 |
| 15a short event day 15:40 -> 16:12 | 63 | 21 | 12 | 0.36 | 0.02 | -1.56 | 0.18 | 4.07 | 0.19 | -7.26 | 0.43 | 2,712.97 | 0.29 | 3.34 |

### Pick (robust p1 score of the 2 = their average, so the better own p1 Sharpe): 15a short event day 15:10 -> 16:12 - p1 Sharpe 0.55 (passes the 0.3 screen)

- Event days: 96 trades, gross 8.8 bp, net AP 5.3 bp a trade, win 49%
- of which S&P/ASX quarterly days: 48 trades, gross 7.1 bp, net AP 3.6 bp a trade, win 46%
- of which MSCI days: 48 trades, gross 10.5 bp, net AP 7.0 bp a trade, win 52%
- Placebo, all other Fridays: 488 trades, gross -1.0 bp, net AP -4.6 bp a trade, win 38%
- Placebo, all other ASX days: 2734 trades, gross -0.7 bp, net AP -4.2 bp a trade, win 40%

- Random-day placebo (same count per year, 1000 draws, mean net a trade): p 0.002. t-test t 1.62, Bonferroni x2 p 0.218.

Per year (AP):

| year | trades | sharpe | A$_AP | net_bp |
|---|---|---|---|---|
| 2013 | 6 | -1.84 | -2,211.00 | -28.62 |
| 2014 | 7 | -0.92 | -554.50 | -6.00 |
| 2015 | 4 | -1.31 | -176.50 | -3.40 |
| 2016 | 8 | -0.22 | -178.80 | -1.70 |
| 2017 | 8 | 1.62 | 1,430.52 | 12.29 |
| 2018 | 8 | 0.09 | 87.92 | 0.67 |
| 2019 | 8 | 0.59 | 585.25 | 4.20 |
| 2020 | 8 | 1.98 | 6,292.00 | 55.59 |
| 2021 | 8 | 1.90 | 3,995.75 | 27.73 |
| 2022 | 8 | 0.15 | 143.00 | 0.94 |
| 2023 | 7 | 0.35 | 272.30 | 2.09 |
| 2024 | 8 | -2.15 | -1,951.25 | -12.38 |
| 2025 | 8 | 0.33 | 502.80 | 2.75 |

Dollars on 1 contract:

| measure | SPI AP (A$25/pt, 2.24 pts) | mini SPI (A$5/pt, 3.2 pts) |
|---|---|---|
| trades | 96.00 | 96.00 |
| A$_per_year | 634.09 | 91.35 |
| A$_per_trade | 85.81 | 12.36 |
| win_rate | 0.49 | 0.46 |
| worst_month | -731.00 | -151.00 |
| worst_drop | 3,371.30 | 760.66 |
| losing_streak | 5.00 | 9.00 |
| A$_total | 8,237.50 | 1,186.70 |
| A$_without_best_1pct | 6,118.50 | 767.70 |
| buys_n | 0.00 | 0.00 |
| buys_A$ | 0.00 | 0.00 |
| sells_n | 96.00 | 96.00 |
| sells_A$ | 8,237.50 | 1,186.70 |
| hold_min_median | 62.00 | 62.00 |

| run | sh_p1 | sh_p2 | sh_p3 | sh_all | n_p1 | n_p2 | n_p3 | bp_p1 | bp_p2 | bp_p3 |
|---|---|---|---|---|---|---|---|---|---|---|
| AP | 0.55 | 0.38 | -0.16 | 0.46 | 63 | 21 | 12 | 7.02 | 3.76 | -1.11 |
| mini | 0.42 | 0.25 | -0.32 | 0.33 | 63 | 21 | 12 | 5.37 | 2.44 | -2.26 |
| 0.005% | 0.79 | 0.63 | 0.15 | 0.70 | 63 | 21 | 12 | 10.38 | 6.36 | 1.06 |
| 0.02% | 0.69 | 0.49 | -0.06 | 0.58 | 63 | 21 | 12 | 8.88 | 4.86 | -0.44 |
| 2x | 0.25 | 0.07 | -0.54 | 0.15 | 63 | 21 | 12 | 3.17 | 0.67 | -3.78 |
| bad fills | 0.01 | -0.18 | -0.81 | -0.09 | 63 | 21 | 12 | 0.14 | -1.76 | -5.88 |
| gross | 0.83 | 0.68 | 0.22 | 0.74 | 63 | 21 | 12 | 10.88 | 6.86 | 1.56 |

**15a verdict: FAILED**: Sharpe 0.46 < 0.5; only 21 trades in p2 (too few to judge); loses in p3 at real AP cost; loses in p3 at 0.02%; only 12 trades in p3 (too few to judge)

## 15b - end of financial year (buy late June, sell in July)

### Old-years gate: ^AXJO 1993-2012

| name | years | mean net % | sum net % | win |
|---|---|---|---|---|
| 15b buy close of 3rd-last June day, sell close of July day 5 | 20 | 0.62 | 12.35 | 0.65 |
| 15b buy close of 3rd-last June day, sell close of July day 10 | 20 | 0.76 | 15.24 | 0.70 |
| 15b buy close of last June day, sell close of July day 5 | 20 | -0.16 | -3.13 | 0.45 |
| 15b buy close of last June day, sell close of July day 10 | 20 | -0.00 | -0.05 | 0.45 |

### Lab window (Dukascopy, 2013-2025)

| name | n_p1 | n_p2 | n_p3 | sh_p1 | sh_p2 | sh_p3 | sh_all | bp_p1 | bp_p2 | bp_p3 | robust | win | A$_AP_total | skipped_years |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15b buy close of 3rd-last June day, sell close of July day 5 | 8 | 3 | 1 | 0.75 | -0.75 | 0.84 | 0.33 | 121.62 | -127.48 | 39.48 | 0.73 | 0.75 | 7,969.03 | 2015 |
| 15b buy close of 3rd-last June day, sell close of July day 10 | 8 | 3 | 1 | 0.66 | 0.28 | 0.84 | 0.55 | 192.14 | 52.19 | 19.56 | 0.73 | 0.83 | 24,186.40 | 2015 |
| 15b buy close of last June day, sell close of July day 5 | 8 | 3 | 1 | 0.78 | -0.09 | 0.84 | 0.51 | 100.90 | -13.21 | 45.50 | 0.77 | 0.92 | 12,090.43 | 2015 |
| 15b buy close of last June day, sell close of July day 10 | 8 | 3 | 1 | 0.79 | 1.00 | 0.84 | 0.80 | 170.01 | 166.34 | 25.57 | 0.74 | 1.00 | 28,307.80 | 2015 |

Pick (best robust p1 score): 15b buy close of last June day, sell close of July day 5; p1 Sharpe 0.78; old-years gate FAILED (lost money 1993-2012) -> dead.

Per trade:

| entry | exit | ep | xp | net_% | A$_AP |
|---|---|---|---|---|---|
| 2013-06-28 00:00:00 | 2013-07-05 00:00:00 | 4,805.00 | 4,830.00 | 0.47 | 569.00 |
| 2014-06-30 00:00:00 | 2014-07-07 00:00:00 | 5,388.00 | 5,515.00 | 2.32 | 3,119.00 |
| 2016-06-30 00:00:00 | 2016-07-07 00:00:00 | 5,216.81 | 5,234.00 | 0.29 | 373.85 |
| 2017-06-30 00:00:00 | 2017-07-07 00:00:00 | 5,694.97 | 5,699.97 | 0.05 | 69.03 |
| 2018-06-29 00:00:00 | 2018-07-06 00:00:00 | 6,193.97 | 6,268.97 | 1.17 | 1,819.00 |
| 2019-06-28 00:00:00 | 2019-07-05 00:00:00 | 6,619.67 | 6,749.27 | 1.92 | 3,184.00 |
| 2020-06-30 00:00:00 | 2020-07-07 00:00:00 | 5,922.70 | 6,017.15 | 1.56 | 2,305.25 |
| 2021-06-30 00:00:00 | 2021-07-07 00:00:00 | 7,307.00 | 7,330.57 | 0.29 | 533.25 |
| 2022-06-30 00:00:00 | 2022-07-07 00:00:00 | 6,558.60 | 6,650.57 | 1.37 | 2,243.25 |
| 2023-06-30 00:00:00 | 2023-07-07 00:00:00 | 7,195.20 | 7,032.69 | -2.29 | -4,118.70 |
| 2024-06-28 00:00:00 | 2024-07-05 00:00:00 | 7,778.56 | 7,821.65 | 0.53 | 1,021.30 |
| 2025-06-30 00:00:00 | 2025-07-07 00:00:00 | 8,546.56 | 8,587.69 | 0.46 | 972.20 |

- Placebo (random holds of the same length in other months, 1000 draws): real 0.68% a trade, placebo mean 0.04%, p 0.123. 12 trades: no luck test can pass.

| run | sh_p1 | sh_p2 | sh_p3 | sh_all | n_p1 | n_p2 | n_p3 | bp_p1 | bp_p2 | bp_p3 |
|---|---|---|---|---|---|---|---|---|---|---|
| AP | 0.78 | -0.09 | 0.84 | 0.51 | 8 | 3 | 1 | 100.90 | -13.21 | 45.50 |
| 0.02% | 0.78 | -0.08 | 0.84 | 0.51 | 8 | 3 | 1 | 102.76 | -12.08 | 46.12 |
| mini | 0.77 | -0.10 | 0.84 | 0.50 | 8 | 3 | 1 | 99.24 | -14.56 | 44.38 |

**15b verdict: DEAD at the old-years gate**: lost money on ^AXJO 1993-2012

Random walk: mean gross Sharpe -0.02 over 36 version-seeds.

## 15a luck block (pick)

- t-test on net AP return per trade: n 96, t 1.62, p 0.1091, Bonferroni x2 (this idea) p 0.218, x230 (all t3 versions) p 1.000.
- 10,000 trade-order reshuffles (A$ on 1 AP): real worst drop A$3,371; reshuffled median A$2,313, 95% A$3,733, worst A$6,113.
- Deflated Sharpe (counting 288,303 TRIALS.csv rows, sd of this idea's version Sharpes 0.25): 0.001 (luck bar Sharpe 1.15).
- Market-structure null: random-day placebo p 0.002 (see RESULTS_tables.md)
(sd of version Sharpes floored at 0.25: only 2 versions)
