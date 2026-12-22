# close_pressure_fade: RESULTS (R7-T1, 2026-12-22)

**Status: NEAR-MISS - failed Sharpe >= 0.5 p2, Sharpe >= 0.5 p3, profitable p2 and p3, 30 trades per period, works on the S&P, beats holding the index.** Pick (p1 robust score 0.47): `z=2.0|F=on|X=X3|sides=both`.
Versions: 36; positive at real cost (Nasdaq) p1 30, p2 25, p3 1, all three 1.

Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only (2026 never read). Real MNQ cost 1.12 points a round trip ($2/point); MES 0.75 points ($5/point). Sharpe from daily % pnl on all sessions of the period.

## Nasdaq (MNQ), per period

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | NNQ | touch fills | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 96 | 0.54 | 0.50 | 0.50 | 0.57 | 0.54 | 0.50 | 0.54 | 2,145.98 | 22.35 | 0.59 |
| p2 | 28 | 0.12 | 0.09 | 0.09 | 0.13 | 0.07 | 0.09 | 0.12 | 6.14 | 0.22 | 0.57 |
| p3 | 14 | -0.37 | -0.38 | -0.38 | -0.37 | -0.39 | -0.38 | -0.37 | -199.43 | -14.25 | 0.50 |
| all | 138 | 0.35 | 0.32 | 0.32 | 0.38 | 0.35 | 0.32 | 0.35 | 1,952.69 | 14.15 | 0.58 |

(2x cost = 2.24 points; bad fills = +2 ticks on every market/stop side; NNQ = 2.25 points a round trip; touch fills = limits/targets fill when price only touches the level.)

## S&P 500 (MES), the same version unchanged (S&P minutes start 23 May 2013)

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 103 | 0.59 | 0.52 | 0.50 | 0.65 | 0.61 | 741.50 | 7.20 | 0.65 |
| p2 | 28 | -0.14 | -0.22 | -0.24 | -0.09 | -0.16 | -20.00 | -0.71 | 0.57 |
| p3 | 16 | 0.13 | 0.10 | 0.09 | 0.15 | 0.11 | 106.75 | 6.67 | 0.69 |
| all | 147 | 0.44 | 0.38 | 0.35 | 0.49 | 0.45 | 828.25 | 5.63 | 0.64 |

## Dollars per 1 contract (whole window)

| contract | trades | $/year | avg $/trade | worst month | worst drop | losing streak | without best 1% | total | win |
|---|---|---|---|---|---|---|---|---|---|
| 1 MNQ (real cost) | 138 | 303 | 28 | -1,856 | 3,563 | 4 | 774 | 3,905 | 58% |
| 1 MNQ (2x cost) | 138 | 279 | 26 | -1,863 | 3,662 | 4 | 469 | 3,596 | 57% |
| 1 MNQ (bad fills) | 138 | 282 | 26 | -1,862 | 3,651 | 4 | 502 | 3,629 | 57% |
| 1 NNQ (2.25 pts) | 138 | 28 | 3 | -186 | 366 | 4 | 47 | 359 | 57% |
| 1 MES (real cost) | 147 | 320 | 28 | -1,005 | 1,696 | 4 | 1,806 | 4,141 | 64% |

## Buys vs sells (MNQ, real cost)

| side | trades | avg pts | net pts | $ 1 MNQ |
|---|---|---|---|---|
| buys | 81 | 5.4 | 438.3 | 876.6 |
| sells | 57 | 26.6 | 1,514.4 | 3,028.8 |

Hold time: average 27.8 hours, median 18.0, longest 90.0 (weekends and holidays included). Positions closed at the Feb-May 2013 data hole: 0.

## Per year (MNQ, real cost)

| year | trades | net pts | $ 1 contract | Sharpe |
|---|---|---|---|---|
| 2012 | 1 | -68.87 | -137.74 | 0.00 |
| 2013 | 6 | 38.28 | 76.56 | -0.58 |
| 2014 | 15 | -38.80 | -77.60 | -0.40 |
| 2015 | 9 | -226.58 | -453.16 | -1.18 |
| 2016 | 10 | 218.55 | 437.10 | 1.54 |
| 2017 | 7 | -63.09 | -126.18 | -0.69 |
| 2018 | 17 | 485.21 | 970.42 | 1.55 |
| 2019 | 10 | 226.80 | 453.60 | 1.26 |
| 2020 | 14 | 1,643.57 | 3,287.14 | 1.47 |
| 2021 | 9 | 82.42 | 164.84 | 0.12 |
| 2022 | 11 | -350.32 | -700.64 | -0.72 |
| 2023 | 7 | 241.16 | 482.32 | 0.66 |
| 2024 | 11 | 166.43 | 332.86 | 0.42 |
| 2025 | 11 | -402.07 | -804.14 | -0.47 |

Holding the Nasdaq (close to close) Sharpe: p1 1.13, p2 0.53, p3 0.96, all 0.95.

## Extra checks from the declaration

- Overlap with IBS days (IBS < 0.2 for buys, > 0.8 for sells): 90% of trades. On IBS days 1,750 points (124 trades); on the other days 203 points (14 trades).
- Before 2018: -141 points (48 trades); 2018 on: 2,093 points (90 trades).

## Luck tests

- (a) t-test on R per trade (138 trades): t 1.41, p 0.1615; Bonferroni x 286,807 TRIALS.csv rows: p 1.000; x 680 family versions: p 1.000.
- (b) trade-order Monte Carlo (10,000): worst drop in R real 2.9, median 3.6, 95th percentile 5.8, worst 9.0 (final 7.6 R).
- (c) day-shift placebo (614 shifts, family = 680 stage-2 versions of ideas 2-7): real whole-window Sharpe 0.35 vs placebo median -0.04 (95th 0.46); single p 0.094; family-wise p 1.000 (the family max has median 0.78).
- (d) deflated Sharpe (286,807 trials): 0.000 (needs >= 0.95; trial-adjusted bar 1.32 vs Sharpe 0.35).
- (e) random walk: the engine and every idea show no edge on synthetic random-walk minutes (tests/test_r7_t1_*.py; ../SYNTHETIC.md).

## Pass bar

- PASS: Sharpe >= 0.5 p1
- fail: Sharpe >= 0.5 p2
- fail: Sharpe >= 0.5 p3
- fail: profitable p2 and p3
- fail: 30 trades per period
- PASS: profitable at 0.02%
- fail: works on the S&P
- fail: beats holding the index
- fail: day-shift family-wise p <= 0.05
- fail: Bonferroni p <= 0.05
- fail: deflated Sharpe >= 0.95

