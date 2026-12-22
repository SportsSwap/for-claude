# Idea 15 - full tables for the p1 pick `T:s=0.01,N=3,side=long` (R7-T3, generated)


## Sharpe by period and cost (daily, annualised)
| cost | market | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real cost | MES | 0.57 | 0.36 | -1.01 | -0.42 | 0.34 |
| real cost | MNQ | 0.84 | 0.60 | -1.15 | -0.22 | 0.56 |
| 2x cost | MES | 0.56 | 0.35 | -1.01 | -0.43 | 0.33 |
| 2x cost | MNQ | 0.83 | 0.60 | -1.15 | -0.22 | 0.55 |
| bad fills (+2 ticks/side) | MES | 0.55 | 0.34 | -1.01 | -0.43 | 0.32 |
| bad fills (+2 ticks/side) | MNQ | 0.83 | 0.60 | -1.15 | -0.22 | 0.55 |
| +4 ticks/side | MES | 0.53 | 0.32 | -1.01 | -0.44 | 0.30 |
| +4 ticks/side | MNQ | 0.83 | 0.60 | -1.15 | -0.23 | 0.54 |
| 0.005% | MES | 0.58 | 0.38 | -1.00 | -0.42 | 0.35 |
| 0.005% | MNQ | 0.85 | 0.60 | -1.14 | -0.22 | 0.56 |
| 0.02% | MES | 0.57 | 0.36 | -1.01 | -0.42 | 0.34 |
| 0.02% | MNQ | 0.84 | 0.60 | -1.15 | -0.23 | 0.56 |
| NNQ / NES cost | MES | 0.55 | 0.33 | -1.01 | -0.44 | 0.32 |
| NNQ / NES cost | MNQ | 0.83 | 0.60 | -1.15 | -0.22 | 0.55 |
| no cost | MES | 0.58 | 0.38 | -1.00 | -0.41 | 0.35 |
| no cost | MNQ | 0.85 | 0.61 | -1.14 | -0.22 | 0.56 |

## Holding the index (Sharpe)
| market | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|
| MES | 0.85 | 0.59 | 0.96 | 0.71 | 0.80 |
| MNQ | 1.10 | 0.53 | 0.96 | 0.66 | 0.94 |

## Trades and $ per period (1 contract, real cost)
| market | trades p1 | trades p2 | trades p3 | $ p1 | $ p2 | $ p3 |
|---|---|---|---|---|---|---|
| MES | 27 | 5 | 2 | 3585 | 339 | -2098 |
| MNQ | 27 | 5 | 2 | 6068 | 1358 | -3451 |

## Dollars, 1 contract, real cost (whole Dec 2012 - Dec 2025)
| item | MES | MNQ |
|---|---|---|
| trades | 34 | 34 |
| total_usd | 1825 | 3975 |
| usd_per_year | 140 | 304 |
| avg_usd_trade | 53.70 | 116.90 |
| win_rate | 0.73 | 0.73 |
| worst_month | -1556 | -2697 |
| worst_drop | 2122 | 3451 |
| longest_losing_streak | 2 | 2 |
| without_best_1pct | 1097 | 2870 |
| buys | 34 trades $1825 | 34 trades $3975 |
| sells | 0 trades $0 | 0 trades $0 |
| hold_median_min | 1440.00 | 2880.00 |
| hold_max_min | 8640.00 | 8640.00 |
| usd_per_year_2x_cost | 130 | 298 |
| usd_per_year_bad_fills | 127 | 299 |
| usd_per_year_nano_contract | 12 | 30 |

## Per year (real cost)
| year | MES $ | MES Sharpe | MNQ $ | MNQ Sharpe |
|---|---|---|---|---|
| 2012 | 0 | 0.00 | 0 | 0.00 |
| 2013 | 0 | 0.00 | 0 | 0.00 |
| 2014 | -90 | -0.48 | -72 | -0.48 |
| 2015 | 24 | 0.11 | 15 | 0.13 |
| 2016 | 310 | 0.86 | 331 | 1.02 |
| 2017 | 95 | 1.01 | 87 | 1.00 |
| 2018 | 1094 | 1.14 | 1951 | 1.57 |
| 2019 | 430 | 1.44 | 542 | 1.55 |
| 2020 | 1722 | 0.93 | 3215 | 1.46 |
| 2021 | 0 | 0.00 | 0 | 0.00 |
| 2022 | 59 | 0.09 | 641 | 0.50 |
| 2023 | 280 | 0.92 | 718 | 1.27 |
| 2024 | -542 | -0.66 | -754 | -0.68 |
| 2025 | -1556 | -1.00 | -2697 | -1.19 |

## Versions with a positive real-cost Sharpe
- ES: {'p1': 22, 'p2': 24, 'p3': 7, 'all three': 5, 'of': 24}
- NQ: {'p1': 24, 'p2': 24, 'p3': 7, 'all three': 7, 'of': 24}

## Luck tests
```
{
 "t_test": {
  "trades": 68,
  "t": 2.98,
  "p": 0.004,
  "p_bonferroni_idea": 0.1913,
  "n_idea": 48,
  "p_bonferroni_all_R7T3": 1.0,
  "n_R7T3": 304
 },
 "deflated_sharpe": {
  "dsr": 0.1826,
  "sr0_ann": 0.585,
  "n_trials": 286807
 },
 "trade_order_mc_usd": {
  "MES": {
   "n": 10000,
   "trades": 34,
   "final_R": 1825.0,
   "dd_real": 2122.0,
   "dd_median": 1807.0,
   "dd_p5": 1556.0,
   "dd_p95": 2522.0,
   "dd_worst": 3350.0
  },
  "MNQ": {
   "n": 10000,
   "trades": 34,
   "final_R": 3975.0,
   "dd_real": 3451.0,
   "dd_median": 2825.0,
   "dd_p5": 2697.0,
   "dd_p95": 3772.0,
   "dd_worst": 4877.0
  }
 },
 "market_null": {
  "kind": "day-shift placebo (signal moved 20-60 trading days)",
  "draws": 1000,
  "pick": "T:s=0.01,N=3,side=long",
  "pick_real_p23": -0.4221371146311226,
  "pick_p_single_p23": 0.7982017982017982,
  "pick_p_family_p23": 1.0,
  "pick_real_all": 0.3388956294354201,
  "pick_p_family_all": 0.7862137862137862,
  "null_max_median_p23": 0.6549413201819256
 }
}
```

## next-day return after a signal (MES, signed the paper's way)
- |Th|>=0.5% p1: 822 days, avg next-day +0.061%
- |Th|>=0.5% p2: 283 days, avg next-day +0.109%
- |Th|>=0.5% p3: 143 days, avg next-day +0.120%
- |Th|>=0.5% all: 1248 days, avg next-day +0.078%
- |Th|>=1.0% p1: 87 days, avg next-day +0.797%
- |Th|>=1.0% p2: 19 days, avg next-day +0.140%
- |Th|>=1.0% p3: 9 days, avg next-day -0.531%
- |Th|>=1.0% all: 115 days, avg next-day +0.585%

## next-day return after a signal (MNQ, signed the paper's way)
- |Th|>=0.5% p1: 827 days, avg next-day +0.074%
- |Th|>=0.5% p2: 283 days, avg next-day +0.204%
- |Th|>=0.5% p3: 143 days, avg next-day +0.160%
- |Th|>=0.5% all: 1253 days, avg next-day +0.113%
- |Th|>=1.0% p1: 87 days, avg next-day +1.048%
- |Th|>=1.0% p2: 19 days, avg next-day +0.409%
- |Th|>=1.0% p3: 9 days, avg next-day -0.449%
- |Th|>=1.0% all: 115 days, avg next-day +0.825%

## pick split (MES, real cost)
- month-end week trades: 7 trades $1384
- mid-month trades: 27 trades $442
- high VIX (above 1-year median): 33 trades $1545
- low VIX: 1 trades $280

## pick split (MNQ, real cost)
- month-end week trades: 7 trades $2468
- mid-month trades: 27 trades $1507
- high VIX (above 1-year median): 33 trades $3258
- low VIX: 1 trades $718

## MNQ's own best p1 version
- name: T:s=0.01,N=3,side=both
- NQ_p1: 0.91
- NQ_p2: 0.46
- NQ_p3: -0.96
