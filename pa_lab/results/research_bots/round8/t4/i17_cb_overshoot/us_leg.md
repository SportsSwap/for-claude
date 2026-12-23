# Idea 17 US leg: round-7 FOMC press-conference reversal (fixed, re-run)

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | MES | 0.80 | 0.95 | -0.47 | 0.69 | 0.71 |
| real | MNQ | 0.57 | 1.19 | -0.51 | 0.81 | 0.64 |
| real | pooled | 0.70 | 1.12 | -0.55 | 0.79 | 0.69 |
| x2 | MES | 0.75 | 0.93 | -0.49 | 0.67 | 0.67 |
| x2 | MNQ | 0.53 | 1.18 | -0.52 | 0.80 | 0.62 |
| x2 | pooled | 0.66 | 1.10 | -0.56 | 0.77 | 0.66 |
| bad | MES | 0.73 | 0.92 | -0.50 | 0.66 | 0.66 |
| bad | MNQ | 0.53 | 1.18 | -0.52 | 0.80 | 0.62 |
| bad | pooled | 0.65 | 1.10 | -0.57 | 0.77 | 0.66 |
| pct005 | MES | 0.85 | 0.97 | -0.46 | 0.71 | 0.74 |
| pct005 | MNQ | 0.60 | 1.19 | -0.51 | 0.81 | 0.65 |
| pct005 | pooled | 0.74 | 1.13 | -0.55 | 0.79 | 0.71 |
| pct02 | MES | 0.82 | 0.95 | -0.48 | 0.68 | 0.71 |
| pct02 | MNQ | 0.57 | 1.18 | -0.53 | 0.79 | 0.63 |
| pct02 | pooled | 0.71 | 1.11 | -0.57 | 0.77 | 0.69 |
| nano | MES | 0.71 | 0.91 | -0.51 | 0.65 | 0.64 |
| nano | MNQ | 0.53 | 1.18 | -0.52 | 0.80 | 0.62 |
| nano | pooled | 0.64 | 1.10 | -0.57 | 0.76 | 0.65 |
| gross | MES | 0.86 | 0.98 | -0.45 | 0.71 | 0.74 |
| gross | MNQ | 0.61 | 1.20 | -0.50 | 0.81 | 0.66 |
| gross | pooled | 0.75 | 1.14 | -0.54 | 0.80 | 0.72 |

Holding the market (Sharpe): ES: p1 0.85, p2 0.59, p3 0.96; NQ: p1 1.10, p2 0.53, p3 0.96

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| MES | 26 | 16 | 4 | 46 |
| MNQ | 32 | 17 | 5 | 54 |

## Dollars per 1 contract (real cost; exit-date calendar)
- MES real: {"trades": 46, "total": 3222, "per_year": 246, "avg_trade": 70.0, "win_rate": 0.478, "worst_month": -272, "worst_drop": 753, "longest_losing_streak": 5, "without_best_1pct": 2279, "buys": "18 trades 875", "sells": "28 trades 2347", "hold_median_h": 19.5, "hold_max_h": 19.5}
  - per year: {"2013": 111, "2014": 11, "2015": 141, "2016": 153, "2017": 2, "2018": 279, "2019": 129, "2020": 808, "2021": 130, "2022": 834, "2023": 1137, "2024": -391, "2025": -122}
  - per period: {"p1": 1405, "p2": 2084, "p3": -268, "p23": 1817, "all": 3222}
- MES 2x cost: {"trades": 46, "total": 3049, "per_year": 233, "avg_trade": 66.3, "win_rate": 0.457, "worst_month": -276, "worst_drop": 768, "longest_losing_streak": 5, "without_best_1pct": 2111, "buys": "18 trades 808", "sells": "28 trades 2242", "hold_median_h": 19.5, "hold_max_h": 19.5}
- MES bad fills +2 ticks/side: {"trades": 46, "total": 2992, "per_year": 229, "avg_trade": 65.0, "win_rate": 0.457, "worst_month": -278, "worst_drop": 773, "longest_losing_streak": 5, "without_best_1pct": 2054, "buys": "18 trades 785", "sells": "28 trades 2207", "hold_median_h": 19.5, "hold_max_h": 19.5}
- MES nano view (NNQ/NES; GC for gold): {"trades": 46, "total": 293, "per_year": 22, "avg_trade": 6.4, "win_rate": 0.457, "worst_month": -28, "worst_drop": 78, "longest_losing_streak": 5, "without_best_1pct": 200, "buys": "18 trades 76", "sells": "28 trades 217", "hold_median_h": 19.5, "hold_max_h": 19.5}
- MNQ real: {"trades": 54, "total": 4773, "per_year": 365, "avg_trade": 88.4, "win_rate": 0.444, "worst_month": -478, "worst_drop": 1429, "longest_losing_streak": 7, "without_best_1pct": 3357, "buys": "22 trades 3030", "sells": "32 trades 1742", "hold_median_h": 18.9, "hold_max_h": 19.5}
  - per year: {"2013": 74, "2014": -106, "2015": 68, "2016": 144, "2017": -49, "2018": 296, "2019": 252, "2020": 949, "2021": 284, "2022": 1427, "2023": 2742, "2024": -1208, "2025": -100}
  - per period: {"p1": 1400, "p2": 4152, "p3": -779, "p23": 3372, "all": 4773}
- MNQ 2x cost: {"trades": 54, "total": 4652, "per_year": 356, "avg_trade": 86.1, "win_rate": 0.426, "worst_month": -480, "worst_drop": 1452, "longest_losing_streak": 7, "without_best_1pct": 3239, "buys": "22 trades 2981", "sells": "32 trades 1671", "hold_median_h": 18.9, "hold_max_h": 19.5}
- MNQ bad fills +2 ticks/side: {"trades": 54, "total": 4665, "per_year": 357, "avg_trade": 86.4, "win_rate": 0.426, "worst_month": -480, "worst_drop": 1449, "longest_losing_streak": 7, "without_best_1pct": 3251, "buys": "22 trades 2986", "sells": "32 trades 1678", "hold_median_h": 18.9, "hold_max_h": 19.5}
- MNQ nano view (NNQ/NES; GC for gold): {"trades": 54, "total": 465, "per_year": 36, "avg_trade": 8.6, "win_rate": 0.426, "worst_month": -48, "worst_drop": 145, "longest_losing_streak": 7, "without_best_1pct": 324, "buys": "22 trades 298", "sells": "32 trades 167", "hold_median_h": 18.9, "hold_max_h": 19.5}
