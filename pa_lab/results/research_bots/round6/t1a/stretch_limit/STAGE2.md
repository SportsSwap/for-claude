# stretch_limit: stage-2 report of the p1 pick

Generated 2026-12-20 by r6t1a_report.py. Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 (2026 unseen). Pick (robust p1 score, pooled NQ+ES): `E=E0,s=0.08,exit=ma5,k=6.0`.

**Status: NEAR-MISS - failed 30 trades per period.**

## Periods x costs (% of price per position; Sharpe of daily pnl)

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe |
|---|---|---|---|---|---|---|---|
| NQ | real | p1 | 96 | 0.812 | 0.926 | 88.869 | 1.235 |
| NQ | real | p2 | 24 | 0.792 | 1.278 | 30.660 | 1.582 |
| NQ | real | p3 | 11 | 0.727 | 1.388 | 15.270 | 1.152 |
| NQ | real | all | 131 | 0.802 | 1.029 | 134.799 | 1.283 |
| NQ | 0.005% | p1 | 96 | 0.812 | 0.942 | 90.423 | 1.253 |
| NQ | 0.005% | p2 | 24 | 0.792 | 1.280 | 30.730 | 1.585 |
| NQ | 0.005% | p3 | 11 | 0.727 | 1.389 | 15.275 | 1.152 |
| NQ | 0.005% | all | 131 | 0.802 | 1.041 | 136.428 | 1.296 |
| NQ | 0.02% | p1 | 96 | 0.812 | 0.927 | 88.983 | 1.236 |
| NQ | 0.02% | p2 | 24 | 0.792 | 1.265 | 30.370 | 1.571 |
| NQ | 0.02% | p3 | 11 | 0.727 | 1.374 | 15.110 | 1.142 |
| NQ | 0.02% | all | 131 | 0.802 | 1.026 | 134.463 | 1.280 |
| ES | real | p1 | 94 | 0.777 | 0.466 | 43.840 | 0.594 |
| ES | real | p2 | 29 | 0.759 | 0.731 | 21.209 | 1.380 |
| ES | real | p3 | 14 | 0.714 | 0.405 | 5.663 | 0.820 |
| ES | real | all | 137 | 0.766 | 0.516 | 70.712 | 0.715 |
| ES | 0.005% | p1 | 94 | 0.777 | 0.493 | 46.316 | 0.626 |
| ES | 0.005% | p2 | 29 | 0.759 | 0.744 | 21.570 | 1.401 |
| ES | 0.005% | p3 | 14 | 0.714 | 0.412 | 5.773 | 0.835 |
| ES | 0.005% | all | 137 | 0.766 | 0.538 | 73.660 | 0.743 |
| ES | 0.02% | p1 | 94 | 0.777 | 0.478 | 44.906 | 0.608 |
| ES | 0.02% | p2 | 29 | 0.759 | 0.729 | 21.135 | 1.376 |
| ES | 0.02% | p3 | 14 | 0.714 | 0.397 | 5.563 | 0.806 |
| ES | 0.02% | all | 137 | 0.766 | 0.523 | 71.605 | 0.724 |

Pooled NQ+ES real-cost Sharpe: p1 1.14, p2 1.67, p3 1.28, all 1.25.

Touch-fill variant (limits/targets fill on a touch; NQ, real cost) Sharpe: p1 1.23, p2 1.58, p3 1.15, all 1.28

## Dollars per 1 contract (real cost)

- 1 MNQ: $1,813 a year (total $23,719, 131 trades, win 80%), worst month $-1,784, worst drop $1,784, longest losing streak 3, without the best 1% of trades $18,911; hold 2.8 days on average (median 2, longest 7). All trades are buys.
- 1 MES: $854 a year (total $11,176, 137 trades, win 77%), worst month $-1,278, worst drop $2,675, longest losing streak 3, without the best 1% of trades $9,606; hold 2.8 days on average (median 2, longest 7). All trades are buys.

## Per year ($, 1 contract)

| year | MNQ_trades | MNQ_usd | MES_trades | MES_usd |
|---|---|---|---|---|
| 2012 | 2 | 138 | 1 | 14 |
| 2013 | 5 | 770 | 7 | 1056 |
| 2014 | 9 | 663 | 8 | 471 |
| 2015 | 18 | 2136 | 12 | 901 |
| 2016 | 12 | 393 | 12 | 536 |
| 2017 | 10 | 995 | 9 | 640 |
| 2018 | 14 | 389 | 16 | -1488 |
| 2019 | 9 | 975 | 8 | 108 |
| 2020 | 8 | 135 | 11 | -475 |
| 2021 | 11 | 3620 | 12 | 3620 |
| 2022 | 13 | 5731 | 15 | 3412 |
| 2023 | 4 | 25 | 8 | 316 |
| 2024 | 8 | 2246 | 10 | 1436 |
| 2025 | 8 | 5503 | 8 | 628 |

## Filter / missed-trade report (CLAUDE.md item 6)

| group | trades | win | avg_pct | sum_pct | usd_1_contract |
|---|---|---|---|---|---|
| NQ: E1 f=0.5 same s/exit/stop (fill rate 0.50) | 76 | 0.776 | 1.352 | 102.741 | 20794.260 |
| NQ: E1 setups the limit MISSED, bought at the close | 67 | 0.925 | 1.765 | 118.256 | 18954.420 |
| NQ: E2 f=0.5 same s/exit/stop (fill rate 0.49) | 131 | 0.824 | 1.597 | 209.197 | 40336.200 |
| NQ: the pick (E0, close entry) | 131 | 0.802 | 1.029 | 134.799 | 23718.560 |
| ES: E1 f=0.5 same s/exit/stop (fill rate 0.53) | 87 | 0.713 | 0.296 | 25.794 | 5803.750 |
| ES: E1 setups the limit MISSED, bought at the close | 63 | 0.873 | 1.077 | 67.864 | 10250.000 |
| ES: E2 f=0.5 same s/exit/stop (fill rate 0.54) | 137 | 0.766 | 0.905 | 123.996 | 20568.750 |
| ES: the pick (E0, close entry) | 137 | 0.766 | 0.516 | 70.712 | 11176.250 |

## Compared with the user's dip rules on the same days (to Dec 2025)

| rule | NQ_all_sh | pool_p1 | pool_p2 | pool_p3 | MNQ_usd_year | MNQ_max_drop | NQ_trades | pick_entries_also_baseline_entries | pick_on_NOT_baseline_days_NQ | pick_on_NOT_baseline_days_n |
|---|---|---|---|---|---|---|---|---|---|---|
| round-3 Dip buy + VIX stretch pick | 1.22 | 1.24 | 1.57 | 1.56 | 1717.93 | 2216.98 | 160.00 | 0.70 | 48.98 | 39.00 |
| plain IBS < 0.2 (round-3 pick) | 1.60 | 1.66 | 1.11 | 2.62 | 3450.48 | 3965.77 | 388.00 | 0.15 | 102.64 | 111.00 |
| holding the Nasdaq-100 (MNQ) all the time | 0.95 | 1.11 | 0.53 | 0.96 |  |  |  |  |  |  |

## Luck

- t-test on R per trade: n 268, t 4.76, p 3.1e-06, Bonferroni x284,062 p 0.889.
- Trade-order Monte Carlo (10,000): worst drop in R median 12.0, 95% 18.9, real 15.8.
- Deflated Sharpe probability 0.32 (needs 0.95; benchmark Sharpe 1.31 for 284,062 trials).
- Day-shift placebo: real daily-bar Sharpe 1.27, placebo median 0.56, single p 0.011, family-wise over all 774 versions p 0.480.

## Checks

- Sharpe >= 0.5 in p2: yes
- Sharpe >= 0.5 in p3: yes
- profitable p2 and p3 at real cost: yes
- 30 trades per period: NO
- profitable at 0.02%: yes
- day-shift family-wise p <= 0.05: NO
- Bonferroni t-test p <= 0.05: NO
- deflated Sharpe >= 0.95: NO
