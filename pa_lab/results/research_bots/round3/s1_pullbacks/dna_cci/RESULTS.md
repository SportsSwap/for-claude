# Idea 13b - Trader DNA CCI sister: results (R3-S1, generated 2026-12-16)

Rules: DECLARATION.md here and ../COMMON_DECLARATION.md. 17,280 versions run on Nasdaq-100 (and the same on the S&P 500). The pick was made on p1 (Dec 2012 - Sep 2021) only.

**Verdict: FAILS: not Sharpe >= 0.5 and profitable in both p2 and p3 (real cost and 0.02%).**

**The p1 pick:** 240-minute bars; idea switch A on; higher-timeframe bias off; cash-session filter on; target 1.5R; stop 1ATR; break-even at 1R on; trailing ATR; time stop off.
Robust p1 score (Sharpe averaged with its grid neighbours): 0.71; its own p1 Sharpe 0.84.

## Plain words

- One MNQ contract, real costs ($2.24 a round trip incl. 1 tick slippage each side): 53 trades 2012-2026, total $2,983; p1 $2,869, p2 $-374, p3 $488.
- Worst month $-411; worst drop $938; longest losing streak 5 trades; without the best 1% of trades $1,865.
- Buys $698 (39 trades), sells $2,285 (14 trades).
- Simply holding the Nasdaq had a Sharpe of 1.09 / 0.53 / 0.76 in p1 / p2 / p3.

## Periods (daily Sharpe, sum of daily % pnl, trades, win rate, avg R)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.843 | 18.060 | 1.297 | 32 | 0.531 | 0.425 | 13.612 | 2.170 | 2.165 |
| real | p2 | -0.218 | -1.532 | 4.186 | 15 | 0.267 | -0.097 | -1.460 | 0.820 | 4.609 |
| real | p3 | 0.445 | 1.533 | 1.365 | 6 | 0.333 | 0.327 | 1.961 | 2.917 | 1.015 |
| real | all | 0.559 | 18.062 | 4.186 | 53 | 0.434 | 0.266 | 14.114 | 1.679 | 4.609 |
| 0.005% | p1 | 0.864 | 18.544 | 1.263 | 32 | 0.531 | 0.458 | 14.647 | 2.327 | 2.032 |
| 0.005% | p2 | -0.212 | -1.490 | 4.160 | 15 | 0.267 | -0.094 | -1.406 | 0.826 | 4.572 |
| 0.005% | p3 | 0.444 | 1.532 | 1.367 | 6 | 0.333 | 0.327 | 1.959 | 2.911 | 1.018 |
| 0.005% | all | 0.575 | 18.586 | 4.160 | 53 | 0.434 | 0.287 | 15.201 | 1.755 | 4.572 |
| 0.02% | p1 | 0.844 | 18.064 | 1.293 | 32 | 0.531 | 0.428 | 13.705 | 2.186 | 2.129 |
| 0.02% | p2 | -0.243 | -1.715 | 4.295 | 15 | 0.267 | -0.115 | -1.732 | 0.792 | 4.788 |
| 0.02% | p3 | 0.418 | 1.442 | 1.397 | 6 | 0.333 | 0.306 | 1.837 | 2.668 | 1.072 |
| 0.02% | all | 0.551 | 17.791 | 4.295 | 53 | 0.434 | 0.261 | 13.810 | 1.658 | 4.788 |

## Touch variant (targets fill when price only touches the level)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.843 | 18.060 | 1.297 | 32 | 0.531 | 0.425 | 13.612 | 2.170 | 2.165 |
| real | p2 | -0.218 | -1.532 | 4.186 | 15 | 0.267 | -0.097 | -1.460 | 0.820 | 4.609 |
| real | p3 | 0.445 | 1.533 | 1.365 | 6 | 0.333 | 0.327 | 1.961 | 2.917 | 1.015 |
| real | all | 0.559 | 18.062 | 4.186 | 53 | 0.434 | 0.266 | 14.114 | 1.679 | 4.609 |

## Per year (real MNQ cost)

| period | from | to | days | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2012 | 2012-01-01 | 2012-12-31 | 21 | 0.000 | 0.000 | 0.000 | 0 |  |  | 0.000 |  | 0.000 |
| 2013 | 2013-01-01 | 2013-12-31 | 195 | 0.319 | 0.153 | 0.393 | 2 | 0.500 | 0.230 | 0.459 | 1.484 | 0.950 |
| 2014 | 2014-01-01 | 2014-12-31 | 258 | 0.292 | 0.216 | 0.352 | 6 | 0.333 | 0.085 | 0.511 | 1.222 | 1.091 |
| 2015 | 2015-01-01 | 2015-12-31 | 258 | 0.497 | 0.704 | 0.647 | 4 | 0.500 | 0.196 | 0.786 | 1.370 | 1.085 |
| 2016 | 2016-01-01 | 2016-12-31 | 258 | -0.070 | -0.109 | 0.890 | 3 | 0.333 | -0.204 | -0.611 | 0.706 | 1.050 |
| 2017 | 2017-01-01 | 2017-12-31 | 257 | -1.267 | -0.474 | 0.474 | 1 | 0.000 | -1.046 | -1.046 | 0.000 | 1.046 |
| 2018 | 2018-01-01 | 2018-12-31 | 258 | 1.221 | 3.020 | 0.335 | 4 | 0.500 | 0.726 | 2.904 | 46.166 | 0.064 |
| 2019 | 2019-01-01 | 2019-12-31 | 258 | 1.043 | 2.096 | 0.634 | 4 | 0.750 | 0.848 | 3.393 | 4.303 | 1.027 |
| 2020 | 2020-01-01 | 2020-12-31 | 259 | 2.081 | 12.593 | 0.542 | 5 | 1.000 | 1.554 | 7.768 | inf | 0.000 |
| 2021 | 2021-01-01 | 2021-12-31 | 259 | -0.137 | -0.139 | 0.503 | 3 | 0.333 | -0.184 | -0.552 | 0.729 | 1.021 |
| 2022 | 2022-01-01 | 2022-12-31 | 258 | -0.158 | -0.587 | 2.403 | 6 | 0.333 | 0.109 | 0.653 | 1.215 | 1.019 |
| 2023 | 2023-01-01 | 2023-12-31 | 257 | -0.406 | -0.643 | 1.201 | 6 | 0.167 | -0.263 | -1.580 | 0.485 | 2.042 |
| 2024 | 2024-01-01 | 2024-12-31 | 259 | -0.273 | -0.302 | 1.141 | 3 | 0.333 | -0.178 | -0.533 | 0.737 | 2.023 |
| 2025 | 2025-01-01 | 2025-12-31 | 258 | 0.987 | 2.207 | 0.691 | 5 | 0.400 | 0.593 | 2.966 | 172.685 | 0.010 |
| 2026 | 2026-01-01 | 2026-12-31 | 220 | -1.506 | -0.674 | 0.674 | 1 | 0.000 | -1.005 | -1.005 | 0.000 | 1.005 |

## Dollars per year, 1 MNQ

| year | usd |
|---|---|
| 2013 | 8 |
| 2014 | 17 |
| 2015 | 62 |
| 2016 | -14 |
| 2017 | -51 |
| 2018 | 410 |
| 2019 | 303 |
| 2020 | 2,178 |
| 2021 | -43 |
| 2022 | -108 |
| 2023 | -187 |
| 2024 | -79 |
| 2025 | 899 |
| 2026 | -411 |

## Buys vs sells by period ($, 1 MNQ)

| period | buys_usd | buy_trades | sells_usd | sell_trades |
|---|---|---|---|---|
| p1 | 935 | 25 | 1,934 | 7 |
| p2 | -730 | 10 | 356 | 5 |
| p3 | 493 | 4 | -4 | 2 |

## What the filters removed (CLAUDE.md item 6; trades of the filter-off run)

| filter | group | period | trades | avg_R | usd |
|---|---|---|---|---|---|
| A | kept | p1 | 32 | 0.425 | 2,868.836 |
| A | kept | p2+p3 | 21 | 0.024 | 113.962 |
| A | removed | p1 | 0 |  | 0.000 |
| A | removed | p2+p3 | 0 |  | 0.000 |
| sess | kept | p1 | 32 | 0.425 | 2,868.836 |
| sess | kept | p2+p3 | 21 | 0.024 | 113.962 |
| sess | removed | p1 | 19 | -0.040 | -23.187 |
| sess | removed | p2+p3 | 13 | -0.202 | -261.944 |

## Same version, unchanged, on the S&P 500 (MES cost 0.75 points, $5/point)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.185 | 1.532 | 2.512 | 28 | 0.429 | 0.069 | 1.935 | 1.127 | 5.381 |
| real | p2 | 0.434 | 2.539 | 2.377 | 19 | 0.421 | 0.105 | 1.993 | 1.204 | 5.019 |
| real | p3 | 0.034 | 0.103 | 1.834 | 7 | 0.286 | -0.158 | -1.107 | 0.729 | 2.104 |
| real | all | 0.230 | 4.174 | 2.589 | 54 | 0.407 | 0.052 | 2.822 | 1.097 | 5.665 |
| 0.02% | p1 | 0.223 | 1.845 | 2.350 | 28 | 0.429 | 0.100 | 2.787 | 1.189 | 4.730 |
| 0.02% | p2 | 0.425 | 2.488 | 2.409 | 19 | 0.421 | 0.099 | 1.876 | 1.190 | 5.103 |
| 0.02% | p3 | 0.016 | 0.047 | 1.853 | 7 | 0.286 | -0.174 | -1.217 | 0.709 | 2.164 |
| 0.02% | all | 0.241 | 4.381 | 2.649 | 54 | 0.407 | 0.064 | 3.447 | 1.120 | 5.827 |

S&P dollars per 1 MES: total $704, p1 $316, p2 $419, p3 $-31.

## Luck tests

- t-test on R per trade (real cost), all trades: t = 1.66, p = 0.1029, Bonferroni x279,793 p = 1.000; p2+p3 only: t = 0.10, p = 0.9232, Bonferroni p = 1.000.
- Deflated Sharpe (p1, 279,793 trials incl. earlier TRIALS.csv rows): probability the true Sharpe > 0 = 0.000; luck alone would give a best p1 Sharpe of about 2.72.
- Trade-order reshuffle (10,000) worst drop in $: median 874, 95% 1,426, worst 2,255; actual 938.
- Slot-shuffle null (200 shuffles, every one of 103,680 versions re-run): real p2+p3 Sharpe 0.00; family-wise p (max over all versions) = 1.000 (shuffle max median 1.49); over versions with 30+ p1 trades p = 1.000; re-pick null (p1 pick re-made in every shuffle, max of the six ideas) p = 0.960, this idea alone p = 0.517.

## Exit reasons

| stop | target |
|---|---|
| 30 | 23 |

## Versions

| versions | p1_positive | p2_positive | p3_positive | all_positive | p1_sh>=0.3 | positive_all_three | median_p1_sh | best_raw_p1_sh |
|---|---|---|---|---|---|---|---|---|
| 17280 | 5551 | 5612 | 7046 | 5424 | 2069 | 1553 | -0.256 | 0.843 |

Best robust version per bar size (information only; the pick is the best over all bar sizes):

| tf | A | htf | sess | target | stop | be | trail | tstop | robust_p1 | p1_sh_real | p2_sh_real | p3_sh_real | p23_sh_real | p1_trades | p2_trades | p3_trades | p1_sum_real | p2_sum_real | p3_sum_real | p2_sum_hi | p3_sum_hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | 0 | 1 | 2 | 0 | 0 | 0 | 0 | 0.03 | 0.30 | 0.10 | 0.66 | 0.36 | 391.00 | 116.00 | 78.00 | 12.12 | 1.61 | 9.56 | 0.21 | 8.36 |
| 1 | 1 | 1 | 1 | 4 | 0 | 0 | 0 | 0 | 0.30 | 0.69 | 0.17 | 0.09 | 0.14 | 242.00 | 83.00 | 44.00 | 31.37 | 3.60 | 1.09 | 2.60 | 0.42 |
| 2 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0.07 | 0.20 | -0.35 | 0.24 | -0.14 | 306.00 | 140.00 | 75.00 | 5.61 | -6.19 | 2.31 | -7.89 | 1.18 |
| 3 | 1 | 0 | 1 | 2 | 0 | 0 | 0 | 0 | 0.19 | 0.39 | -0.60 | 0.29 | -0.29 | 219.00 | 104.00 | 69.00 | 17.39 | -12.24 | 3.00 | -13.52 | 1.96 |
| 4 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0.56 | 0.77 | -0.63 | 0.08 | -0.35 | 103.00 | 39.00 | 31.00 | 21.91 | -6.58 | 0.55 | -7.06 | 0.08 |
| 5 | 1 | 0 | 1 | 1 | 2 | 1 | 2 | 0 | 0.71 | 0.84 | -0.22 | 0.44 | 0.00 | 32.00 | 15.00 | 6.00 | 18.06 | -1.53 | 1.53 | -1.71 | 1.44 |
