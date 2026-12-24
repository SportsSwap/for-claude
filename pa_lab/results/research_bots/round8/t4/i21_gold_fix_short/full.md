# Idea 21 short gold before the London fixes

TradingView-way fills: this rule has no targets or limits, so the TradingView-way result is the same as the strict result (same numbers).

positive versions (real cost): {"p1": 0, "p2": 0, "p3": 4, "all3": 0, "of": 6}

| name | robust | GOLD_p1 | GOLD_p2 | GOLD_p3 | GOLD_all | GOLD_n_p1 | GOLD_n_p2 | GOLD_n_p3 |
|---|---|---|---|---|---|---|---|---|
| 21:win=AM,exit=start | -1.61 | -1.96 | -2.58 | -1.18 | -1.99 | 2277 | 731 | 366 |
| 21:win=AM,exit=+5 | -1.44 | -1.19 | -2.91 | -0.57 | -1.46 | 2277 | 731 | 366 |
| 21:win=both,exit=start | -1.41 | -1.67 | -2.55 | 0.46 | -1.62 | 4552 | 1462 | 732 |
| 21:win=both,exit=+5 | -1.18 | -1.16 | -2.15 | 1.15 | -1.10 | 4552 | 1462 | 732 |
| 21:win=PM,exit=start | -1.06 | -0.84 | -1.64 | 1.10 | -0.79 | 2275 | 731 | 366 |
| 21:win=PM,exit=+5 | -0.90 | -0.69 | -1.09 | 1.51 | -0.51 | 2275 | 731 | 366 |

## Before / after the 20 Mar 2015 ICE auction (gross basis points a trade)
| name | pre_sharpe_real | post_sharpe_real | pre_gross_bp | post_gross_bp | pre_trades | post_trades | pre_win | post_win |
|---|---|---|---|---|---|---|---|---|
| 21:win=AM,exit=start | -0.929 | -2.272 | 1.667 | 0.440 | 591 | 2783 | 0.563 | 0.513 |
| 21:win=AM,exit=+5 | 0.214 | -1.903 | 2.645 | 0.545 | 591 | 2783 | 0.574 | 0.509 |
| 21:win=both,exit=start | -1.656 | -1.607 | 1.088 | 0.721 | 1181 | 5565 | 0.523 | 0.504 |
| 21:win=both,exit=+5 | -0.938 | -1.142 | 1.520 | 0.967 | 1181 | 5565 | 0.533 | 0.510 |
| 21:win=PM,exit=start | -1.344 | -0.674 | 0.507 | 1.002 | 590 | 2782 | 0.483 | 0.495 |
| 21:win=PM,exit=+5 | -1.149 | -0.371 | 0.393 | 1.389 | 590 | 2782 | 0.493 | 0.511 |

p1 pick: 21:win=PM,exit=+5

## pick 21:win=PM,exit=+5

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | MGC | -0.69 | -1.09 | 1.51 | -0.17 | -0.51 |
| x2 | MGC | -2.10 | -2.09 | 0.95 | -1.01 | -1.74 |
| bad | MGC | -2.43 | -2.32 | 0.81 | -1.20 | -2.02 |
| pct005 | MGC | 0.43 | -0.38 | 1.81 | 0.39 | 0.42 |
| pct02 | MGC | -0.46 | -1.28 | 0.99 | -0.47 | -0.46 |
| nano | MGC | -0.28 | -0.80 | 1.68 | 0.08 | -0.16 |
| gross | MGC | 0.73 | -0.09 | 2.08 | 0.68 | 0.71 |

Holding the market (Sharpe): GOLD: p1 0.09, p2 0.89, p3 2.26

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| MGC | 2275 | 731 | 366 | 3372 |

## Dollars per 1 contract (real cost; exit-date calendar)
- MGC real: {"trades": 3372, "total": -1212, "per_year": -93, "avg_trade": -0.4, "win_rate": 0.469, "worst_month": -799, "worst_drop": 5703, "longest_losing_streak": 14, "without_best_1pct": -9557, "buys": "0 trades 0", "sells": "3372 trades -1212", "hold_median_h": 0.6, "hold_max_h": 0.6}
  - per year: {"2012": -220, "2013": -1182, "2014": -424, "2015": -367, "2016": -245, "2017": -490, "2018": -757, "2019": -576, "2020": 1040, "2021": -18, "2022": -1188, "2023": -542, "2024": 540, "2025": 3215}
  - per period: {"p1": -2679, "p2": -2473, "p3": 3940, "p23": 1467, "all": -1212}
- MGC 2x cost: {"trades": 3372, "total": -12138, "per_year": -928, "avg_trade": -3.6, "win_rate": 0.429, "worst_month": -873, "worst_drop": 15569, "longest_losing_streak": 17, "without_best_1pct": -20372, "buys": "0 trades 0", "sells": "3372 trades -12138", "hold_median_h": 0.6, "hold_max_h": 0.6}
- MGC bad fills +2 ticks/side: {"trades": 3372, "total": -14700, "per_year": -1124, "avg_trade": -4.4, "win_rate": 0.414, "worst_month": -891, "worst_drop": 17986, "longest_losing_streak": 17, "without_best_1pct": -22909, "buys": "0 trades 0", "sells": "3372 trades -14700", "hold_median_h": 0.6, "hold_max_h": 0.6}
- MGC nano view (NNQ/NES; GC for gold): {"trades": 3372, "total": 19574, "per_year": 1497, "avg_trade": 5.8, "win_rate": 0.483, "worst_month": -7769, "worst_drop": 36058, "longest_losing_streak": 14, "without_best_1pct": -64194, "buys": "0 trades 0", "sells": "3372 trades 19574", "hold_median_h": 0.6, "hold_max_h": 0.6}

- per-year Sharpe (real): {"2012": -7.62, "2013": -1.77, "2014": -0.86, "2015": -0.81, "2016": -0.47, "2017": -1.36, "2018": -2.55, "2019": -1.17, "2020": 0.75, "2021": -0.04, "2022": -1.49, "2023": -0.64, "2024": 0.49, "2025": 1.45}