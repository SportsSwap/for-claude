# nr7: stage 2 (Dukascopy minutes) - the p1 pick

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/report.py. Rules: DECLARATION.md, ../COMMON_RULES.md. Entries and close exits at the 16:00 New York close (about 08:00 Sydney in summer, 06:00 in winter); stops/targets on the 1-minute path day and night. Real cost: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt).

**Pick (robust p1 score, NQ):** `side=1,sub=-,N=7,trend=0,kind=pdh,H=7,k=6.0,R=0.0`

Versions positive in p1 / p2 / p3 (NQ, real cost): 426 / 31 / 155 of 426.

## Pass bar checks (the shuffle test and the confirmation markets are in ../SCOREBOARD.md)

- FAIL: Sharpe >= 0.5 in p2 and p3 (real cost)
- FAIL: profitable in p2 and p3 (real cost)
- PASS: >= 30 trades in each period
- PASS: profitable at 0.02% (whole span)
- FAIL: Bonferroni t-test p <= 0.05 (x275,972)
- FAIL: deflated Sharpe probability >= 0.95
- FAIL: beats holding NQ (whole-span Sharpe)

Judged Sharpe p1 / p2 / p3: 1.38 / -0.32 / 0.25; whole span 0.72 vs holding NQ 0.92.

## Periods (pnl % of price per position; Sharpe from daily pnl booked on exit days)

| market | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|
| NQ | p1 | 292 | 0.791 | 0.359 | 104.952 | 1.376 | 23.841 |
| NQ | p2 | 85 | 0.659 | -0.095 | -8.115 | -0.321 | 28.609 |
| NQ | p3 | 72 | 0.736 | 0.075 | 5.397 | 0.248 | 9.822 |
| NQ | all | 449 | 0.757 | 0.228 | 102.235 | 0.720 | 28.609 |
| ES | p1 | 285 | 0.761 | 0.152 | 43.453 | 0.664 | 13.828 |
| ES | p2 | 88 | 0.682 | -0.090 | -7.909 | -0.346 | 21.832 |
| ES | p3 | 78 | 0.692 | 0.170 | 13.258 | 0.860 | 6.549 |
| ES | all | 451 | 0.734 | 0.108 | 48.801 | 0.421 | 21.832 |

Other costs:

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|---|
| NQ | 0.005% | p1 | 292 | 0.791 | 0.375 | 109.415 | 1.430 | 23.351 |
| NQ | 0.005% | p2 | 85 | 0.659 | -0.093 | -7.877 | -0.315 | 28.522 |
| NQ | 0.005% | p3 | 72 | 0.736 | 0.075 | 5.384 | 0.247 | 9.845 |
| NQ | 0.005% | all | 449 | 0.757 | 0.238 | 106.922 | 0.753 | 28.522 |
| NQ | 0.02% | p1 | 292 | 0.791 | 0.360 | 105.035 | 1.378 | 23.711 |
| NQ | 0.02% | p2 | 85 | 0.659 | -0.108 | -9.152 | -0.348 | 28.912 |
| NQ | 0.02% | p3 | 72 | 0.736 | 0.060 | 4.304 | 0.198 | 10.250 |
| NQ | 0.02% | all | 449 | 0.757 | 0.223 | 100.187 | 0.706 | 28.912 |
| ES | 0.005% | p1 | 285 | 0.761 | 0.179 | 50.911 | 0.770 | 13.307 |
| ES | 0.005% | p2 | 88 | 0.682 | -0.078 | -6.853 | -0.310 | 21.469 |
| ES | 0.005% | p3 | 78 | 0.692 | 0.177 | 13.779 | 0.893 | 6.417 |
| ES | 0.005% | all | 451 | 0.734 | 0.128 | 57.837 | 0.498 | 21.469 |
| ES | 0.02% | p1 | 285 | 0.761 | 0.164 | 46.636 | 0.710 | 13.667 |
| ES | 0.02% | p2 | 88 | 0.682 | -0.093 | -8.173 | -0.354 | 21.889 |
| ES | 0.02% | p3 | 78 | 0.692 | 0.162 | 12.609 | 0.819 | 6.672 |
| ES | 0.02% | all | 451 | 0.734 | 0.113 | 51.072 | 0.440 | 21.889 |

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

- **NQ (1 MNQ)**: 449 trades, total $12,997, about $866 a year; worst month $-3,272; worst drop $8,087; longest losing streak 5; without the best 1% of trades $7,302; win rate 76%; buys 449 ($12,997), sells 0 ($0); units 449, $29 per unit.
- **ES (1 MES)**: 451 trades, total $7,654, about $510 a year; worst month $-1,517; worst drop $4,734; longest losing streak 5; without the best 1% of trades $3,427; win rate 73%; buys 451 ($7,654), sells 0 ($0); units 451, $17 per unit.

Per year (trades, % and dollars by ENTRY year; Sharpe from daily pnl booked on exit days in that year):

| market | year | trades | sum_pct | sharpe | usd_1_contract |
|---|---|---|---|---|---|
| NQ | 2012 | 2 | 0.05 | 0.10 | 1.02 |
| NQ | 2013 | 21 | 5.15 | 1.80 | 327.46 |
| NQ | 2014 | 34 | 3.38 | 0.90 | 193.63 |
| NQ | 2015 | 34 | -7.96 | -0.81 | -717.66 |
| NQ | 2016 | 34 | 13.75 | 2.31 | 1171.34 |
| NQ | 2017 | 40 | 11.59 | 2.80 | 1355.90 |
| NQ | 2018 | 33 | 16.69 | 1.61 | 2226.08 |
| NQ | 2019 | 36 | 12.79 | 1.52 | 1878.00 |
| NQ | 2020 | 34 | 44.17 | 2.92 | 7359.34 |
| NQ | 2021 | 33 | 9.86 | 1.38 | 2718.58 |
| NQ | 2022 | 29 | -24.69 | -1.26 | -7210.03 |
| NQ | 2023 | 33 | 8.87 | 1.06 | 1757.08 |
| NQ | 2024 | 26 | 7.44 | 0.86 | 2617.26 |
| NQ | 2025 | 41 | 8.51 | 0.90 | 3832.16 |
| NQ | 2026 | 19 | -7.36 | -0.84 | -4513.56 |
| ES | 2012 | 2 | 1.51 | 4.94 | 106.25 |
| ES | 2013 | 20 | 6.89 | 2.73 | 565.00 |
| ES | 2014 | 32 | 2.31 | 0.67 | 211.25 |
| ES | 2015 | 31 | -6.93 | -1.05 | -734.29 |
| ES | 2016 | 38 | 5.22 | 0.73 | 495.00 |
| ES | 2017 | 34 | 8.68 | 3.69 | 1053.75 |
| ES | 2018 | 31 | -8.14 | -0.63 | -1085.36 |
| ES | 2019 | 37 | 6.68 | 0.97 | 934.46 |
| ES | 2020 | 38 | 21.21 | 1.57 | 2791.25 |
| ES | 2021 | 34 | 12.22 | 2.68 | 2610.00 |
| ES | 2022 | 32 | -17.84 | -1.22 | -3966.96 |
| ES | 2023 | 29 | 1.13 | 0.45 | 122.50 |
| ES | 2024 | 30 | 4.48 | 0.78 | 1097.86 |
| ES | 2025 | 38 | 10.53 | 1.44 | 3253.75 |
| ES | 2026 | 25 | 0.86 | 0.10 | 200.00 |

Exit reasons (NQ): {'exit': 421, 'stop': 4, 'time': 24}

## Filter checks (CLAUDE.md item 6; NQ, whole span, real cost)

| group | trades | avg_pct | sum_pct | win |
|---|---|---|---|---|
| 200-day filter: trades it keeps | 383 | 0.151 | 57.943 | 0.749 |
| 200-day filter: trades it removes | 66 | 0.671 | 44.292 | 0.803 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 449, t 2.56, p 0.011, Bonferroni x275,972 (all D1 versions + every other row in TRIALS.csv) p 1.
- Trade-order reshuffle (10,000): worst drop in R real 20.0, median 14.7, 95% 23.4, worst 38.0 (final 59.6 R).
- Deflated Sharpe (p1, 275,972 trials): probability 0.313 (bar 0.95); Sharpe needed just to beat the best-of-trials luck 1.58.
