# Idea 25 - Chew 50 EMA on 5-15m with a day-type filter: results (R6-T3, 2026-12-21)

Rules: DECLARATION.md here and ../COMMON_DECLARATION.md. 72 versions run on Nasdaq-100 (and the same on the S&P 500). Data Dec 2012 - 31 Dec 2025 only (2026 kept for the user's TradingView test). The pick was made on p1 (Dec 2012 - Sep 2021) only.

**Verdict: DEAD at the first screen (p1 Sharpe < 0.3 at real MNQ cost).**

**The p1 pick:** 15-minute bars; daytype nr4, tf 15, T 2, s 1.5. Robust p1 score 0.04; own p1 Sharpe 0.21.

## Plain words

- One MNQ contract, real costs ($2.24 a round trip incl. 1 tick slippage each side): 520 trades Dec 2012 - Dec 2025, total $3,178 (about $243 a year); p1 $1,356, p2 $1,285, p3 $537.
- Worst month $-769; worst drop $1,502; longest losing streak 10 trades; without the best 1% of trades $860.
- Buys $2,168 (248 trades), sells $1,010 (272 trades).
- Hold time: median 1.2 h, 90% of trades within 4.0 h, longest 0.2 days; 0% held overnight.
- Same rules on 1 MES (S&P 500): total $-1,838 (about $-141 a year); p1 $-1,320, p2 $-129, p3 $-389.
- Holding the Nasdaq: Sharpe 1.09 / 0.53 / 0.94 in p1 / p2 / p3.

## Periods (daily Sharpe, sum of daily % pnl, drawdown, trades, win rate, avg R)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.213 | 4.824 | 5.537 | 372 | 0.409 | -0.021 | -7.695 | 0.964 | 34.737 |
| real | p2 | 0.363 | 3.052 | 5.790 | 95 | 0.442 | 0.119 | 11.261 | 1.234 | 10.187 |
| real | p3 | 0.460 | 1.339 | 1.046 | 53 | 0.415 | 0.087 | 4.612 | 1.180 | 4.497 |
| real | all | 0.270 | 9.215 | 5.790 | 520 | 0.415 | 0.016 | 8.178 | 1.028 | 34.737 |
| 0.005% | p1 | 0.455 | 10.257 | 4.101 | 372 | 0.417 | 0.058 | 21.541 | 1.110 | 15.413 |
| 0.005% | p2 | 0.392 | 3.286 | 5.701 | 95 | 0.442 | 0.127 | 12.031 | 1.252 | 9.966 |
| 0.005% | p3 | 0.465 | 1.353 | 1.043 | 53 | 0.415 | 0.088 | 4.641 | 1.182 | 4.482 |
| 0.005% | all | 0.438 | 14.897 | 5.701 | 520 | 0.421 | 0.073 | 38.214 | 1.142 | 15.413 |
| 0.02% | p1 | 0.207 | 4.677 | 4.672 | 372 | 0.409 | -0.020 | -7.378 | 0.965 | 28.785 |
| 0.02% | p2 | 0.222 | 1.861 | 6.031 | 95 | 0.432 | 0.068 | 6.421 | 1.126 | 10.824 |
| 0.02% | p3 | 0.193 | 0.558 | 1.133 | 53 | 0.396 | 0.027 | 1.407 | 1.051 | 4.865 |
| 0.02% | all | 0.208 | 7.097 | 6.031 | 520 | 0.412 | 0.001 | 0.451 | 1.002 | 28.785 |

## Touch variant (targets fill when price only touches the level)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.224 | 5.068 | 5.290 | 372 | 0.409 | -0.017 | -6.412 | 0.970 | 33.441 |
| real | p2 | 0.363 | 3.052 | 5.790 | 95 | 0.442 | 0.119 | 11.261 | 1.234 | 10.187 |
| real | p3 | 0.460 | 1.339 | 1.046 | 53 | 0.415 | 0.087 | 4.612 | 1.180 | 4.497 |
| real | all | 0.277 | 9.459 | 5.790 | 520 | 0.415 | 0.018 | 9.462 | 1.033 | 33.441 |

## Per year (real MNQ cost)

| period | from | to | days | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2012 | 2012-01-01 | 2012-12-31 | 21 | 0.000 | 0.000 | 0.000 | 0 |  |  | 0.000 |  | 0.000 |
| 2013 | 2013-01-01 | 2013-12-31 | 195 | -2.368 | -1.877 | 2.137 | 18 | 0.222 | -0.629 | -11.319 | 0.289 | 12.539 |
| 2014 | 2014-01-01 | 2014-12-31 | 258 | -0.723 | -1.312 | 3.023 | 47 | 0.319 | -0.224 | -10.551 | 0.663 | 19.011 |
| 2015 | 2015-01-01 | 2015-12-31 | 258 | 0.961 | 2.756 | 2.083 | 49 | 0.531 | 0.223 | 10.913 | 1.440 | 6.104 |
| 2016 | 2016-01-01 | 2016-12-31 | 258 | -1.252 | -2.828 | 4.679 | 45 | 0.311 | -0.192 | -8.618 | 0.712 | 16.661 |
| 2017 | 2017-01-01 | 2017-12-31 | 257 | -1.506 | -1.574 | 1.993 | 40 | 0.325 | -0.328 | -13.121 | 0.503 | 16.150 |
| 2018 | 2018-01-01 | 2018-12-31 | 258 | 1.122 | 3.342 | 1.661 | 42 | 0.500 | 0.203 | 8.517 | 1.426 | 6.943 |
| 2019 | 2019-01-01 | 2019-12-31 | 258 | 0.073 | 0.142 | 1.958 | 45 | 0.400 | 0.044 | 2.001 | 1.081 | 7.319 |
| 2020 | 2020-01-01 | 2020-12-31 | 259 | 1.082 | 5.403 | 1.582 | 47 | 0.489 | 0.212 | 9.978 | 1.491 | 4.362 |
| 2021 | 2021-01-01 | 2021-12-31 | 259 | 1.054 | 2.328 | 1.651 | 47 | 0.489 | 0.163 | 7.669 | 1.321 | 7.219 |
| 2022 | 2022-01-01 | 2022-12-31 | 258 | -0.613 | -2.477 | 5.395 | 28 | 0.286 | -0.207 | -5.803 | 0.705 | 9.240 |
| 2023 | 2023-01-01 | 2023-12-31 | 257 | 0.899 | 2.048 | 1.462 | 35 | 0.457 | 0.184 | 6.442 | 1.419 | 4.087 |
| 2024 | 2024-01-01 | 2024-12-31 | 259 | 1.267 | 2.554 | 1.413 | 42 | 0.500 | 0.239 | 10.026 | 1.557 | 6.067 |
| 2025 | 2025-01-01 | 2025-12-31 | 258 | 0.354 | 0.713 | 0.958 | 35 | 0.400 | 0.058 | 2.045 | 1.117 | 4.084 |

## Dollars per year, 1 MNQ

| year | usd |
|---|---|
| 2013 | -125 |
| 2014 | -122 |
| 2015 | 251 |
| 2016 | -219 |
| 2017 | -200 |
| 2018 | 467 |
| 2019 | 11 |
| 2020 | 1,056 |
| 2021 | 736 |
| 2022 | -486 |
| 2023 | 609 |
| 2024 | 926 |
| 2025 | 273 |

## Buys vs sells by period ($, 1 MNQ)

| period | buys_usd | buy_trades | sells_usd | sell_trades |
|---|---|---|---|---|
| p1 | 567 | 181 | 789 | 191 |
| p2 | 546 | 43 | 738 | 52 |
| p3 | 1,055 | 24 | -517 | 29 |

## What the filter removes (CLAUDE.md item 6): day-type filter

Trades of the same version with this filter switched off, split into the ones the filter keeps and the ones it removes (real MNQ cost).

| group | period | trades | avg_R | usd_1_contract |
|---|---|---|---|---|
| kept | p1 | 372 | -0.02 | 1,355.70 |
| kept | p2+p3 | 148 | 0.11 | 1,821.85 |
| removed | p1 | 1125 | -0.14 | -2,835.60 |
| removed | p2+p3 | 492 | 0.00 | -354.88 |

## Same version, unchanged, on the S&P 500 (MES cost 0.75 points, $5/point)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | -0.457 | -9.466 | 9.636 | 382 | 0.353 | -0.214 | -81.781 | 0.688 | 84.729 |
| real | p2 | -0.141 | -0.831 | 5.119 | 121 | 0.405 | -0.101 | -12.189 | 0.834 | 24.120 |
| real | p3 | -0.546 | -1.270 | 1.646 | 54 | 0.407 | -0.062 | -3.371 | 0.897 | 7.620 |
| real | all | -0.397 | -11.567 | 11.916 | 557 | 0.370 | -0.175 | -97.341 | 0.736 | 105.507 |
| 0.02% | p1 | -0.262 | -5.396 | 7.090 | 382 | 0.356 | -0.147 | -55.978 | 0.772 | 60.613 |
| 0.02% | p2 | -0.207 | -1.222 | 5.312 | 121 | 0.405 | -0.120 | -14.495 | 0.807 | 25.366 |
| 0.02% | p3 | -0.717 | -1.681 | 1.786 | 54 | 0.407 | -0.107 | -5.793 | 0.831 | 8.816 |
| 0.02% | all | -0.286 | -8.300 | 10.056 | 557 | 0.372 | -0.137 | -76.267 | 0.785 | 83.043 |

## Luck tests

- t-test on R per trade (real cost), all trades: t = 0.29, p = 0.7736, Bonferroni x285,151 p = 1.000; p2+p3 only: t = 1.05, p = 0.2948, Bonferroni p = 1.000.
- Deflated Sharpe (p1, 285,151 trials = every row of TRIALS.csv incl. these): probability the true Sharpe > 0 = 0.000; luck alone would give a best p1 Sharpe of about 2.67.
- Trade-order reshuffle (10,000) worst drop in $: median 1,370, 95% 2,163, worst 3,898; actual 1,502.
- Slot-shuffle null (1000 shuffles of the 5-minute bars; every one of the 384 R6-T3 versions re-run each time): real p2+p3 Sharpe 0.38; family-wise p (max over all 384 versions) = 1.000 (shuffle max median 1.15); over versions with 30+ p1 trades p = 1.000; max within this idea only p = 0.804; re-pick null (p1 pick re-made in every shuffle) this idea p = 0.124, max of the six ideas p = 0.818.
- Random-entry placebo: not needed (not a long-only pick past the screen).
- Random walk: the whole grid on a driftless random walk shows no edge (random_walk_counts.csv).

## Exit reasons

| stop | eod | target | time |
|---|---|---|---|
| 244 | 133 | 116 | 27 |

## Versions

| versions | p1_positive | p2_positive | p3_positive | all_three_positive | p1_sh>=0.3 | median_p1_sh | best_p1_sh | median_p23_sh |
|---|---|---|---|---|---|---|---|---|
| 72 | 6 | 12 | 17 | 5 | 0 | -0.45 | 0.28 | -0.44 |
