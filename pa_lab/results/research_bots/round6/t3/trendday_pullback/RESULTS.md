# Idea 21 - Trend-day pullback (5m/15m): results (R6-T3, 2026-12-21)

Rules: DECLARATION.md here and ../COMMON_DECLARATION.md. 48 versions run on Nasdaq-100 (and the same on the S&P 500). Data Dec 2012 - 31 Dec 2025 only (2026 kept for the user's TradingView test). The pick was made on p1 (Dec 2012 - Sep 2021) only.

**Verdict: DEAD at the first screen (p1 Sharpe < 0.3 at real MNQ cost).**

**The p1 pick:** 15-minute bars; daydef noise, trigger irb, tf 15, stop 2ATR, exit trail. Robust p1 score 0.04; own p1 Sharpe 0.15.

## Plain words

- One MNQ contract, real costs ($2.24 a round trip incl. 1 tick slippage each side): 561 trades Dec 2012 - Dec 2025, total $8,336 (about $637 a year); p1 $479, p2 $4,459, p3 $3,397.
- Worst month $-503; worst drop $1,433; longest losing streak 8 trades; without the best 1% of trades $1,905.
- Buys $6,624 (295 trades), sells $1,712 (266 trades).
- Hold time: median 2.4 h, 90% of trades within 4.5 h, longest 0.2 days; 0% held overnight.
- Same rules on 1 MES (S&P 500): total $3,156 (about $241 a year); p1 $-82, p2 $2,063, p3 $1,175.
- Holding the Nasdaq: Sharpe 1.09 / 0.53 / 0.94 in p1 / p2 / p3.

## Periods (daily Sharpe, sum of daily % pnl, drawdown, trades, win rate, avg R)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.155 | 4.401 | 7.558 | 364 | 0.404 | 0.018 | 6.501 | 1.043 | 13.858 |
| real | p2 | 1.195 | 15.351 | 3.103 | 136 | 0.456 | 0.168 | 22.874 | 1.483 | 5.477 |
| real | p3 | 0.842 | 9.562 | 2.246 | 61 | 0.443 | 0.105 | 6.432 | 1.288 | 5.701 |
| real | all | 0.525 | 29.313 | 7.558 | 561 | 0.421 | 0.064 | 35.807 | 1.162 | 13.858 |
| 0.005% | p1 | 0.349 | 9.930 | 6.905 | 364 | 0.412 | 0.065 | 23.589 | 1.168 | 11.880 |
| 0.005% | p2 | 1.225 | 15.752 | 3.064 | 136 | 0.456 | 0.174 | 23.640 | 1.504 | 5.410 |
| 0.005% | p3 | 0.842 | 9.569 | 2.240 | 61 | 0.443 | 0.106 | 6.438 | 1.289 | 5.685 |
| 0.005% | all | 0.631 | 35.251 | 6.905 | 561 | 0.426 | 0.096 | 53.666 | 1.256 | 11.880 |
| 0.02% | p1 | 0.157 | 4.470 | 8.225 | 364 | 0.401 | 0.020 | 7.306 | 1.049 | 14.077 |
| 0.02% | p2 | 1.070 | 13.712 | 3.204 | 136 | 0.456 | 0.142 | 19.373 | 1.392 | 5.661 |
| 0.02% | p3 | 0.763 | 8.654 | 2.420 | 61 | 0.443 | 0.064 | 3.913 | 1.165 | 6.168 |
| 0.02% | all | 0.481 | 26.836 | 8.247 | 561 | 0.419 | 0.055 | 30.592 | 1.137 | 14.657 |

## Touch variant (targets fill when price only touches the level)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.155 | 4.401 | 7.558 | 364 | 0.404 | 0.018 | 6.501 | 1.043 | 13.858 |
| real | p2 | 1.195 | 15.351 | 3.103 | 136 | 0.456 | 0.168 | 22.874 | 1.483 | 5.477 |
| real | p3 | 0.842 | 9.562 | 2.246 | 61 | 0.443 | 0.105 | 6.432 | 1.288 | 5.701 |
| real | all | 0.525 | 29.313 | 7.558 | 561 | 0.421 | 0.064 | 35.807 | 1.162 | 13.858 |

## Per year (real MNQ cost)

| period | from | to | days | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2012 | 2012-01-01 | 2012-12-31 | 21 | 0.967 | 0.196 | 0.377 | 2 | 0.500 | 0.110 | 0.221 | 1.244 | 0.903 |
| 2013 | 2013-01-01 | 2013-12-31 | 195 | -0.411 | -0.613 | 2.440 | 20 | 0.250 | -0.099 | -1.984 | 0.813 | 7.980 |
| 2014 | 2014-01-01 | 2014-12-31 | 258 | -0.998 | -2.997 | 3.754 | 53 | 0.377 | -0.153 | -8.121 | 0.693 | 8.121 |
| 2015 | 2015-01-01 | 2015-12-31 | 258 | 0.693 | 1.628 | 1.615 | 38 | 0.500 | 0.117 | 4.438 | 1.351 | 3.970 |
| 2016 | 2016-01-01 | 2016-12-31 | 258 | 0.631 | 2.698 | 2.285 | 48 | 0.417 | 0.157 | 7.548 | 1.387 | 7.168 |
| 2017 | 2017-01-01 | 2017-12-31 | 257 | 0.038 | 0.076 | 1.232 | 40 | 0.400 | -0.036 | -1.440 | 0.921 | 5.790 |
| 2018 | 2018-01-01 | 2018-12-31 | 258 | 1.749 | 8.301 | 1.493 | 42 | 0.524 | 0.269 | 11.288 | 1.919 | 2.868 |
| 2019 | 2019-01-01 | 2019-12-31 | 258 | -1.222 | -2.749 | 2.749 | 35 | 0.314 | -0.129 | -4.520 | 0.742 | 6.503 |
| 2020 | 2020-01-01 | 2020-12-31 | 259 | -1.123 | -4.591 | 6.169 | 45 | 0.356 | -0.138 | -6.194 | 0.697 | 8.403 |
| 2021 | 2021-01-01 | 2021-12-31 | 259 | 0.302 | 0.971 | 3.670 | 49 | 0.367 | 0.035 | 1.723 | 1.104 | 8.046 |
| 2022 | 2022-01-01 | 2022-12-31 | 258 | 1.398 | 9.011 | 3.030 | 55 | 0.491 | 0.166 | 9.123 | 1.446 | 4.506 |
| 2023 | 2023-01-01 | 2023-12-31 | 257 | 1.566 | 5.311 | 2.066 | 50 | 0.460 | 0.202 | 10.088 | 1.638 | 5.000 |
| 2024 | 2024-01-01 | 2024-12-31 | 259 | 0.422 | 0.945 | 2.462 | 40 | 0.425 | 0.100 | 3.999 | 1.312 | 6.052 |
| 2025 | 2025-01-01 | 2025-12-31 | 258 | 1.173 | 11.127 | 1.680 | 44 | 0.477 | 0.219 | 9.639 | 1.591 | 3.313 |

## Dollars per year, 1 MNQ

| year | usd |
|---|---|
| 2012 | 11 |
| 2013 | -20 |
| 2014 | -235 |
| 2015 | 152 |
| 2016 | 253 |
| 2017 | 17 |
| 2018 | 1,094 |
| 2019 | -407 |
| 2020 | -988 |
| 2021 | 150 |
| 2022 | 2,530 |
| 2023 | 1,414 |
| 2024 | 353 |
| 2025 | 4,012 |

## Buys vs sells by period ($, 1 MNQ)

| period | buys_usd | buy_trades | sells_usd | sell_trades |
|---|---|---|---|---|
| p1 | 700 | 196 | -221 | 168 |
| p2 | 2,085 | 67 | 2,374 | 69 |
| p3 | 3,839 | 32 | -442 | 29 |

## What the filter removes (CLAUDE.md item 6): trend-day direction at 10:30

Trades of the same version with this filter switched off, split into the ones the filter keeps and the ones it removes (real MNQ cost).

| group | period | trades | avg_R | usd_1_contract |
|---|---|---|---|---|
| kept | p1 | 364 | 0.02 | 479.07 |
| kept | p2+p3 | 197 | 0.15 | 7,856.62 |
| removed | p1 | 518 | -0.01 | -342.16 |
| removed | p2+p3 | 224 | 0.00 | -715.00 |

## Same version, unchanged, on the S&P 500 (MES cost 0.75 points, $5/point)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.104 | 2.493 | 5.967 | 329 | 0.362 | -0.021 | -6.820 | 0.955 | 20.910 |
| real | p2 | 1.083 | 10.211 | 2.667 | 120 | 0.442 | 0.188 | 22.532 | 1.501 | 5.370 |
| real | p3 | 0.554 | 5.072 | 2.541 | 52 | 0.346 | -0.039 | -2.024 | 0.904 | 6.831 |
| real | all | 0.395 | 17.776 | 8.634 | 501 | 0.379 | 0.027 | 13.688 | 1.063 | 26.280 |
| 0.02% | p1 | 0.256 | 6.165 | 6.019 | 329 | 0.380 | 0.024 | 7.840 | 1.055 | 19.939 |
| 0.02% | p2 | 1.050 | 9.901 | 2.702 | 120 | 0.442 | 0.179 | 21.429 | 1.469 | 5.502 |
| 0.02% | p3 | 0.510 | 4.670 | 2.629 | 52 | 0.346 | -0.067 | -3.504 | 0.842 | 7.597 |
| 0.02% | all | 0.461 | 20.735 | 8.721 | 501 | 0.391 | 0.051 | 25.765 | 1.122 | 25.441 |

## Luck tests

- t-test on R per trade (real cost), all trades: t = 1.39, p = 0.1644, Bonferroni x285,151 p = 1.000; p2+p3 only: t = 1.94, p = 0.0544, Bonferroni p = 1.000.
- Deflated Sharpe (p1, 285,151 trials = every row of TRIALS.csv incl. these): probability the true Sharpe > 0 = 0.000; luck alone would give a best p1 Sharpe of about 2.67.
- Trade-order reshuffle (10,000) worst drop in $: median 1,646, 95% 2,606, worst 4,450; actual 1,433.
- Slot-shuffle null (1000 shuffles of the 5-minute bars; every one of the 384 R6-T3 versions re-run each time): real p2+p3 Sharpe 0.99; family-wise p (max over all 384 versions) = 0.754 (shuffle max median 1.15); over versions with 30+ p1 trades p = 0.754; max within this idea only p = 0.125; re-pick null (p1 pick re-made in every shuffle) this idea p = 0.008, max of the six ideas p = 0.185.
- Random-entry placebo: not needed (not a long-only pick past the screen).
- Random walk: the whole grid on a driftless random walk shows no edge (random_walk_counts.csv).

## Exit reasons

| stop | eod |
|---|---|
| 337 | 224 |

## Versions

| versions | p1_positive | p2_positive | p3_positive | all_three_positive | p1_sh>=0.3 | median_p1_sh | best_p1_sh | median_p23_sh |
|---|---|---|---|---|---|---|---|---|
| 48 | 9 | 33 | 14 | 1 | 0 | -0.34 | 0.30 | 0.37 |
