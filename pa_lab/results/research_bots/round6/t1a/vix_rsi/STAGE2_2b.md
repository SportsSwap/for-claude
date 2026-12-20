# vix_rsi 2b: stage-2 report of the p1 pick

Generated 2026-12-20 by r6t1a_report.py. Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 (2026 unseen). Pick (robust p1 score, pooled NQ+ES): `sub=2b,s=0.15,R=R2,exit=rsi65,H=10,k=6.0`.

**Status: NEAR-MISS - failed 30 trades per period.**

## Periods x costs (% of price per position; Sharpe of daily pnl)

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe |
|---|---|---|---|---|---|---|---|
| NQ | real | p1 | 29 | 0.862 | 1.368 | 39.678 | 1.205 |
| NQ | real | p2 | 9 | 0.778 | 1.751 | 15.760 | 1.078 |
| NQ | real | p3 | 6 | 0.667 | 1.670 | 10.022 | 0.560 |
| NQ | real | all | 44 | 0.818 | 1.488 | 65.461 | 0.885 |
| NQ | 0.005% | p1 | 29 | 0.862 | 1.386 | 40.188 | 1.214 |
| NQ | 0.005% | p2 | 9 | 0.778 | 1.755 | 15.792 | 1.080 |
| NQ | 0.005% | p3 | 6 | 0.667 | 1.671 | 10.026 | 0.560 |
| NQ | 0.005% | all | 44 | 0.818 | 1.500 | 66.007 | 0.891 |
| NQ | 0.02% | p1 | 29 | 0.862 | 1.371 | 39.753 | 1.206 |
| NQ | 0.02% | p2 | 9 | 0.778 | 1.740 | 15.657 | 1.074 |
| NQ | 0.02% | p3 | 6 | 0.667 | 1.656 | 9.936 | 0.555 |
| NQ | 0.02% | all | 44 | 0.818 | 1.485 | 65.347 | 0.884 |
| ES | real | p1 | 35 | 0.829 | 0.741 | 25.921 | 0.571 |
| ES | real | p2 | 10 | 0.700 | 1.362 | 13.625 | 1.276 |
| ES | real | p3 | 6 | 0.667 | 1.606 | 9.636 | 0.703 |
| ES | real | all | 51 | 0.784 | 0.964 | 49.182 | 0.676 |
| ES | 0.005% | p1 | 35 | 0.829 | 0.769 | 26.904 | 0.591 |
| ES | 0.005% | p2 | 10 | 0.700 | 1.376 | 13.758 | 1.283 |
| ES | 0.005% | p3 | 6 | 0.667 | 1.614 | 9.686 | 0.707 |
| ES | 0.005% | all | 51 | 0.784 | 0.987 | 50.349 | 0.690 |
| ES | 0.02% | p1 | 35 | 0.829 | 0.754 | 26.379 | 0.580 |
| ES | 0.02% | p2 | 10 | 0.700 | 1.361 | 13.608 | 1.275 |
| ES | 0.02% | p3 | 6 | 0.667 | 1.599 | 9.596 | 0.701 |
| ES | 0.02% | all | 51 | 0.784 | 0.972 | 49.584 | 0.681 |

Pooled NQ+ES real-cost Sharpe: p1 1.06, p2 1.21, p3 0.62, all 0.87.

Touch-fill variant (limits/targets fill on a touch; NQ, real cost) Sharpe: p1 1.20, p2 1.08, p3 0.56, all 0.88

## Dollars per 1 contract (real cost)

- 1 MNQ: $948 a year (total $12,402, 44 trades, win 82%), worst month $-3,552, worst drop $3,552, longest losing streak 2, without the best 1% of trades $8,354; hold 3.4 days on average (median 3, longest 9). All trades are buys.
- 1 MES: $584 a year (total $7,636, 51 trades, win 78%), worst month $-1,759, worst drop $1,831, longest losing streak 2, without the best 1% of trades $5,331; hold 3.1 days on average (median 3, longest 10). All trades are buys.

## Per year ($, 1 contract)

| year | MNQ_trades | MNQ_usd | MES_trades | MES_usd |
|---|---|---|---|---|
| 2012 | 1 | 53 | 1 | 0 |
| 2013 | 2 | 83 | 3 | 421 |
| 2014 | 4 | 370 | 4 | 348 |
| 2015 | 4 | 756 | 4 | 1069 |
| 2016 | 6 | 585 | 7 | 604 |
| 2017 | 1 | 169 | 1 | 132 |
| 2018 | 3 | 810 | 5 | 216 |
| 2019 | 3 | -101 | 3 | -556 |
| 2020 | 2 | 811 | 4 | -716 |
| 2021 | 4 | 2336 | 4 | 1365 |
| 2022 | 7 | 3143 | 7 | 2109 |
| 2023 | 1 | 6 | 2 | 244 |
| 2024 | 3 | 1269 | 3 | 1058 |
| 2025 | 3 | 2112 | 3 | 1344 |

## Filter / missed-trade report (CLAUDE.md item 6)

| group | trades | win | avg_pct | sum_pct | usd_1_contract |
|---|---|---|---|---|---|
| NQ: stretch + turn R2 (taken) | 44 | 0.818 | 1.488 | 65.461 | 12402.440 |
| NQ: stretch without the turn (removed) | 45 | 0.711 | 0.243 | 10.914 | 3107.200 |
| ES: stretch + turn R2 (taken) | 51 | 0.784 | 0.964 | 49.182 | 7636.250 |
| ES: stretch without the turn (removed) | 50 | 0.720 | -0.071 | -3.574 | 338.750 |

## Compared with the user's dip rules on the same days (to Dec 2025)

| rule | NQ_all_sh | pool_p1 | pool_p2 | pool_p3 | MNQ_usd_year | MNQ_max_drop | NQ_trades | pick_entries_also_baseline_entries | pick_on_NOT_baseline_days_NQ | pick_on_NOT_baseline_days_n |
|---|---|---|---|---|---|---|---|---|---|---|
| round-3 Dip buy + VIX stretch pick | 1.22 | 1.24 | 1.57 | 1.56 | 1717.93 | 2216.98 | 160.00 | 0.18 | 50.38 | 36.00 |
| plain IBS < 0.2 (round-3 pick) | 1.60 | 1.66 | 1.11 | 2.62 | 3450.48 | 3965.77 | 388.00 | 0.14 | 51.76 | 38.00 |
| holding the Nasdaq-100 (MNQ) all the time | 0.95 | 1.11 | 0.53 | 0.96 |  |  |  |  |  |  |

## Luck

- t-test on R per trade: n 95, t 3.14, p 0.0023, Bonferroni x284,062 p 1.000.
- Trade-order Monte Carlo (10,000): worst drop in R median 10.5, 95% 16.7, real 12.3.
- Deflated Sharpe probability 0.01 (needs 0.95; benchmark Sharpe 1.58 for 284,062 trials).
- Day-shift placebo: real daily-bar Sharpe 0.91, placebo median 0.39, single p 0.077, family-wise over all 774 versions p 0.952.

## Checks

- Sharpe >= 0.5 in p2: yes
- Sharpe >= 0.5 in p3: yes
- profitable p2 and p3 at real cost: yes
- 30 trades per period: NO
- profitable at 0.02%: yes
- day-shift family-wise p <= 0.05: NO
- Bonferroni t-test p <= 0.05: NO
- deflated Sharpe >= 0.95: NO
