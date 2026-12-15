# rsi25_tps: stage 2 (Dukascopy minutes) - the p1 pick

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/report.py. Rules: DECLARATION.md, ../COMMON_RULES.md. Entries and close exits at the 16:00 New York close (about 08:00 Sydney in summer, 06:00 in winter); stops/targets on the 1-minute path day and night. Real cost: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt).

**Pick (robust p1 score, NQ):** `side=1,sub=4a,x=30,units=1,kind=rsi,H=3,k=2.0,R=0.0`

Versions positive in p1 / p2 / p3 (NQ, real cost): 596 / 446 / 588 of 600.

## Pass bar checks (the shuffle test and the confirmation markets are in ../SCOREBOARD.md)

- FAIL: Sharpe >= 0.5 in p2 and p3 (real cost)
- PASS: profitable in p2 and p3 (real cost)
- FAIL: >= 30 trades in each period
- PASS: profitable at 0.02% (whole span)
- FAIL: Bonferroni t-test p <= 0.05 (x275,972)
- FAIL: deflated Sharpe probability >= 0.95
- FAIL: beats holding NQ (whole-span Sharpe)

Judged Sharpe p1 / p2 / p3: 0.94 / 0.31 / 0.98; whole span 0.84 vs holding NQ 0.92.

## Periods (pnl % of price per position; Sharpe from daily pnl booked on exit days)

| market | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|
| NQ | p1 | 116 | 0.629 | 0.612 | 71.015 | 0.943 | 10.576 |
| NQ | p2 | 28 | 0.571 | 0.205 | 5.734 | 0.306 | 12.618 |
| NQ | p3 | 39 | 0.667 | 0.509 | 19.866 | 0.980 | 7.279 |
| NQ | all | 183 | 0.628 | 0.528 | 96.615 | 0.840 | 12.618 |
| ES | p1 | 108 | 0.630 | 0.350 | 37.805 | 0.708 | 9.554 |
| ES | p2 | 25 | 0.520 | -0.044 | -1.092 | -0.072 | 6.952 |
| ES | p3 | 41 | 0.707 | 0.487 | 19.973 | 1.321 | 8.105 |
| ES | all | 174 | 0.632 | 0.326 | 56.686 | 0.682 | 9.647 |

Other costs:

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|---|
| NQ | 0.005% | p1 | 116 | 0.629 | 0.628 | 72.833 | 0.966 | 10.417 |
| NQ | 0.005% | p2 | 28 | 0.571 | 0.207 | 5.799 | 0.309 | 12.599 |
| NQ | 0.005% | p3 | 39 | 0.667 | 0.509 | 19.855 | 0.980 | 7.278 |
| NQ | 0.005% | all | 183 | 0.628 | 0.538 | 98.488 | 0.855 | 12.599 |
| NQ | 0.02% | p1 | 116 | 0.629 | 0.613 | 71.093 | 0.944 | 10.642 |
| NQ | 0.02% | p2 | 28 | 0.571 | 0.192 | 5.379 | 0.286 | 12.704 |
| NQ | 0.02% | p3 | 39 | 0.667 | 0.494 | 19.270 | 0.952 | 7.323 |
| NQ | 0.02% | all | 183 | 0.628 | 0.523 | 95.743 | 0.832 | 12.704 |
| ES | 0.005% | p1 | 108 | 0.639 | 0.377 | 40.662 | 0.758 | 9.111 |
| ES | 0.005% | p2 | 25 | 0.520 | -0.032 | -0.803 | -0.051 | 6.832 |
| ES | 0.005% | p3 | 41 | 0.707 | 0.494 | 20.239 | 1.337 | 8.074 |
| ES | 0.005% | all | 174 | 0.638 | 0.345 | 60.099 | 0.721 | 9.510 |
| ES | 0.02% | p1 | 108 | 0.639 | 0.362 | 39.042 | 0.730 | 9.411 |
| ES | 0.02% | p2 | 25 | 0.520 | -0.047 | -1.178 | -0.078 | 6.997 |
| ES | 0.02% | p3 | 41 | 0.707 | 0.479 | 19.624 | 1.300 | 8.134 |
| ES | 0.02% | all | 174 | 0.638 | 0.330 | 57.489 | 0.691 | 9.705 |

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

- **NQ (1 MNQ)**: 183 trades, total $19,779, about $1,413 a year; worst month $-3,352; worst drop $3,854; longest losing streak 5; without the best 1% of trades $15,921; win rate 63%; buys 183 ($19,779), sells 0 ($0); units 183, $108 per unit.
- **ES (1 MES)**: 174 trades, total $10,983, about $785 a year; worst month $-1,502; worst drop $2,376; longest losing streak 4; without the best 1% of trades $9,331; win rate 63%; buys 174 ($10,983), sells 0 ($0); units 174, $63 per unit.

Per year (trades, % and dollars by ENTRY year; Sharpe from daily pnl booked on exit days in that year):

| market | year | trades | sum_pct | sharpe | usd_1_contract |
|---|---|---|---|---|---|
| NQ | 2012 | 0 | 0.00 | 0.00 | 0.00 |
| NQ | 2013 | 6 | 12.40 | 1.43 | 697.56 |
| NQ | 2014 | 18 | 16.02 | 1.86 | 1176.89 |
| NQ | 2015 | 19 | 16.58 | 2.13 | 1440.08 |
| NQ | 2016 | 13 | -2.25 | -0.75 | -180.76 |
| NQ | 2017 | 15 | 14.84 | 2.79 | 1750.40 |
| NQ | 2018 | 11 | -4.35 | -0.32 | -673.50 |
| NQ | 2019 | 11 | 1.37 | 0.16 | 190.43 |
| NQ | 2020 | 10 | 7.83 | 0.69 | 1561.24 |
| NQ | 2021 | 16 | 10.72 | 0.95 | 2786.66 |
| NQ | 2022 | 3 | -10.87 | -1.73 | -3352.08 |
| NQ | 2023 | 13 | 7.48 | 1.40 | 1920.38 |
| NQ | 2024 | 18 | 12.64 | 1.13 | 4884.54 |
| NQ | 2025 | 14 | 3.23 | 0.58 | 1764.00 |
| NQ | 2026 | 16 | 10.99 | 1.61 | 5813.45 |
| ES | 2012 | 1 | 2.66 | 0.00 | 188.75 |
| ES | 2013 | 8 | 9.75 | 1.48 | 738.21 |
| ES | 2014 | 15 | 2.25 | 0.37 | 186.25 |
| ES | 2015 | 12 | 8.44 | 2.05 | 864.46 |
| ES | 2016 | 15 | 4.50 | 1.24 | 473.75 |
| ES | 2017 | 8 | 4.81 | 2.32 | 582.50 |
| ES | 2018 | 15 | -4.96 | -0.79 | -699.82 |
| ES | 2019 | 11 | 1.30 | 0.21 | 189.46 |
| ES | 2020 | 11 | -1.30 | -0.20 | -208.39 |
| ES | 2021 | 15 | 13.26 | 1.77 | 2744.11 |
| ES | 2022 | 2 | -4.92 | -1.42 | -1141.43 |
| ES | 2023 | 13 | 2.48 | 0.44 | 423.57 |
| ES | 2024 | 14 | 0.34 | 0.06 | 165.71 |
| ES | 2025 | 14 | 4.97 | 0.71 | 1686.25 |
| ES | 2026 | 20 | 13.11 | 2.56 | 4789.82 |

Exit reasons (NQ): {'exit': 94, 'stop': 27, 'time': 62}

## Luck tests

- t-test on R per trade (net points / ATR14): n 183, t 3.40, p 0.00084, Bonferroni x275,972 (all D1 versions + every other row in TRIALS.csv) p 1.
- Trade-order reshuffle (10,000): worst drop in R real 7.3, median 9.0, 95% 14.3, worst 25.8 (final 72.8 R).
- Deflated Sharpe (p1, 275,972 trials): probability 0.020 (bar 0.95); Sharpe needed just to beat the best-of-trials luck 1.58.
