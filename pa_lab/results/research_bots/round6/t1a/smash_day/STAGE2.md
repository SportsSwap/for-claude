# smash_day: stage-2 report of the p1 pick

Generated 2026-12-20 by r6t1a_report.py. Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 (2026 unseen). Pick (robust p1 score, NQ): `type=both,N=5,trend=0,exit=bailC,k=3.0`.

**Status: NEAR-MISS - failed 30 trades per period.**

## Periods x costs (% of price per position; Sharpe of daily pnl)

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe |
|---|---|---|---|---|---|---|---|
| NQ | real | p1 | 70 | 0.943 | 0.358 | 25.041 | 0.831 |
| NQ | real | p2 | 26 | 0.962 | 0.664 | 17.275 | 1.477 |
| NQ | real | p3 | 17 | 0.882 | 0.513 | 8.719 | 0.794 |
| NQ | real | all | 113 | 0.938 | 0.452 | 51.035 | 0.922 |
| NQ | 0.005% | p1 | 70 | 0.943 | 0.374 | 26.158 | 0.865 |
| NQ | 0.005% | p2 | 26 | 0.962 | 0.668 | 17.359 | 1.482 |
| NQ | 0.005% | p3 | 17 | 0.882 | 0.513 | 8.725 | 0.795 |
| NQ | 0.005% | all | 113 | 0.938 | 0.462 | 52.242 | 0.942 |
| NQ | 0.02% | p1 | 70 | 0.943 | 0.359 | 25.108 | 0.833 |
| NQ | 0.02% | p2 | 26 | 0.962 | 0.653 | 16.969 | 1.456 |
| NQ | 0.02% | p3 | 17 | 0.882 | 0.498 | 8.470 | 0.772 |
| NQ | 0.02% | all | 113 | 0.938 | 0.447 | 50.547 | 0.914 |
| ES | real | p1 | 79 | 0.848 | 0.287 | 22.708 | 0.646 |
| ES | real | p2 | 27 | 0.852 | 0.021 | 0.556 | 0.058 |
| ES | real | p3 | 18 | 0.833 | 0.336 | 6.044 | 0.870 |
| ES | real | all | 124 | 0.847 | 0.236 | 29.307 | 0.517 |
| ES | 0.005% | p1 | 79 | 0.924 | 0.313 | 24.719 | 0.701 |
| ES | 0.005% | p2 | 27 | 0.852 | 0.033 | 0.884 | 0.081 |
| ES | 0.005% | p3 | 18 | 0.889 | 0.343 | 6.180 | 0.888 |
| ES | 0.005% | all | 124 | 0.903 | 0.256 | 31.783 | 0.559 |
| ES | 0.02% | p1 | 79 | 0.886 | 0.298 | 23.534 | 0.669 |
| ES | 0.02% | p2 | 27 | 0.852 | 0.018 | 0.479 | 0.052 |
| ES | 0.02% | p3 | 18 | 0.833 | 0.328 | 5.910 | 0.851 |
| ES | 0.02% | all | 124 | 0.871 | 0.241 | 29.923 | 0.528 |

Pooled NQ+ES real-cost Sharpe: p1 0.92, p2 0.89, p3 0.94, all 0.89.

Touch-fill variant (limits/targets fill on a touch; NQ, real cost) Sharpe: p1 0.83, p2 1.48, p3 0.79, all 0.92

## Dollars per 1 contract (real cost)

- 1 MNQ: $892 a year (total $11,669, 113 trades, win 94%), worst month $-1,878, worst drop $2,928, longest losing streak 1, without the best 1% of trades $8,528; hold 2.3 days on average (median 1, longest 11). All trades are buys.
- 1 MES: $380 a year (total $4,974, 124 trades, win 85%), worst month $-1,191, worst drop $2,151, longest losing streak 2, without the best 1% of trades $3,279; hold 2.1 days on average (median 1, longest 11). All trades are buys.

## Per year ($, 1 contract)

| year | MNQ_trades | MNQ_usd | MES_trades | MES_usd |
|---|---|---|---|---|
| 2012 | 1 | 37 | 0 | 0 |
| 2013 | 8 | 196 | 7 | -98 |
| 2014 | 5 | 187 | 6 | -135 |
| 2015 | 12 | 565 | 11 | 459 |
| 2016 | 6 | -401 | 7 | -464 |
| 2017 | 5 | 113 | 6 | 176 |
| 2018 | 8 | 651 | 9 | -111 |
| 2019 | 7 | -2 | 7 | 402 |
| 2020 | 12 | 1628 | 15 | 2879 |
| 2021 | 11 | 2224 | 15 | 308 |
| 2022 | 11 | 2448 | 9 | -1465 |
| 2023 | 7 | 281 | 8 | 790 |
| 2024 | 7 | -895 | 9 | 222 |
| 2025 | 13 | 4638 | 15 | 2010 |

## Filter / missed-trade report (CLAUDE.md item 6)

| group | trades | win | avg_pct | sum_pct | usd_1_contract |
|---|---|---|---|---|---|
| NQ: the pick (buy stop filled, fill rate 0.32) | 113 | 0.938 | 0.452 | 51.035 | 11669.380 |
| NQ: the same filled setups bought at the close (ma5 exit) | 109 | 0.908 | 1.419 | 154.704 | 34630.840 |
| NQ: setups the buy stop MISSED, bought at the close (ma5 exit) | 159 | 0.604 | 0.070 | 11.166 | 333.840 |
| ES: the pick (buy stop filled, fill rate 0.36) | 124 | 0.847 | 0.236 | 29.307 | 4973.750 |
| ES: the same filled setups bought at the close (ma5 exit) | 121 | 0.860 | 1.038 | 125.606 | 22661.250 |
| ES: setups the buy stop MISSED, bought at the close (ma5 exit) | 147 | 0.680 | 0.116 | 17.028 | 2310.000 |

## Compared with the user's dip rules on the same days (to Dec 2025)

| rule | NQ_all_sh | pool_p1 | pool_p2 | pool_p3 | MNQ_usd_year | MNQ_max_drop | NQ_trades | pick_entries_also_baseline_entries | pick_on_NOT_baseline_days_NQ | pick_on_NOT_baseline_days_n |
|---|---|---|---|---|---|---|---|---|---|---|
| round-3 Dip buy + VIX stretch pick | 1.22 | 1.24 | 1.57 | 1.56 | 1717.93 | 2216.98 | 160.00 | 0.27 | 26.97 | 83.00 |
| plain IBS < 0.2 (round-3 pick) | 1.60 | 1.66 | 1.11 | 2.62 | 3450.48 | 3965.77 | 388.00 | 0.20 | 33.28 | 90.00 |
| holding the Nasdaq-100 (MNQ) all the time | 0.95 | 1.11 | 0.53 | 0.96 |  |  |  |  |  |  |

## Luck

- t-test on R per trade: n 113, t 2.81, p 0.0059, Bonferroni x284,062 p 1.000.
- Trade-order Monte Carlo (10,000): worst drop in R median 5.8, 95% 9.0, real 5.7.
- Deflated Sharpe probability 0.11 (needs 0.95; benchmark Sharpe 1.38 for 284,062 trials).
- Day-shift placebo: real daily-bar Sharpe 0.67, placebo median 0.38, single p 0.195, family-wise over all 774 versions p 0.997.

## Checks

- Sharpe >= 0.5 in p2: yes
- Sharpe >= 0.5 in p3: yes
- profitable p2 and p3 at real cost: yes
- 30 trades per period: NO
- profitable at 0.02%: yes
- day-shift family-wise p <= 0.05: NO
- Bonferroni t-test p <= 0.05: NO
- deflated Sharpe >= 0.95: NO
