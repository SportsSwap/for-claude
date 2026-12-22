# weak_mornings: RESULTS (R7-T1, 2026-12-22)

**Status: NEAR-MISS - failed Sharpe >= 0.5 p2, profitable p2 and p3, beats holding the index.** Pick (p1 robust score 0.50): `n=2|C=on|X=X3`.
Versions: 18; positive at real cost (Nasdaq) p1 12, p2 12, p3 17, all three 8.

Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only (2026 never read). Real MNQ cost 1.12 points a round trip ($2/point); MES 0.75 points ($5/point). Sharpe from daily % pnl on all sessions of the period.

## Nasdaq (MNQ), per period

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | NNQ | touch fills | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 188 | 0.55 | 0.47 | 0.48 | 0.61 | 0.55 | 0.47 | 0.55 | 2,597.44 | 13.82 | 0.53 |
| p2 | 76 | -0.45 | -0.47 | -0.47 | -0.44 | -0.49 | -0.47 | -0.45 | -1,854.12 | -24.40 | 0.42 |
| p3 | 40 | 0.84 | 0.82 | 0.82 | 0.84 | 0.78 | 0.82 | 0.84 | 1,520.70 | 38.02 | 0.60 |
| all | 304 | 0.29 | 0.23 | 0.24 | 0.32 | 0.27 | 0.23 | 0.29 | 2,264.02 | 7.45 | 0.51 |

(2x cost = 2.24 points; bad fills = +2 ticks on every market/stop side; NNQ = 2.25 points a round trip; touch fills = limits/targets fill when price only touches the level.)

## S&P 500 (MES), the same version unchanged (S&P minutes start 23 May 2013)

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 220 | 0.18 | 0.07 | 0.03 | 0.28 | 0.22 | 381.00 | 1.73 | 0.59 |
| p2 | 58 | 0.54 | 0.48 | 0.45 | 0.58 | 0.53 | 327.50 | 5.65 | 0.43 |
| p3 | 30 | 0.86 | 0.81 | 0.79 | 0.89 | 0.83 | 299.50 | 9.98 | 0.57 |
| all | 308 | 0.31 | 0.21 | 0.18 | 0.38 | 0.33 | 1,008.00 | 3.27 | 0.56 |

## Dollars per 1 contract (whole window)

| contract | trades | $/year | avg $/trade | worst month | worst drop | losing streak | without best 1% | total | win |
|---|---|---|---|---|---|---|---|---|---|
| 1 MNQ (real cost) | 304 | 347 | 15 | -1,937 | 6,056 | 9 | -18 | 4,528 | 51% |
| 1 MNQ (2x cost) | 304 | 295 | 13 | -1,948 | 6,123 | 9 | -691 | 3,847 | 51% |
| 1 MNQ (bad fills) | 304 | 300 | 13 | -1,947 | 6,116 | 9 | -618 | 3,920 | 51% |
| 1 NNQ (2.25 pts) | 304 | 29 | 1 | -195 | 612 | 9 | -70 | 384 | 51% |
| 1 MES (real cost) | 308 | 386 | 16 | -716 | 1,971 | 6 | 1,754 | 5,040 | 56% |

## Buys vs sells (MNQ, real cost)

| side | trades | avg pts | net pts | $ 1 MNQ |
|---|---|---|---|---|
| buys | 304 | 7.4 | 2,264.0 | 4,528.0 |
| sells | 0 |  | 0.0 | 0.0 |

Hold time: average 35.3 hours, median 24.0, longest 120.0 (weekends and holidays included). Positions closed at the Feb-May 2013 data hole: 0.

## Per year (MNQ, real cost)

| year | trades | net pts | $ 1 contract | Sharpe |
|---|---|---|---|---|
| 2012 | 2 | 15.51 | 31.02 | 3.52 |
| 2013 | 16 | 58.33 | 116.66 | 0.82 |
| 2014 | 19 | -122.03 | -244.06 | -0.89 |
| 2015 | 30 | -420.85 | -841.70 | -1.33 |
| 2016 | 25 | 31.25 | 62.50 | 0.03 |
| 2017 | 21 | -2.27 | -4.54 | -0.41 |
| 2018 | 27 | 539.76 | 1,079.52 | 1.20 |
| 2019 | 18 | 797.34 | 1,594.68 | 2.17 |
| 2020 | 18 | 1,174.59 | 2,349.18 | 1.57 |
| 2021 | 18 | 677.84 | 1,355.68 | 0.92 |
| 2022 | 32 | -1,826.34 | -3,652.68 | -0.93 |
| 2023 | 16 | -320.92 | -641.84 | -0.24 |
| 2024 | 34 | 560.67 | 1,121.34 | 0.60 |
| 2025 | 28 | 1,101.14 | 2,202.28 | 0.80 |

Holding the Nasdaq (close to close) Sharpe: p1 1.13, p2 0.53, p3 0.96, all 0.95.

## Luck tests

- (a) t-test on R per trade (304 trades): t 0.26, p 0.7923; Bonferroni x 286,807 TRIALS.csv rows: p 1.000; x 680 family versions: p 1.000.
- (b) trade-order Monte Carlo (10,000): worst drop in R real 13.9, median 13.9, 95th percentile 21.5, worst 31.0 (final 3.9 R).
- (c) day-shift placebo (614 shifts, family = 680 stage-2 versions of ideas 2-7): real whole-window Sharpe 0.29 vs placebo median 0.21 (95th 0.64); single p 0.410; family-wise p 1.000 (the family max has median 0.78).
- (d) deflated Sharpe (286,807 trials): 0.000 (needs >= 0.95; trial-adjusted bar 1.32 vs Sharpe 0.29).
- (e) random walk: the engine and every idea show no edge on synthetic random-walk minutes (tests/test_r7_t1_*.py; ../SYNTHETIC.md).

## Pass bar

- PASS: Sharpe >= 0.5 p1
- fail: Sharpe >= 0.5 p2
- PASS: Sharpe >= 0.5 p3
- fail: profitable p2 and p3
- PASS: 30 trades per period
- PASS: profitable at 0.02%
- PASS: works on the S&P
- fail: beats holding the index
- fail: day-shift family-wise p <= 0.05
- fail: Bonferroni p <= 0.05
- fail: deflated Sharpe >= 0.95

