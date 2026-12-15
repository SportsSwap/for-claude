# ibs: stage 2 (Dukascopy minutes) - the p1 pick

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/report.py. Rules: DECLARATION.md, ../COMMON_RULES.md. Entries and close exits at the 16:00 New York close (about 08:00 Sydney in summer, 06:00 in winter); stops/targets on the 1-minute path day and night. Real cost: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt).

**Pick (robust p1 score, NQ):** `side=1,sub=long,theta=0.2,trend=0,kind=ma5,H=15,k=6.0,R=0.0`

Versions positive in p1 / p2 / p3 (NQ, real cost): 576 / 615 / 572 of 632.

## Pass bar checks (the shuffle test and the confirmation markets are in ../SCOREBOARD.md)

- PASS: Sharpe >= 0.5 in p2 and p3 (real cost)
- PASS: profitable in p2 and p3 (real cost)
- PASS: >= 30 trades in each period
- PASS: profitable at 0.02% (whole span)
- PASS: Bonferroni t-test p <= 0.05 (x275,972)
- FAIL: deflated Sharpe probability >= 0.95
- PASS: beats holding NQ (whole-span Sharpe)

Judged Sharpe p1 / p2 / p3: 1.84 / 1.03 / 1.83; whole span 1.59 vs holding NQ 0.92.

## Periods (pnl % of price per position; Sharpe from daily pnl booked on exit days)

| market | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|
| NQ | p1 | 251 | 0.781 | 0.688 | 172.702 | 1.844 | 9.668 |
| NQ | p2 | 100 | 0.710 | 0.430 | 43.005 | 1.034 | 13.021 |
| NQ | p3 | 60 | 0.700 | 0.499 | 29.962 | 1.834 | 8.192 |
| NQ | all | 411 | 0.752 | 0.598 | 245.670 | 1.589 | 13.021 |
| ES | p1 | 234 | 0.714 | 0.212 | 49.495 | 0.627 | 21.662 |
| ES | p2 | 96 | 0.750 | 0.354 | 33.980 | 1.045 | 9.691 |
| ES | p3 | 61 | 0.689 | 0.455 | 27.783 | 2.385 | 2.048 |
| ES | all | 391 | 0.719 | 0.285 | 111.258 | 0.883 | 21.662 |

Other costs:

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|---|
| NQ | 0.005% | p1 | 251 | 0.789 | 0.703 | 176.569 | 1.881 | 9.611 |
| NQ | 0.005% | p2 | 100 | 0.710 | 0.433 | 43.297 | 1.041 | 12.971 |
| NQ | 0.005% | p3 | 60 | 0.700 | 0.499 | 29.951 | 1.833 | 8.191 |
| NQ | 0.005% | all | 411 | 0.757 | 0.608 | 249.816 | 1.613 | 12.971 |
| NQ | 0.02% | p1 | 251 | 0.785 | 0.688 | 172.804 | 1.845 | 9.686 |
| NQ | 0.02% | p2 | 100 | 0.700 | 0.418 | 41.797 | 1.005 | 13.211 |
| NQ | 0.02% | p3 | 60 | 0.700 | 0.484 | 29.051 | 1.784 | 8.236 |
| NQ | 0.02% | all | 411 | 0.752 | 0.593 | 243.651 | 1.576 | 13.211 |
| ES | 0.005% | p1 | 234 | 0.726 | 0.238 | 55.611 | 0.702 | 20.492 |
| ES | 0.005% | p2 | 96 | 0.750 | 0.366 | 35.137 | 1.081 | 9.595 |
| ES | 0.005% | p3 | 61 | 0.689 | 0.462 | 28.199 | 2.413 | 2.040 |
| ES | 0.005% | all | 391 | 0.726 | 0.304 | 118.947 | 0.942 | 20.492 |
| ES | 0.02% | p1 | 234 | 0.722 | 0.223 | 52.101 | 0.659 | 21.317 |
| ES | 0.02% | p2 | 96 | 0.750 | 0.351 | 33.697 | 1.037 | 9.700 |
| ES | 0.02% | p3 | 61 | 0.689 | 0.447 | 27.284 | 2.349 | 2.055 |
| ES | 0.02% | all | 391 | 0.724 | 0.289 | 113.082 | 0.897 | 21.317 |

## Holding the index (same days)

| market | period | hold_sharpe | hold_sum_pct |
|---|---|---|---|
| NQ | p1 | 1.112 | 187.220 |
| NQ | p2 | 0.531 | 35.540 |
| NQ | p3 | 0.779 | 38.697 |
| NQ | all | 0.915 | 261.457 |
| ES | p1 | 0.861 | 123.654 |
| ES | p2 | 0.592 | 29.188 |
| ES | p3 | 0.882 | 31.920 |
| ES | all | 0.806 | 184.762 |

## Dollars per 1 contract (real cost)

- **NQ (1 MNQ)**: 411 trades, total $49,606, about $3,307 a year; worst month $-2,735; worst drop $3,966; longest losing streak 5; without the best 1% of trades $42,895; win rate 75%; buys 411 ($49,606), sells 0 ($0); units 411, $121 per unit.
- **ES (1 MES)**: 391 trades, total $21,551, about $1,437 a year; worst month $-1,756; worst drop $3,087; longest losing streak 3; without the best 1% of trades $18,290; win rate 72%; buys 391 ($21,551), sells 0 ($0); units 391, $55 per unit.

Per year (trades, % and dollars by ENTRY year; Sharpe from daily pnl booked on exit days in that year):

| market | year | trades | sum_pct | sharpe | usd_1_contract |
|---|---|---|---|---|---|
| NQ | 2012 | 3 | 2.38 | 4.29 | 124.78 |
| NQ | 2013 | 21 | 17.58 | 2.13 | 1000.46 |
| NQ | 2014 | 26 | 20.09 | 2.78 | 1467.26 |
| NQ | 2015 | 32 | -4.06 | 0.35 | -431.47 |
| NQ | 2016 | 30 | 15.88 | 0.51 | 1357.80 |
| NQ | 2017 | 20 | 15.09 | 2.64 | 1782.70 |
| NQ | 2018 | 31 | 3.42 | 0.42 | 476.13 |
| NQ | 2019 | 25 | 9.97 | 1.31 | 1367.50 |
| NQ | 2020 | 38 | 76.34 | 4.47 | 13927.38 |
| NQ | 2021 | 34 | 20.35 | 3.22 | 5780.34 |
| NQ | 2022 | 36 | 5.69 | 0.28 | 192.43 |
| NQ | 2023 | 35 | 24.74 | 2.83 | 6503.10 |
| NQ | 2024 | 33 | 18.68 | 2.00 | 6825.08 |
| NQ | 2025 | 25 | 11.10 | 1.55 | 4629.00 |
| NQ | 2026 | 22 | 8.41 | 1.73 | 4603.22 |
| ES | 2012 | 3 | 1.01 | 3.56 | 71.25 |
| ES | 2013 | 18 | 12.36 | 1.53 | 932.50 |
| ES | 2014 | 21 | 5.06 | 1.15 | 425.00 |
| ES | 2015 | 33 | -0.95 | 0.70 | -136.79 |
| ES | 2016 | 28 | 12.98 | 0.40 | 1307.50 |
| ES | 2017 | 24 | 7.94 | 2.77 | 968.75 |
| ES | 2018 | 25 | -14.12 | -1.46 | -1954.82 |
| ES | 2019 | 24 | 4.52 | 0.65 | 559.11 |
| ES | 2020 | 32 | 8.98 | 0.54 | 1486.07 |
| ES | 2021 | 36 | 16.85 | 3.79 | 3606.25 |
| ES | 2022 | 33 | 14.81 | 0.90 | 2605.00 |
| ES | 2023 | 32 | 6.16 | 0.76 | 1245.00 |
| ES | 2024 | 36 | 18.18 | 3.19 | 4798.75 |
| ES | 2025 | 25 | 12.62 | 2.26 | 3855.00 |
| ES | 2026 | 21 | 4.85 | 1.51 | 1782.50 |

Exit reasons (NQ): {'exit': 407, 'stop': 4}

## Filter checks (CLAUDE.md item 6; NQ, whole span, real cost)

| group | trades | avg_pct | sum_pct | win |
|---|---|---|---|---|
| IBS trades with RSI(2) < 10 too | 55 | 0.709 | 38.981 | 0.745 |
| IBS trades with RSI(2) >= 10 | 356 | 0.581 | 206.689 | 0.753 |
| IBS trades on a down day | 364 | 0.620 | 225.557 | 0.758 |
| IBS trades on an up day (close near low but up) | 47 | 0.428 | 20.113 | 0.702 |
| 200-day filter: trades it keeps | 334 | 0.503 | 167.976 | 0.754 |
| 200-day filter: trades it removes | 77 | 1.009 | 77.693 | 0.740 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 411, t 6.01, p 4.2e-09, Bonferroni x275,972 (all D1 versions + every other row in TRIALS.csv) p 0.00115.
- Trade-order reshuffle (10,000): worst drop in R real 7.9, median 9.6, 95% 15.0, worst 28.6 (final 144.5 R).
- Deflated Sharpe (p1, 275,972 trials): probability 0.760 (bar 0.95); Sharpe needed just to beat the best-of-trials luck 1.58.
