# Idea 19 gold calendar sweep

TradingView-way fills: this rule has no targets or limits, so the TradingView-way result is the same as the strict result (same numbers).

positive versions (real cost): {"p1": 2, "p2": 12, "p3": 6, "all3": 0, "of": 12}

| name | robust | GOLD_p1 | GOLD_p2 | GOLD_p3 | GOLD_all | GOLD_pct02_p2 | GOLD_pct02_p3 | GOLD_n_p1 | GOLD_n_p2 | GOLD_n_p3 |
|---|---|---|---|---|---|---|---|---|---|---|
| 19a:hold=last2,clock=close | -0.80 | -0.75 | 0.58 | 0.43 | -0.37 | 0.57 | 0.41 | 106 | 34 | 17 |
| 19a:hold=last2,clock=settle | -0.84 | -0.84 | 0.66 | 0.13 | -0.46 | 0.65 | 0.11 | 106 | 34 | 17 |
| 19a:hold=last3,clock=close | -0.69 | -0.82 | 0.25 | 0.17 | -0.49 | 0.24 | 0.15 | 106 | 34 | 17 |
| 19a:hold=last3,clock=settle | -0.72 | -0.93 | 0.26 | 0.34 | -0.53 | 0.25 | 0.33 | 106 | 34 | 17 |
| 19a:hold=last2+first1,clock=close | -0.46 | -0.26 | 1.38 | 1.35 | 0.25 | 1.37 | 1.33 | 106 | 34 | 16 |
| 19a:hold=last2+first1,clock=settle | -0.49 | -0.29 | 1.03 | 1.15 | 0.14 | 1.02 | 1.13 | 106 | 34 | 16 |
| 19b:start=-2,fest=all | 0.04 | 0.24 | 0.62 | -0.56 | 0.13 | 0.61 | -0.56 | 35 | 12 | 6 |
| 19b:start=-2,fest=asian | -0.06 | -0.17 | 0.39 | -0.26 | -0.07 | 0.38 | -0.26 | 26 | 9 | 4 |
| 19b:start=-1,fest=all | 0.01 | 0.05 | 0.52 | -0.64 | -0.02 | 0.51 | -0.64 | 35 | 12 | 6 |
| 19b:start=-1,fest=asian | -0.12 | -0.25 | 0.38 | -0.33 | -0.13 | 0.38 | -0.34 | 26 | 9 | 4 |
| 19c:months=all | -0.26 | -0.25 | 0.28 | -0.60 | -0.20 | 0.28 | -0.62 | 106 | 34 | 17 |
| 19c:months=active | -0.26 | -0.26 | 0.52 | -1.48 | -0.24 | 0.51 | -1.49 | 53 | 17 | 8 |

## 19a pick 19a:hold=last2+first1,clock=close

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | MGC | -0.26 | 1.38 | 1.35 | 1.36 | 0.25 |
| x2 | MGC | -0.31 | 1.34 | 1.33 | 1.33 | 0.21 |
| bad | MGC | -0.32 | 1.33 | 1.32 | 1.32 | 0.20 |
| pct005 | MGC | -0.22 | 1.41 | 1.36 | 1.38 | 0.29 |
| pct02 | MGC | -0.25 | 1.37 | 1.33 | 1.35 | 0.26 |
| nano | MGC | -0.24 | 1.39 | 1.35 | 1.37 | 0.27 |
| gross | MGC | -0.21 | 1.42 | 1.37 | 1.39 | 0.30 |

Holding the market (Sharpe): GOLD: p1 0.09, p2 0.89, p3 2.26

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| MGC | 106 | 34 | 16 | 156 |

## Dollars per 1 contract (real cost; exit-date calendar)
- MGC real: {"trades": 156, "total": 6916, "per_year": 529, "avg_trade": 44.3, "win_rate": 0.513, "worst_month": -1054, "worst_drop": 3430, "longest_losing_streak": 8, "without_best_1pct": 4913, "buys": "156 trades 6916", "sells": "0 trades 0", "hold_median_h": 120.0, "hold_max_h": 144.0}
  - per year: {"2013": -1042, "2014": -485, "2015": -783, "2016": 510, "2017": -194, "2018": -188, "2019": -180, "2020": 406, "2021": 443, "2022": 898, "2023": 1045, "2024": 1640, "2025": 4844}
  - per period: {"p1": -1359, "p2": 3942, "p3": 4333, "p23": 8275, "all": 6916}
- MGC 2x cost: {"trades": 156, "total": 6410, "per_year": 490, "avg_trade": 41.1, "win_rate": 0.513, "worst_month": -1057, "worst_drop": 3706, "longest_losing_streak": 8, "without_best_1pct": 4414, "buys": "156 trades 6410", "sells": "0 trades 0", "hold_median_h": 120.0, "hold_max_h": 144.0}
- MGC bad fills +2 ticks/side: {"trades": 156, "total": 6292, "per_year": 481, "avg_trade": 40.3, "win_rate": 0.513, "worst_month": -1058, "worst_drop": 3772, "longest_losing_streak": 8, "without_best_1pct": 4297, "buys": "156 trades 6292", "sells": "0 trades 0", "hold_median_h": 120.0, "hold_max_h": 144.0}
- MGC nano view (NNQ/NES; GC for gold): {"trades": 156, "total": 70622, "per_year": 5401, "avg_trade": 452.7, "win_rate": 0.513, "worst_month": -10533, "worst_drop": 33526, "longest_losing_streak": 8, "without_best_1pct": 50578, "buys": "156 trades 70622", "sells": "0 trades 0", "hold_median_h": 120.0, "hold_max_h": 144.0}

- per-year Sharpe (real): {"2012": 1.87, "2013": -1.16, "2014": -0.46, "2015": -1.41, "2016": 1.05, "2017": -0.27, "2018": -0.53, "2019": -0.26, "2020": 0.36, "2021": 0.47, "2022": 0.85, "2023": 0.94, "2024": 1.6, "2025": 1.98}
- mean net % a trade: 0.120

## 19b pick 19b:start=-2,fest=all

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | MGC | 0.24 | 0.62 | -0.56 | -0.00 | 0.13 |
| x2 | MGC | 0.21 | 0.59 | -0.56 | -0.02 | 0.11 |
| bad | MGC | 0.20 | 0.59 | -0.57 | -0.02 | 0.10 |
| pct005 | MGC | 0.26 | 0.63 | -0.55 | 0.01 | 0.15 |
| pct02 | MGC | 0.24 | 0.61 | -0.56 | -0.01 | 0.13 |
| nano | MGC | 0.25 | 0.62 | -0.56 | 0.00 | 0.14 |
| gross | MGC | 0.27 | 0.64 | -0.55 | 0.01 | 0.15 |

Holding the market (Sharpe): GOLD: p1 0.09, p2 0.89, p3 2.26

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| MGC | 35 | 12 | 6 | 53 |

## Dollars per 1 contract (real cost; exit-date calendar)
- MGC real: {"trades": 53, "total": -1204, "per_year": -92, "avg_trade": -22.7, "win_rate": 0.509, "worst_month": -2294, "worst_drop": 3756, "longest_losing_streak": 4, "without_best_1pct": -1952, "buys": "53 trades -1204", "sells": "0 trades 0", "hold_median_h": 144.0, "hold_max_h": 168.0}
  - per year: {"2012": -15, "2013": 176, "2014": -95, "2015": -750, "2016": 1134, "2017": 413, "2018": -444, "2019": 416, "2020": 107, "2021": 171, "2022": 584, "2023": 353, "2024": -826, "2025": -2428}
  - per period: {"p1": 750, "p2": 922, "p3": -2875, "p23": -1953, "all": -1204}
- MGC 2x cost: {"trades": 53, "total": -1375, "per_year": -105, "avg_trade": -26.0, "win_rate": 0.509, "worst_month": -2297, "worst_drop": 3763, "longest_losing_streak": 4, "without_best_1pct": -2121, "buys": "53 trades -1375", "sells": "0 trades 0", "hold_median_h": 144.0, "hold_max_h": 168.0}
- MGC bad fills +2 ticks/side: {"trades": 53, "total": -1416, "per_year": -108, "avg_trade": -26.7, "win_rate": 0.491, "worst_month": -2298, "worst_drop": 3764, "longest_losing_streak": 4, "without_best_1pct": -2160, "buys": "53 trades -1416", "sells": "0 trades 0", "hold_median_h": 144.0, "hold_max_h": 168.0}
- MGC nano view (NNQ/NES; GC for gold): {"trades": 53, "total": -11539, "per_year": -882, "avg_trade": -217.7, "win_rate": 0.509, "worst_month": -22933, "worst_drop": 37546, "longest_losing_streak": 4, "without_best_1pct": -19036, "buys": "53 trades -11539", "sells": "0 trades 0", "hold_median_h": 144.0, "hold_max_h": 168.0}

- per-year Sharpe (real): {"2012": -0.53, "2013": 0.53, "2014": -0.16, "2015": -1.74, "2016": 3.11, "2017": 1.45, "2018": -1.16, "2019": 1.27, "2020": 0.28, "2021": 0.28, "2022": 1.13, "2023": 0.75, "2024": -1.04, "2025": -0.48}
- mean net % a trade: 0.122

## 19c pick 19c:months=all

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | MGC | -0.25 | 0.28 | -0.60 | -0.09 | -0.20 |
| x2 | MGC | -0.29 | 0.25 | -0.62 | -0.12 | -0.23 |
| bad | MGC | -0.30 | 0.24 | -0.62 | -0.12 | -0.24 |
| pct005 | MGC | -0.22 | 0.31 | -0.60 | -0.08 | -0.17 |
| pct02 | MGC | -0.25 | 0.28 | -0.62 | -0.10 | -0.20 |
| nano | MGC | -0.24 | 0.29 | -0.60 | -0.09 | -0.19 |
| gross | MGC | -0.21 | 0.31 | -0.59 | -0.07 | -0.17 |

Holding the market (Sharpe): GOLD: p1 0.09, p2 0.89, p3 2.26

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| MGC | 106 | 34 | 17 | 157 |

## Dollars per 1 contract (real cost; exit-date calendar)
- MGC real: {"trades": 157, "total": -2128, "per_year": -163, "avg_trade": -13.6, "win_rate": 0.465, "worst_month": -1832, "worst_drop": 7577, "longest_losing_streak": 5, "without_best_1pct": -6899, "buys": "0 trades 0", "sells": "157 trades -2128", "hold_median_h": 168.0, "hold_max_h": 240.0}
  - per year: {"2012": 383, "2013": 522, "2014": 575, "2015": 35, "2016": 878, "2017": -483, "2018": -440, "2019": -1435, "2020": -2059, "2021": -11, "2022": 315, "2023": -232, "2024": -914, "2025": 737}
  - per period: {"p1": -2074, "p2": 1317, "p3": -1370, "p23": -53, "all": -2128}
- MGC 2x cost: {"trades": 157, "total": -2636, "per_year": -202, "avg_trade": -16.8, "win_rate": 0.465, "worst_month": -1835, "worst_drop": 7930, "longest_losing_streak": 5, "without_best_1pct": -7401, "buys": "0 trades 0", "sells": "157 trades -2636", "hold_median_h": 168.0, "hold_max_h": 240.0}
- MGC bad fills +2 ticks/side: {"trades": 157, "total": -2756, "per_year": -211, "avg_trade": -17.6, "win_rate": 0.465, "worst_month": -1836, "worst_drop": 8013, "longest_losing_streak": 5, "without_best_1pct": -7519, "buys": "0 trades 0", "sells": "157 trades -2756", "hold_median_h": 168.0, "hold_max_h": 240.0}
- MGC nano view (NNQ/NES; GC for gold): {"trades": 157, "total": -19801, "per_year": -1514, "avg_trade": -126.1, "win_rate": 0.465, "worst_month": -18313, "worst_drop": 74747, "longest_losing_streak": 5, "without_best_1pct": -67535, "buys": "0 trades 0", "sells": "157 trades -19801", "hold_median_h": 168.0, "hold_max_h": 240.0}

- per-year Sharpe (real): {"2012": 3.93, "2013": 0.28, "2014": 0.59, "2015": -0.0, "2016": 0.97, "2017": -0.89, "2018": -0.81, "2019": -1.98, "2020": -1.38, "2021": -0.03, "2022": 0.26, "2023": -0.24, "2024": -0.46, "2025": 0.0}
- mean net % a trade: -0.126

Overlap: 19a pick and 19c pick share 0 held days (19a 468, 19c 785).