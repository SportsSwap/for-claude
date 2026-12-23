# Idea 16 pick A:T=0.0,H=15,short=off,stop=None (MES pick, MNQ unchanged)

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | MES | 0.67 | 0.91 | -0.03 | 0.52 | 0.60 |
| real | MNQ | 0.81 | 0.89 | -0.01 | 0.54 | 0.68 |
| real | pooled | 0.76 | 0.91 | -0.02 | 0.53 | 0.66 |
| x2 | MES | 0.65 | 0.90 | -0.03 | 0.51 | 0.59 |
| x2 | MNQ | 0.80 | 0.89 | -0.01 | 0.54 | 0.68 |
| x2 | pooled | 0.75 | 0.91 | -0.02 | 0.53 | 0.65 |
| bad | MES | 0.65 | 0.90 | -0.03 | 0.51 | 0.58 |
| bad | MNQ | 0.80 | 0.89 | -0.01 | 0.54 | 0.68 |
| bad | pooled | 0.75 | 0.90 | -0.02 | 0.53 | 0.64 |
| pct005 | MES | 0.69 | 0.92 | -0.03 | 0.52 | 0.61 |
| pct005 | MNQ | 0.82 | 0.89 | -0.01 | 0.54 | 0.69 |
| pct005 | pooled | 0.77 | 0.91 | -0.02 | 0.54 | 0.66 |
| pct02 | MES | 0.68 | 0.91 | -0.03 | 0.51 | 0.60 |
| pct02 | MNQ | 0.81 | 0.88 | -0.01 | 0.53 | 0.68 |
| pct02 | pooled | 0.77 | 0.91 | -0.02 | 0.53 | 0.66 |
| nano | MES | 0.64 | 0.90 | -0.03 | 0.51 | 0.58 |
| nano | MNQ | 0.80 | 0.89 | -0.01 | 0.54 | 0.68 |
| nano | pooled | 0.74 | 0.90 | -0.02 | 0.53 | 0.64 |
| gross | MES | 0.69 | 0.92 | -0.03 | 0.52 | 0.61 |
| gross | MNQ | 0.82 | 0.89 | -0.01 | 0.54 | 0.69 |
| gross | pooled | 0.78 | 0.92 | -0.02 | 0.54 | 0.67 |

Holding the market (Sharpe): ES: p1 0.85, p2 0.59, p3 0.96; NQ: p1 1.10, p2 0.53, p3 0.96

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| MES | 33 | 14 | 2 | 49 |
| MNQ | 33 | 14 | 2 | 49 |

## Dollars per 1 contract (real cost; exit-date calendar)
- MES real: {"trades": 49, "total": 9570, "per_year": 732, "avg_trade": 195.3, "win_rate": 0.673, "worst_month": -1611, "worst_drop": 1611, "longest_losing_streak": 3, "without_best_1pct": 7980, "buys": "49 trades 9570", "sells": "0 trades 0", "hold_median_h": 528.0, "hold_max_h": 552.0}
  - per year: {"2013": -335, "2014": 510, "2015": 289, "2016": 769, "2017": -368, "2018": 624, "2019": 1905, "2020": 1166, "2021": 616, "2022": 184, "2023": 1392, "2024": 3972, "2025": -1155}
  - per period: {"p1": 5176, "p2": 5242, "p3": -849, "p23": 4394, "all": 9570}
- MES 2x cost: {"trades": 49, "total": 9386, "per_year": 718, "avg_trade": 191.6, "win_rate": 0.673, "worst_month": -1615, "worst_drop": 1615, "longest_losing_streak": 3, "without_best_1pct": 7800, "buys": "49 trades 9386", "sells": "0 trades 0", "hold_median_h": 528.0, "hold_max_h": 552.0}
- MES bad fills +2 ticks/side: {"trades": 49, "total": 9325, "per_year": 713, "avg_trade": 190.3, "win_rate": 0.673, "worst_month": -1616, "worst_drop": 1616, "longest_losing_streak": 3, "without_best_1pct": 7740, "buys": "49 trades 9325", "sells": "0 trades 0", "hold_median_h": 528.0, "hold_max_h": 552.0}
- MES nano view (NNQ/NES; GC for gold): {"trades": 49, "total": 926, "per_year": 71, "avg_trade": 18.9, "win_rate": 0.673, "worst_month": -162, "worst_drop": 162, "longest_losing_streak": 3, "without_best_1pct": 768, "buys": "49 trades 926", "sells": "0 trades 0", "hold_median_h": 528.0, "hold_max_h": 552.0}
- MNQ real: {"trades": 49, "total": 16805, "per_year": 1285, "avg_trade": 343.0, "win_rate": 0.673, "worst_month": -3182, "worst_drop": 3182, "longest_losing_streak": 3, "without_best_1pct": 14013, "buys": "49 trades 16805", "sells": "0 trades 0", "hold_median_h": 528.0, "hold_max_h": 552.0}
  - per year: {"2013": -275, "2014": 754, "2015": 193, "2016": 565, "2017": -331, "2018": 731, "2019": 2301, "2020": 3525, "2021": 1110, "2022": -354, "2023": 3252, "2024": 6560, "2025": -1226}
  - per period: {"p1": 8572, "p2": 9800, "p3": -1567, "p23": 8233, "all": 16805}
- MNQ 2x cost: {"trades": 49, "total": 16695, "per_year": 1277, "avg_trade": 340.7, "win_rate": 0.673, "worst_month": -3184, "worst_drop": 3184, "longest_losing_streak": 3, "without_best_1pct": 13905, "buys": "49 trades 16695", "sells": "0 trades 0", "hold_median_h": 528.0, "hold_max_h": 552.0}
- MNQ bad fills +2 ticks/side: {"trades": 49, "total": 16707, "per_year": 1278, "avg_trade": 341.0, "win_rate": 0.673, "worst_month": -3184, "worst_drop": 3184, "longest_losing_streak": 3, "without_best_1pct": 13917, "buys": "49 trades 16707", "sells": "0 trades 0", "hold_median_h": 528.0, "hold_max_h": 552.0}
- MNQ nano view (NNQ/NES; GC for gold): {"trades": 49, "total": 1669, "per_year": 128, "avg_trade": 34.1, "win_rate": 0.673, "worst_month": -318, "worst_drop": 318, "longest_losing_streak": 3, "without_best_1pct": 1390, "buys": "49 trades 1669", "sells": "0 trades 0", "hold_median_h": 528.0, "hold_max_h": 552.0}

## Report-only: same pick, entered at the NEXT day's close
| leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|
| MES | 0.93 | 0.94 | -0.19 | 0.44 | 0.71 |
| MNQ | 1.03 | 0.89 | -0.11 | 0.48 | 0.78 |

## Version counts
{"p1": {"ES": 18, "NQ": 23}, "p2": {"ES": 28, "NQ": 30}, "p3": {"ES": 2, "NQ": 2}, "all3_ES": 2}

## Extras (MES unless stated)
|z| quintiles (net % per trade):
| q | n | absz_mean | net_pct_mean |
|---|---|---|---|
| 0 | 10 | 0.53 | 1.78 |
| 1 | 10 | 0.89 | 1.41 |
| 2 | 9 | 1.12 | 2.28 |
| 3 | 10 | 1.53 | 0.50 |
| 4 | 10 | 3.18 | 0.09 |

- longs: 49 trades, mean net 1.191% a trade
- shorts: 0 trades, mean net nan% a trade
- worst open drop inside a hold: -15.33% (median trade's worst -1.83%)
