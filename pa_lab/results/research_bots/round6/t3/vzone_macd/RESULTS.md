# Idea 23 - Value-zone MACD turn below rolling VWAP (1h, volume proxy): results (R6-T3, 2026-12-21)

Rules: DECLARATION.md here and ../COMMON_DECLARATION.md. 32 versions run on Nasdaq-100 (and the same on the S&P 500). Data Dec 2012 - 31 Dec 2025 only (2026 kept for the user's TradingView test). The pick was made on p1 (Dec 2012 - Sep 2021) only.

**Verdict: DEAD at the first screen (p1 Sharpe < 0.3 at real MNQ cost).**

**The p1 pick:** 60-minute bars; v 1, d 0, k 1.5, sides long, W 5. Robust p1 score 0.05; own p1 Sharpe 0.14.

## Plain words

- One MNQ contract, real costs ($2.24 a round trip incl. 1 tick slippage each side): 445 trades Dec 2012 - Dec 2025, total $828 (about $63 a year); p1 $-557, p2 $40, p3 $1,346.
- Worst month $-697; worst drop $3,180; longest losing streak 6 trades; without the best 1% of trades $-3,090.
- Buys $828 (445 trades), sells $0 (0 trades).
- Hold time: median 10.1 h, 90% of trades within 58.1 h, longest 4.0 days; 59% held overnight.
- Same rules on 1 MES (S&P 500): total $-1,370 (about $-105 a year); p1 $-1,893, p2 $147, p3 $375.
- Holding the Nasdaq: Sharpe 1.09 / 0.53 / 0.94 in p1 / p2 / p3.

## Periods (daily Sharpe, sum of daily % pnl, drawdown, trades, win rate, avg R)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.144 | 4.188 | 6.960 | 283 | 0.512 | 0.054 | 15.251 | 1.128 | 10.862 |
| real | p2 | -0.039 | -0.375 | 6.285 | 105 | 0.495 | 0.002 | 0.175 | 1.004 | 11.030 |
| real | p3 | 0.606 | 3.031 | 2.602 | 57 | 0.526 | 0.068 | 3.857 | 1.158 | 5.479 |
| real | all | 0.156 | 6.844 | 11.297 | 445 | 0.510 | 0.043 | 19.283 | 1.102 | 18.105 |
| 0.005% | p1 | 0.287 | 8.358 | 6.468 | 283 | 0.534 | 0.089 | 25.163 | 1.219 | 9.305 |
| 0.005% | p2 | -0.012 | -0.119 | 6.198 | 105 | 0.495 | 0.006 | 0.661 | 1.015 | 10.615 |
| 0.005% | p3 | 0.607 | 3.034 | 2.599 | 57 | 0.526 | 0.068 | 3.863 | 1.158 | 5.483 |
| 0.005% | all | 0.258 | 11.274 | 10.705 | 445 | 0.524 | 0.067 | 29.687 | 1.162 | 17.235 |
| 0.02% | p1 | 0.141 | 4.113 | 7.818 | 283 | 0.512 | 0.056 | 15.817 | 1.132 | 10.859 |
| 0.02% | p2 | -0.174 | -1.694 | 7.099 | 105 | 0.486 | -0.024 | -2.480 | 0.946 | 12.880 |
| 0.02% | p3 | 0.435 | 2.179 | 2.659 | 57 | 0.526 | 0.039 | 2.220 | 1.088 | 5.813 |
| 0.02% | all | 0.105 | 4.599 | 13.061 | 445 | 0.508 | 0.035 | 15.557 | 1.082 | 21.531 |

## Touch variant (targets fill when price only touches the level)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.154 | 4.469 | 6.833 | 283 | 0.516 | 0.057 | 16.040 | 1.135 | 10.844 |
| real | p2 | 0.006 | 0.062 | 6.285 | 105 | 0.505 | 0.014 | 1.493 | 1.034 | 9.712 |
| real | p3 | 0.683 | 3.383 | 2.602 | 57 | 0.544 | 0.088 | 5.022 | 1.209 | 5.479 |
| real | all | 0.181 | 7.914 | 11.170 | 445 | 0.517 | 0.051 | 22.556 | 1.121 | 16.544 |

## Per year (real MNQ cost)

| period | from | to | days | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2012 | 2012-01-01 | 2012-12-31 | 21 | 0.000 | 0.000 | 0.000 | 0 |  |  | 0.000 |  | 0.000 |
| 2013 | 2013-01-01 | 2013-12-31 | 195 | 2.560 | 7.175 | 0.809 | 29 | 0.655 | 0.535 | 15.529 | 3.535 | 2.358 |
| 2014 | 2014-01-01 | 2014-12-31 | 258 | -1.831 | -3.814 | 4.008 | 32 | 0.406 | -0.283 | -9.041 | 0.496 | 10.862 |
| 2015 | 2015-01-01 | 2015-12-31 | 258 | 0.773 | 2.761 | 2.968 | 36 | 0.500 | 0.124 | 4.467 | 1.235 | 6.298 |
| 2016 | 2016-01-01 | 2016-12-31 | 258 | 0.136 | 0.331 | 3.975 | 22 | 0.500 | 0.122 | 2.691 | 1.291 | 8.088 |
| 2017 | 2017-01-01 | 2017-12-31 | 257 | 1.360 | 3.230 | 1.639 | 26 | 0.654 | 0.189 | 4.922 | 1.513 | 4.367 |
| 2018 | 2018-01-01 | 2018-12-31 | 258 | -0.466 | -1.350 | 2.759 | 33 | 0.515 | 0.021 | 0.697 | 1.067 | 3.456 |
| 2019 | 2019-01-01 | 2019-12-31 | 258 | -0.221 | -0.767 | 3.770 | 35 | 0.543 | 0.064 | 2.226 | 1.149 | 5.132 |
| 2020 | 2020-01-01 | 2020-12-31 | 259 | 0.402 | 2.105 | 5.143 | 35 | 0.543 | 0.055 | 1.930 | 1.138 | 4.877 |
| 2021 | 2021-01-01 | 2021-12-31 | 259 | -1.611 | -6.294 | 6.352 | 45 | 0.356 | -0.219 | -9.873 | 0.586 | 9.873 |
| 2022 | 2022-01-01 | 2022-12-31 | 258 | -1.346 | -4.087 | 4.709 | 21 | 0.381 | -0.292 | -6.130 | 0.499 | 7.138 |
| 2023 | 2023-01-01 | 2023-12-31 | 257 | 0.459 | 1.578 | 2.718 | 41 | 0.512 | 0.083 | 3.383 | 1.208 | 5.527 |
| 2024 | 2024-01-01 | 2024-12-31 | 259 | 0.944 | 3.442 | 3.101 | 52 | 0.577 | 0.120 | 6.251 | 1.339 | 5.244 |
| 2025 | 2025-01-01 | 2025-12-31 | 258 | 0.718 | 2.534 | 2.015 | 38 | 0.500 | 0.059 | 2.229 | 1.136 | 5.479 |

## Dollars per year, 1 MNQ

| year | usd |
|---|---|
| 2013 | 430 |
| 2014 | -287 |
| 2015 | 238 |
| 2016 | 41 |
| 2017 | 359 |
| 2018 | -178 |
| 2019 | -116 |
| 2020 | 431 |
| 2021 | -1,732 |
| 2022 | -1,089 |
| 2023 | 315 |
| 2024 | 1,309 |
| 2025 | 1,108 |

## Buys vs sells by period ($, 1 MNQ)

| period | buys_usd | buy_trades | sells_usd | sell_trades |
|---|---|---|---|---|
| p1 | -557 | 283 | 0 | 0 |
| p2 | 40 | 105 | 0 | 0 |
| p3 | 1,346 | 57 | 0 | 0 |

## What the filter removes (CLAUDE.md item 6): volume check (Dukascopy volume proxy)

Trades of the same version with this filter switched off, split into the ones the filter keeps and the ones it removes (real MNQ cost).

| group | period | trades | avg_R | usd_1_contract |
|---|---|---|---|---|
| kept | p1 | 282 | 0.06 | -513.96 |
| kept | p2+p3 | 162 | 0.02 | 1,385.57 |
| removed | p1 | 34 | -0.04 | 43.90 |
| removed | p2+p3 | 0 |  | 0.00 |

## Same version, unchanged, on the S&P 500 (MES cost 0.75 points, $5/point)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | -0.561 | -11.779 | 14.157 | 275 | 0.465 | -0.140 | -38.589 | 0.711 | 43.430 |
| real | p2 | 0.134 | 0.948 | 3.180 | 86 | 0.512 | 0.017 | 1.420 | 1.039 | 9.987 |
| real | p3 | 0.321 | 1.215 | 1.905 | 49 | 0.490 | 0.023 | 1.121 | 1.046 | 3.763 |
| real | all | -0.302 | -9.615 | 15.114 | 410 | 0.478 | -0.088 | -36.048 | 0.815 | 45.772 |
| 0.02% | p1 | -0.428 | -8.952 | 11.494 | 275 | 0.480 | -0.108 | -29.593 | 0.770 | 34.763 |
| 0.02% | p2 | 0.094 | 0.665 | 3.243 | 86 | 0.477 | 0.007 | 0.622 | 1.017 | 10.177 |
| 0.02% | p3 | 0.220 | 0.832 | 1.944 | 49 | 0.469 | 0.001 | 0.037 | 1.001 | 3.865 |
| 0.02% | all | -0.234 | -7.454 | 12.773 | 410 | 0.478 | -0.071 | -28.935 | 0.848 | 38.005 |

## Luck tests

- t-test on R per trade (real cost), all trades: t = 0.81, p = 0.4170, Bonferroni x285,151 p = 1.000; p2+p3 only: t = 0.29, p = 0.7751, Bonferroni p = 1.000.
- Deflated Sharpe (p1, 285,151 trials = every row of TRIALS.csv incl. these): probability the true Sharpe > 0 = 0.000; luck alone would give a best p1 Sharpe of about 2.67.
- Trade-order reshuffle (10,000) worst drop in $: median 3,237, 95% 4,965, worst 8,428; actual 3,180.
- Slot-shuffle null (1000 shuffles of the 5-minute bars; every one of the 384 R6-T3 versions re-run each time): real p2+p3 Sharpe 0.18; family-wise p (max over all 384 versions) = 1.000 (shuffle max median 1.15); over versions with 30+ p1 trades p = 1.000; max within this idea only p = 0.800; re-pick null (p1 pick re-made in every shuffle) this idea p = 0.442, max of the six ideas p = 0.948.
- Random-entry placebo: not needed (not a long-only pick past the screen).
- Random walk: the whole grid on a driftless random walk shows no edge (random_walk_counts.csv).

## Exit reasons

| stop | target | time | signal | maxhold |
|---|---|---|---|---|
| 155 | 137 | 117 | 35 | 1 |

## Versions

| versions | p1_positive | p2_positive | p3_positive | all_three_positive | p1_sh>=0.3 | median_p1_sh | best_p1_sh | median_p23_sh |
|---|---|---|---|---|---|---|---|---|
| 32 | 6 | 3 | 32 | 0 | 0 | -0.23 | 0.20 | 0.09 |
