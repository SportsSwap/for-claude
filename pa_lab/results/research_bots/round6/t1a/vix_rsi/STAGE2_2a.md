# vix_rsi 2a: stage-2 report of the p1 pick

Generated 2026-12-20 by r6t1a_report.py. Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 (2026 unseen). Pick (robust p1 score, pooled NQ+ES): `sub=2a,v=85,idx=ibs20,trend=1,exit=ma5,H=10,k=6.0`.

**Status: NEAR-MISS - failed Sharpe >= 0.5 in p2; profitable p2 and p3 at real cost; 30 trades per period.**

## Periods x costs (% of price per position; Sharpe of daily pnl)

| market | cost | period | trades | win | avg_pct | sum_pct | sharpe |
|---|---|---|---|---|---|---|---|
| NQ | real | p1 | 24 | 0.750 | 0.966 | 23.188 | 0.585 |
| NQ | real | p2 | 8 | 0.625 | -0.207 | -1.657 | -0.186 |
| NQ | real | p3 | 1 | 1.000 | 1.386 | 1.386 | 0.847 |
| NQ | real | all | 33 | 0.727 | 0.694 | 22.917 | 0.438 |
| NQ | 0.005% | p1 | 24 | 0.750 | 0.983 | 23.585 | 0.594 |
| NQ | 0.005% | p2 | 8 | 0.625 | -0.205 | -1.640 | -0.184 |
| NQ | 0.005% | p3 | 1 | 1.000 | 1.386 | 1.386 | 0.847 |
| NQ | 0.005% | all | 33 | 0.727 | 0.707 | 23.331 | 0.445 |
| NQ | 0.02% | p1 | 24 | 0.750 | 0.968 | 23.225 | 0.586 |
| NQ | 0.02% | p2 | 8 | 0.625 | -0.220 | -1.760 | -0.197 |
| NQ | 0.02% | p3 | 1 | 1.000 | 1.371 | 1.371 | 0.847 |
| NQ | 0.02% | all | 33 | 0.727 | 0.692 | 22.836 | 0.436 |
| ES | real | p1 | 21 | 0.857 | 0.923 | 19.386 | 1.019 |
| ES | real | p2 | 8 | 0.750 | 0.174 | 1.394 | 0.265 |
| ES | real | p3 | 0 |  |  | 0.000 | 0.000 |
| ES | real | all | 29 | 0.828 | 0.717 | 20.780 | 0.804 |
| ES | 0.005% | p1 | 21 | 0.857 | 0.951 | 19.974 | 1.038 |
| ES | 0.005% | p2 | 8 | 0.750 | 0.185 | 1.479 | 0.281 |
| ES | 0.005% | p3 | 0 |  |  | 0.000 | 0.000 |
| ES | 0.005% | all | 29 | 0.828 | 0.740 | 21.453 | 0.822 |
| ES | 0.02% | p1 | 21 | 0.857 | 0.936 | 19.659 | 1.028 |
| ES | 0.02% | p2 | 8 | 0.750 | 0.170 | 1.359 | 0.259 |
| ES | 0.02% | p3 | 0 |  |  | 0.000 | 0.000 |
| ES | 0.02% | all | 29 | 0.828 | 0.725 | 21.018 | 0.810 |

Pooled NQ+ES real-cost Sharpe: p1 0.85, p2 -0.02, p3 0.85, all 0.65.

Touch-fill variant (limits/targets fill on a touch; NQ, real cost) Sharpe: p1 0.58, p2 -0.19, p3 0.85, all 0.44

## Dollars per 1 contract (real cost)

- 1 MNQ: $246 a year (total $3,221, 33 trades, win 73%), worst month $-1,202, worst drop $1,323, longest losing streak 2, without the best 1% of trades $2,320; hold 3.3 days on average (median 2, longest 9). All trades are buys.
- 1 MES: $228 a year (total $2,978, 29 trades, win 83%), worst month $-506, worst drop $506, longest losing streak 2, without the best 1% of trades $2,441; hold 3.2 days on average (median 3, longest 8). All trades are buys.

## Per year ($, 1 contract)

| year | MNQ_trades | MNQ_usd | MES_trades | MES_usd |
|---|---|---|---|---|
| 2012 | 0 | 0 | 1 | 72 |
| 2013 | 3 | 192 | 2 | 222 |
| 2014 | 4 | 436 | 5 | 205 |
| 2015 | 2 | -495 | 0 | 0 |
| 2016 | 2 | -92 | 2 | 46 |
| 2017 | 3 | 383 | 2 | 230 |
| 2018 | 4 | 1079 | 4 | 521 |
| 2019 | 0 | 0 | 0 | 0 |
| 2020 | 4 | 1256 | 3 | 616 |
| 2021 | 3 | 469 | 3 | 715 |
| 2022 | 1 | -1202 | 1 | -506 |
| 2023 | 4 | 983 | 3 | 130 |
| 2024 | 2 | -385 | 3 | 725 |
| 2025 | 1 | 600 | 0 | 0 |

## Filter / missed-trade report (CLAUDE.md item 6)

| group | trades | win | avg_pct | sum_pct | usd_1_contract |
|---|---|---|---|---|---|
| NQ: VIX opened up today (taken) | 33 | 0.727 | 0.694 | 22.917 | 3221.080 |
| NQ: VIX did not open up (removed) | 29 | 0.897 | 0.769 | 22.295 | 3652.540 |
| ES: VIX opened up today (taken) | 29 | 0.828 | 0.717 | 20.780 | 2977.500 |
| ES: VIX did not open up (removed) | 31 | 0.677 | 0.117 | 3.615 | 867.500 |

## Compared with the user's dip rules on the same days (to Dec 2025)

| rule | NQ_all_sh | pool_p1 | pool_p2 | pool_p3 | MNQ_usd_year | MNQ_max_drop | NQ_trades | pick_entries_also_baseline_entries | pick_on_NOT_baseline_days_NQ | pick_on_NOT_baseline_days_n |
|---|---|---|---|---|---|---|---|---|---|---|
| round-3 Dip buy + VIX stretch pick | 1.22 | 1.24 | 1.57 | 1.56 | 1717.93 | 2216.98 | 160.00 | 0.30 | 18.54 | 23.00 |
| plain IBS < 0.2 (round-3 pick) | 1.60 | 1.66 | 1.11 | 2.62 | 3450.48 | 3965.77 | 388.00 | 0.55 | 20.66 | 15.00 |
| holding the Nasdaq-100 (MNQ) all the time | 0.95 | 1.11 | 0.53 | 0.96 |  |  |  |  |  |  |

## Luck

- t-test on R per trade: n 62, t 3.31, p 0.0015, Bonferroni x284,062 p 1.000.
- Trade-order Monte Carlo (10,000): worst drop in R median 6.3, 95% 8.7, real 6.0.
- Deflated Sharpe probability 0.05 (needs 0.95; benchmark Sharpe 1.58 for 284,062 trials).
- Day-shift placebo: real daily-bar Sharpe 0.65, placebo median 0.37, single p 0.210, family-wise over all 774 versions p 0.997.

## Checks

- Sharpe >= 0.5 in p2: NO
- Sharpe >= 0.5 in p3: yes
- profitable p2 and p3 at real cost: NO
- 30 trades per period: NO
- profitable at 0.02%: yes
- day-shift family-wise p <= 0.05: NO
- Bonferroni t-test p <= 0.05: NO
- deflated Sharpe >= 0.95: NO
