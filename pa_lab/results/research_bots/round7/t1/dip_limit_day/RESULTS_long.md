# dip_limit_day - long: RESULTS (R7-T1, 2026-12-22)

**Status: NEAR-MISS - failed 30 trades per period, works on the S&P.** Pick (p1 robust score 1.03): `side=long|T=L2|G=G1|k=0.25|W=W1|X=X2|S=S0`.
Versions: 576; positive at real cost (Nasdaq) p1 571, p2 501, p3 555, all three 483.

Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only (2026 never read). Real MNQ cost 1.12 points a round trip ($2/point); MES 0.75 points ($5/point). Sharpe from daily % pnl on all sessions of the period.

## Nasdaq (MNQ), per period

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | NNQ | touch fills | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 64 | 1.22 | 1.15 | 1.21 | 1.27 | 1.23 | 1.15 | 1.26 | 1,252.32 | 19.57 | 0.81 |
| p2 | 29 | 1.25 | 1.23 | 1.25 | 1.25 | 1.22 | 1.23 | 1.25 | 1,599.27 | 55.15 | 0.83 |
| p3 | 8 | 1.24 | 1.23 | 1.24 | 1.24 | 1.22 | 1.23 | 1.24 | 1,115.04 | 139.38 | 0.88 |
| all | 101 | 1.18 | 1.13 | 1.17 | 1.20 | 1.17 | 1.13 | 1.20 | 3,966.63 | 39.27 | 0.82 |

(2x cost = 2.24 points; bad fills = +2 ticks on every market/stop side; NNQ = 2.25 points a round trip; touch fills = limits/targets fill when price only touches the level.)

## S&P 500 (MES), the same version unchanged (S&P minutes start 23 May 2013)

| period | trades | Sharpe real | 2x cost | bad fills | 0.005% | 0.02% | net pts | avg pts | win |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 73 | -0.03 | -0.14 | -0.06 | 0.06 | 0.01 | -31.50 | -0.43 | 0.73 |
| p2 | 29 | 1.23 | 1.17 | 1.21 | 1.26 | 1.22 | 374.50 | 12.91 | 0.76 |
| p3 | 11 | 0.39 | 0.37 | 0.39 | 0.40 | 0.38 | 125.00 | 11.36 | 0.82 |
| all | 113 | 0.33 | 0.24 | 0.31 | 0.39 | 0.35 | 468.00 | 4.14 | 0.74 |

## Dollars per 1 contract (whole window)

| contract | trades | $/year | avg $/trade | worst month | worst drop | losing streak | without best 1% | total | win |
|---|---|---|---|---|---|---|---|---|---|
| 1 MNQ (real cost) | 101 | 612 | 79 | -717 | 1,292 | 2 | 5,792 | 7,933 | 82% |
| 1 MNQ (2x cost) | 101 | 594 | 76 | -722 | 1,299 | 2 | 5,570 | 7,707 | 82% |
| 1 MNQ (bad fills) | 101 | 610 | 78 | -718 | 1,294 | 2 | 5,771 | 7,912 | 82% |
| 1 NNQ (2.25 pts) | 101 | 59 | 8 | -72 | 130 | 2 | 557 | 770 | 82% |
| 1 MES (real cost) | 113 | 181 | 21 | -385 | 976 | 2 | 974 | 2,340 | 74% |

## Buys vs sells (MNQ, real cost)

| side | trades | avg pts | net pts | $ 1 MNQ |
|---|---|---|---|---|
| buys | 101 | 39.3 | 3,966.6 | 7,933.3 |
| sells | 0 |  | 0.0 | 0.0 |

Hold time: average 2.0 hours, median 0.8, longest 6.5 (weekends and holidays included). Positions closed at the Feb-May 2013 data hole: 0.

## Per year (MNQ, real cost)

| year | trades | net pts | $ 1 contract | Sharpe |
|---|---|---|---|---|
| 2012 | 1 | 7.13 | 14.26 | 3.55 |
| 2013 | 3 | 27.39 | 54.78 | 2.02 |
| 2014 | 12 | 181.56 | 363.12 | 2.82 |
| 2015 | 10 | 49.55 | 99.10 | 0.67 |
| 2016 | 11 | 77.18 | 154.36 | 1.04 |
| 2017 | 2 | 25.01 | 50.02 | 1.41 |
| 2018 | 15 | 456.95 | 913.90 | 2.55 |
| 2019 | 1 | -55.87 | -111.74 | -1.00 |
| 2020 | 4 | 461.27 | 922.54 | 1.46 |
| 2021 | 9 | 56.92 | 113.84 | 0.11 |
| 2022 | 15 | 1,784.45 | 3,568.90 | 2.54 |
| 2023 | 5 | 275.90 | 551.80 | 2.25 |
| 2024 | 7 | -269.84 | -539.68 | -0.52 |
| 2025 | 6 | 889.03 | 1,778.06 | 1.24 |

Holding the Nasdaq (close to close) Sharpe: p1 1.13, p2 0.53, p3 0.96, all 0.95.

## Extra checks from the declaration

- Signals 173, filled 101 (58%). Next-session close-to-close return of the FILLED signal days -0.322% vs the UNFILLED ones +1.646% (what the limit removes).
- The same signal days held the multi-day IBS way (buy the 16:00 close, out at the first close beyond SMA5, cap 15): 21,683 net points over 173 trades; this one-day limit trade made 3,967 points (18% of it) while holding 2.0 hours on average instead of days.
- Information only (NOT the pick; the same settings with the VIX/VXN stretch gate OFF, a declared grid neighbour): Nasdaq Sharpe 0.81 / 0.91 / 0.36 on 245 / 120 / 35 trades, 5,101 net points ($779 a year on 1 MNQ); S&P -0.14 / 0.67 / 0.41.
- What the stretch gate removes (CLAUDE.md item 6): 299 trades averaging 3.8 net points (p1 6.9, p2 4.4, p3 -18.9) vs 39.3 for the 101 kept: it removes the weaker trades in every period (a filter that only fits p1 would not).

## Luck tests

- (a) t-test on R per trade (101 trades): t 4.35, p 0.0000; Bonferroni x 286,807 TRIALS.csv rows: p 1.000; x 680 family versions: p 0.022.
- (b) trade-order Monte Carlo (10,000): worst drop in R real 2.2, median 2.0, 95th percentile 3.2, worst 5.8 (final 19.6 R).
- (c) day-shift placebo (614 shifts, family = 680 stage-2 versions of ideas 2-7): real whole-window Sharpe 1.18 vs placebo median 0.04 (95th 0.50); single p 0.002; family-wise p 0.011 (the family max has median 0.78).
- (d) deflated Sharpe (286,807 trials): 0.250 (needs >= 0.95; trial-adjusted bar 1.32 vs Sharpe 1.18).
- (e) random walk: the engine and every idea show no edge on synthetic random-walk minutes (tests/test_r7_t1_*.py; ../SYNTHETIC.md).

## Pass bar

- PASS: Sharpe >= 0.5 p1
- PASS: Sharpe >= 0.5 p2
- PASS: Sharpe >= 0.5 p3
- PASS: profitable p2 and p3
- fail: 30 trades per period
- PASS: profitable at 0.02%
- fail: works on the S&P
- PASS: beats holding the index
- PASS: day-shift family-wise p <= 0.05
- fail: Bonferroni p <= 0.05
- fail: deflated Sharpe >= 0.95

