# three_day_hl: stage 2 (Dukascopy minutes) - the p1 pick

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/report.py. Rules: DECLARATION.md, ../COMMON_RULES.md. Entries and close exits at the 16:00 New York close (about 08:00 Sydney in summer, 06:00 in winter); stops/targets on the 1-minute path day and night. Real cost: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt).

**Pick (robust p1 score, NQ):** `side=1,sub=3DHL,trend=1,kind=rt,H=10,k=2.0,R=1.5`

Versions positive in p1 / p2 / p3 (NQ, real cost): 282 / 265 / 259 of 284.

## Pass bar checks (the shuffle test and the confirmation markets are in ../SCOREBOARD.md)

- FAIL: Sharpe >= 0.5 in p2 and p3 (real cost)
- PASS: profitable in p2 and p3 (real cost)
- FAIL: >= 30 trades in each period
- PASS: profitable at 0.02% (whole span)
- FAIL: Bonferroni t-test p <= 0.05 (x275,972)
- FAIL: deflated Sharpe probability >= 0.95
- FAIL: beats holding NQ (whole-span Sharpe)

Judged Sharpe p1 / p2 / p3: 1.27 / 0.11 / 0.19; whole span 0.87 vs holding NQ 0.92.

## Periods (pnl % of price per position; Sharpe from daily pnl booked on exit days)

| market | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|
| NQ | p1 | 46 | 0.739 | 1.771 | 81.462 | 1.268 | 7.784 |
| NQ | p2 | 13 | 0.538 | 0.144 | 1.873 | 0.115 | 6.952 |
| NQ | p3 | 15 | 0.600 | 0.217 | 3.255 | 0.190 | 9.029 |
| NQ | all | 74 | 0.676 | 1.170 | 86.590 | 0.873 | 12.129 |
| ES | p1 | 48 | 0.562 | 0.522 | 25.061 | 0.570 | 9.126 |
| ES | p2 | 16 | 0.375 | -0.228 | -3.645 | -0.216 | 10.063 |
| ES | p3 | 13 | 0.692 | 1.534 | 19.943 | 1.371 | 1.946 |
| ES | all | 77 | 0.545 | 0.537 | 41.360 | 0.546 | 10.063 |

Other costs:

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|---|
| NQ | 0.005% | p1 | 46 | 0.739 | 1.786 | 82.165 | 1.276 | 7.737 |
| NQ | 0.005% | p2 | 13 | 0.538 | 0.146 | 1.902 | 0.117 | 6.935 |
| NQ | 0.005% | p3 | 15 | 0.600 | 0.217 | 3.249 | 0.190 | 9.030 |
| NQ | 0.005% | all | 74 | 0.676 | 1.180 | 87.316 | 0.880 | 12.129 |
| NQ | 0.02% | p1 | 46 | 0.739 | 1.771 | 81.475 | 1.269 | 7.812 |
| NQ | 0.02% | p2 | 13 | 0.538 | 0.131 | 1.707 | 0.105 | 7.025 |
| NQ | 0.02% | p3 | 15 | 0.600 | 0.202 | 3.024 | 0.176 | 9.180 |
| NQ | 0.02% | all | 74 | 0.676 | 1.165 | 86.206 | 0.870 | 12.294 |
| ES | 0.005% | p1 | 48 | 0.562 | 0.549 | 26.348 | 0.597 | 8.911 |
| ES | 0.005% | p2 | 16 | 0.375 | -0.216 | -3.459 | -0.205 | 10.002 |
| ES | 0.005% | p3 | 13 | 0.692 | 1.541 | 20.029 | 1.374 | 1.940 |
| ES | 0.005% | all | 77 | 0.545 | 0.557 | 42.919 | 0.566 | 10.002 |
| ES | 0.02% | p1 | 48 | 0.562 | 0.534 | 25.628 | 0.582 | 9.016 |
| ES | 0.02% | p2 | 16 | 0.375 | -0.231 | -3.699 | -0.219 | 10.077 |
| ES | 0.02% | p3 | 13 | 0.692 | 1.526 | 19.834 | 1.365 | 1.955 |
| ES | 0.02% | all | 77 | 0.545 | 0.542 | 41.764 | 0.551 | 10.077 |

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

- **NQ (1 MNQ)**: 74 trades, total $16,451, about $1,175 a year; worst month $-1,769; worst drop $5,349; longest losing streak 3; without the best 1% of trades $13,223; win rate 68%; buys 74 ($16,451), sells 0 ($0); units 74, $222 per unit.
- **ES (1 MES)**: 77 trades, total $8,411, about $601 a year; worst month $-1,146; worst drop $2,307; longest losing streak 5; without the best 1% of trades $6,925; win rate 55%; buys 77 ($8,411), sells 0 ($0); units 77, $109 per unit.

Per year (trades, % and dollars by ENTRY year; Sharpe from daily pnl booked on exit days in that year):

| market | year | trades | sum_pct | sharpe | usd_1_contract |
|---|---|---|---|---|---|
| NQ | 2012 | 0 | 0.00 | 0.00 | 0.00 |
| NQ | 2013 | 3 | 6.96 | 1.91 | 431.28 |
| NQ | 2014 | 6 | 12.61 | 1.54 | 984.88 |
| NQ | 2015 | 8 | 6.23 | 0.92 | 534.29 |
| NQ | 2016 | 6 | 6.27 | 0.64 | 603.99 |
| NQ | 2017 | 4 | 10.76 | 2.21 | 1252.22 |
| NQ | 2018 | 6 | 1.89 | 0.25 | 240.63 |
| NQ | 2019 | 1 | -1.28 | -1.01 | -202.24 |
| NQ | 2020 | 6 | 19.20 | 1.60 | 4071.81 |
| NQ | 2021 | 6 | 18.83 | 2.10 | 5086.45 |
| NQ | 2022 | 1 | -3.38 | -1.00 | -1054.10 |
| NQ | 2023 | 7 | -2.88 | -0.40 | -1031.11 |
| NQ | 2024 | 8 | 7.25 | 0.89 | 2383.83 |
| NQ | 2025 | 5 | -4.51 | -0.78 | -2042.56 |
| NQ | 2026 | 7 | 8.66 | 1.00 | 5191.46 |
| ES | 2012 | 1 | 2.67 | 0.00 | 190.00 |
| ES | 2013 | 6 | 8.56 | 2.26 | 702.41 |
| ES | 2014 | 4 | 1.48 | 0.33 | 155.98 |
| ES | 2015 | 7 | -1.42 | -0.32 | -157.77 |
| ES | 2016 | 6 | -1.15 | -0.43 | -121.25 |
| ES | 2017 | 3 | 3.83 | 1.67 | 450.80 |
| ES | 2018 | 6 | -3.02 | -0.76 | -417.86 |
| ES | 2019 | 3 | 3.80 | 0.98 | 539.11 |
| ES | 2020 | 6 | 1.43 | 0.21 | 262.68 |
| ES | 2021 | 7 | 13.10 | 1.74 | 2675.00 |
| ES | 2022 | 3 | -7.97 | -1.73 | -1824.11 |
| ES | 2023 | 8 | -0.97 | -0.17 | -239.64 |
| ES | 2024 | 6 | 6.67 | 1.00 | 1771.96 |
| ES | 2025 | 6 | 13.18 | 1.65 | 3997.41 |
| ES | 2026 | 5 | 1.16 | 0.47 | 426.61 |

Exit reasons (NQ): {'stop': 20, 'target': 27, 'time': 27}

## Target touch-fill variant (price stopped ON the target counts as filled)

| market | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|
| NQ touch-fill targets | p1 | 46 | 0.739 | 1.771 | 81.462 | 1.268 | 7.784 |
| NQ touch-fill targets | p2 | 13 | 0.538 | 0.144 | 1.873 | 0.115 | 6.952 |
| NQ touch-fill targets | p3 | 15 | 0.600 | 0.217 | 3.255 | 0.190 | 9.029 |
| NQ touch-fill targets | all | 74 | 0.676 | 1.170 | 86.590 | 0.873 | 12.129 |

## Filter checks (CLAUDE.md item 6; NQ, whole span, real cost)

| group | trades | avg_pct | sum_pct | win |
|---|---|---|---|---|
| 200-day filter: trades it keeps | 74 | 1.170 | 86.590 | 0.676 |
| 200-day filter: trades it removes | 27 | -0.243 | -6.552 | 0.481 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 74, t 3.49, p 0.00083, Bonferroni x275,972 (all D1 versions + every other row in TRIALS.csv) p 1.
- Trade-order reshuffle (10,000): worst drop in R real 6.9, median 7.3, 95% 12.0, worst 22.1 (final 62.5 R).
- Deflated Sharpe (p1, 275,972 trials): probability 0.105 (bar 0.95); Sharpe needed just to beat the best-of-trials luck 1.58.
