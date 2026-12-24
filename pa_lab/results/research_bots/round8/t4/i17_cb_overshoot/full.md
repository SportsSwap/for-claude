# Idea 17 gold FOMC leg, RBA leg and the pooled book

TradingView-way fills: this rule has no targets or limits, so the TradingView-way result is the same as the strict result (same numbers).

## gold leg (MGC)
- events: 79; not in the day table 0; window too thin / bars missing 0; skipped per year {}
- positive versions (real cost): {"p1": 0, "p2": 4, "p3": 2, "all3": 0, "of": 8}
- p1 pick: G:E=30,c=0.5,X=next03:00 (robust -0.52; p1 trades 41)

| name | robust | GOLD_p1 | GOLD_p2 | GOLD_p3 | GOLD_all | GOLD_n_p1 | GOLD_n_p2 | GOLD_n_p3 |
|---|---|---|---|---|---|---|---|---|
| G:E=30,c=0.0,X=17:00 | -0.59 | -0.58 | 0.40 | 0.73 | -0.13 | 45 | 23 | 11 |
| G:E=30,c=0.0,X=next03:00 | -0.54 | -0.40 | 1.01 | -0.31 | -0.02 | 45 | 23 | 11 |
| G:E=30,c=0.5,X=17:00 | -0.57 | -0.59 | 0.10 | 0.85 | -0.21 | 41 | 20 | 10 |
| G:E=30,c=0.5,X=next03:00 | -0.52 | -0.38 | 0.80 | -0.22 | -0.07 | 41 | 20 | 10 |
| G:E=60,c=0.0,X=17:00 | -0.74 | -0.82 | -0.40 | -1.97 | -0.87 | 45 | 23 | 11 |
| G:E=60,c=0.0,X=next03:00 | -0.68 | -0.81 | -0.67 | -1.18 | -0.81 | 45 | 23 | 11 |
| G:E=60,c=0.5,X=17:00 | -0.72 | -0.76 | -0.51 | -1.86 | -0.86 | 43 | 21 | 10 |
| G:E=60,c=0.5,X=next03:00 | -0.66 | -0.71 | -0.75 | -1.01 | -0.75 | 43 | 21 | 10 |

### gold pick G:E=30,c=0.5,X=next03:00

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | MGC | -0.38 | 0.80 | -0.22 | 0.40 | -0.07 |
| x2 | MGC | -0.44 | 0.74 | -0.25 | 0.35 | -0.13 |
| bad | MGC | -0.45 | 0.72 | -0.25 | 0.34 | -0.14 |
| pct005 | MGC | -0.33 | 0.84 | -0.20 | 0.43 | -0.03 |
| pct02 | MGC | -0.37 | 0.78 | -0.24 | 0.38 | -0.08 |
| nano | MGC | -0.36 | 0.81 | -0.21 | 0.41 | -0.06 |
| gross | MGC | -0.32 | 0.86 | -0.19 | 0.45 | -0.02 |

Holding the market (Sharpe): GOLD: p1 0.09, p2 0.89, p3 2.26

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| MGC | 41 | 20 | 10 | 71 |

## Dollars per 1 contract (real cost; exit-date calendar)
- MGC real: {"trades": 71, "total": -228, "per_year": -17, "avg_trade": -3.2, "win_rate": 0.338, "worst_month": -451, "worst_drop": 997, "longest_losing_streak": 7, "without_best_1pct": -608, "buys": "31 trades 291", "sells": "40 trades -519", "hold_median_h": 11.6, "hold_max_h": 12.5}
  - per year: {"2013": -87, "2014": 18, "2015": -118, "2016": -212, "2017": -104, "2018": -15, "2019": 167, "2020": 240, "2021": -768, "2022": 274, "2023": 475, "2024": 440, "2025": -536}
  - per period: {"p1": -771, "p2": 932, "p3": -389, "p23": 543, "all": -228}
- MGC 2x cost: {"trades": 71, "total": -458, "per_year": -35, "avg_trade": -6.5, "win_rate": 0.338, "worst_month": -454, "worst_drop": 1124, "longest_losing_streak": 7, "without_best_1pct": -835, "buys": "31 trades 190", "sells": "40 trades -648", "hold_median_h": 11.6, "hold_max_h": 12.5}
- MGC bad fills +2 ticks/side: {"trades": 71, "total": -512, "per_year": -39, "avg_trade": -7.2, "win_rate": 0.338, "worst_month": -455, "worst_drop": 1153, "longest_losing_streak": 7, "without_best_1pct": -888, "buys": "31 trades 167", "sells": "40 trades -679", "hold_median_h": 11.6, "hold_max_h": 12.5}
- MGC nano view (NNQ/NES; GC for gold): {"trades": 71, "total": -1613, "per_year": -123, "avg_trade": -22.7, "win_rate": 0.338, "worst_month": -4503, "worst_drop": 9607, "longest_losing_streak": 7, "without_best_1pct": -5420, "buys": "31 trades 3197", "sells": "40 trades -4810", "hold_median_h": 11.6, "hold_max_h": 12.5}

- per-year Sharpe (real): {"2012": 0.0, "2013": -0.32, "2014": 0.1, "2015": -0.97, "2016": -1.05, "2017": -1.43, "2018": -0.12, "2019": 0.5, "2020": 0.77, "2021": -2.48, "2022": 0.67, "2023": 1.14, "2024": 0.62, "2025": -0.89}
- per-year trades: {"2013": 4, "2014": 3, "2015": 4, "2016": 4, "2017": 2, "2018": 4, "2019": 8, "2020": 6, "2021": 7, "2022": 7, "2023": 7, "2024": 8, "2025": 7}

## rba leg (SPI AP)
- events: 137; not in the day table 7; window too thin / bars missing 6; skipped per year {"2013": 2, "2014": 1, "2015": 7, "2017": 2, "2018": 1}
- positive versions (real cost): {"p1": 0, "p2": 0, "p3": 6, "all3": 0, "of": 10}
- p1 pick: R:E=15,c=0.5,X=16:25 (robust -0.35; p1 trades 55)

| name | robust | ASX_p1 | ASX_p2 | ASX_p3 | ASX_all | ASX_n_p1 | ASX_n_p2 | ASX_n_p3 |
|---|---|---|---|---|---|---|---|---|
| R:E=15,c=0.0,X=16:25 | -0.41 | -0.30 | -0.33 | 1.62 | -0.11 | 80 | 29 | 12 |
| R:E=15,c=0.0,X=next10:15 | -0.40 | -0.25 | -0.40 | 0.97 | -0.16 | 80 | 29 | 12 |
| R:E=15,c=0.5,X=16:25 | -0.35 | -0.29 | -0.33 | 1.19 | -0.16 | 55 | 29 | 10 |
| R:E=15,c=0.5,X=next10:15 | -0.45 | -0.35 | -0.40 | 1.13 | -0.20 | 55 | 29 | 10 |
| R:E=30,c=0.0,X=16:25 | -0.56 | -0.80 | -0.10 | 0.23 | -0.54 | 82 | 29 | 12 |
| R:E=30,c=0.0,X=next10:15 | -0.66 | -0.70 | -0.38 | -0.41 | -0.59 | 82 | 29 | 12 |
| R:E=30,c=0.5,X=16:25 | -0.61 | -0.46 | -0.32 | 0.23 | -0.36 | 64 | 26 | 12 |
| R:E=30,c=0.5,X=next10:15 | -0.60 | -0.88 | -0.51 | -0.41 | -0.73 | 64 | 26 | 12 |
| P:X=16:25 | 0.00 | 0.00 | -0.46 | -0.39 | -0.24 | 0 | 4 | 12 |
| P:X=next10:15 | 0.00 | 0.00 | -0.88 | -0.76 | -0.38 | 0 | 4 | 12 |

### rba pick R:E=15,c=0.5,X=16:25

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | SPI AP | -0.29 | -0.33 | 1.19 | 0.14 | -0.16 |
| x2 | SPI AP | -0.65 | -0.80 | 0.91 | -0.30 | -0.54 |
| bad | SPI AP | -0.90 | -1.13 | 0.66 | -0.63 | -0.82 |
| pct005 | SPI AP | 0.03 | 0.09 | 1.39 | 0.50 | 0.18 |
| pct02 | SPI AP | -0.12 | -0.15 | 1.26 | 0.29 | 0.01 |
| nano | SPI AP | -0.45 | -0.53 | 1.08 | -0.05 | -0.32 |
| gross | SPI AP | 0.08 | 0.17 | 1.43 | 0.57 | 0.24 |

Holding the market (Sharpe): ASX: p1 0.41, p2 0.33, p3 0.46

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| SPI AP | 55 | 29 | 10 | 94 |

## Dollars per 1 contract (real cost; exit-date calendar)
- SPI AP real: {"trades": 94, "total": -1389, "per_year": -107, "avg_trade": -14.8, "win_rate": 0.394, "worst_month": -1063, "worst_drop": 4835, "longest_losing_streak": 11, "without_best_1pct": -2931, "buys": "44 trades -2524", "sells": "50 trades 1135", "hold_median_h": 1.7, "hold_max_h": 1.7}
  - per year: {"2013": 538, "2014": -703, "2015": -701, "2016": -586, "2017": -38, "2018": -432, "2019": -1363, "2020": 151, "2021": 1283, "2022": -1633, "2023": -214, "2024": 1603, "2025": 704}
  - per period: {"p1": -2431, "p2": -959, "p3": 2001, "p23": 1042, "all": -1389}
- SPI AP 2x cost: {"trades": 94, "total": -6653, "per_year": -512, "avg_trade": -70.8, "win_rate": 0.394, "worst_month": -1119, "worst_drop": 8755, "longest_losing_streak": 11, "without_best_1pct": -8139, "buys": "44 trades -4988", "sells": "50 trades -1665", "hold_median_h": 1.7, "hold_max_h": 1.7}
- SPI AP bad fills +2 ticks/side: {"trades": 94, "total": -10789, "per_year": -831, "avg_trade": -114.8, "win_rate": 0.372, "worst_month": -1163, "worst_drop": 12008, "longest_losing_streak": 11, "without_best_1pct": -12231, "buys": "44 trades -6924", "sells": "50 trades -3865", "hold_median_h": 1.7, "hold_max_h": 1.7}
- SPI AP nano view (NNQ/NES; GC for gold): {"trades": 94, "total": -729, "per_year": -56, "avg_trade": -7.8, "win_rate": 0.394, "worst_month": -217, "worst_drop": 1303, "longest_losing_streak": 11, "without_best_1pct": -1033, "buys": "44 trades -716", "sells": "50 trades -13", "hold_median_h": 1.7, "hold_max_h": 1.7}

- per-year Sharpe (real): {"2013": 0.8, "2014": -1.8, "2015": -0.9, "2016": -0.55, "2017": -0.07, "2018": -0.71, "2019": -1.84, "2020": 0.24, "2021": 0.61, "2022": -1.25, "2023": -0.25, "2024": 1.75, "2025": 0.56}
- per-year trades: {"2013": 4, "2014": 5, "2015": 4, "2016": 9, "2017": 7, "2018": 7, "2019": 6, "2020": 7, "2021": 9, "2022": 11, "2023": 11, "2024": 8, "2025": 6}

## Book: US leg (MES + MNQ, round-7 rule) + gold pick + RBA pick

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | MES | 0.80 | 0.95 | -0.47 | 0.69 | 0.71 |
| real | MNQ | 0.57 | 1.19 | -0.51 | 0.81 | 0.64 |
| real | MGC | -0.38 | 0.80 | -0.22 | 0.40 | -0.07 |
| real | SPI AP | -0.29 | -0.33 | 1.19 | 0.14 | -0.16 |
| real | pooled | 0.38 | 1.14 | -0.36 | 0.80 | 0.55 |
| x2 | MES | 0.75 | 0.93 | -0.49 | 0.67 | 0.67 |
| x2 | MNQ | 0.53 | 1.18 | -0.52 | 0.80 | 0.62 |
| x2 | MGC | -0.44 | 0.74 | -0.25 | 0.35 | -0.13 |
| x2 | SPI AP | -0.65 | -0.80 | 0.91 | -0.30 | -0.54 |
| x2 | pooled | 0.25 | 1.08 | -0.42 | 0.74 | 0.47 |
| bad | MES | 0.73 | 0.92 | -0.50 | 0.66 | 0.66 |
| bad | MNQ | 0.53 | 1.18 | -0.52 | 0.80 | 0.62 |
| bad | MGC | -0.45 | 0.72 | -0.25 | 0.34 | -0.14 |
| bad | SPI AP | -0.90 | -1.13 | 0.66 | -0.63 | -0.82 |
| bad | pooled | 0.19 | 1.05 | -0.45 | 0.71 | 0.42 |
| pct005 | MES | 0.85 | 0.97 | -0.46 | 0.71 | 0.74 |
| pct005 | MNQ | 0.60 | 1.19 | -0.51 | 0.81 | 0.65 |
| pct005 | MGC | -0.33 | 0.84 | -0.20 | 0.43 | -0.03 |
| pct005 | SPI AP | 0.03 | 0.09 | 1.39 | 0.50 | 0.18 |
| pct005 | pooled | 0.49 | 1.19 | -0.32 | 0.84 | 0.62 |
| pct02 | MES | 0.82 | 0.95 | -0.48 | 0.68 | 0.71 |
| pct02 | MNQ | 0.57 | 1.18 | -0.53 | 0.79 | 0.63 |
| pct02 | MGC | -0.37 | 0.78 | -0.24 | 0.38 | -0.08 |
| pct02 | SPI AP | -0.12 | -0.15 | 1.26 | 0.29 | 0.01 |
| pct02 | pooled | 0.42 | 1.14 | -0.37 | 0.79 | 0.57 |
| nano | MES | 0.71 | 0.91 | -0.51 | 0.65 | 0.64 |
| nano | MNQ | 0.53 | 1.18 | -0.52 | 0.80 | 0.62 |
| nano | MGC | -0.36 | 0.81 | -0.21 | 0.41 | -0.06 |
| nano | SPI AP | -0.45 | -0.53 | 1.08 | -0.05 | -0.32 |
| nano | pooled | 0.31 | 1.11 | -0.38 | 0.77 | 0.50 |
| gross | MES | 0.86 | 0.98 | -0.45 | 0.71 | 0.74 |
| gross | MNQ | 0.61 | 1.20 | -0.50 | 0.81 | 0.66 |
| gross | MGC | -0.32 | 0.86 | -0.19 | 0.45 | -0.02 |
| gross | SPI AP | 0.08 | 0.17 | 1.43 | 0.57 | 0.24 |
| gross | pooled | 0.51 | 1.20 | -0.30 | 0.86 | 0.64 |

Holding the market (Sharpe): ES: p1 0.85, p2 0.59, p3 0.96; NQ: p1 1.10, p2 0.53, p3 0.96; GOLD: p1 0.09, p2 0.89, p3 2.26; ASX: p1 0.41, p2 0.33, p3 0.46

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| MES | 26 | 16 | 4 | 46 |
| MNQ | 32 | 17 | 5 | 54 |
| MGC | 41 | 20 | 10 | 71 |
| SPI AP | 55 | 29 | 10 | 94 |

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
- MGC real: {"trades": 71, "total": -228, "per_year": -17, "avg_trade": -3.2, "win_rate": 0.338, "worst_month": -451, "worst_drop": 997, "longest_losing_streak": 7, "without_best_1pct": -608, "buys": "31 trades 291", "sells": "40 trades -519", "hold_median_h": 11.6, "hold_max_h": 12.5}
  - per year: {"2013": -87, "2014": 18, "2015": -118, "2016": -212, "2017": -104, "2018": -15, "2019": 167, "2020": 240, "2021": -768, "2022": 274, "2023": 475, "2024": 440, "2025": -536}
  - per period: {"p1": -771, "p2": 932, "p3": -389, "p23": 543, "all": -228}
- MGC 2x cost: {"trades": 71, "total": -458, "per_year": -35, "avg_trade": -6.5, "win_rate": 0.338, "worst_month": -454, "worst_drop": 1124, "longest_losing_streak": 7, "without_best_1pct": -835, "buys": "31 trades 190", "sells": "40 trades -648", "hold_median_h": 11.6, "hold_max_h": 12.5}
- MGC bad fills +2 ticks/side: {"trades": 71, "total": -512, "per_year": -39, "avg_trade": -7.2, "win_rate": 0.338, "worst_month": -455, "worst_drop": 1153, "longest_losing_streak": 7, "without_best_1pct": -888, "buys": "31 trades 167", "sells": "40 trades -679", "hold_median_h": 11.6, "hold_max_h": 12.5}
- MGC nano view (NNQ/NES; GC for gold): {"trades": 71, "total": -1613, "per_year": -123, "avg_trade": -22.7, "win_rate": 0.338, "worst_month": -4503, "worst_drop": 9607, "longest_losing_streak": 7, "without_best_1pct": -5420, "buys": "31 trades 3197", "sells": "40 trades -4810", "hold_median_h": 11.6, "hold_max_h": 12.5}
- SPI AP real: {"trades": 94, "total": -1389, "per_year": -107, "avg_trade": -14.8, "win_rate": 0.394, "worst_month": -1063, "worst_drop": 4835, "longest_losing_streak": 11, "without_best_1pct": -2931, "buys": "44 trades -2524", "sells": "50 trades 1135", "hold_median_h": 1.7, "hold_max_h": 1.7}
  - per year: {"2013": 538, "2014": -703, "2015": -701, "2016": -586, "2017": -38, "2018": -432, "2019": -1363, "2020": 151, "2021": 1283, "2022": -1633, "2023": -214, "2024": 1603, "2025": 704}
  - per period: {"p1": -2431, "p2": -959, "p3": 2001, "p23": 1042, "all": -1389}
- SPI AP 2x cost: {"trades": 94, "total": -6653, "per_year": -512, "avg_trade": -70.8, "win_rate": 0.394, "worst_month": -1119, "worst_drop": 8755, "longest_losing_streak": 11, "without_best_1pct": -8139, "buys": "44 trades -4988", "sells": "50 trades -1665", "hold_median_h": 1.7, "hold_max_h": 1.7}
- SPI AP bad fills +2 ticks/side: {"trades": 94, "total": -10789, "per_year": -831, "avg_trade": -114.8, "win_rate": 0.372, "worst_month": -1163, "worst_drop": 12008, "longest_losing_streak": 11, "without_best_1pct": -12231, "buys": "44 trades -6924", "sells": "50 trades -3865", "hold_median_h": 1.7, "hold_max_h": 1.7}
- SPI AP nano view (NNQ/NES; GC for gold): {"trades": 94, "total": -729, "per_year": -56, "avg_trade": -7.8, "win_rate": 0.394, "worst_month": -217, "worst_drop": 1303, "longest_losing_streak": 11, "without_best_1pct": -1033, "buys": "44 trades -716", "sells": "50 trades -13", "hold_median_h": 1.7, "hold_max_h": 1.7}

- book per-year Sharpe (real): {"2012": 0.0, "2013": 0.77, "2014": -0.61, "2015": 0.19, "2016": 0.16, "2017": -0.71, "2018": 0.79, "2019": 0.67, "2020": 1.67, "2021": -0.53, "2022": 0.83, "2023": 2.21, "2024": -0.41, "2025": -0.37}
- book trades per period: {"p1": 154, "p2": 82, "p3": 29, "all": 265}

