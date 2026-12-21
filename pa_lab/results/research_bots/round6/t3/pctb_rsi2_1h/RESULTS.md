# Idea 24 - 1h %b / RSI(2) pullback in a daily uptrend (VXN gate): results (R6-T3, 2026-12-21)

Rules: DECLARATION.md here and ../COMMON_DECLARATION.md. 96 versions run on Nasdaq-100 (and the same on the S&P 500). Data Dec 2012 - 31 Dec 2025 only (2026 kept for the user's TradingView test). The pick was made on p1 (Dec 2012 - Sep 2021) only.

**Verdict: DEAD at the first screen (p1 Sharpe < 0.3 at real MNQ cost).**

**The p1 pick:** 60-minute bars; trigger pctb, streak 2, gate vxn, exit mid, N 24, m 6. Robust p1 score 0.12; own p1 Sharpe 0.27.

## Plain words

- One MNQ contract, real costs ($2.24 a round trip incl. 1 tick slippage each side): 86 trades Dec 2012 - Dec 2025, total $3,136 (about $240 a year); p1 $912, p2 $2,127, p3 $97.
- Worst month $-846; worst drop $1,382; longest losing streak 4 trades; without the best 1% of trades $2,473.
- Buys $3,136 (86 trades), sells $0 (0 trades).
- Hold time: median 18.0 h, 90% of trades within 68.5 h, longest 3.7 days; 81% held overnight.
- Same rules on 1 MES (S&P 500): total $2,601 (about $199 a year); p1 $487, p2 $1,951, p3 $162.
- Holding the Nasdaq: Sharpe 1.09 / 0.53 / 0.94 in p1 / p2 / p3.

## Periods (daily Sharpe, sum of daily % pnl, drawdown, trades, win rate, avg R)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.265 | 6.385 | 6.990 | 56 | 0.679 | 0.040 | 2.236 | 1.246 | 2.981 |
| real | p2 | 1.090 | 6.976 | 2.456 | 18 | 0.833 | 0.165 | 2.972 | 3.816 | 1.003 |
| real | p3 | 0.068 | 0.250 | 3.164 | 12 | 0.667 | 0.006 | 0.070 | 1.031 | 1.528 |
| real | all | 0.397 | 13.611 | 6.990 | 86 | 0.709 | 0.061 | 5.279 | 1.426 | 2.981 |
| 0.005% | p1 | 0.306 | 7.385 | 6.945 | 56 | 0.679 | 0.050 | 2.806 | 1.316 | 2.907 |
| 0.005% | p2 | 1.093 | 7.005 | 2.455 | 18 | 0.833 | 0.166 | 2.987 | 3.833 | 1.003 |
| 0.005% | p3 | 0.068 | 0.251 | 3.163 | 12 | 0.667 | 0.006 | 0.071 | 1.031 | 1.528 |
| 0.005% | all | 0.426 | 14.641 | 6.945 | 86 | 0.709 | 0.068 | 5.863 | 1.481 | 2.907 |
| 0.02% | p1 | 0.272 | 6.545 | 7.035 | 56 | 0.679 | 0.042 | 2.360 | 1.261 | 2.948 |
| 0.02% | p2 | 1.058 | 6.735 | 2.470 | 18 | 0.833 | 0.159 | 2.853 | 3.643 | 1.030 |
| 0.02% | p3 | 0.019 | 0.071 | 3.193 | 12 | 0.667 | -0.002 | -0.028 | 0.988 | 1.542 |
| 0.02% | all | 0.389 | 13.351 | 7.035 | 86 | 0.709 | 0.060 | 5.186 | 1.418 | 2.948 |

## Touch variant (targets fill when price only touches the level)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.265 | 6.385 | 6.990 | 56 | 0.679 | 0.040 | 2.236 | 1.246 | 2.981 |
| real | p2 | 1.090 | 6.976 | 2.456 | 18 | 0.833 | 0.165 | 2.972 | 3.816 | 1.003 |
| real | p3 | 0.068 | 0.250 | 3.164 | 12 | 0.667 | 0.006 | 0.070 | 1.031 | 1.528 |
| real | all | 0.397 | 13.611 | 6.990 | 86 | 0.709 | 0.061 | 5.279 | 1.426 | 2.981 |

## Per year (real MNQ cost)

| period | from | to | days | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2012 | 2012-01-01 | 2012-12-31 | 21 | 0.000 | 0.000 | 0.000 | 0 |  |  | 0.000 |  | 0.000 |
| 2013 | 2013-01-01 | 2013-12-31 | 195 | 0.562 | 1.606 | 1.355 | 9 | 0.667 | 0.064 | 0.579 | 1.310 | 1.031 |
| 2014 | 2014-01-01 | 2014-12-31 | 258 | -0.215 | -0.577 | 3.557 | 13 | 0.538 | 0.014 | 0.177 | 1.072 | 1.950 |
| 2015 | 2015-01-01 | 2015-12-31 | 258 | -0.458 | -0.884 | 1.800 | 8 | 0.500 | -0.090 | -0.721 | 0.534 | 0.993 |
| 2016 | 2016-01-01 | 2016-12-31 | 258 | -0.988 | -0.337 | 0.337 | 1 | 1.000 | 0.343 | 0.343 | inf | 0.000 |
| 2017 | 2017-01-01 | 2017-12-31 | 257 | 1.916 | 2.014 | 0.000 | 2 | 1.000 | 0.388 | 0.776 | inf | 0.000 |
| 2018 | 2018-01-01 | 2018-12-31 | 258 | 1.245 | 2.315 | 0.279 | 6 | 0.833 | 0.109 | 0.653 | 12.642 | 0.056 |
| 2019 | 2019-01-01 | 2019-12-31 | 258 | 0.521 | 2.170 | 3.421 | 9 | 0.889 | 0.143 | 1.290 | 2.284 | 1.005 |
| 2020 | 2020-01-01 | 2020-12-31 | 259 | -0.330 | -1.586 | 4.439 | 5 | 0.400 | -0.303 | -1.517 | 0.300 | 1.938 |
| 2021 | 2021-01-01 | 2021-12-31 | 259 | 3.195 | 5.662 | 0.180 | 9 | 1.000 | 0.236 | 2.120 | inf | 0.000 |
| 2022 | 2022-01-01 | 2022-12-31 | 258 | 0.000 | 0.000 | 0.000 | 0 |  |  | 0.000 |  | 0.000 |
| 2023 | 2023-01-01 | 2023-12-31 | 257 | 1.484 | 2.137 | 0.000 | 3 | 1.000 | 0.425 | 1.276 | inf | 0.000 |
| 2024 | 2024-01-01 | 2024-12-31 | 259 | 0.955 | 3.361 | 2.456 | 14 | 0.786 | 0.109 | 1.528 | 2.447 | 1.003 |
| 2025 | 2025-01-01 | 2025-12-31 | 258 | -0.830 | -2.270 | 3.164 | 7 | 0.429 | -0.175 | -1.225 | 0.456 | 1.528 |

## Dollars per year, 1 MNQ

| year | usd |
|---|---|
| 2013 | 93 |
| 2014 | -25 |
| 2015 | -73 |
| 2017 | 182 |
| 2018 | 313 |
| 2019 | 330 |
| 2020 | -383 |
| 2021 | 1,754 |
| 2023 | 605 |
| 2024 | 1,283 |
| 2025 | -943 |

## Buys vs sells by period ($, 1 MNQ)

| period | buys_usd | buy_trades | sells_usd | sell_trades |
|---|---|---|---|---|
| p1 | 912 | 56 | 0 | 0 |
| p2 | 2,127 | 18 | 0 | 0 |
| p3 | 97 | 12 | 0 | 0 |

## What the filter removes (CLAUDE.md item 6): daily uptrend (SMA50/200) and VXN gate

Trades of the same version with this filter switched off, split into the ones the filter keeps and the ones it removes (real MNQ cost).

| group | period | trades | avg_R | usd_1_contract |
|---|---|---|---|---|
| kept | p1 | 52 | 0.02 | 793.81 |
| kept | p2+p3 | 28 | 0.08 | 2,219.59 |
| removed | p1 | 331 | -0.05 | -5,965.62 |
| removed | p2+p3 | 267 | 0.00 | -70.97 |

## Same version, unchanged, on the S&P 500 (MES cost 0.75 points, $5/point)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.189 | 3.355 | 3.476 | 54 | 0.648 | 0.028 | 1.524 | 1.178 | 2.295 |
| real | p2 | 1.839 | 8.610 | 0.625 | 15 | 0.800 | 0.332 | 4.981 | 29.771 | 0.131 |
| real | p3 | 0.366 | 0.774 | 1.940 | 14 | 0.643 | 0.005 | 0.064 | 1.029 | 1.897 |
| real | all | 0.515 | 12.740 | 3.476 | 83 | 0.675 | 0.079 | 6.568 | 1.601 | 2.295 |
| 0.02% | p1 | 0.219 | 3.908 | 3.435 | 54 | 0.648 | 0.035 | 1.898 | 1.224 | 2.216 |
| 0.02% | p2 | 1.834 | 8.554 | 0.632 | 15 | 0.800 | 0.330 | 4.947 | 27.924 | 0.139 |
| 0.02% | p3 | 0.315 | 0.664 | 1.984 | 14 | 0.643 | -0.001 | -0.011 | 0.995 | 1.917 |
| 0.02% | all | 0.530 | 13.127 | 3.435 | 83 | 0.675 | 0.082 | 6.835 | 1.629 | 2.216 |

## Luck tests

- t-test on R per trade (real cost), all trades: t = 1.25, p = 0.2145, Bonferroni x285,151 p = 1.000; p2+p3 only: t = 1.30, p = 0.2030, Bonferroni p = 1.000.
- Deflated Sharpe (p1, 285,151 trials = every row of TRIALS.csv incl. these): probability the true Sharpe > 0 = 0.000; luck alone would give a best p1 Sharpe of about 2.67.
- Trade-order reshuffle (10,000) worst drop in $: median 1,439, 95% 2,336, worst 3,410; actual 1,382.
- Slot-shuffle null (1000 shuffles of the 5-minute bars; every one of the 384 R6-T3 versions re-run each time): real p2+p3 Sharpe 0.71; family-wise p (max over all 384 versions) = 0.967 (shuffle max median 1.15); over versions with 30+ p1 trades p = 0.967; max within this idea only p = 0.699; re-pick null (p1 pick re-made in every shuffle) this idea p = 0.167, max of the six ideas p = 0.440.
- Random-entry placebo: not needed (not a long-only pick past the screen).
- Random walk: the whole grid on a driftless random walk shows no edge (random_walk_counts.csv).

## Exit reasons

| signal | stop | time |
|---|---|---|
| 73 | 7 | 6 |

## Versions

| versions | p1_positive | p2_positive | p3_positive | all_three_positive | p1_sh>=0.3 | median_p1_sh | best_p1_sh | median_p23_sh |
|---|---|---|---|---|---|---|---|---|
| 96 | 28 | 92 | 70 | 20 | 1 | -0.15 | 0.32 | 0.51 |
