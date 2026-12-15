# double7: stage 2 (Dukascopy minutes) - the p1 pick

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/report.py. Rules: DECLARATION.md, ../COMMON_RULES.md. Entries and close exits at the 16:00 New York close (about 08:00 Sydney in summer, 06:00 in winter); stops/targets on the 1-minute path day and night. Real cost: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt).

**Pick (robust p1 score, NQ):** `side=1,sub=-,N=7,trend=0,kind=rt,H=10,k=2.0,R=3.0`

Versions positive in p1 / p2 / p3 (NQ, real cost): 498 / 466 / 491 of 498.

## Pass bar checks (the shuffle test and the confirmation markets are in ../SCOREBOARD.md)

- FAIL: Sharpe >= 0.5 in p2 and p3 (real cost)
- PASS: profitable in p2 and p3 (real cost)
- PASS: >= 30 trades in each period
- PASS: profitable at 0.02% (whole span)
- FAIL: Bonferroni t-test p <= 0.05 (x275,972)
- FAIL: deflated Sharpe probability >= 0.95
- PASS: beats holding NQ (whole-span Sharpe)

Judged Sharpe p1 / p2 / p3: 1.43 / 0.06 / 1.07; whole span 1.07 vs holding NQ 0.92.

## Periods (pnl % of price per position; Sharpe from daily pnl booked on exit days)

| market | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|
| NQ | p1 | 133 | 0.624 | 1.491 | 198.320 | 1.430 | 15.493 |
| NQ | p2 | 48 | 0.417 | 0.038 | 1.800 | 0.061 | 44.822 |
| NQ | p3 | 35 | 0.600 | 1.256 | 43.970 | 1.071 | 9.167 |
| NQ | all | 216 | 0.574 | 1.130 | 244.091 | 1.069 | 45.331 |
| ES | p1 | 133 | 0.556 | 0.624 | 83.003 | 0.812 | 18.764 |
| ES | p2 | 49 | 0.469 | 0.333 | 16.315 | 0.465 | 20.242 |
| ES | p3 | 36 | 0.556 | 0.458 | 16.478 | 0.551 | 9.994 |
| ES | all | 218 | 0.537 | 0.531 | 115.796 | 0.689 | 20.242 |

Other costs:

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|---|
| NQ | 0.005% | p1 | 133 | 0.624 | 1.507 | 200.399 | 1.443 | 15.469 |
| NQ | 0.005% | p2 | 48 | 0.417 | 0.040 | 1.940 | 0.064 | 44.758 |
| NQ | 0.005% | p3 | 35 | 0.600 | 1.256 | 43.962 | 1.071 | 9.171 |
| NQ | 0.005% | all | 216 | 0.574 | 1.140 | 246.301 | 1.078 | 45.257 |
| NQ | 0.02% | p1 | 133 | 0.624 | 1.492 | 198.404 | 1.431 | 15.514 |
| NQ | 0.02% | p2 | 48 | 0.417 | 0.025 | 1.220 | 0.050 | 45.043 |
| NQ | 0.02% | p3 | 35 | 0.600 | 1.241 | 43.437 | 1.057 | 9.276 |
| NQ | 0.02% | all | 216 | 0.574 | 1.125 | 243.061 | 1.065 | 45.602 |
| ES | 0.005% | p1 | 133 | 0.556 | 0.651 | 86.565 | 0.845 | 18.684 |
| ES | 0.005% | p2 | 49 | 0.469 | 0.345 | 16.920 | 0.480 | 20.021 |
| ES | 0.005% | p3 | 36 | 0.556 | 0.464 | 16.719 | 0.561 | 9.953 |
| ES | 0.005% | all | 218 | 0.537 | 0.551 | 120.204 | 0.714 | 20.021 |
| ES | 0.02% | p1 | 133 | 0.556 | 0.636 | 84.570 | 0.826 | 18.744 |
| ES | 0.02% | p2 | 49 | 0.469 | 0.330 | 16.185 | 0.462 | 20.276 |
| ES | 0.02% | p3 | 36 | 0.556 | 0.449 | 16.179 | 0.540 | 10.028 |
| ES | 0.02% | all | 218 | 0.537 | 0.536 | 116.934 | 0.695 | 20.276 |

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

- **NQ (1 MNQ)**: 216 trades, total $45,688, about $3,046 a year; worst month $-3,599; worst drop $12,868; longest losing streak 7; without the best 1% of trades $34,953; win rate 57%; buys 216 ($45,688), sells 0 ($0); units 216, $212 per unit.
- **ES (1 MES)**: 218 trades, total $17,399, about $1,243 a year; worst month $-1,949; worst drop $4,447; longest losing streak 4; without the best 1% of trades $12,328; win rate 54%; buys 218 ($17,399), sells 0 ($0); units 218, $80 per unit.

Per year (trades, % and dollars by ENTRY year; Sharpe from daily pnl booked on exit days in that year):

| market | year | trades | sum_pct | sharpe | usd_1_contract |
|---|---|---|---|---|---|
| NQ | 2012 | 2 | 6.26 | 3.64 | 330.02 |
| NQ | 2013 | 8 | 25.23 | 2.86 | 1486.08 |
| NQ | 2014 | 14 | 7.65 | 0.46 | 530.50 |
| NQ | 2015 | 19 | 3.24 | 0.57 | 168.65 |
| NQ | 2016 | 18 | 23.00 | 1.13 | 2030.54 |
| NQ | 2017 | 13 | 26.36 | 2.90 | 3114.81 |
| NQ | 2018 | 18 | 25.68 | 1.18 | 3192.11 |
| NQ | 2019 | 12 | 20.78 | 1.79 | 2970.69 |
| NQ | 2020 | 15 | 40.45 | 1.60 | 7900.11 |
| NQ | 2021 | 17 | 25.31 | 1.43 | 6341.13 |
| NQ | 2022 | 22 | -36.17 | -1.74 | -10785.28 |
| NQ | 2023 | 12 | 16.60 | 1.29 | 4774.26 |
| NQ | 2024 | 17 | 34.63 | 1.78 | 12817.56 |
| NQ | 2025 | 15 | 16.45 | 1.14 | 6396.97 |
| NQ | 2026 | 14 | 8.63 | 0.70 | 4419.71 |
| ES | 2012 | 1 | 3.70 | 0.00 | 262.50 |
| ES | 2013 | 10 | 13.30 | 1.65 | 999.11 |
| ES | 2014 | 15 | 5.04 | 0.30 | 456.07 |
| ES | 2015 | 18 | 1.56 | 0.39 | 122.14 |
| ES | 2016 | 17 | 5.97 | 0.43 | 615.71 |
| ES | 2017 | 13 | 18.47 | 2.74 | 2272.68 |
| ES | 2018 | 20 | 4.05 | 0.52 | 504.82 |
| ES | 2019 | 12 | 10.53 | 1.24 | 1517.68 |
| ES | 2020 | 15 | 15.43 | 0.78 | 2011.96 |
| ES | 2021 | 15 | 8.93 | 0.55 | 2025.18 |
| ES | 2022 | 21 | -5.24 | -0.39 | -1715.36 |
| ES | 2023 | 15 | 15.58 | 1.53 | 3184.11 |
| ES | 2024 | 15 | 5.38 | 0.53 | 1343.21 |
| ES | 2025 | 16 | 13.53 | 1.04 | 4047.68 |
| ES | 2026 | 15 | -0.42 | -0.05 | -248.39 |

Exit reasons (NQ): {'stop': 78, 'target': 7, 'time': 131}

## Target touch-fill variant (price stopped ON the target counts as filled)

| market | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|
| NQ touch-fill targets | p1 | 133 | 0.624 | 1.491 | 198.320 | 1.430 | 15.493 |
| NQ touch-fill targets | p2 | 48 | 0.417 | 0.038 | 1.800 | 0.061 | 44.822 |
| NQ touch-fill targets | p3 | 35 | 0.600 | 1.256 | 43.970 | 1.071 | 9.167 |
| NQ touch-fill targets | all | 216 | 0.574 | 1.130 | 244.091 | 1.069 | 45.331 |

## Filter checks (CLAUDE.md item 6; NQ, whole span, real cost)

| group | trades | avg_pct | sum_pct | win |
|---|---|---|---|---|
| 200-day filter: trades it keeps | 170 | 1.236 | 210.169 | 0.588 |
| 200-day filter: trades it removes | 46 | 0.737 | 33.921 | 0.522 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 216, t 4.41, p 1.6e-05, Bonferroni x275,972 (all D1 versions + every other row in TRIALS.csv) p 1.
- Trade-order reshuffle (10,000): worst drop in R real 23.5, median 13.4, 95% 21.0, worst 39.0 (final 166.9 R).
- Deflated Sharpe (p1, 275,972 trials): probability 0.301 (bar 0.95); Sharpe needed just to beat the best-of-trials luck 1.58.
