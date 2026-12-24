# gold_dip - gold dip book (S1) + gold after a US stock shock day (H2): RESULTS (R8-T1, 2026-12-24)

**Status: NEAR-MISS - failed Sharpe >= 0.5 p3, profitable p2 and p3, 30 trades per period (+ luck: day-shift family-wise p <= 0.05, Bonferroni p <= 0.05, deflated Sharpe >= 0.95).** Pick (p1 robust score 0.48, over the 72 declared S1 + H2 rows): `src=S1|T=T1|D=D1|X=X2|S=S1|Q=Q2`.
Versions positive (real cost): p1 30, p2 49, p3 56 of 72 (S1 rows: p1 26, p2 43, p3 32 of 48). H2 rows (US shock days) are rare: none has 30 trades in p2 or p3; see the H2 table.

Data: Dukascopy XAUUSD minutes (spot gold CFD) Dec 2012 - 31 Dec 2025, the gold 24h day 18:00-17:00 New York (close = the 16:59 bar); ES = Dukascopy S&P 500 regular hours of the same New York date. MGC cost 0.324 pts a round trip ($10/pt).

## The rule in plain words (the pick)
At the 17:00 New York gold close: if gold closed above its 100-day average (uptrend) and in the bottom 20% of the day's range (IBS < 0.2), buy 1 MGC at that close. Resting stop 2.5 x ATR(14) below the entry. Sell at the first later close above the 5-day average, or at the 10th close. Buy 2 MGC instead of 1 when that day was a US 'margin-call day' (S&P regular-hours return <= -1.5 x its 20-day volatility AND gold down).

## Gold (the judged unit)

| period | trades | Sharpe real | TradingView way | 0.005% | 0.02% | 2x cost | bad fills | avg net pts | win |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 141 | 0.56 | 0.56 | 0.61 | 0.57 | 0.50 | 0.49 | 3.44 | 0.65 |
| p2 | 62 | 1.08 | 1.08 | 1.12 | 1.07 | 1.03 | 1.02 | 6.99 | 0.71 |
| p3 | 27 | -0.32 | -0.32 | -0.31 | -0.34 | -0.34 | -0.35 | -6.92 | 0.63 |
| all | 230 | 0.54 | 0.54 | 0.58 | 0.54 | 0.49 | 0.47 | 3.18 | 0.66 |

TradingView way (touch fills) = the strict result: the only resting order is the protective stop, which fills on a touch in both. They agree.

## Dollars per 1 contract (x 2 on margin-call days), whole window

| leg | contract | cur | trades | per year | avg a trade | worst month | worst drop | losing streak | without best 1% | total | win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GOLD | 1 MGC (real cost) | $ | 230 | 559 | 32 | -2,225 | 4,182 | 5 | 4,762 | 7,310 | 66% |
| GOLD | 1 MGC (2x cost) | $ | 230 | 498 | 28 | -2,228 | 4,241 | 5 | 3,985 | 6,517 | 66% |
| GOLD | 1 MGC (bad fills) | $ | 230 | 484 | 28 | -2,229 | 4,254 | 5 | 3,802 | 6,330 | 66% |

Hold: average 3.0 sessions (4.3 calendar days), median 2 sessions, longest 10 sessions. All trades are buys (long-only idea): buys vs sells = 230 vs 0.

## Per year (real cost)

| year | unit Sharpe | GOLD trades | GOLD $ |
|---|---|---|---|
| 2012 | 0.00 | 0 | 0.00 |
| 2013 | -0.73 | 4 | -512.40 |
| 2014 | -0.22 | 9 | -151.50 |
| 2015 | 0.24 | 8 | 182.29 |
| 2016 | 0.45 | 24 | 390.32 |
| 2017 | -0.16 | 23 | -123.52 |
| 2018 | 1.66 | 17 | 825.05 |
| 2019 | 1.43 | 26 | 1,561.86 |
| 2020 | 1.80 | 22 | 3,039.21 |
| 2021 | -0.52 | 14 | -612.00 |
| 2022 | 0.89 | 16 | 1,043.70 |
| 2023 | 0.75 | 23 | 632.95 |
| 2024 | 1.24 | 26 | 2,558.53 |
| 2025 | -0.34 | 18 | -1,524.15 |

## Baselines (side by side)

| baseline | trades | p1 Sharpe | p2 Sharpe | p3 Sharpe | all Sharpe | avg net pts |
|---|---|---|---|---|---|---|
| buy EVERY 16:59 close, hold H1 | 3373 | 1.07 | 1.03 | 2.58 | 1.27 | 0.72 |
| buy EVERY 16:59 close, hold H5 | 675 | 0.00 | 0.84 | 2.35 | 0.46 | 3.53 |
| buy EVERY 16:59 close, hold H10 | 338 | 0.06 | 0.83 | 2.16 | 0.50 | 7.38 |
| plain gold IBS < 0.2 (T0|D1|X1|S0|Q1) | 338 | 0.04 | 0.54 | 0.20 | 0.16 | 1.10 |
| buy and hold gold | 1 | 0.09 | 0.89 | 2.26 | 0.54 |  |

Note on the baselines: buying gold at EVERY 17:00 New York close and selling at the 03:00 bar next morning (H1, unconditional) is far better than any dip or shock rule here - most of gold's rise in 2013-2025 came in the New York evening / Asian hours. That is tester t2's gold-night idea (SHORTLIST 6), not this one; it is only reported here as the declared H2 baseline.

## Best 12 by p1 robust score

| version | robust_p1 | p1_sh | p2_sh | p3_sh | all_sh | p1_tr | p2_tr | p3_tr |
|---|---|---|---|---|---|---|---|---|
| src=S1|T=T1|D=D1|X=X2|S=S1|Q=Q2 | 0.48 | 0.56 | 1.08 | -0.32 | 0.54 | 141 | 62 | 27 |
| src=S1|T=T1|D=D1|X=X2|S=S1|Q=Q1 | 0.45 | 0.46 | 0.84 | -0.54 | 0.37 | 141 | 62 | 27 |
| src=S1|T=T1|D=D1|X=X2|S=S0|Q=Q2 | 0.44 | 0.43 | 1.23 | -0.17 | 0.51 | 137 | 61 | 25 |
| src=S1|T=T1|D=D1|X=X2|S=S0|Q=Q1 | 0.40 | 0.33 | 1.01 | -0.40 | 0.35 | 137 | 61 | 25 |
| src=S1|T=T2|D=D1|X=X2|S=S1|Q=Q2 | 0.40 | 0.49 | 0.98 | -0.32 | 0.48 | 142 | 64 | 25 |
| src=S1|T=T2|D=D1|X=X2|S=S1|Q=Q1 | 0.37 | 0.41 | 0.75 | -0.54 | 0.33 | 142 | 64 | 25 |
| src=S1|T=T2|D=D1|X=X2|S=S0|Q=Q2 | 0.34 | 0.30 | 0.84 | -0.17 | 0.36 | 137 | 63 | 23 |
| src=S1|T=T2|D=D1|X=X2|S=S0|Q=Q1 | 0.31 | 0.21 | 0.60 | -0.41 | 0.22 | 137 | 63 | 23 |
| src=S1|T=T1|D=D1|X=X1|S=S1|Q=Q2 | 0.24 | 0.33 | 0.94 | 0.11 | 0.42 | 115 | 55 | 26 |
| src=S1|T=T2|D=D2|X=X2|S=S0|Q=Q1 | 0.22 | 0.28 | 0.92 | 1.74 | 0.51 | 48 | 17 | 10 |
| src=S1|T=T1|D=D1|X=X1|S=S0|Q=Q2 | 0.21 | 0.20 | 0.92 | 0.42 | 0.39 | 111 | 54 | 24 |
| src=S1|T=T1|D=D1|X=X1|S=S1|Q=Q1 | 0.20 | 0.20 | 0.81 | -0.09 | 0.28 | 115 | 55 | 26 |

## H2 rows (gold after a US stock shock day; C2 = gold also down, report only)

| version | kind | p1_sh | p2_sh | p3_sh | all_sh | p1_tr | p2_tr | p3_tr | avg_net_pts |
|---|---|---|---|---|---|---|---|---|---|
| src=H2|k=2.0|C=C0|H=H1|S=S0 | grid | 0.04 | -0.12 | 0.89 | 0.12 | 87 | 25 | 12 | 0.58 |
| src=H2|k=2.0|C=C0|H=H1|S=S1 | grid | 0.04 | -0.12 | 0.89 | 0.12 | 87 | 25 | 12 | 0.58 |
| src=H2|k=2.0|C=C0|H=H5|S=S0 | grid | -0.57 | 0.21 | 1.00 | -0.20 | 64 | 20 | 10 | -0.21 |
| src=H2|k=2.0|C=C0|H=H5|S=S1 | grid | -0.56 | 0.21 | 0.32 | -0.26 | 64 | 20 | 10 | -1.76 |
| src=H2|k=2.0|C=C0|H=H10|S=S0 | grid | 0.28 | -0.35 | 0.77 | 0.19 | 51 | 17 | 9 | 4.76 |
| src=H2|k=2.0|C=C0|H=H10|S=S1 | grid | -0.05 | -0.52 | 0.43 | -0.12 | 52 | 18 | 9 | -2.13 |
| src=H2|k=2.0|C=C1|H=H1|S=S0 | grid | -0.27 | 0.02 | 0.97 | -0.08 | 55 | 8 | 3 | 0.21 |
| src=H2|k=2.0|C=C1|H=H1|S=S1 | grid | -0.27 | 0.02 | 0.97 | -0.08 | 55 | 8 | 3 | 0.21 |
| src=H2|k=2.0|C=C1|H=H5|S=S0 | grid | -0.53 | 0.18 | 0.95 | -0.18 | 44 | 7 | 3 | 0.19 |
| src=H2|k=2.0|C=C1|H=H5|S=S1 | grid | -0.51 | 0.18 | 0.95 | -0.15 | 44 | 7 | 3 | 0.98 |
| src=H2|k=2.0|C=C1|H=H10|S=S0 | grid | -0.14 | -0.04 | 0.97 | -0.02 | 35 | 7 | 3 | 0.50 |
| src=H2|k=2.0|C=C1|H=H10|S=S1 | grid | -0.25 | -0.11 | 0.97 | -0.10 | 36 | 7 | 3 | -1.11 |
| src=H2|k=2.0|C=C2|H=H1|S=S0 | report | 0.45 | -0.16 | 0.38 | 0.26 | 32 | 17 | 9 | 1.01 |
| src=H2|k=2.0|C=C2|H=H1|S=S1 | report | 0.45 | -0.16 | 0.38 | 0.26 | 32 | 17 | 9 | 1.01 |
| src=H2|k=2.0|C=C2|H=H5|S=S0 | report | -0.40 | -0.34 | 0.49 | -0.27 | 27 | 16 | 7 | -4.39 |
| src=H2|k=2.0|C=C2|H=H5|S=S1 | report | -0.48 | -0.34 | -0.32 | -0.42 | 27 | 16 | 7 | -9.20 |
| src=H2|k=2.0|C=C2|H=H10|S=S0 | report | 0.22 | -0.64 | 0.68 | 0.10 | 26 | 13 | 7 | 5.11 |
| src=H2|k=2.0|C=C2|H=H10|S=S1 | report | -0.24 | -0.93 | 0.29 | -0.33 | 26 | 14 | 7 | -8.08 |
| src=H2|k=2.5|C=C0|H=H1|S=S0 | grid | -0.02 | -0.54 | 1.01 | 0.04 | 54 | 12 | 9 | 0.60 |
| src=H2|k=2.5|C=C0|H=H1|S=S1 | grid | -0.02 | -0.54 | 1.01 | 0.04 | 54 | 12 | 9 | 0.60 |
| src=H2|k=2.5|C=C0|H=H5|S=S0 | grid | -0.55 | -0.49 | 1.27 | -0.22 | 42 | 11 | 8 | 0.52 |
| src=H2|k=2.5|C=C0|H=H5|S=S1 | grid | -0.51 | -0.57 | 0.55 | -0.31 | 42 | 11 | 8 | -2.38 |
| src=H2|k=2.5|C=C0|H=H10|S=S0 | grid | 0.19 | -1.00 | 0.80 | 0.11 | 37 | 9 | 8 | 4.90 |
| src=H2|k=2.5|C=C0|H=H10|S=S1 | grid | -0.26 | -1.20 | 0.47 | -0.33 | 37 | 9 | 8 | -6.07 |
| src=H2|k=2.5|C=C1|H=H1|S=S0 | grid | -0.52 | -0.18 | 0.82 | -0.28 | 34 | 4 | 2 | -0.52 |
| src=H2|k=2.5|C=C1|H=H1|S=S1 | grid | -0.52 | -0.18 | 0.82 | -0.28 | 34 | 4 | 2 | -0.52 |
| src=H2|k=2.5|C=C1|H=H5|S=S0 | grid | -0.45 | -0.23 | 0.97 | -0.17 | 28 | 4 | 2 | 1.39 |
| src=H2|k=2.5|C=C1|H=H5|S=S1 | grid | -0.40 | -0.23 | 0.97 | -0.09 | 28 | 4 | 2 | 3.23 |
| src=H2|k=2.5|C=C1|H=H10|S=S0 | grid | -0.12 | -0.57 | 0.50 | -0.17 | 24 | 4 | 2 | -3.98 |
| src=H2|k=2.5|C=C1|H=H10|S=S1 | grid | -0.37 | -0.56 | 0.50 | -0.34 | 24 | 4 | 2 | -6.89 |
| src=H2|k=2.5|C=C2|H=H1|S=S0 | report | 0.68 | -0.50 | 0.63 | 0.34 | 20 | 8 | 7 | 1.87 |
| src=H2|k=2.5|C=C2|H=H1|S=S1 | report | 0.68 | -0.50 | 0.63 | 0.34 | 20 | 8 | 7 | 1.87 |
| src=H2|k=2.5|C=C2|H=H5|S=S0 | report | -0.36 | -0.39 | 0.83 | -0.17 | 18 | 8 | 6 | -0.50 |
| src=H2|k=2.5|C=C2|H=H5|S=S1 | report | -0.46 | -0.48 | -0.08 | -0.39 | 18 | 8 | 6 | -9.63 |
| src=H2|k=2.5|C=C2|H=H10|S=S0 | report | 0.28 | -0.89 | 0.71 | 0.15 | 18 | 7 | 6 | 8.83 |
| src=H2|k=2.5|C=C2|H=H10|S=S1 | report | -0.21 | -1.10 | 0.33 | -0.30 | 18 | 7 | 6 | -8.82 |

## Margin-call-day dips vs other dips (the pick's trades)

| group | trades | avg net pts per contract | p1 trades | p2 trades | p3 trades |
|---|---|---|---|---|---|
| margin-call-day dips (ES <= -1.5 sigma, gold down) | 15 | 22.32 | 7 | 5 | 3 |
| other dips | 215 | 0.29 | 134 | 57 | 24 |

## What the trend filter removes (same dip rule on the down-trend days)

p1: 160 trades, avg -1.01 net pts, Sharpe -0.10; p2: 39 trades, avg -1.64 net pts, Sharpe -0.15; p3: 1 trades, avg 75.07 net pts, Sharpe 0.83; all: 200 trades, avg -0.75 net pts, Sharpe -0.08.

GVZ stretch as the 2nd-contract signal instead (report only): Sharpe p1 0.40, p2 0.55, p3 -0.82, all 0.19 (53 trades on stretch days).

## The pick unchanged on Nasdaq / S&P (report only; 1 MNQ / 1 MES)

| market | trades | p1 Sharpe | p2 Sharpe | p3 Sharpe | all Sharpe | per year $ | avg $ a trade |
|---|---|---|---|---|---|---|---|
| NQ | 304 | 1.17 | 1.17 | 0.47 | 1.09 | 2,398.22 | 103.20 |
| ES | 289 | 0.24 | 1.15 | 0.92 | 0.50 | 855.74 | 38.64 |

## Luck tests
- (a) t-test on R per trade (net points / ATR14 of the signal day, per contract; 230 trades): t 1.44, p 0.1510; Bonferroni x 287,776 TRIALS.csv rows: p 1.000; x 120 SWING-family versions: p 1.000.
- (b) trade-order Monte Carlo (10,000 reshuffles, R): worst drop real 9.0 R, median 11.3, 95th percentile 18.0, worst 28.5 (final 23.0 R).
- (c) day-shift placebo (536 shifts of every signal series, s = 63, 68, ... sessions; family = 120 SWING versions of ideas 3-5): real whole-window Sharpe 0.54 vs placebo median 0.19 (95th 0.57); single p 0.067; family-wise p 0.974 (family max median 0.88).
- (d) deflated Sharpe (287,776 trials): 0.000 (needs >= 0.95; trial-adjusted bar 1.70 vs Sharpe 0.54).
- (e) random walk: the swing builders and the engine show no edge on synthetic random-walk minutes (tests/test_r8_t1_stage2.py::test_swing_rules_show_no_edge_on_random_walk_minutes; ../SYNTHETIC.md).

## Pass bar

- PASS: Sharpe >= 0.5 p1
- PASS: Sharpe >= 0.5 p2
- fail: Sharpe >= 0.5 p3
- fail: profitable p2 and p3
- fail: 30 trades per period
- PASS: profitable at 0.02%
- PASS: beats holding gold
- fail: day-shift family-wise p <= 0.05
- fail: Bonferroni p <= 0.05
- fail: deflated Sharpe >= 0.95

## How the user places it from Sydney
The decision is at the 17:00 New York gold close = 09:00 Sydney (Nov-Mar) / 07:00 Sydney (Apr-Oct), a morning check by hand: a few minutes before, look at the day's range (18:00 NY the evening before to now) and the 100-day average; buy 1 MGC (2 after a US margin-call day) with a market order before 17:00 New York; place the resting stop. Exits are checked at the same morning time each day (market order).
