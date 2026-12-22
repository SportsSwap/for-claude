# last_hour_fade: RESULTS (R7-T1, 2026-12-22)

**Status: NEAR-MISS - failed 30 trades per period, beats holding the index.** Pick (p1 robust score 0.42): `k=1.5|X=X3|sides=long`.
Versions: 12; positive at real cost (Nasdaq) p1 11, p2 12, p3 12, all three 11.

Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only (2026 never read). Real MNQ cost 1.12 points a round trip ($2/point); MES 0.75 points ($5/point). Sharpe from daily % pnl on all sessions of the period.

## Nasdaq (MNQ), per period

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | NNQ | touch fills | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 79 | 0.53 | 0.50 | 0.50 | 0.56 | 0.53 | 0.50 | 0.53 | 1,169.52 | 14.80 | 0.59 |
| p2 | 25 | 0.62 | 0.60 | 0.60 | 0.62 | 0.59 | 0.60 | 0.62 | 1,030.75 | 41.23 | 0.56 |
| p3 | 11 | 0.85 | 0.85 | 0.85 | 0.85 | 0.84 | 0.85 | 0.85 | 2,398.18 | 218.02 | 0.64 |
| all | 115 | 0.58 | 0.56 | 0.56 | 0.60 | 0.58 | 0.56 | 0.58 | 4,598.45 | 39.99 | 0.59 |

(2x cost = 2.24 points; bad fills = +2 ticks on every market/stop side; NNQ = 2.25 points a round trip; touch fills = limits/targets fill when price only touches the level.)

## S&P 500 (MES), the same version unchanged (S&P minutes start 23 May 2013)

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 81 | 0.30 | 0.21 | 0.19 | 0.37 | 0.33 | 189.00 | 2.33 | 0.56 |
| p2 | 26 | 0.75 | 0.70 | 0.68 | 0.79 | 0.75 | 238.25 | 9.16 | 0.62 |
| p3 | 13 | 0.72 | 0.70 | 0.70 | 0.72 | 0.71 | 432.75 | 33.29 | 0.62 |
| all | 120 | 0.44 | 0.39 | 0.37 | 0.49 | 0.46 | 860.00 | 7.17 | 0.57 |

## Dollars per 1 contract (whole window)

| contract | trades | $/year | avg $/trade | worst month | worst drop | losing streak | without best 1% | total | win |
|---|---|---|---|---|---|---|---|---|---|
| 1 MNQ (real cost) | 115 | 709 | 80 | -742 | 1,875 | 3 | 3,904 | 9,197 | 59% |
| 1 MNQ (2x cost) | 115 | 689 | 78 | -744 | 1,881 | 3 | 3,651 | 8,939 | 59% |
| 1 MNQ (bad fills) | 115 | 691 | 78 | -744 | 1,881 | 3 | 3,678 | 8,967 | 59% |
| 1 NNQ (2.25 pts) | 115 | 69 | 8 | -74 | 188 | 3 | 365 | 894 | 59% |
| 1 MES (real cost) | 120 | 331 | 36 | -444 | 1,081 | 4 | 1,444 | 4,300 | 57% |

## Buys vs sells (MNQ, real cost)

| side | trades | avg pts | net pts | $ 1 MNQ |
|---|---|---|---|---|
| buys | 115 | 40.0 | 4,598.5 | 9,196.9 |
| sells | 0 |  | 0.0 | 0.0 |

Hold time: average 32.5 hours, median 24.0, longest 96.0 (weekends and holidays included). Positions closed at the Feb-May 2013 data hole: 0.

## Per year (MNQ, real cost)

| year | trades | net pts | $ 1 contract | Sharpe |
|---|---|---|---|---|
| 2012 | 0 | 0.00 | 0.00 | 0.00 |
| 2013 | 3 | 30.39 | 60.78 | 0.83 |
| 2014 | 6 | 87.78 | 175.56 | 0.74 |
| 2015 | 12 | 41.56 | 83.12 | 0.16 |
| 2016 | 10 | 88.80 | 177.60 | 0.54 |
| 2017 | 15 | 264.70 | 529.40 | 1.61 |
| 2018 | 12 | 731.81 | 1,463.62 | 1.45 |
| 2019 | 6 | -134.47 | -268.94 | -0.62 |
| 2020 | 10 | -4.95 | -9.90 | 0.37 |
| 2021 | 9 | 81.67 | 163.34 | 0.31 |
| 2022 | 8 | -54.21 | -108.42 | -0.19 |
| 2023 | 7 | 1,002.66 | 2,005.32 | 2.15 |
| 2024 | 6 | 64.53 | 129.06 | 0.17 |
| 2025 | 11 | 2,398.18 | 4,796.36 | 1.01 |

Holding the Nasdaq (close to close) Sharpe: p1 1.13, p2 0.53, p3 0.96, all 0.95.

## Extra checks from the declaration

- Overlap with IBS days (IBS < 0.2 for buys, > 0.8 for sells): 74% of trades. On IBS days 2,714 points (85 trades); on the other days 1,884 points (30 trades).

## Luck tests

- (a) t-test on R per trade (115 trades): t 2.10, p 0.0377; Bonferroni x 286,807 TRIALS.csv rows: p 1.000; x 680 family versions: p 1.000.
- (b) trade-order Monte Carlo (10,000): worst drop in R real 4.2, median 5.2, 95th percentile 8.4, worst 14.8 (final 20.2 R).
- (c) day-shift placebo (614 shifts, family = 680 stage-2 versions of ideas 2-7): real whole-window Sharpe 0.58 vs placebo median 0.18 (95th 0.58); single p 0.049; family-wise p 0.919 (the family max has median 0.78).
- (d) deflated Sharpe (286,807 trials): 0.001 (needs >= 0.95; trial-adjusted bar 1.32 vs Sharpe 0.58).
- (e) random walk: the engine and every idea show no edge on synthetic random-walk minutes (tests/test_r7_t1_*.py; ../SYNTHETIC.md).

## Pass bar

- PASS: Sharpe >= 0.5 p1
- PASS: Sharpe >= 0.5 p2
- PASS: Sharpe >= 0.5 p3
- PASS: profitable p2 and p3
- fail: 30 trades per period
- PASS: profitable at 0.02%
- PASS: works on the S&P
- fail: beats holding the index
- fail: day-shift family-wise p <= 0.05
- fail: Bonferroni p <= 0.05
- fail: deflated Sharpe >= 0.95

