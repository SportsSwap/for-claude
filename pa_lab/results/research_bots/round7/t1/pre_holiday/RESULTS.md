# pre_holiday: RESULTS (R7-T1, 2026-12-22)

**Status: NEAR-MISS - failed Sharpe >= 0.5 p2, profitable p2 and p3, 30 trades per period, works on the S&P, beats holding the index.** Pick (p1 robust score 0.65): `X=X3|C=C1`.
Versions: 6; positive at real cost (Nasdaq, pooled) p1 6, p2 0, p3 3, all three 0.

Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only (2026 never read). Real MNQ cost 1.12 points a round trip ($2/point); MES 0.75 points ($5/point). Sharpe from daily % pnl on all sessions of the period.

Judged POOLED (equal-weight NQ + ES): Sharpe 0.59 / -1.05 / 1.04 (all 0.21); trades 145 / 56 / 26; at 0.02% all-window 0.21.

## Nasdaq (MNQ), per period

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | NNQ | touch fills | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 75 | 0.73 | 0.69 | 0.69 | 0.76 | 0.73 | 0.69 | 0.73 | 1,725.25 | 23.00 | 0.65 |
| p2 | 28 | -0.90 | -0.92 | -0.91 | -0.90 | -0.92 | -0.92 | -0.90 | -1,949.11 | -69.61 | 0.32 |
| p3 | 13 | 1.14 | 1.14 | 1.14 | 1.15 | 1.12 | 1.14 | 1.14 | 1,549.69 | 119.21 | 0.85 |
| all | 116 | 0.36 | 0.33 | 0.34 | 0.38 | 0.36 | 0.33 | 0.36 | 1,325.83 | 11.43 | 0.59 |

(2x cost = 2.24 points; bad fills = +2 ticks on every market/stop side; NNQ = 2.25 points a round trip; touch fills = limits/targets fill when price only touches the level.)

## S&P 500 (MES), the same version unchanged (S&P minutes start 23 May 2013)

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 70 | 0.34 | 0.25 | 0.23 | 0.40 | 0.36 | 194.00 | 2.77 | 0.56 |
| p2 | 28 | -1.16 | -1.19 | -1.20 | -1.13 | -1.16 | -630.25 | -22.51 | 0.32 |
| p3 | 13 | 0.84 | 0.80 | 0.79 | 0.85 | 0.82 | 228.25 | 17.56 | 0.85 |
| all | 111 | -0.03 | -0.10 | -0.12 | 0.02 | -0.02 | -208.00 | -1.87 | 0.53 |

## Dollars per 1 contract (whole window)

| contract | trades | $/year | avg $/trade | worst month | worst drop | losing streak | without best 1% | total | win |
|---|---|---|---|---|---|---|---|---|---|
| 1 MNQ (real cost) | 116 | 203 | 23 | -1,284 | 5,631 | 8 | 770 | 2,652 | 59% |
| 1 MNQ (2x cost) | 116 | 183 | 21 | -1,286 | 5,692 | 8 | 514 | 2,392 | 59% |
| 1 MNQ (bad fills) | 116 | 185 | 21 | -1,286 | 5,685 | 8 | 542 | 2,420 | 59% |
| 1 NNQ (2.25 pts) | 116 | 18 | 2 | -129 | 569 | 8 | 51 | 239 | 59% |
| 1 MES (real cost) | 111 | -80 | -9 | -622 | 3,869 | 6 | -1,899 | -1,040 | 53% |

## Buys vs sells (MNQ, real cost)

| side | trades | avg pts | net pts | $ 1 MNQ |
|---|---|---|---|---|
| buys | 116 | 11.4 | 1,325.8 | 2,651.7 |
| sells | 0 |  | 0.0 | 0.0 |

Hold time: average 113.2 hours, median 120.0, longest 144.0 (weekends and holidays included). Positions closed at the Feb-May 2013 data hole: 0.

## Per year (MNQ, real cost)

| year | trades | net pts | $ 1 contract | Sharpe |
|---|---|---|---|---|
| 2012 | 2 | 42.26 | 84.52 | -3.55 |
| 2013 | 7 | 42.41 | 84.82 | 2.01 |
| 2014 | 8 | 62.29 | 124.58 | 0.10 |
| 2015 | 8 | 159.04 | 318.08 | 1.72 |
| 2016 | 9 | 340.67 | 681.34 | 1.38 |
| 2017 | 8 | 171.79 | 343.58 | 0.77 |
| 2018 | 9 | -72.83 | -145.66 | 0.92 |
| 2019 | 9 | 11.42 | 22.84 | -0.89 |
| 2020 | 9 | 296.67 | 593.34 | 0.99 |
| 2021 | 8 | 896.29 | 1,792.58 | 0.90 |
| 2022 | 10 | -776.45 | -1,552.90 | -0.66 |
| 2023 | 10 | -1,086.45 | -2,172.90 | -1.87 |
| 2024 | 10 | 27.55 | 55.10 | -0.74 |
| 2025 | 9 | 1,211.17 | 2,422.34 | 2.26 |

Holding the Nasdaq (close to close) Sharpe: p1 1.13, p2 0.53, p3 0.96, all 0.95.

## Luck tests

- (a) t-test on R per trade (116 trades): t 1.49, p 0.1383; Bonferroni x 286,807 TRIALS.csv rows: p 1.000; x 680 family versions: p 1.000.
- (b) trade-order Monte Carlo (10,000): worst drop in R real 5.7, median 3.4, 95th percentile 5.5, worst 8.8 (final 8.0 R).
- (c) day-shift placebo (614 shifts, family = 680 stage-2 versions of ideas 2-7): real whole-window Sharpe 0.21 vs placebo median 0.25 (95th 0.71); single p 0.561; family-wise p 1.000 (the family max has median 0.78).
- (d) deflated Sharpe (286,807 trials): 0.000 (needs >= 0.95; trial-adjusted bar 1.32 vs Sharpe 0.21).
- (e) random walk: the engine and every idea show no edge on synthetic random-walk minutes (tests/test_r7_t1_*.py; ../SYNTHETIC.md).

## Pass bar

- PASS: Sharpe >= 0.5 p1
- fail: Sharpe >= 0.5 p2
- PASS: Sharpe >= 0.5 p3
- fail: profitable p2 and p3
- fail: 30 trades per period
- PASS: profitable at 0.02%
- fail: works on the S&P
- fail: beats holding the index
- fail: day-shift family-wise p <= 0.05
- fail: Bonferroni p <= 0.05
- fail: deflated Sharpe >= 0.95

