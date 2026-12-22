# Idea 20 - full tables for the p1 pick `G:s=0.005,signal=both,nonflow=normal` (R7-T3, generated)


## Sharpe by period and cost (daily, annualised)
| cost | market | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real cost | MES | -0.18 | 1.55 | 0.07 | 1.20 | 0.28 |
| real cost | MNQ | 0.40 | 1.80 | 0.60 | 1.50 | 0.77 |
| 2x cost | MES | -1.07 | 1.04 | -0.19 | 0.76 | -0.47 |
| 2x cost | MNQ | -0.17 | 1.61 | 0.51 | 1.34 | 0.33 |
| bad fills (+2 ticks/side) | MES | -1.36 | 0.87 | -0.27 | 0.61 | -0.71 |
| bad fills (+2 ticks/side) | MNQ | -0.11 | 1.63 | 0.52 | 1.36 | 0.37 |
| +4 ticks/side | MES | -2.44 | 0.19 | -0.61 | 0.02 | -1.64 |
| +4 ticks/side | MNQ | -0.62 | 1.46 | 0.45 | 1.21 | -0.02 |
| 0.005% | MES | 0.58 | 1.91 | 0.23 | 1.50 | 0.89 |
| 0.005% | MNQ | 0.84 | 1.87 | 0.61 | 1.56 | 1.08 |
| 0.02% | MES | 0.13 | 1.46 | -0.07 | 1.10 | 0.46 |
| 0.02% | MNQ | 0.42 | 1.51 | 0.38 | 1.23 | 0.69 |
| NNQ / NES cost | MES | -1.64 | 0.70 | -0.36 | 0.46 | -0.95 |
| NNQ / NES cost | MNQ | -0.18 | 1.61 | 0.51 | 1.34 | 0.32 |
| no cost | MES | 0.73 | 2.06 | 0.33 | 1.64 | 1.04 |
| no cost | MNQ | 0.98 | 1.99 | 0.68 | 1.66 | 1.21 |

## Holding the index (Sharpe)
| market | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|
| MES | 0.85 | 0.59 | 0.96 | 0.71 | 0.80 |
| MNQ | 1.10 | 0.53 | 0.96 | 0.66 | 0.94 |

## Trades and $ per period (1 contract, real cost)
| market | trades p1 | trades p2 | trades p3 | $ p1 | $ p2 | $ p3 |
|---|---|---|---|---|---|---|
| MES | 1355 | 512 | 91 | -140 | 5612 | 127 |
| MNQ | 1623 | 534 | 84 | 4204 | 11352 | 1423 |

## Dollars, 1 contract, real cost (whole Dec 2012 - Dec 2025)
| item | MES | MNQ |
|---|---|---|
| trades | 1958 | 2241 |
| total_usd | 5599 | 16979 |
| usd_per_year | 428 | 1298 |
| avg_usd_trade | 2.90 | 7.60 |
| win_rate | 0.34 | 0.37 |
| worst_month | -692 | -1210 |
| worst_drop | 2804 | 2233 |
| longest_losing_streak | 18 | 18 |
| without_best_1pct | -1985 | 3407 |
| buys | 849 trades $1714 | 977 trades $8787 |
| sells | 1109 trades $3884 | 1264 trades $8193 |
| hold_median_min | 60.00 | 60.00 |
| hold_max_min | 360.00 | 360.00 |
| usd_per_year_2x_cost | -133 | 914 |
| usd_per_year_bad_fills | -320 | 955 |
| usd_per_year_nano_contract | -51 | 91 |

## Per year (real cost)
| year | MES $ | MES Sharpe | MNQ $ | MNQ Sharpe |
|---|---|---|---|---|
| 2012 | 0 | 0.00 | 42 | 2.25 |
| 2013 | 94 | 0.53 | -190 | -1.10 |
| 2014 | -81 | -0.19 | 176 | 0.54 |
| 2015 | -300 | -0.68 | 35 | 0.00 |
| 2016 | -887 | -1.63 | -12 | -0.01 |
| 2017 | -1085 | -3.09 | -146 | -0.32 |
| 2018 | 1443 | 1.41 | 3319 | 2.54 |
| 2019 | -314 | -0.52 | -316 | -0.33 |
| 2020 | 127 | -0.07 | 503 | -0.07 |
| 2021 | 1248 | 1.32 | 2049 | 1.11 |
| 2022 | 3669 | 2.05 | 5369 | 1.83 |
| 2023 | 2003 | 2.06 | 4142 | 2.58 |
| 2024 | -317 | -0.31 | 2008 | 0.76 |
| 2025 | 0 | 0.00 | 0 | 0.00 |

## Versions with a positive real-cost Sharpe
- ES: {'p1': 0, 'p2': 7, 'p3': 6, 'all three': 0, 'of': 8}
- NQ: {'p1': 4, 'p2': 7, 'p3': 7, 'all three': 4, 'of': 8}

## Luck tests
```
{
 "t_test": {
  "trades": 4199,
  "t": 2.77,
  "p": 0.0056,
  "p_bonferroni_idea": 0.0901,
  "n_idea": 16,
  "p_bonferroni_all_R7T3": 1.0,
  "n_R7T3": 304
 },
 "deflated_sharpe": {
  "dsr": 0.0037,
  "sr0_ann": 1.023,
  "n_trials": 286807
 },
 "trade_order_mc_usd": {
  "MES": {
   "n": 10000,
   "trades": 1958,
   "final_R": 5599.0,
   "dd_real": 2804.0,
   "dd_median": 2101.0,
   "dd_p5": 1438.0,
   "dd_p95": 3315.0,
   "dd_worst": 5456.0
  },
  "MNQ": {
   "n": 10000,
   "trades": 2241,
   "final_R": 16979.0,
   "dd_real": 2233.0,
   "dd_median": 2423.0,
   "dd_p5": 1712.0,
   "dd_p95": 3736.0,
   "dd_worst": 6045.0
  }
 },
 "market_null": null
}
```
