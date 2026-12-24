# Idea 20 gold settlement-window momentum

TradingView-way fills: this rule has no targets or limits, so the TradingView-way result is the same as the strict result (same numbers).

positive versions (real cost): {"p1": 1, "p2": 0, "p3": 1, "all3": 0, "of": 3}

| name | robust | GOLD_p1 | GOLD_p2 | GOLD_p3 | GOLD_all | GOLD_n_p1 | GOLD_n_p2 | GOLD_n_p3 |
|---|---|---|---|---|---|---|---|---|
| 20:c=0.0 | -1.13 | -2.05 | -2.05 | -0.78 | -1.91 | 2165 | 722 | 364 |
| 20:c=1.0 | -0.61 | -0.21 | -0.36 | 0.21 | -0.18 | 570 | 211 | 123 |
| 20:c=1.5 | 0.10 | 0.41 | -0.79 | -0.01 | 0.12 | 303 | 114 | 59 |

p1 pick: 20:c=1.5

- 20:c=0.0: 3251 trades, mean gross 0.0046% vs cost 0.0208% a trade; gross Sharpe all 0.55
- 20:c=1.0: 904 trades, mean gross 0.0171% vs cost 0.0205% a trade; gross Sharpe all 0.93
- 20:c=1.5: 476 trades, mean gross 0.0237% vs cost 0.0205% a trade; gross Sharpe all 0.85

## pick 20:c=1.5

## Sharpe by cost variant (daily, zeros included)
| variant | leg | p1 | p2 | p3 | p23 | all |
|---|---|---|---|---|---|---|
| real | MGC | 0.41 | -0.79 | -0.01 | -0.45 | 0.12 |
| x2 | MGC | -0.42 | -1.52 | -0.33 | -1.00 | -0.62 |
| bad | MGC | -0.61 | -1.68 | -0.40 | -1.13 | -0.79 |
| pct005 | MGC | 1.06 | -0.27 | 0.15 | -0.09 | 0.67 |
| pct02 | MGC | 0.55 | -0.93 | -0.32 | -0.66 | 0.13 |
| nano | MGC | 0.65 | -0.58 | 0.09 | -0.29 | 0.33 |
| gross | MGC | 1.22 | -0.04 | 0.31 | 0.11 | 0.85 |

Holding the market (Sharpe): GOLD: p1 0.09, p2 0.89, p3 2.26

## Trades per period
| leg | p1 | p2 | p3 | all |
|---|---|---|---|---|
| MGC | 303 | 114 | 59 | 476 |

## Dollars per 1 contract (real cost; exit-date calendar)
- MGC real: {"trades": 476, "total": 185, "per_year": 14, "avg_trade": 0.4, "win_rate": 0.464, "worst_month": -133, "worst_drop": 882, "longest_losing_streak": 13, "without_best_1pct": -479, "buys": "248 trades -736", "sells": "228 trades 920", "hold_median_h": 0.5, "hold_max_h": 0.5}
  - per year: {"2013": 177, "2014": 33, "2015": -54, "2016": 54, "2017": 11, "2018": 98, "2019": -16, "2020": 309, "2021": -163, "2022": -70, "2023": -254, "2024": -29, "2025": 88}
  - per period: {"p1": 497, "p2": -347, "p3": 35, "p23": -313, "all": 185}
- MGC 2x cost: {"trades": 476, "total": -1357, "per_year": -104, "avg_trade": -2.9, "win_rate": 0.408, "worst_month": -153, "worst_drop": 1779, "longest_losing_streak": 13, "without_best_1pct": -2005, "buys": "248 trades -1539", "sells": "228 trades 182", "hold_median_h": 0.5, "hold_max_h": 0.5}
- MGC bad fills +2 ticks/side: {"trades": 476, "total": -1719, "per_year": -131, "avg_trade": -3.6, "win_rate": 0.391, "worst_month": -157, "worst_drop": 2124, "longest_losing_streak": 13, "without_best_1pct": -2363, "buys": "248 trades -1728", "sells": "228 trades 8", "hold_median_h": 0.5, "hold_max_h": 0.5}
- MGC nano view (NNQ/NES; GC for gold): {"trades": 476, "total": 6322, "per_year": 483, "avg_trade": 13.3, "win_rate": 0.487, "worst_month": -1278, "worst_drop": 7085, "longest_losing_streak": 13, "without_best_1pct": -363, "buys": "248 trades -5024", "sells": "228 trades 11346", "hold_median_h": 0.5, "hold_max_h": 0.5}

- per-year Sharpe (real): {"2012": 0.0, "2013": 1.12, "2014": 0.32, "2015": -0.55, "2016": 0.5, "2017": 0.08, "2018": 0.64, "2019": -0.04, "2020": 1.27, "2021": -1.24, "2022": -0.59, "2023": -1.46, "2024": -0.14, "2025": 0.13}