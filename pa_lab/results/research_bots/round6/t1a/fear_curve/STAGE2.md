# fear_curve: stage-2 report of the p1 pick

Generated 2026-12-20 by r6t1a_report.py. Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 (2026 unseen). Pick (robust p1 score, pooled NQ+ES): `g=0.9,T=T3,exit=pdh,H=10,k=3.0`.

**Status: PASSED all but luck test.**

## Periods x costs (% of price per position; Sharpe of daily pnl)

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe |
|---|---|---|---|---|---|---|---|
| NQ | real | p1 | 77 | 0.753 | 0.590 | 45.448 | 0.583 |
| NQ | real | p2 | 35 | 0.743 | 0.885 | 30.980 | 1.301 |
| NQ | real | p3 | 16 | 0.812 | 1.183 | 18.931 | 0.895 |
| NQ | real | all | 128 | 0.758 | 0.745 | 95.359 | 0.767 |
| NQ | 0.005% | p1 | 77 | 0.753 | 0.608 | 46.848 | 0.601 |
| NQ | 0.005% | p2 | 35 | 0.743 | 0.889 | 31.098 | 1.305 |
| NQ | 0.005% | p3 | 16 | 0.812 | 1.184 | 18.940 | 0.895 |
| NQ | 0.005% | all | 128 | 0.758 | 0.757 | 96.886 | 0.778 |
| NQ | 0.02% | p1 | 77 | 0.753 | 0.593 | 45.693 | 0.586 |
| NQ | 0.02% | p2 | 35 | 0.743 | 0.874 | 30.573 | 1.286 |
| NQ | 0.02% | p3 | 16 | 0.812 | 1.169 | 18.700 | 0.885 |
| NQ | 0.02% | all | 128 | 0.758 | 0.742 | 94.966 | 0.764 |
| ES | real | p1 | 88 | 0.807 | 0.989 | 87.024 | 1.226 |
| ES | real | p2 | 34 | 0.706 | 0.186 | 6.308 | 0.389 |
| ES | real | p3 | 14 | 0.500 | 0.052 | 0.726 | 0.054 |
| ES | real | all | 136 | 0.750 | 0.692 | 94.058 | 0.899 |
| ES | 0.005% | p1 | 88 | 0.818 | 1.017 | 89.481 | 1.256 |
| ES | 0.005% | p2 | 34 | 0.735 | 0.198 | 6.746 | 0.409 |
| ES | 0.005% | p3 | 14 | 0.500 | 0.060 | 0.841 | 0.063 |
| ES | 0.005% | all | 136 | 0.765 | 0.714 | 97.068 | 0.925 |
| ES | 0.02% | p1 | 88 | 0.807 | 1.002 | 88.161 | 1.240 |
| ES | 0.02% | p2 | 34 | 0.706 | 0.183 | 6.236 | 0.385 |
| ES | 0.02% | p3 | 14 | 0.500 | 0.045 | 0.631 | 0.047 |
| ES | 0.02% | all | 136 | 0.750 | 0.699 | 95.028 | 0.907 |

Pooled NQ+ES real-cost Sharpe: p1 1.03, p2 1.04, p3 0.65, all 0.96.

Touch-fill variant (limits/targets fill on a touch; NQ, real cost) Sharpe: p1 0.58, p2 1.30, p3 0.89, all 0.77

## Dollars per 1 contract (real cost)

- 1 MNQ: $1,550 a year (total $20,271, 128 trades, win 76%), worst month $-1,772, worst drop $4,848, longest losing streak 3, without the best 1% of trades $14,841; hold 3.0 days on average (median 3, longest 10). All trades are buys.
- 1 MES: $953 a year (total $12,460, 136 trades, win 75%), worst month $-2,095, worst drop $3,390, longest losing streak 3, without the best 1% of trades $9,379; hold 2.9 days on average (median 2, longest 9). All trades are buys.

## Per year ($, 1 contract)

| year | MNQ_trades | MNQ_usd | MES_trades | MES_usd |
|---|---|---|---|---|
| 2012 | 3 | 195 | 2 | 51 |
| 2013 | 7 | 419 | 8 | 289 |
| 2014 | 13 | 1117 | 13 | 1121 |
| 2015 | 13 | 666 | 12 | 1168 |
| 2016 | 7 | -291 | 7 | 21 |
| 2017 | 2 | 254 | 3 | 272 |
| 2018 | 11 | -1335 | 14 | 478 |
| 2019 | 9 | 565 | 10 | 1302 |
| 2020 | 7 | 485 | 13 | 3165 |
| 2021 | 6 | 2947 | 7 | 3908 |
| 2022 | 21 | 3977 | 20 | 22 |
| 2023 | 7 | 1703 | 8 | -326 |
| 2024 | 12 | 5922 | 10 | 1261 |
| 2025 | 10 | 3647 | 9 | -272 |

## Filter / missed-trade report (CLAUDE.md item 6)

| group | trades | win | avg_pct | sum_pct | usd_1_contract |
|---|---|---|---|---|---|
| NQ: same trigger, curve >= g (taken) | 128 | 0.758 | 0.745 | 95.359 | 20271.280 |
| NQ: same trigger, curve < g (removed) | 112 | 0.759 | 0.447 | 50.104 | 11747.620 |
| ES: same trigger, curve >= g (taken) | 136 | 0.750 | 0.692 | 94.058 | 12460.000 |
| ES: same trigger, curve < g (removed) | 116 | 0.724 | 0.164 | 19.025 | 3370.000 |

## Compared with the user's dip rules on the same days (to Dec 2025)

| rule | NQ_all_sh | pool_p1 | pool_p2 | pool_p3 | MNQ_usd_year | MNQ_max_drop | NQ_trades | pick_entries_also_baseline_entries | pick_on_NOT_baseline_days_NQ | pick_on_NOT_baseline_days_n |
|---|---|---|---|---|---|---|---|---|---|---|
| round-3 Dip buy + VIX stretch pick | 1.22 | 1.24 | 1.57 | 1.56 | 1717.93 | 2216.98 | 160.00 | 0.37 | 74.53 | 81.00 |
| plain IBS < 0.2 (round-3 pick) | 1.60 | 1.66 | 1.11 | 2.62 | 3450.48 | 3965.77 | 388.00 | 0.23 | 80.72 | 99.00 |
| holding the Nasdaq-100 (MNQ) all the time | 0.95 | 1.11 | 0.53 | 0.96 |  |  |  |  |  |  |

## Luck

- t-test on R per trade: n 264, t 3.84, p 0.00016, Bonferroni x284,062 p 1.000.
- Trade-order Monte Carlo (10,000): worst drop in R median 12.4, 95% 19.7, real 9.7.
- Deflated Sharpe probability 0.33 (needs 0.95; benchmark Sharpe 1.19 for 284,062 trials).
- Day-shift placebo: real daily-bar Sharpe 0.92, placebo median 0.42, single p 0.046, family-wise over all 774 versions p 0.951.

## Checks

- Sharpe >= 0.5 in p2: yes
- Sharpe >= 0.5 in p3: yes
- profitable p2 and p3 at real cost: yes
- 30 trades per period: yes
- profitable at 0.02%: yes
- day-shift family-wise p <= 0.05: NO
- Bonferroni t-test p <= 0.05: NO
- deflated Sharpe >= 0.95: NO
