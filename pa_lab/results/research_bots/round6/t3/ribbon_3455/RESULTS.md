# Idea 22 - EMA 34/55/200 ribbon pullback (1h/30m): results (R6-T3, 2026-12-21)

Rules: DECLARATION.md here and ../COMMON_DECLARATION.md. 64 versions run on Nasdaq-100 (and the same on the S&P 500). Data Dec 2012 - 31 Dec 2025 only (2026 kept for the user's TradingView test). The pick was made on p1 (Dec 2012 - Sep 2021) only.

**Verdict: NEAR-MISS - failed Sharpe 0.5 in p2, Sharpe 0.5 in p3.**

**The p1 pick:** 60-minute bars; q 0.6, j 1, R 2, sides long, tf 60. Robust p1 score 0.18; own p1 Sharpe 0.35.

## Plain words

- One MNQ contract, real costs ($2.24 a round trip incl. 1 tick slippage each side): 687 trades Dec 2012 - Dec 2025, total $5,943 (about $454 a year); p1 $3,523, p2 $1,735, p3 $685.
- Worst month $-738; worst drop $2,048; longest losing streak 11 trades; without the best 1% of trades $1,256.
- Buys $5,943 (687 trades), sells $0 (0 trades).
- Hold time: median 21.0 h, 90% of trades within 68.8 h, longest 3.9 days; 71% held overnight.
- Same rules on 1 MES (S&P 500): total $-1,359 (about $-104 a year); p1 $-3,209, p2 $2,365, p3 $-515.
- Holding the Nasdaq: Sharpe 1.09 / 0.53 / 0.94 in p1 / p2 / p3.

## Periods (daily Sharpe, sum of daily % pnl, drawdown, trades, win rate, avg R)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.355 | 12.379 | 15.093 | 473 | 0.410 | 0.019 | 8.850 | 1.053 | 31.070 |
| real | p2 | 0.401 | 6.131 | 7.205 | 126 | 0.397 | 0.050 | 6.250 | 1.140 | 7.292 |
| real | p3 | 0.299 | 1.704 | 2.795 | 88 | 0.352 | 0.002 | 0.147 | 1.005 | 5.290 |
| real | all | 0.359 | 20.214 | 15.093 | 687 | 0.400 | 0.022 | 15.247 | 1.063 | 31.070 |
| 0.005% | p1 | 0.554 | 19.194 | 11.216 | 473 | 0.414 | 0.046 | 21.614 | 1.135 | 23.696 |
| 0.005% | p2 | 0.421 | 6.423 | 7.084 | 126 | 0.405 | 0.052 | 6.606 | 1.148 | 7.055 |
| 0.005% | p3 | 0.299 | 1.706 | 2.800 | 88 | 0.352 | 0.002 | 0.145 | 1.005 | 5.274 |
| 0.005% | all | 0.487 | 27.324 | 11.216 | 687 | 0.405 | 0.041 | 28.364 | 1.121 | 23.696 |
| 0.02% | p1 | 0.347 | 12.099 | 13.601 | 473 | 0.410 | 0.019 | 9.095 | 1.054 | 28.246 |
| 0.02% | p2 | 0.296 | 4.533 | 7.905 | 126 | 0.389 | 0.032 | 3.987 | 1.086 | 8.875 |
| 0.02% | p3 | 0.067 | 0.386 | 2.920 | 88 | 0.352 | -0.023 | -2.011 | 0.936 | 6.314 |
| 0.02% | all | 0.302 | 17.019 | 13.601 | 687 | 0.399 | 0.016 | 11.071 | 1.045 | 28.246 |

## Touch variant (targets fill when price only touches the level)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.361 | 12.621 | 14.852 | 473 | 0.410 | 0.019 | 9.193 | 1.055 | 30.727 |
| real | p2 | 0.401 | 6.131 | 7.205 | 126 | 0.397 | 0.050 | 6.250 | 1.140 | 7.292 |
| real | p3 | 0.299 | 1.704 | 2.795 | 88 | 0.352 | 0.002 | 0.147 | 1.005 | 5.290 |
| real | all | 0.363 | 20.456 | 14.852 | 687 | 0.400 | 0.023 | 15.590 | 1.064 | 30.727 |

## Per year (real MNQ cost)

| period | from | to | days | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2012 | 2012-01-01 | 2012-12-31 | 21 | 0.000 | 0.000 | 0.000 | 0 |  |  | 0.000 |  | 0.000 |
| 2013 | 2013-01-01 | 2013-12-31 | 195 | -2.262 | -5.679 | 5.679 | 41 | 0.317 | -0.238 | -9.771 | 0.480 | 9.771 |
| 2014 | 2014-01-01 | 2014-12-31 | 258 | -1.675 | -6.187 | 7.004 | 66 | 0.318 | -0.206 | -13.568 | 0.536 | 13.693 |
| 2015 | 2015-01-01 | 2015-12-31 | 258 | -0.782 | -2.453 | 4.147 | 41 | 0.366 | -0.146 | -5.999 | 0.625 | 8.414 |
| 2016 | 2016-01-01 | 2016-12-31 | 258 | 0.708 | 2.516 | 2.941 | 39 | 0.436 | 0.100 | 3.898 | 1.314 | 5.661 |
| 2017 | 2017-01-01 | 2017-12-31 | 257 | 1.282 | 4.240 | 1.790 | 54 | 0.389 | 0.200 | 10.784 | 1.651 | 2.953 |
| 2018 | 2018-01-01 | 2018-12-31 | 258 | 0.243 | 0.938 | 2.640 | 43 | 0.419 | 0.081 | 3.497 | 1.241 | 4.027 |
| 2019 | 2019-01-01 | 2019-12-31 | 258 | 1.510 | 5.768 | 1.747 | 63 | 0.460 | 0.132 | 8.316 | 1.463 | 4.623 |
| 2020 | 2020-01-01 | 2020-12-31 | 259 | 1.868 | 12.438 | 3.672 | 79 | 0.519 | 0.139 | 10.997 | 1.401 | 3.883 |
| 2021 | 2021-01-01 | 2021-12-31 | 259 | 0.338 | 1.408 | 3.855 | 62 | 0.387 | 0.020 | 1.213 | 1.058 | 6.674 |
| 2022 | 2022-01-01 | 2022-12-31 | 258 | 1.136 | 5.672 | 4.066 | 17 | 0.529 | 0.379 | 6.436 | 2.424 | 2.008 |
| 2023 | 2023-01-01 | 2023-12-31 | 257 | -0.063 | -0.420 | 7.205 | 55 | 0.382 | -0.023 | -1.260 | 0.943 | 5.883 |
| 2024 | 2024-01-01 | 2024-12-31 | 259 | 0.226 | 0.896 | 2.970 | 66 | 0.379 | -0.000 | -0.029 | 0.999 | 4.291 |
| 2025 | 2025-01-01 | 2025-12-31 | 258 | 0.275 | 1.076 | 2.795 | 61 | 0.344 | 0.012 | 0.732 | 1.035 | 4.849 |

## Dollars per year, 1 MNQ

| year | usd |
|---|---|
| 2013 | -349 |
| 2014 | -471 |
| 2015 | -233 |
| 2016 | 228 |
| 2017 | 475 |
| 2018 | 107 |
| 2019 | 870 |
| 2020 | 2,713 |
| 2021 | 342 |
| 2022 | 1,594 |
| 2023 | -160 |
| 2024 | 395 |
| 2025 | 433 |

## Buys vs sells by period ($, 1 MNQ)

| period | buys_usd | buy_trades | sells_usd | sell_trades |
|---|---|---|---|---|
| p1 | 3,523 | 473 | 0 | 0 |
| p2 | 1,735 | 126 | 0 | 0 |
| p3 | 685 | 88 | 0 | 0 |

## What the filter removes (CLAUDE.md item 6): prior daily close vs SMA50

Trades of the same version with this filter switched off, split into the ones the filter keeps and the ones it removes (real MNQ cost).

| group | period | trades | avg_R | usd_1_contract |
|---|---|---|---|---|
| kept | p1 | 473 | 0.02 | 3,522.70 |
| kept | p2+p3 | 214 | 0.03 | 2,420.18 |
| removed | p1 | 42 | 0.02 | 176.40 |
| removed | p2+p3 | 30 | 0.09 | 1,239.74 |

## Same version, unchanged, on the S&P 500 (MES cost 0.75 points, $5/point)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | -0.962 | -25.415 | 27.754 | 449 | 0.339 | -0.113 | -50.812 | 0.737 | 58.367 |
| real | p2 | 1.091 | 10.355 | 3.790 | 137 | 0.453 | 0.122 | 16.780 | 1.366 | 6.691 |
| real | p3 | -0.462 | -1.747 | 4.814 | 90 | 0.400 | -0.020 | -1.824 | 0.942 | 8.956 |
| real | all | -0.422 | -16.806 | 27.754 | 676 | 0.370 | -0.053 | -35.856 | 0.867 | 58.367 |
| 0.02% | p1 | -0.801 | -20.976 | 23.683 | 449 | 0.339 | -0.088 | -39.583 | 0.787 | 48.399 |
| 0.02% | p2 | 1.037 | 9.850 | 3.834 | 137 | 0.453 | 0.114 | 15.566 | 1.334 | 7.053 |
| 0.02% | p3 | -0.644 | -2.449 | 5.163 | 90 | 0.389 | -0.038 | -3.425 | 0.894 | 9.486 |
| 0.02% | all | -0.343 | -13.574 | 23.683 | 676 | 0.368 | -0.041 | -27.442 | 0.896 | 48.399 |

## Luck tests

- t-test on R per trade (real cost), all trades: t = 0.66, p = 0.5095, Bonferroni x285,151 p = 1.000; p2+p3 only: t = 0.49, p = 0.6217, Bonferroni p = 1.000.
- Deflated Sharpe (p1, 285,151 trials = every row of TRIALS.csv incl. these): probability the true Sharpe > 0 = 0.000; luck alone would give a best p1 Sharpe of about 2.67.
- Trade-order reshuffle (10,000) worst drop in $: median 2,837, 95% 4,520, worst 7,591; actual 2,048.
- Slot-shuffle null (1000 shuffles of the 5-minute bars; every one of the 384 R6-T3 versions re-run each time): real p2+p3 Sharpe 0.37; family-wise p (max over all 384 versions) = 1.000 (shuffle max median 1.15); over versions with 30+ p1 trades p = 1.000; max within this idea only p = 0.754; re-pick null (p1 pick re-made in every shuffle) this idea p = 0.380, max of the six ideas p = 0.828.
- Random-entry placebo (long-only pick; 1000 draws of random entries on the allowed bars, same count per year, same exits): real Sharpe all years 0.36 vs placebo median 0.26 (95% 0.63), p = 0.346; p2+p3 real 0.37 vs median 0.29, p = 0.432.
- Random walk: the whole grid on a driftless random walk shows no edge (random_walk_counts.csv).

## Exit reasons

| signal | time | stop | target |
|---|---|---|---|
| 306 | 251 | 79 | 51 |

## Versions

| versions | p1_positive | p2_positive | p3_positive | all_three_positive | p1_sh>=0.3 | median_p1_sh | best_p1_sh | median_p23_sh |
|---|---|---|---|---|---|---|---|---|
| 64 | 16 | 46 | 14 | 2 | 5 | -0.20 | 0.35 | 0.02 |
