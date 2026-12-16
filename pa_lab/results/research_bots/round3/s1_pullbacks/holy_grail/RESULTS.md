# Idea 12 - Raschke Holy Grail: results (R3-S1, generated 2026-12-16)

Rules: DECLARATION.md here and ../COMMON_DECLARATION.md. 17,280 versions run on Nasdaq-100 (and the same on the S&P 500). The pick was made on p1 (Dec 2012 - Sep 2021) only.

**Verdict: FAILS: not Sharpe >= 0.5 and profitable in both p2 and p3 (real cost and 0.02%).**

**The p1 pick:** 240-minute bars; idea switch A off; higher-timeframe bias off; cash-session filter off; target 1R; stop 2ATR; break-even at 1R on; trailing EMA; time stop off.
Robust p1 score (Sharpe averaged with its grid neighbours): 0.41; its own p1 Sharpe 0.71.

## Plain words

- One MNQ contract, real costs ($2.24 a round trip incl. 1 tick slippage each side): 129 trades 2012-2026, total $6,206; p1 $2,189, p2 $400, p3 $3,616.
- Worst month $-734; worst drop $2,115; longest losing streak 10 trades; without the best 1% of trades $3,597.
- Buys $597 (49 trades), sells $5,609 (80 trades).
- Simply holding the Nasdaq had a Sharpe of 1.09 / 0.53 / 0.76 in p1 / p2 / p3.

## Periods (daily Sharpe, sum of daily % pnl, trades, win rate, avg R)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.714 | 21.272 | 9.078 | 64 | 0.484 | 0.260 | 16.616 | 2.340 | 3.401 |
| real | p2 | 0.105 | 1.262 | 6.478 | 42 | 0.333 | 0.058 | 2.444 | 1.209 | 5.197 |
| real | p3 | 0.695 | 6.609 | 2.355 | 23 | 0.435 | 0.146 | 3.351 | 1.593 | 1.630 |
| real | all | 0.566 | 29.143 | 10.065 | 129 | 0.426 | 0.174 | 22.411 | 1.754 | 5.197 |
| 0.005% | p1 | 0.740 | 22.111 | 9.015 | 64 | 0.484 | 0.271 | 17.374 | 2.440 | 3.370 |
| 0.005% | p2 | 0.115 | 1.379 | 6.402 | 42 | 0.333 | 0.060 | 2.525 | 1.217 | 5.144 |
| 0.005% | p3 | 0.695 | 6.604 | 2.354 | 23 | 0.435 | 0.146 | 3.347 | 1.592 | 1.629 |
| 0.005% | all | 0.583 | 30.094 | 9.876 | 129 | 0.426 | 0.180 | 23.246 | 1.792 | 5.144 |
| 0.02% | p1 | 0.709 | 21.151 | 9.165 | 64 | 0.484 | 0.259 | 16.559 | 2.329 | 3.448 |
| 0.02% | p2 | 0.062 | 0.749 | 6.717 | 42 | 0.333 | 0.049 | 2.042 | 1.171 | 5.399 |
| 0.02% | p3 | 0.660 | 6.259 | 2.399 | 23 | 0.435 | 0.136 | 3.131 | 1.542 | 1.686 |
| 0.02% | all | 0.547 | 28.159 | 10.611 | 129 | 0.426 | 0.168 | 21.731 | 1.721 | 5.399 |

## Touch variant (targets fill when price only touches the level)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | 0.714 | 21.272 | 9.078 | 64 | 0.484 | 0.260 | 16.616 | 2.340 | 3.401 |
| real | p2 | 0.105 | 1.262 | 6.478 | 42 | 0.333 | 0.058 | 2.444 | 1.209 | 5.197 |
| real | p3 | 0.695 | 6.609 | 2.355 | 23 | 0.435 | 0.146 | 3.351 | 1.593 | 1.630 |
| real | all | 0.566 | 29.143 | 10.065 | 129 | 0.426 | 0.174 | 22.411 | 1.754 | 5.197 |

## Per year (real MNQ cost)

| period | from | to | days | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2012 | 2012-01-01 | 2012-12-31 | 21 | 0.000 | 0.000 | 0.000 | 0 |  |  | 0.000 |  | 0.000 |
| 2013 | 2013-01-01 | 2013-12-31 | 195 | -1.137 | -0.458 | 0.458 | 1 | 0.000 | -0.730 | -0.730 | 0.000 | 0.730 |
| 2014 | 2014-01-01 | 2014-12-31 | 258 | 1.203 | 2.488 | 0.737 | 8 | 0.625 | 0.378 | 3.021 | 2.671 | 0.698 |
| 2015 | 2015-01-01 | 2015-12-31 | 258 | 1.107 | 1.465 | 0.492 | 4 | 0.750 | 0.364 | 1.457 | 3.412 | 0.604 |
| 2016 | 2016-01-01 | 2016-12-31 | 258 | 1.684 | 8.267 | 1.342 | 9 | 0.556 | 0.412 | 3.708 | 4.053 | 0.555 |
| 2017 | 2017-01-01 | 2017-12-31 | 257 | 0.672 | 0.906 | 0.800 | 4 | 0.500 | 0.434 | 1.735 | 3.930 | 0.298 |
| 2018 | 2018-01-01 | 2018-12-31 | 258 | 1.567 | 8.033 | 1.084 | 8 | 0.625 | 0.428 | 3.425 | 7.026 | 0.568 |
| 2019 | 2019-01-01 | 2019-12-31 | 258 | 1.903 | 6.709 | 0.885 | 11 | 0.545 | 0.409 | 4.502 | 4.166 | 0.824 |
| 2020 | 2020-01-01 | 2020-12-31 | 259 | -1.558 | -7.012 | 8.869 | 11 | 0.091 | -0.202 | -2.221 | 0.309 | 3.181 |
| 2021 | 2021-01-01 | 2021-12-31 | 259 | 0.270 | 1.095 | 2.142 | 14 | 0.429 | 0.186 | 2.610 | 1.733 | 1.314 |
| 2022 | 2022-01-01 | 2022-12-31 | 258 | -0.188 | -1.054 | 5.653 | 14 | 0.214 | -0.113 | -1.588 | 0.653 | 3.235 |
| 2023 | 2023-01-01 | 2023-12-31 | 257 | 0.653 | 2.319 | 2.885 | 17 | 0.412 | 0.157 | 2.674 | 1.625 | 2.296 |
| 2024 | 2024-01-01 | 2024-12-31 | 259 | -0.270 | -0.709 | 1.978 | 9 | 0.333 | 0.022 | 0.202 | 1.073 | 1.151 |
| 2025 | 2025-01-01 | 2025-12-31 | 258 | 0.830 | 3.212 | 2.180 | 9 | 0.444 | 0.225 | 2.025 | 2.032 | 1.115 |
| 2026 | 2026-01-01 | 2026-12-31 | 220 | 0.939 | 3.882 | 1.503 | 10 | 0.500 | 0.159 | 1.591 | 1.655 | 1.510 |

## Dollars per year, 1 MNQ

| year | usd |
|---|---|
| 2013 | -28 |
| 2014 | 188 |
| 2015 | 133 |
| 2016 | 710 |
| 2017 | 109 |
| 2018 | 1,057 |
| 2019 | 991 |
| 2020 | -1,245 |
| 2021 | 328 |
| 2022 | -395 |
| 2023 | 832 |
| 2024 | -280 |
| 2025 | 1,500 |
| 2026 | 2,306 |

## Buys vs sells by period ($, 1 MNQ)

| period | buys_usd | buy_trades | sells_usd | sell_trades |
|---|---|---|---|---|
| p1 | 303 | 25 | 1,885 | 39 |
| p2 | 216 | 19 | 184 | 23 |
| p3 | 78 | 5 | 3,539 | 18 |

## What the filters removed (CLAUDE.md item 6; trades of the filter-off run)

No filter switched on in the pick.

## Same version, unchanged, on the S&P 500 (MES cost 0.75 points, $5/point)

| cost | period | sharpe | sum_pct | dd_pct | trades | win | avg_R | sum_R | pf | dd_R |
|---|---|---|---|---|---|---|---|---|---|---|
| real | p1 | -0.093 | -2.548 | 13.873 | 66 | 0.333 | -0.006 | -0.376 | 0.982 | 5.352 |
| real | p2 | -0.394 | -3.600 | 7.692 | 35 | 0.314 | -0.039 | -1.354 | 0.868 | 4.054 |
| real | p3 | -0.357 | -1.987 | 2.904 | 16 | 0.250 | -0.126 | -2.013 | 0.663 | 2.686 |
| real | all | -0.192 | -8.135 | 19.905 | 117 | 0.316 | -0.032 | -3.744 | 0.899 | 7.451 |
| 0.02% | p1 | -0.067 | -1.849 | 13.806 | 66 | 0.333 | 0.007 | 0.462 | 1.023 | 5.311 |
| 0.02% | p2 | -0.404 | -3.701 | 7.734 | 35 | 0.314 | -0.042 | -1.466 | 0.859 | 4.084 |
| 0.02% | p3 | -0.379 | -2.113 | 2.953 | 16 | 0.250 | -0.133 | -2.128 | 0.649 | 2.768 |
| 0.02% | all | -0.181 | -7.662 | 19.885 | 117 | 0.316 | -0.027 | -3.133 | 0.914 | 7.597 |

S&P dollars per 1 MES: total $-1,740, p1 $-284, p2 $-904, p3 $-553.

## Luck tests

- t-test on R per trade (real cost), all trades: t = 2.80, p = 0.0060, Bonferroni x279,793 p = 1.000; p2+p3 only: t = 1.02, p = 0.3121, Bonferroni p = 1.000.
- Deflated Sharpe (p1, 279,793 trials incl. earlier TRIALS.csv rows): probability the true Sharpe > 0 = 0.000; luck alone would give a best p1 Sharpe of about 2.72.
- Trade-order reshuffle (10,000) worst drop in $: median 2,208, 95% 3,525, worst 6,082; actual 2,115.
- Slot-shuffle null (200 shuffles, every one of 103,680 versions re-run): real p2+p3 Sharpe 0.37; family-wise p (max over all versions) = 1.000 (shuffle max median 1.49); over versions with 30+ p1 trades p = 1.000; re-pick null (p1 pick re-made in every shuffle, max of the six ideas) p = 0.746, this idea alone p = 0.234.

## Exit reasons

| stop | target |
|---|---|
| 77 | 52 |

## Versions

| versions | p1_positive | p2_positive | p3_positive | all_positive | p1_sh>=0.3 | positive_all_three | median_p1_sh | best_raw_p1_sh |
|---|---|---|---|---|---|---|---|---|
| 17280 | 2820 | 6140 | 5046 | 2009 | 408 | 452 | -0.326 | 0.714 |

Best robust version per bar size (information only; the pick is the best over all bar sizes):

| tf | A | htf | sess | target | stop | be | trail | tstop | robust_p1 | p1_sh_real | p2_sh_real | p3_sh_real | p23_sh_real | p1_trades | p2_trades | p3_trades | p1_sum_real | p2_sum_real | p3_sum_real | p2_sum_hi | p3_sum_hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 3 | 1 | 1 | 0 | 0 | 0.26 | 0.64 | 0.33 | 0.14 | 0.23 | 404.00 | 140.00 | 104.00 | 35.00 | 5.90 | 2.35 | 4.19 | 0.77 |
| 1 | 1 | 0 | 0 | 5 | 4 | 0 | 0 | 0 | -0.18 | 0.08 | 0.13 | -0.16 | 0.02 | 273.00 | 104.00 | 95.00 | 6.47 | 4.49 | -3.51 | 3.23 | -4.97 |
| 2 | 1 | 0 | 0 | 5 | 3 | 0 | 0 | 0 | 0.07 | 0.39 | -0.57 | -0.84 | -0.66 | 179.00 | 82.00 | 57.00 | 27.11 | -16.20 | -13.63 | -17.21 | -14.50 |
| 3 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 1 | 0.30 | 0.59 | -0.00 | -1.08 | -0.41 | 157.00 | 51.00 | 36.00 | 14.25 | -0.03 | -5.40 | -0.65 | -5.95 |
| 4 | 1 | 1 | 1 | 0 | 4 | 1 | 0 | 0 | 0.21 | 0.43 | -0.34 | 0.05 | -0.21 | 33.00 | 20.00 | 7.00 | 8.52 | -3.12 | 0.21 | -3.35 | 0.11 |
| 5 | 0 | 0 | 0 | 0 | 4 | 1 | 1 | 0 | 0.41 | 0.71 | 0.11 | 0.70 | 0.37 | 64.00 | 42.00 | 23.00 | 21.27 | 1.26 | 6.61 | 0.75 | 6.26 |
