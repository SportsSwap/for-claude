# Idea 20 - Compass IRB (30m): results (R6-T3, 2026-12-21)

Rules: DECLARATION.md here and ../COMMON_DECLARATION.md. 72 versions run on Nasdaq-100 (and the same on the S&P 500). Data Dec 2012 - 31 Dec 2025 only (2026 kept for the user's TradingView test). The pick was made on p1 (Dec 2012 - Sep 2021) only.

**Verdict: NEAR-MISS - failed Sharpe 0.5 in p3.**

**The p1 pick:** 30-minute bars; c 0.333333, shorts off, T 1.5, trail none, s 2. Robust p1 score 1.04; own p1 Sharpe 1.17.

## Plain words

- One MNQ contract, real costs ($2.24 a round trip incl. 1 tick slippage each side): 402 trades Dec 2012 - Dec 2025, total $8,330 (about $637 a year); p1 $4,572, p2 $2,857, p3 $901.
- Worst month $-522; worst drop $1,446; longest losing streak 9 trades; without the best 1% of trades $6,456.
- Buys $8,330 (402 trades), sells $0 (0 trades).
- Hold time: median 16.2 h, 90% of trades within 68.7 h, longest 4.8 days; 71% held overnight.
- Same rules on 1 MES (S&P 500): total $668 (about $51 a year); p1 $-964, p2 $1,606, p3 $25.
- Holding the Nasdaq: Sharpe 1.09 / 0.53 / 0.94 in p1 / p2 / p3.

## Periods (daily Sharpe, sum of daily % pnl, drawdown, trades, win rate, avg R)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 1.170 | 32.582 | 6.976 | 296 | 0.517 | 0.233 | 69.107 | 1.433 | 23.120 |
| real | p2 | 1.197 | 9.319 | 1.440 | 58 | 0.569 | 0.406 | 23.542 | 1.916 | 4.383 |
| real | p3 | 0.374 | 1.669 | 3.602 | 48 | 0.458 | 0.137 | 6.558 | 1.249 | 7.664 |
| real | all | 1.084 | 43.569 | 6.976 | 402 | 0.517 | 0.247 | 99.207 | 1.469 | 23.120 |
| 0.005% | p1 | 1.331 | 37.147 | 6.446 | 296 | 0.517 | 0.282 | 83.517 | 1.548 | 21.230 |
| 0.005% | p2 | 1.213 | 9.443 | 1.419 | 58 | 0.569 | 0.411 | 23.827 | 1.931 | 4.359 |
| 0.005% | p3 | 0.374 | 1.668 | 3.598 | 48 | 0.458 | 0.136 | 6.551 | 1.249 | 7.652 |
| 0.005% | all | 1.199 | 48.258 | 6.446 | 402 | 0.517 | 0.283 | 113.894 | 1.558 | 21.230 |
| 0.02% | p1 | 1.174 | 32.707 | 6.881 | 296 | 0.517 | 0.236 | 69.922 | 1.439 | 22.777 |
| 0.02% | p2 | 1.104 | 8.573 | 1.524 | 58 | 0.569 | 0.375 | 21.721 | 1.821 | 4.522 |
| 0.02% | p3 | 0.212 | 0.948 | 3.748 | 48 | 0.458 | 0.095 | 4.581 | 1.167 | 8.110 |
| 0.02% | all | 1.051 | 42.228 | 6.881 | 402 | 0.517 | 0.239 | 96.224 | 1.452 | 22.777 |

## Touch variant (targets fill when price only touches the level)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 1.285 | 35.565 | 6.976 | 296 | 0.520 | 0.242 | 71.575 | 1.452 | 23.120 |
| real | p2 | 1.197 | 9.319 | 1.440 | 58 | 0.569 | 0.406 | 23.542 | 1.916 | 4.383 |
| real | p3 | 0.374 | 1.669 | 3.602 | 48 | 0.458 | 0.137 | 6.558 | 1.249 | 7.664 |
| real | all | 1.164 | 46.552 | 6.976 | 402 | 0.520 | 0.253 | 101.675 | 1.483 | 23.120 |

## Per year (real MNQ cost)

| period | from | to | days | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2012 | 2012-01-01 | 2012-12-31 | 21 | 0.000 | 0.000 | 0.000 | 0 |  |  | 0.000 |  | 0.000 |
| 2013 | 2013-01-01 | 2013-12-31 | 195 | 1.794 | 4.575 | 2.337 | 29 | 0.552 | 0.335 | 9.725 | 1.653 | 4.924 |
| 2014 | 2014-01-01 | 2014-12-31 | 258 | 1.224 | 3.578 | 1.857 | 42 | 0.571 | 0.300 | 12.599 | 1.593 | 4.627 |
| 2015 | 2015-01-01 | 2015-12-31 | 258 | 1.916 | 6.739 | 1.621 | 32 | 0.531 | 0.402 | 12.871 | 1.802 | 4.272 |
| 2016 | 2016-01-01 | 2016-12-31 | 258 | -2.260 | -5.383 | 6.268 | 25 | 0.160 | -0.723 | -18.066 | 0.242 | 19.509 |
| 2017 | 2017-01-01 | 2017-12-31 | 257 | 1.823 | 5.138 | 1.235 | 45 | 0.578 | 0.360 | 16.179 | 1.751 | 4.067 |
| 2018 | 2018-01-01 | 2018-12-31 | 258 | 2.115 | 6.597 | 1.966 | 29 | 0.621 | 0.536 | 15.556 | 2.354 | 3.172 |
| 2019 | 2019-01-01 | 2019-12-31 | 258 | 0.198 | 0.546 | 2.682 | 26 | 0.462 | -0.011 | -0.274 | 0.985 | 8.512 |
| 2020 | 2020-01-01 | 2020-12-31 | 259 | 2.064 | 8.906 | 2.312 | 33 | 0.576 | 0.418 | 13.798 | 1.964 | 3.676 |
| 2021 | 2021-01-01 | 2021-12-31 | 259 | 1.096 | 3.993 | 2.856 | 45 | 0.511 | 0.250 | 11.233 | 1.493 | 7.608 |
| 2022 | 2022-01-01 | 2022-12-31 | 258 | 1.376 | 2.314 | 0.760 | 4 | 0.750 | 0.862 | 3.449 | 4.406 | 1.013 |
| 2023 | 2023-01-01 | 2023-12-31 | 257 | 1.188 | 4.000 | 1.440 | 28 | 0.571 | 0.422 | 11.829 | 1.970 | 3.053 |
| 2024 | 2024-01-01 | 2024-12-31 | 259 | -0.419 | -1.274 | 3.602 | 30 | 0.400 | -0.016 | -0.477 | 0.974 | 7.664 |
| 2025 | 2025-01-01 | 2025-12-31 | 258 | 1.223 | 3.839 | 2.269 | 34 | 0.529 | 0.317 | 10.785 | 1.666 | 4.097 |

## Dollars per year, 1 MNQ

| year | usd |
|---|---|
| 2013 | 302 |
| 2014 | 277 |
| 2015 | 581 |
| 2016 | -517 |
| 2017 | 596 |
| 2018 | 921 |
| 2019 | 64 |
| 2020 | 1,822 |
| 2021 | 1,212 |
| 2022 | 632 |
| 2023 | 1,202 |
| 2024 | -527 |
| 2025 | 1,764 |

## Buys vs sells by period ($, 1 MNQ)

| period | buys_usd | buy_trades | sells_usd | sell_trades |
|---|---|---|---|---|
| p1 | 4,572 | 296 | 0 | 0 |
| p2 | 2,857 | 58 | 0 | 0 |
| p3 | 901 | 48 | 0 | 0 |

## What the filter removes (CLAUDE.md item 6): daily 1/3/12-month trend compass

Trades of the same version with this filter switched off, split into the ones the filter keeps and the ones it removes (real MNQ cost).

| group | period | trades | avg_R | usd_1_contract |
|---|---|---|---|---|
| kept | p1 | 296 | 0.23 | 4,571.90 |
| kept | p2+p3 | 106 | 0.28 | 3,758.36 |
| removed | p1 | 48 | 0.18 | 41.50 |
| removed | p2+p3 | 39 | 0.36 | 3,754.77 |

## Same version, unchanged, on the S&P 500 (MES cost 0.75 points, $5/point)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | -0.220 | -4.684 | 12.398 | 274 | 0.431 | -0.054 | -14.775 | 0.919 | 35.551 |
| real | p2 | 1.346 | 7.273 | 1.010 | 54 | 0.611 | 0.478 | 25.816 | 2.169 | 3.115 |
| real | p3 | -0.042 | -0.161 | 3.658 | 54 | 0.426 | 0.023 | 1.246 | 1.037 | 12.245 |
| real | all | 0.079 | 2.428 | 12.398 | 382 | 0.455 | 0.032 | 12.287 | 1.051 | 35.551 |
| 0.02% | p1 | -0.088 | -1.878 | 11.182 | 274 | 0.431 | -0.013 | -3.665 | 0.979 | 29.708 |
| 0.02% | p2 | 1.313 | 7.078 | 1.014 | 54 | 0.611 | 0.465 | 25.108 | 2.124 | 3.140 |
| 0.02% | p3 | -0.155 | -0.589 | 3.808 | 54 | 0.426 | -0.005 | -0.270 | 0.992 | 12.784 |
| 0.02% | all | 0.151 | 4.610 | 11.182 | 382 | 0.455 | 0.055 | 21.173 | 1.091 | 29.708 |

## The pick's settings on other bar sizes (reported only, not re-picked)

| bars | p1_sh | p2_sh | p3_sh | trades | usd_total |
|---|---|---|---|---|---|
| 15m | 0.69 | 0.85 | 1.13 | 735 | 8,659.48 |
| 60m | 0.47 | 0.66 | 1.26 | 199 | 4,657.04 |

## Luck tests

- t-test on R per trade (real cost), all trades: t = 3.75, p = 0.0002, Bonferroni x285,151 p = 1.000; p2+p3 only: t = 2.31, p = 0.0226, Bonferroni p = 1.000.
- Deflated Sharpe (p1, 285,151 trials = every row of TRIALS.csv incl. these): probability the true Sharpe > 0 = 0.000; luck alone would give a best p1 Sharpe of about 2.67.
- Trade-order reshuffle (10,000) worst drop in $: median 1,271, 95% 2,012, worst 3,636; actual 1,446.
- Slot-shuffle null (1000 shuffles of the 5-minute bars; every one of the 384 R6-T3 versions re-run each time): real p2+p3 Sharpe 0.90; family-wise p (max over all 384 versions) = 0.856 (shuffle max median 1.15); over versions with 30+ p1 trades p = 0.856; max within this idea only p = 0.237; re-pick null (p1 pick re-made in every shuffle) this idea p = 0.034, max of the six ideas p = 0.246.
- Random-entry placebo (long-only pick; 1000 draws of random entries on the allowed bars, same count per year, same exits): real Sharpe all years 1.08 vs placebo median 0.36 (95% 0.75), p = 0.001; p2+p3 real 0.90 vs median 0.42, p = 0.123.
- Random walk: the whole grid on a driftless random walk shows no edge (random_walk_counts.csv).

## Exit reasons

| target | stop |
|---|---|
| 208 | 194 |

## Versions

| versions | p1_positive | p2_positive | p3_positive | all_three_positive | p1_sh>=0.3 | median_p1_sh | best_p1_sh | median_p23_sh |
|---|---|---|---|---|---|---|---|---|
| 72 | 72 | 72 | 72 | 72 | 63 | 0.71 | 1.22 | 1.00 |
