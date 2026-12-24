# Idea 16 gold and SPI legs (report only; MES pick unchanged: A:T=0.0,H=15,short=off,stop=None)

TradingView-way fills: this rule has no targets or limits, so the TradingView-way result is the same as the strict result (same numbers).

## MGC (gold)
- FOMC events in range 103; skipped (no full entry session / no bar) per year: {}
- positive versions (real cost): {"p1": 28, "p2": 4, "p3": 10, "all3": 3, "of": 30}

### Pick on MGC

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | MGC | 0.25 | -0.19 | 0.15 | -0.07 | 0.15 |
| x2 | MGC | 0.24 | -0.20 | 0.15 | -0.08 | 0.14 |
| bad | MGC | 0.24 | -0.20 | 0.15 | -0.08 | 0.14 |
| pct005 | MGC | 0.26 | -0.18 | 0.16 | -0.06 | 0.16 |
| pct02 | MGC | 0.26 | -0.19 | 0.15 | -0.07 | 0.16 |
| nano | MGC | 0.26 | -0.18 | 0.16 | -0.07 | 0.16 |
| gross | MGC | 0.27 | -0.18 | 0.16 | -0.06 | 0.17 |

Holding the market (Sharpe): GOLD: p1 0.09, p2 0.89, p3 2.26

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| MGC | 34 | 14 | 2 | 50 |

## Dollars per 1 contract (real cost; exit-date calendar)
- MGC real: {"trades": 50, "total": 1706, "per_year": 130, "avg_trade": 34.1, "win_rate": 0.62, "worst_month": -1260, "worst_drop": 3468, "longest_losing_streak": 2, "without_best_1pct": -149, "buys": "50 trades 1706", "sells": "0 trades 0", "hold_median_h": 504.0, "hold_max_h": 552.0}
  - per year: {"2013": -2173, "2014": 1236, "2015": -657, "2016": 460, "2017": 233, "2018": 544, "2019": 925, "2020": 1003, "2021": 103, "2022": -956, "2023": -2123, "2024": 2752, "2025": 359}
  - per period: {"p1": 1674, "p2": 365, "p3": -332, "p23": 32, "all": 1706}
- MGC 2x cost: {"trades": 50, "total": 1544, "per_year": 118, "avg_trade": 30.9, "win_rate": 0.6, "worst_month": -1263, "worst_drop": 3497, "longest_losing_streak": 2, "without_best_1pct": -308, "buys": "50 trades 1544", "sells": "0 trades 0", "hold_median_h": 504.0, "hold_max_h": 552.0}
- MGC bad fills +2 ticks/side: {"trades": 50, "total": 1506, "per_year": 115, "avg_trade": 30.1, "win_rate": 0.6, "worst_month": -1264, "worst_drop": 3504, "longest_losing_streak": 2, "without_best_1pct": -345, "buys": "50 trades 1506", "sells": "0 trades 0", "hold_median_h": 504.0, "hold_max_h": 552.0}
- MGC nano view (NNQ/NES; GC for gold): {"trades": 50, "total": 17530, "per_year": 1341, "avg_trade": 350.6, "win_rate": 0.62, "worst_month": -12593, "worst_drop": 34597, "longest_losing_streak": 2, "without_best_1pct": -1027, "buys": "50 trades 17530", "sells": "0 trades 0", "hold_median_h": 504.0, "hold_max_h": 552.0}

- per-year Sharpe (real): {"2012": 0.0, "2013": -1.51, "2014": 1.78, "2015": -0.67, "2016": 0.38, "2017": 1.37, "2018": 0.84, "2019": 1.09, "2020": 0.49, "2021": 0.19, "2022": -0.89, "2023": -1.29, "2024": 1.15, "2025": 0.25}

## SPI AP (ASX 200)
- FOMC events in range 103; skipped (no full entry session / no bar) per year: {"2013": 1, "2014": 1, "2015": 5, "2016": 3, "2017": 2, "2018": 1, "2022": 2}
- positive versions (real cost): {"p1": 28, "p2": 24, "p3": 0, "all3": 0, "of": 30}

### Pick on SPI AP

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | SPI AP | 0.66 | 0.54 | -0.62 | 0.09 | 0.46 |
| x2 | SPI AP | 0.64 | 0.52 | -0.63 | 0.08 | 0.44 |
| bad | SPI AP | 0.62 | 0.50 | -0.64 | 0.06 | 0.42 |
| pct005 | SPI AP | 0.68 | 0.56 | -0.62 | 0.11 | 0.48 |
| pct02 | SPI AP | 0.67 | 0.55 | -0.62 | 0.10 | 0.47 |
| nano | SPI AP | 0.65 | 0.53 | -0.63 | 0.09 | 0.45 |
| gross | SPI AP | 0.68 | 0.57 | -0.62 | 0.11 | 0.48 |

Holding the market (Sharpe): ASX: p1 0.41, p2 0.33, p3 0.46

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| SPI AP | 28 | 13 | 3 | 44 |

## Dollars per 1 contract (real cost; exit-date calendar)
- SPI AP real: {"trades": 44, "total": 46483, "per_year": 3578, "avg_trade": 1056.4, "win_rate": 0.636, "worst_month": -12632, "worst_drop": 13595, "longest_losing_streak": 2, "without_best_1pct": 36480, "buys": "44 trades 46483", "sells": "0 trades 0", "hold_median_h": 480.0, "hold_max_h": 624.0}
  - per year: {"2013": 5882, "2014": 6776, "2015": 10584, "2016": 1316, "2017": -1187, "2018": -1829, "2019": 14564, "2020": 2378, "2021": 5333, "2022": -1266, "2023": 8028, "2024": 8536, "2025": -12632}
  - per period: {"p1": 43816, "p2": 15210, "p3": -12543, "p23": 2667, "all": 46483}
- SPI AP 2x cost: {"trades": 44, "total": 44019, "per_year": 3388, "avg_trade": 1000.4, "win_rate": 0.636, "worst_month": -12688, "worst_drop": 13819, "longest_losing_streak": 2, "without_best_1pct": 34072, "buys": "44 trades 44019", "sells": "0 trades 0", "hold_median_h": 480.0, "hold_max_h": 624.0}
- SPI AP bad fills +2 ticks/side: {"trades": 44, "total": 42083, "per_year": 3239, "avg_trade": 956.4, "win_rate": 0.614, "worst_month": -12732, "worst_drop": 13995, "longest_losing_streak": 3, "without_best_1pct": 32180, "buys": "44 trades 42083", "sells": "0 trades 0", "hold_median_h": 480.0, "hold_max_h": 624.0}
- SPI AP nano view (NNQ/NES; GC for gold): {"trades": 44, "total": 9085, "per_year": 699, "avg_trade": 206.5, "win_rate": 0.636, "worst_month": -2531, "worst_drop": 2738, "longest_losing_streak": 2, "without_best_1pct": 7090, "buys": "44 trades 9085", "sells": "0 trades 0", "hold_median_h": 480.0, "hold_max_h": 624.0}

- per-year Sharpe (real): {"2013": 1.9, "2014": 0.29, "2015": 2.75, "2016": 0.15, "2017": -0.1, "2018": -0.04, "2019": 1.25, "2020": 0.35, "2021": 1.27, "2022": -0.07, "2023": 0.91, "2024": 0.67, "2025": -0.94}
