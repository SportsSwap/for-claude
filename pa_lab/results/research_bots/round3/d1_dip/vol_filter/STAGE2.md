# vol_filter: stage 2 (Dukascopy minutes) - the p1 pick

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/report.py. Rules: DECLARATION.md, ../COMMON_RULES.md. Entries and close exits at the 16:00 New York close (about 08:00 Sydney in summer, 06:00 in winter); stops/targets on the 1-minute path day and night. Real cost: MNQ 1.12 pts ($2/pt), MES 0.75 pts ($5/pt).

**Pick (robust p1 score, pooled NQ+ES):** `side=1,sub=-,filt=F2,m=1,trend=0,kind=ma5,H=15,k=6.0,R=0.0`

Versions positive in p1 / p2 / p3 (pooled, real cost): 528 / 398 / 528 of 528.

## Pass bar checks (the shuffle test and the confirmation markets are in ../SCOREBOARD.md)

- PASS: Sharpe >= 0.5 in p2 and p3 (real cost)
- PASS: profitable in p2 and p3 (real cost)
- PASS: >= 30 trades in each period
- PASS: profitable at 0.02% (whole span)
- FAIL: Bonferroni t-test p <= 0.05 (x275,972)
- FAIL: deflated Sharpe probability >= 0.95
- PASS: beats holding NQ (whole-span Sharpe)

Judged Sharpe p1 / p2 / p3: 1.24 / 1.57 / 1.94; whole span 1.42 vs holding NQ 0.92.

## Periods (pnl % of price per position; Sharpe from daily pnl booked on exit days)

| market | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|
| NQ | p1 | 115 | 0.800 | 0.783 | 90.069 | 1.214 | 9.770 |
| NQ | p2 | 32 | 0.656 | 0.810 | 25.935 | 1.334 | 3.994 |
| NQ | p3 | 27 | 0.741 | 1.134 | 30.605 | 1.617 | 5.303 |
| NQ | all | 174 | 0.764 | 0.843 | 146.610 | 1.298 | 9.770 |
| ES | p1 | 115 | 0.739 | 0.321 | 36.965 | 0.541 | 13.753 |
| ES | p2 | 36 | 0.722 | 0.618 | 22.249 | 1.405 | 3.204 |
| ES | p3 | 33 | 0.758 | 0.596 | 19.684 | 1.756 | 4.306 |
| ES | all | 184 | 0.739 | 0.429 | 78.898 | 0.808 | 13.753 |

Other costs:

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe | dd_pct |
|---|---|---|---|---|---|---|---|---|
| NQ | 0.005% | p1 | 115 | 0.817 | 0.800 | 91.979 | 1.237 | 9.455 |
| NQ | 0.005% | p2 | 32 | 0.656 | 0.813 | 26.027 | 1.337 | 3.992 |
| NQ | 0.005% | p3 | 27 | 0.741 | 1.133 | 30.598 | 1.617 | 5.302 |
| NQ | 0.005% | all | 174 | 0.776 | 0.854 | 148.603 | 1.313 | 9.455 |
| NQ | 0.02% | p1 | 115 | 0.800 | 0.785 | 90.254 | 1.216 | 9.905 |
| NQ | 0.02% | p2 | 32 | 0.656 | 0.798 | 25.547 | 1.316 | 4.007 |
| NQ | 0.02% | p3 | 27 | 0.741 | 1.118 | 30.193 | 1.600 | 5.332 |
| NQ | 0.02% | all | 174 | 0.764 | 0.839 | 145.993 | 1.293 | 9.905 |
| ES | 0.005% | p1 | 115 | 0.748 | 0.348 | 39.975 | 0.584 | 13.604 |
| ES | 0.005% | p2 | 36 | 0.722 | 0.630 | 22.695 | 1.429 | 3.170 |
| ES | 0.005% | p3 | 33 | 0.758 | 0.603 | 19.910 | 1.772 | 4.291 |
| ES | 0.005% | all | 184 | 0.745 | 0.449 | 82.579 | 0.844 | 13.604 |
| ES | 0.02% | p1 | 115 | 0.739 | 0.333 | 38.250 | 0.560 | 13.724 |
| ES | 0.02% | p2 | 36 | 0.722 | 0.615 | 22.155 | 1.399 | 3.215 |
| ES | 0.02% | p3 | 33 | 0.758 | 0.588 | 19.415 | 1.736 | 4.321 |
| ES | 0.02% | all | 184 | 0.739 | 0.434 | 79.819 | 0.817 | 13.724 |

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

- **NQ (1 MNQ)**: 174 trades, total $30,716, about $2,048 a year; worst month $-2,217; worst drop $2,217; longest losing streak 3; without the best 1% of trades $25,908; win rate 76%; buys 174 ($30,716), sells 0 ($0); units 174, $177 per unit.
- **ES (1 MES)**: 184 trades, total $15,246, about $1,016 a year; worst month $-1,091; worst drop $2,074; longest losing streak 3; without the best 1% of trades $13,596; win rate 74%; buys 184 ($15,246), sells 0 ($0); units 184, $83 per unit.

Per year (trades, % and dollars by ENTRY year; Sharpe from daily pnl booked on exit days in that year):

| market | year | trades | sum_pct | sharpe | usd_1_contract |
|---|---|---|---|---|---|
| NQ | 2012 | 3 | 3.70 | 6.44 | 194.78 |
| NQ | 2013 | 6 | 13.11 | 1.53 | 728.56 |
| NQ | 2014 | 14 | 14.16 | 2.45 | 1028.64 |
| NQ | 2015 | 20 | 19.13 | 3.98 | 1669.70 |
| NQ | 2016 | 15 | 7.93 | 1.15 | 647.40 |
| NQ | 2017 | 10 | 9.22 | 2.36 | 1099.60 |
| NQ | 2018 | 17 | -4.88 | -0.35 | -744.08 |
| NQ | 2019 | 11 | 1.76 | 0.22 | 229.36 |
| NQ | 2020 | 10 | 14.60 | 0.96 | 1920.53 |
| NQ | 2021 | 11 | 13.46 | 2.80 | 3773.86 |
| NQ | 2022 | 15 | 16.42 | 1.63 | 3805.90 |
| NQ | 2023 | 8 | 4.52 | 1.38 | 1228.58 |
| NQ | 2024 | 11 | 4.88 | 1.02 | 1756.86 |
| NQ | 2025 | 9 | 13.30 | 1.18 | 5130.84 |
| NQ | 2026 | 14 | 15.31 | 3.16 | 8245.14 |
| ES | 2012 | 1 | -0.04 | -3.64 | -2.50 |
| ES | 2013 | 8 | 15.14 | 1.85 | 1176.25 |
| ES | 2014 | 10 | 1.41 | 0.33 | 87.50 |
| ES | 2015 | 15 | 8.05 | 0.89 | 796.96 |
| ES | 2016 | 14 | 2.96 | 0.49 | 290.00 |
| ES | 2017 | 14 | 6.09 | 2.89 | 748.75 |
| ES | 2018 | 18 | -7.46 | -0.78 | -1064.11 |
| ES | 2019 | 12 | 5.07 | 0.84 | 719.29 |
| ES | 2020 | 11 | -9.37 | -0.69 | -1347.50 |
| ES | 2021 | 14 | 14.50 | 2.39 | 2860.00 |
| ES | 2022 | 16 | 14.88 | 2.02 | 3031.25 |
| ES | 2023 | 12 | 6.98 | 1.52 | 1422.50 |
| ES | 2024 | 14 | 6.24 | 1.57 | 1716.25 |
| ES | 2025 | 12 | 7.53 | 1.36 | 2340.00 |
| ES | 2026 | 13 | 6.92 | 1.81 | 2471.25 |

Exit reasons (NQ): {'exit': 171, 'stop': 3}

## Filter checks (CLAUDE.md item 6; NQ, whole span, real cost)

| group | trades | avg_pct | sum_pct | win |
|---|---|---|---|---|
| 200-day filter: trades it keeps | 139 | 0.621 | 86.257 | 0.763 |
| 200-day filter: trades it removes | 35 | 1.724 | 60.353 | 0.771 |
| idea 7 trades the F2 filter keeps | 52 | 0.648 | 33.699 | 0.731 |
| idea 7 trades the F2 filter removes | 404 | 0.420 | 169.547 | 0.733 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 358, t 5.21, p 3.2e-07, Bonferroni x275,972 (all D1 versions + every other row in TRIALS.csv) p 0.0891.
- Trade-order reshuffle (10,000): worst drop in R real 12.9, median 12.4, 95% 19.4, worst 35.1 (final 160.0 R).
- Deflated Sharpe (p1, 275,972 trials): probability 0.166 (bar 0.95); Sharpe needed just to beat the best-of-trials luck 1.58.
