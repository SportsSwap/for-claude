# asx_super - ASX IBS dip + super-inflow 2nd contract: RESULTS (R8-T1, 2026-12-24)

**Status: DEAD at the first screen** (p1 robust score 0.29 < 0.30; no rescue filters). Best by the robust score: `W=W3|E=Esma|S=S0|Q=Q2` (own p1 Sharpe 0.38, averaged with its stop-flip and size-flip neighbours). Main version W3|Epdh|S0|Q2: p1 0.24.
All 24 versions positive in p1 (24), p2 24, p3 23, but small: the plain ASX IBS port (Q1 rows) has p1 Sharpe 0.10-0.27 at the SPI cost of 2.24 points a round trip.

Data: Dukascopy AUSIDXAUD minutes Jan 2013 - 31 Dec 2025, decision at 16:25 Sydney (close of the 16:24 bar), range 09:50-16:24. Thin days skipped (< 80% of the window or no 16:2x bar):

| year | sessions kept | skipped (< 80% or no 16:2x bar) |
|---|---|---|
| 2013 | 194 | 58 |
| 2014 | 183 | 67 |
| 2015 | 103 | 124 |
| 2016 | 180 | 73 |
| 2017 | 170 | 81 |
| 2018 | 230 | 22 |
| 2019 | 250 | 3 |
| 2020 | 252 | 3 |
| 2021 | 249 | 5 |
| 2022 | 246 | 4 |
| 2023 | 246 | 5 |
| 2024 | 249 | 4 |
| 2025 | 251 | 2 |

## All 24 versions (real cost, SPI AP 2.24 pts)

| version | robust_p1 | p1_sh | p2_sh | p3_sh | all_sh | p1_tr | p2_tr | p3_tr | avg_net_pts |
|---|---|---|---|---|---|---|---|---|---|
| W=W1|E=Epdh|S=S0|Q=Q1 | 0.19 | 0.17 | 0.44 | 1.02 | 0.27 | 212 | 88 | 46 | 6.45 |
| W=W1|E=Epdh|S=S0|Q=Q2 | 0.24 | 0.28 | 0.37 | 0.61 | 0.33 | 212 | 88 | 46 | 8.16 |
| W=W1|E=Epdh|S=S1|Q=Q1 | 0.18 | 0.12 | 0.66 | 1.38 | 0.33 | 234 | 94 | 50 | 6.87 |
| W=W1|E=Epdh|S=S1|Q=Q2 | 0.22 | 0.26 | 0.59 | 1.05 | 0.40 | 234 | 94 | 50 | 9.24 |
| W=W1|E=Esma|S=S0|Q=Q1 | 0.24 | 0.27 | 0.78 | 0.11 | 0.34 | 251 | 94 | 55 | 5.92 |
| W=W1|E=Esma|S=S0|Q=Q2 | 0.28 | 0.36 | 0.93 | -0.09 | 0.41 | 251 | 94 | 55 | 7.82 |
| W=W1|E=Esma|S=S1|Q=Q1 | 0.19 | 0.10 | 0.96 | 0.21 | 0.26 | 270 | 98 | 59 | 4.31 |
| W=W1|E=Esma|S=S1|Q=Q2 | 0.22 | 0.20 | 1.05 | 0.03 | 0.32 | 270 | 98 | 59 | 5.87 |
| W=W2|E=Epdh|S=S0|Q=Q1 | 0.15 | 0.17 | 0.44 | 1.02 | 0.27 | 212 | 88 | 46 | 6.45 |
| W=W2|E=Epdh|S=S0|Q=Q2 | 0.16 | 0.15 | 0.64 | 0.92 | 0.31 | 212 | 88 | 46 | 9.04 |
| W=W2|E=Epdh|S=S1|Q=Q1 | 0.15 | 0.12 | 0.66 | 1.38 | 0.33 | 234 | 94 | 50 | 6.87 |
| W=W2|E=Epdh|S=S1|Q=Q2 | 0.15 | 0.16 | 0.84 | 1.51 | 0.42 | 234 | 94 | 50 | 10.87 |
| W=W2|E=Esma|S=S0|Q=Q1 | 0.23 | 0.27 | 0.78 | 0.11 | 0.34 | 251 | 94 | 55 | 5.92 |
| W=W2|E=Esma|S=S0|Q=Q2 | 0.26 | 0.31 | 1.19 | 0.10 | 0.43 | 251 | 94 | 55 | 9.34 |
| W=W2|E=Esma|S=S1|Q=Q1 | 0.18 | 0.10 | 0.96 | 0.21 | 0.26 | 270 | 98 | 59 | 4.31 |
| W=W2|E=Esma|S=S1|Q=Q2 | 0.20 | 0.18 | 1.20 | 0.54 | 0.39 | 270 | 98 | 59 | 8.04 |
| W=W3|E=Epdh|S=S0|Q=Q1 | 0.18 | 0.17 | 0.44 | 1.02 | 0.27 | 212 | 88 | 46 | 6.45 |
| W=W3|E=Epdh|S=S0|Q=Q2 | 0.21 | 0.24 | 0.64 | 0.92 | 0.37 | 212 | 88 | 46 | 11.15 |
| W=W3|E=Epdh|S=S1|Q=Q1 | 0.17 | 0.12 | 0.66 | 1.38 | 0.33 | 234 | 94 | 50 | 6.87 |
| W=W3|E=Epdh|S=S1|Q=Q2 | 0.19 | 0.22 | 0.87 | 1.35 | 0.45 | 234 | 94 | 50 | 12.03 |
| W=W3|E=Esma|S=S0|Q=Q1 | 0.25 | 0.27 | 0.78 | 0.11 | 0.34 | 251 | 94 | 55 | 5.92 |
| W=W3|E=Esma|S=S0|Q=Q2 | 0.29 | 0.38 | 1.18 | 0.10 | 0.48 | 251 | 94 | 55 | 10.61 |
| W=W3|E=Esma|S=S1|Q=Q1 | 0.19 | 0.10 | 0.96 | 0.21 | 0.26 | 270 | 98 | 59 | 4.31 |
| W=W3|E=Esma|S=S1|Q=Q2 | 0.23 | 0.21 | 1.19 | 0.28 | 0.38 | 270 | 98 | 59 | 7.97 |

## The robust-best version in detail (for the record)

| period | trades | Sharpe real | TradingView way | 0.005% | 0.02% | 2x cost | bad fills | avg net pts | win |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 251 | 0.38 | 0.38 | 0.48 | 0.44 | 0.27 | 0.17 | 8.05 | 0.69 |
| p2 | 94 | 1.18 | 1.18 | 1.30 | 1.23 | 1.04 | 0.92 | 22.44 | 0.65 |
| p3 | 55 | 0.10 | 0.10 | 0.21 | 0.13 | -0.03 | -0.13 | 2.08 | 0.62 |
| all | 400 | 0.48 | 0.48 | 0.59 | 0.53 | 0.36 | 0.27 | 10.61 | 0.67 |

| leg | contract | cur | trades | per year | avg a trade | worst month | worst drop | losing streak | without best 1% | total | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ASX | 1 SPI AP (A$) (real cost) | A$ | 400 | 8,113 | 265 | -39,529 | 66,279 | 6 | 68,796 | 106,111 | 67% |
| ASX | 1 SPI AP (A$) (2x cost) | A$ | 400 | 5,852 | 191 | -39,753 | 76,135 | 6 | 39,564 | 76,543 | 65% |
| ASX | 1 SPI AP (A$) (bad fills) | A$ | 400 | 4,076 | 133 | -39,929 | 83,879 | 6 | 16,596 | 53,311 | 64% |
| ASX | 1 mini SPI (A$) (mini SPI 3.2 pts) | A$ | 400 | 1,429 | 47 | -7,925 | 14,101 | 6 | 11,254 | 18,688 | 66% |

## Inside vs outside the inflow window W (per contract)

| period | inside W trades | inside avg pts (1 contract) | outside W trades | outside avg pts |
|---|---|---|---|---|
| p1 | 86 | 10.54 | 165 | 1.26 |
| p2 | 30 | 30.84 | 64 | 4.05 |
| p3 | 12 | 3.73 | 43 | 0.57 |
| all | 128 | 14.66 | 272 | 1.81 |

June / July (seasonal note, not traded): month 6: 40 trades, avg 14.8 pts; month 7: 39 trades, avg 24.6 pts.

Buy-and-hold ASX (day-session closes) Sharpe: p1 0.45, p2 0.33, p3 0.49, all 0.42.

## Per year (real cost)

| year | unit Sharpe | ASX trades | ASX A$ |
|---|---|---|---|
| 2013 | 0.14 | 26 | 1,272.00 |
| 2014 | 1.90 | 24 | 16,860.23 |
| 2015 | -0.72 | 12 | -11,230.32 |
| 2016 | -0.39 | 25 | 4,395.62 |
| 2017 | 1.59 | 25 | 8,263.58 |
| 2018 | -0.94 | 36 | -15,465.63 |
| 2019 | 0.42 | 35 | 6,347.50 |
| 2020 | 0.36 | 33 | 4,056.48 |
| 2021 | 4.00 | 43 | 47,560.25 |
| 2022 | 1.23 | 39 | 26,402.83 |
| 2023 | -0.38 | 28 | -3,389.45 |
| 2024 | 0.23 | 33 | 3,271.70 |
| 2025 | 1.14 | 41 | 17,765.75 |

No luck tests, dollars detail or Pine script: the idea did not pass the first screen (COMMON_RULES). Its 24 versions still count in the SWING family's day-shift test and in TRIALS.csv.
