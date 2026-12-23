# Idea 18 pick Q:days=quarterly,sig=overnight,entry=1000,stop=atr1 (pooled MES + MNQ)

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | MES | 0.45 | 0.14 | 1.15 | 0.53 | 0.46 |
| real | MNQ | 0.53 | 0.20 | 1.32 | 0.60 | 0.54 |
| real | pooled | 0.49 | 0.18 | 1.25 | 0.57 | 0.51 |
| x2 | MES | 0.38 | 0.08 | 1.13 | 0.48 | 0.40 |
| x2 | MNQ | 0.49 | 0.18 | 1.31 | 0.58 | 0.51 |
| x2 | pooled | 0.45 | 0.14 | 1.23 | 0.54 | 0.47 |
| bad | MES | 0.36 | 0.06 | 1.12 | 0.47 | 0.38 |
| bad | MNQ | 0.50 | 0.18 | 1.31 | 0.58 | 0.52 |
| bad | pooled | 0.44 | 0.13 | 1.23 | 0.54 | 0.46 |
| pct005 | MES | 0.50 | 0.18 | 1.16 | 0.56 | 0.51 |
| pct005 | MNQ | 0.56 | 0.20 | 1.32 | 0.60 | 0.56 |
| pct005 | pooled | 0.53 | 0.20 | 1.25 | 0.59 | 0.54 |
| pct02 | MES | 0.47 | 0.13 | 1.13 | 0.52 | 0.48 |
| pct02 | MNQ | 0.53 | 0.17 | 1.29 | 0.57 | 0.54 |
| pct02 | pooled | 0.51 | 0.15 | 1.23 | 0.55 | 0.51 |
| nano | MES | 0.33 | 0.04 | 1.11 | 0.45 | 0.36 |
| nano | MNQ | 0.49 | 0.18 | 1.31 | 0.58 | 0.51 |
| nano | pooled | 0.43 | 0.12 | 1.23 | 0.53 | 0.45 |
| gross | MES | 0.51 | 0.20 | 1.17 | 0.57 | 0.52 |
| gross | MNQ | 0.56 | 0.22 | 1.32 | 0.61 | 0.57 |
| gross | pooled | 0.54 | 0.21 | 1.26 | 0.60 | 0.55 |

Holding the market (Sharpe): ES: p1 0.85, p2 0.59, p3 0.96; NQ: p1 1.10, p2 0.53, p3 0.96

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| MES | 33 | 11 | 6 | 50 |
| MNQ | 34 | 11 | 6 | 51 |

## Dollars per 1 contract (real cost; exit-date calendar)
- MES real: {"trades": 50, "total": 1681, "per_year": 129, "avg_trade": 33.6, "win_rate": 0.48, "worst_month": -156, "worst_drop": 288, "longest_losing_streak": 7, "without_best_1pct": 1230, "buys": "24 trades 562", "sells": "26 trades 1119", "hold_median_h": 5.9, "hold_max_h": 5.9}
  - per year: {"2013": -21, "2014": 58, "2015": -211, "2016": 12, "2017": -41, "2018": 330, "2019": 35, "2020": 756, "2021": -46, "2022": 231, "2023": -131, "2024": 528, "2025": 182}
  - per period: {"p1": 878, "p2": 134, "p3": 670, "p23": 804, "all": 1681}
- MES 2x cost: {"trades": 50, "total": 1494, "per_year": 114, "avg_trade": 29.9, "win_rate": 0.48, "worst_month": -160, "worst_drop": 322, "longest_losing_streak": 7, "without_best_1pct": 1046, "buys": "24 trades 472", "sells": "26 trades 1021", "hold_median_h": 5.9, "hold_max_h": 5.9}
- MES bad fills +2 ticks/side: {"trades": 50, "total": 1431, "per_year": 109, "avg_trade": 28.6, "win_rate": 0.48, "worst_month": -161, "worst_drop": 342, "longest_losing_streak": 7, "without_best_1pct": 985, "buys": "24 trades 442", "sells": "26 trades 989", "hold_median_h": 5.9, "hold_max_h": 5.9}
- MES nano view (NNQ/NES; GC for gold): {"trades": 50, "total": 137, "per_year": 10, "avg_trade": 2.7, "win_rate": 0.46, "worst_month": -16, "worst_drop": 36, "longest_losing_streak": 7, "without_best_1pct": 92, "buys": "24 trades 41", "sells": "26 trades 96", "hold_median_h": 5.9, "hold_max_h": 5.9}
- MNQ real: {"trades": 51, "total": 3150, "per_year": 241, "avg_trade": 61.8, "win_rate": 0.569, "worst_month": -244, "worst_drop": 644, "longest_losing_streak": 4, "without_best_1pct": 2466, "buys": "23 trades 1201", "sells": "28 trades 1949", "hold_median_h": 5.9, "hold_max_h": 5.9}
  - per year: {"2012": 10, "2013": -32, "2014": 53, "2015": -143, "2016": -2, "2017": -88, "2018": 557, "2019": 105, "2020": 1149, "2021": 8, "2022": 575, "2023": -365, "2024": 763, "2025": 563}
  - per period: {"p1": 1585, "p2": 255, "p3": 1310, "p23": 1564, "all": 3150}
- MNQ 2x cost: {"trades": 51, "total": 3036, "per_year": 232, "avg_trade": 59.5, "win_rate": 0.549, "worst_month": -246, "worst_drop": 657, "longest_losing_streak": 4, "without_best_1pct": 2354, "buys": "23 trades 1149", "sells": "28 trades 1886", "hold_median_h": 5.9, "hold_max_h": 5.9}
- MNQ bad fills +2 ticks/side: {"trades": 51, "total": 3048, "per_year": 233, "avg_trade": 59.8, "win_rate": 0.549, "worst_month": -246, "worst_drop": 656, "longest_losing_streak": 4, "without_best_1pct": 2366, "buys": "23 trades 1155", "sells": "28 trades 1893", "hold_median_h": 5.9, "hold_max_h": 5.9}
- MNQ nano view (NNQ/NES; GC for gold): {"trades": 51, "total": 303, "per_year": 23, "avg_trade": 6.0, "win_rate": 0.549, "worst_month": -25, "worst_drop": 66, "longest_losing_streak": 4, "without_best_1pct": 235, "buys": "23 trades 115", "sells": "28 trades 189", "hold_median_h": 5.9, "hold_max_h": 5.9}

## Version counts (pooled)
{"p1": 10, "p2": 11, "p3": 8, "all3": 4}

## Baseline: the pick's rule on ordinary (non-OPEX) Fridays
| leg | trades | mean_net_pct | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|---|
| MES | 464 | -0.09 | -0.96 | -0.59 | 0.12 | -0.37 | -0.72 |
| MNQ | 476 | -0.13 | -1.23 | -0.62 | 0.65 | -0.25 | -0.84 |