# turnaround_tue: stage 2 (Dukascopy minutes) - the p1 pick

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/report.py. Rules: DECLARATION.md, ../COMMON_RULES.md. Entries and close exits at the 16:00 New York close (about 08:00 Sydney in summer, 06:00 in winter); stops/targets on the 1-minute path day and night. Real cost: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt).

**Pick (robust p1 score, NQ):** `side=1,sub=-,d=0.005,filt_on=1,kind=ma5,H=7,k=6.0,R=0.0`

Versions positive in p1 / p2 / p3 (NQ, real cost): 425 / 422 / 217 of 426.

## Pass bar checks (the shuffle test and the confirmation markets are in ../SCOREBOARD.md)

- FAIL: Sharpe >= 0.5 in p2 and p3 (real cost)
- FAIL: profitable in p2 and p3 (real cost)
- FAIL: >= 30 trades in each period
- PASS: profitable at 0.02% (whole span)
- FAIL: Bonferroni t-test p <= 0.05 (x275,972)
- FAIL: deflated Sharpe probability >= 0.95
- PASS: beats holding NQ (whole-span Sharpe)

Judged Sharpe p1 / p2 / p3: 1.28 / 1.57 / -0.71; whole span 1.15 vs holding NQ 0.92.

## Periods (pnl % of price per position; Sharpe from daily pnl booked on exit days)

| market | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|
| NQ | p1 | 33 | 0.879 | 1.419 | 46.815 | 1.283 | 0.628 |
| NQ | p2 | 18 | 0.889 | 1.354 | 24.369 | 1.568 | 4.081 |
| NQ | p3 | 2 | 0.000 | -1.838 | -3.677 | -0.709 | 3.677 |
| NQ | all | 53 | 0.849 | 1.274 | 67.508 | 1.148 | 4.081 |
| ES | p1 | 29 | 0.862 | 0.787 | 22.811 | 0.974 | 4.636 |
| ES | p2 | 12 | 0.917 | 1.399 | 16.789 | 1.705 | 0.978 |
| ES | p3 | 1 | 1.000 | 0.458 | 0.458 | 0.668 | 0.000 |
| ES | all | 42 | 0.881 | 0.954 | 40.058 | 1.091 | 4.636 |

Other costs:

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|---|
| NQ | 0.005% | p1 | 33 | 0.879 | 1.434 | 47.314 | 1.290 | 0.625 |
| NQ | 0.005% | p2 | 18 | 0.889 | 1.357 | 24.428 | 1.570 | 4.079 |
| NQ | 0.005% | p3 | 2 | 0.000 | -1.838 | -3.677 | -0.709 | 3.677 |
| NQ | 0.005% | all | 53 | 0.849 | 1.284 | 68.065 | 1.154 | 4.079 |
| NQ | 0.02% | p1 | 33 | 0.879 | 1.419 | 46.819 | 1.283 | 0.640 |
| NQ | 0.02% | p2 | 18 | 0.889 | 1.342 | 24.158 | 1.559 | 4.094 |
| NQ | 0.02% | p3 | 2 | 0.000 | -1.853 | -3.707 | -0.711 | 3.707 |
| NQ | 0.02% | all | 53 | 0.849 | 1.269 | 67.270 | 1.145 | 4.119 |
| ES | 0.005% | p1 | 29 | 0.862 | 0.816 | 23.658 | 0.998 | 4.615 |
| ES | 0.005% | p2 | 12 | 0.917 | 1.412 | 16.945 | 1.710 | 0.968 |
| ES | 0.005% | p3 | 1 | 1.000 | 0.466 | 0.466 | 0.668 | 0.000 |
| ES | 0.005% | all | 42 | 0.881 | 0.978 | 41.069 | 1.107 | 4.615 |
| ES | 0.02% | p1 | 29 | 0.862 | 0.801 | 23.223 | 0.985 | 4.630 |
| ES | 0.02% | p2 | 12 | 0.917 | 1.397 | 16.765 | 1.704 | 0.983 |
| ES | 0.02% | p3 | 1 | 1.000 | 0.451 | 0.451 | 0.668 | 0.000 |
| ES | 0.02% | all | 42 | 0.881 | 0.963 | 40.439 | 1.097 | 4.630 |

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

- **NQ (1 MNQ)**: 53 trades, total $10,513, about $809 a year; worst month $-1,477; worst drop $1,586; longest losing streak 2; without the best 1% of trades $9,326; win rate 85%; buys 53 ($10,513), sells 0 ($0); units 53, $198 per unit.
- **ES (1 MES)**: 42 trades, total $5,738, about $522 a year; worst month $-661; worst drop $661; longest losing streak 1; without the best 1% of trades $5,173; win rate 88%; buys 42 ($5,738), sells 0 ($0); units 42, $137 per unit.

Per year (trades, % and dollars by ENTRY year; Sharpe from daily pnl booked on exit days in that year):

| market | year | trades | sum_pct | sharpe | usd_1_contract |
|---|---|---|---|---|---|
| NQ | 2012 | 0 | 0.00 | 0.00 | 0.00 |
| NQ | 2013 | 2 | 1.78 | 1.53 | 102.02 |
| NQ | 2014 | 4 | 7.88 | 1.73 | 581.04 |
| NQ | 2015 | 5 | 4.57 | 1.90 | 390.80 |
| NQ | 2016 | 4 | 4.70 | 1.38 | 406.04 |
| NQ | 2017 | 2 | 3.21 | 1.29 | 392.52 |
| NQ | 2018 | 5 | 4.81 | 2.02 | 669.30 |
| NQ | 2019 | 1 | 2.44 | 1.01 | 357.26 |
| NQ | 2020 | 5 | 13.70 | 1.50 | 2285.80 |
| NQ | 2021 | 8 | 1.28 | 0.22 | 85.58 |
| NQ | 2022 | 10 | 22.27 | 2.98 | 5584.10 |
| NQ | 2023 | 3 | 4.54 | 1.75 | 1196.28 |
| NQ | 2024 | 2 | 0.00 | 0.00 | 48.52 |
| NQ | 2025 | 2 | -3.68 | -1.07 | -1586.48 |
| NQ | 2026 | 0 | 0.00 | 0.00 | 0.00 |
| ES | 2012 | 0 | 0.00 | 0.00 | 0.00 |
| ES | 2013 | 3 | 2.58 | 2.10 | 206.25 |
| ES | 2014 | 5 | 7.31 | 2.01 | 666.25 |
| ES | 2015 | 6 | 6.37 | 1.98 | 636.25 |
| ES | 2016 | 4 | 4.99 | 1.72 | 491.25 |
| ES | 2017 | 0 | 0.00 | 0.00 | 0.00 |
| ES | 2018 | 6 | -1.43 | -0.28 | -218.57 |
| ES | 2019 | 1 | 0.96 | 1.01 | 150.00 |
| ES | 2020 | 3 | 2.47 | 1.62 | 391.25 |
| ES | 2021 | 3 | 2.14 | 1.07 | 483.75 |
| ES | 2022 | 8 | 13.77 | 2.63 | 2756.25 |
| ES | 2023 | 1 | 1.41 | 1.01 | 283.75 |
| ES | 2024 | 2 | -0.52 | -0.48 | -108.75 |
| ES | 2025 | 0 | 0.00 | 0.00 | 0.00 |
| ES | 2026 | 0 | 0.00 | 0.00 | 0.00 |

Exit reasons (NQ): {'exit': 52, 'time': 1}

## Luck tests

- t-test on R per trade (net points / ATR14): n 53, t 4.25, p 8.9e-05, Bonferroni x275,972 (all D1 versions + every other row in TRIALS.csv) p 1.
- Trade-order reshuffle (10,000): worst drop in R real 3.4, median 3.3, 95% 5.9, worst 7.8 (final 32.9 R).
- Deflated Sharpe (p1, 275,972 trials): probability 0.040 (bar 0.95); Sharpe needed just to beat the best-of-trials luck 1.58.
