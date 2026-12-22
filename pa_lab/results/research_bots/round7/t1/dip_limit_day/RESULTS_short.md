# dip_limit_day - short: RESULTS (R7-T1, 2026-12-22)

**Status: NEAR-MISS - failed Sharpe >= 0.5 p1, Sharpe >= 0.5 p2, Sharpe >= 0.5 p3, profitable p2 and p3, 30 trades per period, works on the S&P, beats holding the index.** Pick (p1 robust score 0.33): `side=short|T=H2|G=G0|k=0.0|W=W1|X=X1|S=S1`.
Versions: 24; positive at real cost (Nasdaq) p1 11, p2 4, p3 20, all three 0.

Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only (2026 never read). Real MNQ cost 1.12 points a round trip ($2/point); MES 0.75 points ($5/point). Sharpe from daily % pnl on all sessions of the period.

## Nasdaq (MNQ), per period

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | NNQ | touch fills | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 69 | 0.35 | 0.30 | 0.33 | 0.39 | 0.36 | 0.30 | 0.35 | 696.97 | 10.10 | 0.52 |
| p2 | 73 | -0.19 | -0.22 | -0.20 | -0.17 | -0.23 | -0.22 | -0.19 | -456.26 | -6.25 | 0.44 |
| p3 | 10 | -0.79 | -0.80 | -0.79 | -0.78 | -0.83 | -0.80 | -0.79 | -453.70 | -45.37 | 0.30 |
| all | 152 | 0.06 | 0.02 | 0.04 | 0.09 | 0.05 | 0.02 | 0.06 | -212.99 | -1.40 | 0.47 |

(2x cost = 2.24 points; bad fills = +2 ticks on every market/stop side; NNQ = 2.25 points a round trip; touch fills = limits/targets fill when price only touches the level.)

## S&P 500 (MES), the same version unchanged (S&P minutes start 23 May 2013)

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 79 | -0.16 | -0.27 | -0.24 | -0.07 | -0.12 | -65.25 | -0.83 | 0.35 |
| p2 | 64 | -0.34 | -0.41 | -0.39 | -0.29 | -0.35 | -208.75 | -3.26 | 0.47 |
| p3 | 10 | -0.34 | -0.39 | -0.38 | -0.30 | -0.37 | -47.25 | -4.72 | 0.40 |
| all | 153 | -0.23 | -0.31 | -0.28 | -0.16 | -0.21 | -321.25 | -2.10 | 0.41 |

## Dollars per 1 contract (whole window)

| contract | trades | $/year | avg $/trade | worst month | worst drop | losing streak | without best 1% | total | win |
|---|---|---|---|---|---|---|---|---|---|
| 1 MNQ (real cost) | 152 | -34 | -3 | -1,159 | 2,582 | 6 | -2,355 | -426 | 47% |
| 1 MNQ (2x cost) | 152 | -62 | -5 | -1,182 | 2,707 | 6 | -2,691 | -766 | 47% |
| 1 MNQ (bad fills) | 152 | -47 | -4 | -1,169 | 2,623 | 6 | -2,505 | -578 | 47% |
| 1 NNQ (2.25 pts) | 152 | -6 | -1 | -118 | 271 | 6 | -269 | -77 | 47% |
| 1 MES (real cost) | 153 | -129 | -10 | -774 | 2,121 | 10 | -2,854 | -1,606 | 41% |

## Buys vs sells (MNQ, real cost)

| side | trades | avg pts | net pts | $ 1 MNQ |
|---|---|---|---|---|
| buys | 0 |  | 0.0 | 0.0 |
| sells | 152 | -1.4 | -213.0 | -426.0 |

Hold time: average 5.9 hours, median 6.5, longest 6.5 (weekends and holidays included). Positions closed at the Feb-May 2013 data hole: 0.

## Per year (MNQ, real cost)

| year | trades | net pts | $ 1 contract | Sharpe |
|---|---|---|---|---|
| 2012 | 2 | -4.99 | -9.98 | -0.43 |
| 2013 | 1 | -18.37 | -36.74 | -1.22 |
| 2014 | 0 | 0.00 | 0.00 | 0.00 |
| 2015 | 14 | 43.07 | 86.14 | 0.24 |
| 2016 | 25 | 149.50 | 299.00 | 0.55 |
| 2017 | 0 | 0.00 | 0.00 | 0.00 |
| 2018 | 11 | 263.43 | 526.86 | 0.81 |
| 2019 | 11 | -177.32 | -354.64 | -1.11 |
| 2020 | 5 | 441.65 | 883.30 | 1.50 |
| 2021 | 0 | 0.00 | 0.00 | 0.00 |
| 2022 | 64 | -25.68 | -51.36 | -0.03 |
| 2023 | 9 | -430.58 | -861.16 | -1.18 |
| 2024 | 0 | 0.00 | 0.00 | 0.00 |
| 2025 | 10 | -453.70 | -907.40 | -0.94 |

Holding the Nasdaq (close to close) Sharpe: p1 1.13, p2 0.53, p3 0.96, all 0.95.

## Extra checks from the declaration

- Signals 190, filled 152 (80%). Next-session close-to-close return of the FILLED signal days +0.387% vs the UNFILLED ones -2.356% (what the limit removes).
- The same signal days held the multi-day IBS way (buy the 16:00 close, out at the first close beyond SMA5, cap 15): 12,481 net points over 190 trades; this one-day limit trade made -213 points (-2% of it) while holding 5.9 hours on average instead of days.

## Luck tests

- (a) t-test on R per trade (152 trades): t 0.31, p 0.7605; Bonferroni x 286,807 TRIALS.csv rows: p 1.000; x 680 family versions: p 1.000.
- (b) trade-order Monte Carlo (10,000): worst drop in R real 3.9, median 6.3, 95th percentile 9.8, worst 15.1 (final 2.1 R).
- (c) day-shift placebo (614 shifts, family = 680 stage-2 versions of ideas 2-7): real whole-window Sharpe 0.06 vs placebo median -0.16 (95th 0.24); single p 0.172; family-wise p 1.000 (the family max has median 0.78).
- (d) deflated Sharpe (286,807 trials): 0.000 (needs >= 0.95; trial-adjusted bar 1.32 vs Sharpe 0.06).
- (e) random walk: the engine and every idea show no edge on synthetic random-walk minutes (tests/test_r7_t1_*.py; ../SYNTHETIC.md).

## Pass bar

- fail: Sharpe >= 0.5 p1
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

