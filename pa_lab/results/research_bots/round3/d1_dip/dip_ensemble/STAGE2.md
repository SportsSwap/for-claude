# dip_ensemble: stage 2 (Dukascopy minutes) - the p1 pick

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/report.py. Rules: DECLARATION.md, ../COMMON_RULES.md. Entries and close exits at the 16:00 New York close (about 08:00 Sydney in summer, 06:00 in winter); stops/targets on the 1-minute path day and night. Real cost: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt).

**Pick (robust p1 score, pooled NQ+ES):** `side=1,sub=-,m=1,trend=0,kind=rsi,H=7,k=2.0,R=0.0`

Versions positive in p1 / p2 / p3 (pooled, real cost): 426 / 391 / 416 of 426.

## Pass bar checks (the shuffle test and the confirmation markets are in ../SCOREBOARD.md)

- FAIL: Sharpe >= 0.5 in p2 and p3 (real cost)
- PASS: profitable in p2 and p3 (real cost)
- PASS: >= 30 trades in each period
- PASS: profitable at 0.02% (whole span)
- FAIL: Bonferroni t-test p <= 0.05 (x275,972)
- FAIL: deflated Sharpe probability >= 0.95
- PASS: beats holding NQ (whole-span Sharpe)

Judged Sharpe p1 / p2 / p3: 1.30 / 0.84 / 0.31; whole span 1.01 vs holding NQ 0.92.

## Periods (pnl % of price per position; Sharpe from daily pnl booked on exit days)

| market | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|
| NQ | p1 | 293 | 0.744 | 0.544 | 159.272 | 1.402 | 11.557 |
| NQ | p2 | 104 | 0.702 | 0.292 | 30.399 | 0.650 | 13.978 |
| NQ | p3 | 75 | 0.680 | 0.051 | 3.851 | 0.122 | 17.899 |
| NQ | all | 472 | 0.725 | 0.410 | 193.521 | 0.999 | 17.899 |
| ES | p1 | 285 | 0.684 | 0.213 | 60.607 | 0.694 | 20.473 |
| ES | p2 | 113 | 0.690 | 0.276 | 31.207 | 0.855 | 10.644 |
| ES | p3 | 74 | 0.676 | 0.153 | 11.315 | 0.491 | 13.476 |
| ES | all | 472 | 0.684 | 0.218 | 103.129 | 0.699 | 20.473 |

Other costs:

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|---|
| NQ | 0.005% | p1 | 293 | 0.751 | 0.559 | 163.748 | 1.439 | 11.431 |
| NQ | 0.005% | p2 | 104 | 0.702 | 0.295 | 30.705 | 0.657 | 13.958 |
| NQ | 0.005% | p3 | 75 | 0.680 | 0.051 | 3.839 | 0.121 | 17.905 |
| NQ | 0.005% | all | 472 | 0.729 | 0.420 | 198.292 | 1.023 | 17.905 |
| NQ | 0.02% | p1 | 293 | 0.744 | 0.544 | 159.353 | 1.403 | 11.521 |
| NQ | 0.02% | p2 | 104 | 0.702 | 0.280 | 29.145 | 0.624 | 14.078 |
| NQ | 0.02% | p3 | 75 | 0.680 | 0.036 | 2.714 | 0.086 | 18.258 |
| NQ | 0.02% | all | 472 | 0.725 | 0.405 | 191.212 | 0.987 | 18.258 |
| ES | 0.005% | p1 | 285 | 0.688 | 0.239 | 68.125 | 0.778 | 19.711 |
| ES | 0.005% | p2 | 113 | 0.690 | 0.288 | 32.587 | 0.892 | 10.411 |
| ES | 0.005% | p3 | 74 | 0.676 | 0.160 | 11.820 | 0.513 | 13.367 |
| ES | 0.005% | all | 472 | 0.686 | 0.238 | 112.533 | 0.762 | 19.711 |
| ES | 0.02% | p1 | 285 | 0.688 | 0.224 | 63.850 | 0.730 | 20.221 |
| ES | 0.02% | p2 | 113 | 0.690 | 0.273 | 30.892 | 0.846 | 10.696 |
| ES | 0.02% | p3 | 74 | 0.676 | 0.145 | 10.710 | 0.465 | 13.652 |
| ES | 0.02% | all | 472 | 0.686 | 0.223 | 105.453 | 0.714 | 20.221 |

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

- **NQ (1 MNQ)**: 472 trades, total $27,929, about $1,862 a year; worst month $-3,222; worst drop $9,285; longest losing streak 3; without the best 1% of trades $18,684; win rate 72%; buys 472 ($27,929), sells 0 ($0); units 472, $59 per unit.
- **ES (1 MES)**: 472 trades, total $16,148, about $1,077 a year; worst month $-1,827; worst drop $4,688; longest losing streak 5; without the best 1% of trades $10,590; win rate 68%; buys 472 ($16,148), sells 0 ($0); units 472, $34 per unit.

Per year (trades, % and dollars by ENTRY year; Sharpe from daily pnl booked on exit days in that year):

| market | year | trades | sum_pct | sharpe | usd_1_contract |
|---|---|---|---|---|---|
| NQ | 2012 | 4 | 2.65 | 2.20 | 135.63 |
| NQ | 2013 | 21 | 24.06 | 2.70 | 1406.46 |
| NQ | 2014 | 29 | 18.70 | 2.50 | 1337.97 |
| NQ | 2015 | 38 | 2.32 | 0.19 | 101.81 |
| NQ | 2016 | 37 | 12.67 | 0.75 | 1093.26 |
| NQ | 2017 | 24 | 15.86 | 2.47 | 1864.60 |
| NQ | 2018 | 40 | 2.19 | 0.23 | 189.83 |
| NQ | 2019 | 30 | 12.21 | 1.03 | 1706.51 |
| NQ | 2020 | 39 | 56.85 | 2.69 | 10614.35 |
| NQ | 2021 | 39 | 18.23 | 1.43 | 5040.50 |
| NQ | 2022 | 43 | 5.97 | 0.18 | 198.11 |
| NQ | 2023 | 31 | 9.66 | 1.27 | 2313.70 |
| NQ | 2024 | 38 | 15.86 | 1.04 | 5794.59 |
| NQ | 2025 | 32 | 8.91 | 0.62 | 2813.32 |
| NQ | 2026 | 27 | -12.63 | -1.15 | -6681.27 |
| ES | 2012 | 3 | 2.41 | -0.53 | 171.25 |
| ES | 2013 | 21 | 10.17 | 1.42 | 747.14 |
| ES | 2014 | 28 | 1.76 | 0.70 | 124.11 |
| ES | 2015 | 42 | 19.20 | 1.63 | 1882.86 |
| ES | 2016 | 34 | 4.44 | 0.13 | 450.89 |
| ES | 2017 | 29 | 8.09 | 2.19 | 989.11 |
| ES | 2018 | 35 | -18.91 | -1.59 | -2612.32 |
| ES | 2019 | 28 | 7.17 | 0.83 | 906.25 |
| ES | 2020 | 38 | 18.90 | 1.22 | 2756.61 |
| ES | 2021 | 38 | 15.15 | 1.66 | 3243.93 |
| ES | 2022 | 42 | 8.95 | 0.42 | 1272.68 |
| ES | 2023 | 38 | 6.61 | 0.85 | 1288.39 |
| ES | 2024 | 40 | 14.01 | 1.62 | 3771.25 |
| ES | 2025 | 31 | 11.06 | 0.88 | 3081.43 |
| ES | 2026 | 25 | -5.89 | -0.70 | -1926.07 |

Exit reasons (NQ): {'exit': 362, 'stop': 102, 'time': 8}

## Filter checks (CLAUDE.md item 6; NQ, whole span, real cost)

| group | trades | avg_pct | sum_pct | win |
|---|---|---|---|---|
| 200-day filter: trades it keeps | 378 | 0.326 | 123.079 | 0.728 |
| 200-day filter: trades it removes | 94 | 0.749 | 70.443 | 0.713 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 944, t 4.34, p 1.6e-05, Bonferroni x275,972 (all D1 versions + every other row in TRIALS.csv) p 1.
- Trade-order reshuffle (10,000): worst drop in R real 15.8, median 18.7, 95% 28.7, worst 50.5 (final 191.6 R).
- Deflated Sharpe (p1, 275,972 trials): probability 0.208 (bar 0.95); Sharpe needed just to beat the best-of-trials luck 1.58.
