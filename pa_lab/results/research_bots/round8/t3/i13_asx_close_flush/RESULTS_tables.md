# Idea 13 - ASX closing-auction flush, one night (R8-T3, run 2026-12-24)

24 declared versions + 3 every-day baselines (report only). Main cost SPI AP 2.24 pts (+ MES 0.75 pts x beta when hedged). Time exits only: strict, touch and TradingView-way fills are identical here.

XVI gate: ^AXVI used; ^VIX fallback on 0 days (no ^AXVI close in the 7 days before).

## Days used (the session up to 16:25 must be >= 80% full, a next ASX day, a 250-day beta)

| year | ASX days (^AXJO) | usable | skipped |
|---|---|---|---|
| 2013 | 250 | 12 | 238 |
| 2014 | 252 | 181 | 71 |
| 2015 | 254 | 104 | 150 |
| 2016 | 253 | 161 | 92 |
| 2017 | 251 | 22 | 229 |
| 2018 | 253 | 141 | 112 |
| 2019 | 252 | 250 | 2 |
| 2020 | 255 | 252 | 3 |
| 2021 | 254 | 248 | 6 |
| 2022 | 251 | 242 | 9 |
| 2023 | 252 | 244 | 8 |
| 2024 | 254 | 249 | 5 |
| 2025 | 253 | 251 | 2 |

## All versions (AP real cost)

| name | n_p1 | n_p2 | n_p3 | sh_p1 | sh_p2 | sh_p3 | sh_all | bp_p1 | bp_p2 | bp_p3 | robust |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D4 IBS<0.15|X10:15|hedge off|gate off | 166 | 69 | 32 | -0.63 | 0.48 | 1.36 | -0.31 | -20.81 | 9.50 | 14.23 | -0.62 |
| D4 IBS<0.15|X10:15|hedge off|gate XVI | 36 | 12 | 8 | -0.71 | -0.44 | 0.98 | -0.56 | -73.44 | -35.81 | 28.31 | -0.67 |
| D4 IBS<0.15|X10:15|hedge on|gate off | 147 | 69 | 32 | -0.58 | 0.19 | -0.55 | -0.38 | -7.99 | 2.10 | -3.83 | -0.58 |
| D4 IBS<0.15|X10:15|hedge on|gate XVI | 31 | 12 | 8 | -0.81 | -0.41 | -0.05 | -0.66 | -36.78 | -15.87 | -1.01 | -0.72 |
| D4 IBS<0.15|X12:00|hedge off|gate off | 166 | 69 | 32 | -0.59 | 0.85 | 1.55 | -0.21 | -19.93 | 16.98 | 16.60 | -0.48 |
| D4 IBS<0.15|X12:00|hedge off|gate XVI | 36 | 12 | 8 | -0.63 | -0.13 | 1.72 | -0.40 | -63.92 | -10.26 | 49.74 | -0.56 |
| D4 IBS<0.15|X12:00|hedge on|gate off | 146 | 69 | 32 | -0.37 | 0.82 | -0.45 | -0.09 | -6.35 | 10.21 | -3.55 | -0.41 |
| D4 IBS<0.15|X12:00|hedge on|gate XVI | 31 | 12 | 8 | -0.72 | 0.13 | 0.52 | -0.44 | -37.07 | 5.58 | 10.78 | -0.56 |
| D4 IBS<0.15|X16:25|hedge off|gate off | 166 | 69 | 32 | -0.24 | 0.80 | 2.34 | 0.02 | -10.05 | 15.32 | 25.57 | -0.24 |
| D4 IBS<0.15|X16:25|hedge off|gate XVI | 36 | 12 | 8 | -0.23 | -0.08 | 1.99 | -0.10 | -29.11 | -5.18 | 62.77 | -0.24 |
| D4 IBS<0.15|X16:25|hedge on|gate off | 151 | 69 | 32 | 0.04 | 0.62 | 0.58 | 0.14 | 1.26 | 7.56 | 4.45 | -0.10 |
| D4 IBS<0.15|X16:25|hedge on|gate XVI | 31 | 12 | 8 | -0.02 | 0.30 | 1.13 | 0.05 | -1.91 | 10.47 | 20.69 | -0.18 |
| D4 IBS<0.25|X10:15|hedge off|gate off | 275 | 115 | 56 | -0.58 | 0.25 | 0.17 | -0.34 | -12.65 | 3.47 | 2.70 | -0.54 |
| D4 IBS<0.25|X10:15|hedge off|gate XVI | 59 | 20 | 11 | -0.57 | 0.15 | -0.51 | -0.43 | -37.91 | 8.18 | -35.71 | -0.63 |
| D4 IBS<0.25|X10:15|hedge on|gate off | 240 | 115 | 56 | -0.52 | -0.48 | -0.89 | -0.54 | -5.16 | -4.04 | -5.45 | -0.55 |
| D4 IBS<0.25|X10:15|hedge on|gate XVI | 48 | 20 | 11 | -0.80 | -0.20 | -1.01 | -0.68 | -24.96 | -4.88 | -19.05 | -0.70 |
| D4 IBS<0.25|X12:00|hedge off|gate off | 275 | 115 | 56 | -0.41 | 0.60 | 0.74 | -0.12 | -9.27 | 8.84 | 9.05 | -0.42 |
| D4 IBS<0.25|X12:00|hedge off|gate XVI | 59 | 20 | 11 | -0.49 | 0.48 | 0.05 | -0.25 | -32.25 | 25.13 | 2.17 | -0.50 |
| D4 IBS<0.25|X12:00|hedge on|gate off | 239 | 115 | 56 | -0.26 | 0.10 | -0.25 | -0.17 | -3.09 | 0.98 | -1.74 | -0.38 |
| D4 IBS<0.25|X12:00|hedge on|gate XVI | 48 | 20 | 11 | -0.81 | 0.41 | 0.14 | -0.45 | -27.93 | 10.83 | 2.58 | -0.51 |
| D4 IBS<0.25|X16:25|hedge off|gate off | 275 | 115 | 56 | -0.17 | 0.52 | 0.90 | 0.04 | -4.63 | 8.08 | 12.61 | -0.17 |
| D4 IBS<0.25|X16:25|hedge off|gate XVI | 59 | 20 | 11 | -0.09 | 0.70 | 0.24 | 0.06 | -7.76 | 35.08 | 13.69 | -0.19 |
| D4 IBS<0.25|X16:25|hedge on|gate off | 249 | 115 | 56 | 0.09 | 0.06 | 0.27 | 0.09 | 1.79 | 0.58 | 1.94 | -0.05 |
| D4 IBS<0.25|X16:25|hedge on|gate XVI | 49 | 20 | 11 | 0.03 | 0.75 | 1.07 | 0.17 | 2.29 | 21.81 | 17.97 | -0.16 |
| BASE every day 16:25 -> next 10:15 | 1309 | 691 | 357 | -0.35 | -0.58 | -0.38 | -0.41 | -2.45 | -2.62 | -1.78 |  |
| BASE every day 16:25 -> next 12:00 | 1309 | 691 | 357 | -0.29 | -0.29 | 0.03 | -0.25 | -2.11 | -1.42 | 0.11 |  |
| BASE every day 16:25 -> next 16:25 | 1309 | 691 | 357 | -0.21 | -0.37 | -0.12 | -0.23 | -1.84 | -2.01 | -0.58 |  |

Positive versions: p1 3/24, p2 18/24, p3 17/24, all three 3/24.

Hedged vs unhedged (mean Sharpe over the 12 versions each):

| hedge | mean p1 | mean p2 | mean p3 | mean all |
|---|---|---|---|---|
| off | -0.45 | 0.35 | 0.96 | -0.22 |
| on | -0.39 | 0.19 | 0.04 | -0.25 |

## The p1 pick: D4 IBS<0.25|X16:25|hedge on|gate off

Robust p1 -0.05; own p1 Sharpe 0.09 (first screen 0.3: FAILS - dead).

| run | sh_p1 | sh_p2 | sh_p3 | sh_all | n_p1 | n_p2 | n_p3 | bp_p1 | bp_p2 | bp_p3 |
|---|---|---|---|---|---|---|---|---|---|---|
| AP (main) | 0.09 | 0.06 | 0.27 | 0.09 | 249 | 115 | 56 | 1.79 | 0.58 | 1.94 |
| mini SPI | 0.01 | -0.07 | 0.11 | 0.00 | 249 | 115 | 56 | 0.19 | -0.75 | 0.81 |
| 0.005% | 0.31 | 0.35 | 0.59 | 0.33 | 249 | 115 | 56 | 6.12 | 3.60 | 4.27 |
| 0.02% | 0.16 | 0.06 | 0.18 | 0.14 | 249 | 115 | 56 | 3.12 | 0.60 | 1.27 |
| 2x AP cost | -0.18 | -0.33 | -0.19 | -0.21 | 249 | 115 | 56 | -3.54 | -3.44 | -1.39 |
| bad fills | -0.36 | -0.59 | -0.52 | -0.40 | 249 | 115 | 56 | -7.01 | -6.18 | -3.70 |
| gross | 0.36 | 0.44 | 0.73 | 0.39 | 249 | 115 | 56 | 7.12 | 4.60 | 5.27 |

Buy-and-hold ASX Sharpe: p1 0.40, p2 0.33, p3 0.46.

### Per year (AP)

| year | trades | sharpe | A$_AP | net_bp |
|---|---|---|---|---|
| 2013 | 2 | 1.35 | 785.73 | 29.96 |
| 2014 | 37 | -1.53 | -9,047.27 | -17.92 |
| 2015 | 11 | 1.98 | 2,351.02 | 14.12 |
| 2016 | 22 | -1.00 | -3,989.84 | -13.31 |
| 2017 | 3 | -1.07 | -1,395.53 | -31.60 |
| 2018 | 39 | -1.71 | -9,767.14 | -16.51 |
| 2019 | 37 | -0.10 | -1,236.16 | -1.04 |
| 2020 | 55 | 0.78 | 11,407.14 | 20.99 |
| 2021 | 56 | 2.01 | 15,201.54 | 15.64 |
| 2022 | 42 | 1.53 | 12,341.85 | 16.97 |
| 2023 | 32 | -1.75 | -13,388.16 | -22.82 |
| 2024 | 42 | 0.82 | 5,409.15 | 6.08 |
| 2025 | 42 | -0.45 | -3,580.95 | -3.10 |

### Dollars on 1 contract

| measure | SPI AP (A$25/pt, 2.24 pts) | mini SPI (A$5/pt, 3.2 pts) |
|---|---|---|
| trades | 420.00 | 420.00 |
| A$_per_year | 391.91 | -76.80 |
| A$_per_trade | 12.12 | -2.38 |
| win_rate | 0.49 | 0.48 |
| worst_month | -6,086.61 | -1,250.92 |
| worst_drop | 37,244.24 | 8,197.65 |
| losing_streak | 8.00 | 8.00 |
| A$_total | 5,091.38 | -997.72 |
| A$_without_best_1pct | -23,398.46 | -6,676.49 |
| buys_n | 420.00 | 420.00 |
| buys_A$ | 5,091.38 | -997.72 |
| sells_n | 0.00 | 0.00 |
| sells_A$ | 0.00 | 0.00 |
| hold_min_median | 1,440.00 | 1,440.00 |

- Unhedged twin (D4 IBS<0.25|X16:25|hedge off|gate off): regressing its gross trade return on the ES return over the same night: slope 0.65, R2 0.46 (share of the variation that is just US beta); intercept 6.0 bp a trade (the ASX-only part before costs).

## Luck tests

- t-test on net AP return per trade: n 420, t 0.33, p 0.7408, Bonferroni x27 (this idea) p 1.000, x230 (all t3 versions) p 1.000.
- 10,000 trade-order reshuffles (A$ on 1 AP): real worst drop A$37,244; reshuffled median A$26,867, 95% A$40,803, worst A$62,355.
- Deflated Sharpe (counting 287,629 TRIALS.csv rows, sd of this idea's version Sharpes 0.26): 0.000 (luck bar Sharpe 1.20).

- Random walk: mean gross Sharpe 0.10 over 162 version-seeds; share > 0.5: 13.6%.

## Verdict

**FAILED**: Sharpe 0.09 < 0.5; luck test p > 0.05
