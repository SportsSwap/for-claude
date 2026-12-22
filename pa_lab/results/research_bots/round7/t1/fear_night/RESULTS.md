# fear_night: RESULTS (R7-T1, 2026-12-22)

**Status: NEAR-MISS - failed Sharpe >= 0.5 p2, Sharpe >= 0.5 p3, profitable p2 and p3, works on the S&P, beats holding the index.** Pick (p1 robust score 0.60): `p=70|D=off|W=W1`.
Versions: 8; positive at real cost (Nasdaq) p1 7, p2 3, p3 6, all three 2.

Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only (2026 never read). Real MNQ cost 1.12 points a round trip ($2/point); MES 0.75 points ($5/point). Sharpe from daily % pnl on all sessions of the period.

## Nasdaq (MNQ), per period

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | NNQ | touch fills | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 329 | 0.75 | 0.58 | 0.60 | 0.88 | 0.74 | 0.58 | 0.75 | 2,001.52 | 6.08 | 0.50 |
| p2 | 173 | -0.25 | -0.40 | -0.39 | -0.19 | -0.46 | -0.41 | -0.25 | -154.26 | -0.89 | 0.48 |
| p3 | 159 | 0.14 | -0.05 | -0.03 | 0.15 | -0.34 | -0.05 | 0.14 | 211.67 | 1.33 | 0.50 |
| all | 661 | 0.49 | 0.32 | 0.34 | 0.59 | 0.39 | 0.32 | 0.49 | 2,058.93 | 3.11 | 0.50 |

(2x cost = 2.24 points; bad fills = +2 ticks on every market/stop side; NNQ = 2.25 points a round trip; touch fills = limits/targets fill when price only touches the level.)

## S&P 500 (MES), the same version unchanged (S&P minutes start 23 May 2013)

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 312 | 0.69 | 0.40 | 0.30 | 0.94 | 0.79 | 520.00 | 1.67 | 0.49 |
| p2 | 174 | -0.68 | -1.08 | -1.21 | -0.40 | -0.73 | -193.75 | -1.11 | 0.46 |
| p3 | 160 | -0.13 | -0.70 | -0.89 | 0.22 | -0.43 | -16.00 | -0.10 | 0.51 |
| all | 646 | 0.37 | 0.03 | -0.09 | 0.63 | 0.40 | 310.25 | 0.48 | 0.49 |

## Dollars per 1 contract (whole window)

| contract | trades | $/year | avg $/trade | worst month | worst drop | losing streak | without best 1% | total | win |
|---|---|---|---|---|---|---|---|---|---|
| 1 MNQ (real cost) | 661 | 317 | 6 | -718 | 3,312 | 9 | 180 | 4,118 | 50% |
| 1 MNQ (2x cost) | 661 | 203 | 4 | -761 | 3,800 | 9 | -1,285 | 2,637 | 48% |
| 1 MNQ (bad fills) | 661 | 215 | 4 | -756 | 3,748 | 9 | -1,128 | 2,796 | 48% |
| 1 NNQ (2.25 pts) | 661 | 20 | 0 | -76 | 380 | 9 | -130 | 262 | 48% |
| 1 MES (real cost) | 646 | 119 | 2 | -490 | 2,570 | 10 | -1,231 | 1,551 | 49% |

## Buys vs sells (MNQ, real cost)

| side | trades | avg pts | net pts | $ 1 MNQ |
|---|---|---|---|---|
| buys | 661 | 3.1 | 2,058.9 | 4,117.9 |
| sells | 0 |  | 0.0 | 0.0 |

Hold time: average 3.6 hours, median 4.0, longest 4.1 (weekends and holidays included). Positions closed at the Feb-May 2013 data hole: 0.

## Per year (MNQ, real cost)

| year | trades | net pts | $ 1 contract | Sharpe |
|---|---|---|---|---|
| 2012 | 0 | 0.00 | 0.00 | 0.00 |
| 2013 | 5 | 35.90 | 71.80 | 2.04 |
| 2014 | 56 | 22.03 | 44.06 | 0.29 |
| 2015 | 39 | 34.07 | 68.14 | 0.60 |
| 2016 | 0 | 0.00 | 0.00 | 0.00 |
| 2017 | 0 | 0.00 | 0.00 | 0.00 |
| 2018 | 77 | 49.26 | 98.52 | 0.16 |
| 2019 | 35 | -95.95 | -191.90 | -0.59 |
| 2020 | 111 | 1,824.68 | 3,649.36 | 2.18 |
| 2021 | 20 | 55.60 | 111.20 | 0.23 |
| 2022 | 139 | -409.43 | -818.86 | -0.69 |
| 2023 | 4 | -37.23 | -74.46 | -0.92 |
| 2024 | 87 | -78.69 | -157.38 | -0.11 |
| 2025 | 88 | 658.69 | 1,317.38 | 0.91 |

Holding the Nasdaq (close to close) Sharpe: p1 1.13, p2 0.53, p3 0.96, all 0.95.

## Extra checks from the declaration

- Same window EVERY night (no VIX condition), real cost: Sharpe 0.18 / -0.40 / -0.16, 2316 trades, 108 net points.

## Luck tests

- (a) t-test on R per trade (661 trades): t 0.97, p 0.3325; Bonferroni x 286,807 TRIALS.csv rows: p 1.000; x 680 family versions: p 1.000.
- (b) trade-order Monte Carlo (10,000): worst drop in R real 24.2, median 20.6, 95th percentile 32.6, worst 55.4 (final 26.8 R).
- (c) day-shift placebo (614 shifts, family = 680 stage-2 versions of ideas 2-7): real whole-window Sharpe 0.49 vs placebo median -0.10 (95th 0.42); single p 0.021; family-wise p 0.982 (the family max has median 0.78).
- (d) deflated Sharpe (286,807 trials): 0.000 (needs >= 0.95; trial-adjusted bar 1.32 vs Sharpe 0.49).
- (e) random walk: the engine and every idea show no edge on synthetic random-walk minutes (tests/test_r7_t1_*.py; ../SYNTHETIC.md).

## Pass bar

- PASS: Sharpe >= 0.5 p1
- fail: Sharpe >= 0.5 p2
- fail: Sharpe >= 0.5 p3
- fail: profitable p2 and p3
- PASS: 30 trades per period
- PASS: profitable at 0.02%
- fail: works on the S&P
- fail: beats holding the index
- fail: day-shift family-wise p <= 0.05
- fail: Bonferroni p <= 0.05
- fail: deflated Sharpe >= 0.95

