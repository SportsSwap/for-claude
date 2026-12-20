# Idea 8 MFI-2 guarded - results (R6-T1b, data to 31 Dec 2025)

**Status: NEAR-MISS - failed Sharpe >= 0.5 in p2 and p3 (real cost); profitable in p2 and p3 (real cost); luck test: family-wise day-shuffle p <= 0.05; MFI extra bar: worst trade/month/drop cut >= 30%, avg trade <= 20% lower.**

Rules: ../DECLARATION.md. Pick (best robust p1 score on Nasdaq at real cost): `x=10,R=R2,H=10,F=F0`.
Hold time: average 3.1 trading days, median 2, longest 10 (entries and exits at the 16:00 New York close; stops rest overnight).

Versions with positive Nasdaq Sharpe at real cost: p1 72/72, p2 72/72, p3 27/72 (control versions not counted).

## Periods (pnl in % of price, Sharpe from daily pnl)

| cost | market | p1 trades | p1 sum % | p1 Sharpe | p2 trades | p2 sum % | p2 Sharpe | p3 trades | p3 sum % | p3 Sharpe | all trades | all sum % | all Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real | Nasdaq (MNQ) | 193 | 87.59 | 1.31 | 62 | 34.49 | 1.26 | 26 | -0.49 | -0.04 | 281 | 121.60 | 1.14 |
| real | S&P (MES) | 182 | 40.18 | 0.72 | 66 | 31.26 | 1.51 | 23 | -3.75 | -0.47 | 271 | 67.69 | 0.80 |
| 0.005% | Nasdaq (MNQ) | 193 | 90.65 | 1.35 | 62 | 34.67 | 1.27 | 26 | -0.48 | -0.04 | 281 | 124.83 | 1.17 |
| 0.005% | S&P (MES) | 182 | 44.99 | 0.80 | 66 | 32.06 | 1.55 | 23 | -3.58 | -0.45 | 271 | 73.47 | 0.87 |
| 0.02% | Nasdaq (MNQ) | 193 | 87.75 | 1.31 | 62 | 33.74 | 1.24 | 26 | -0.87 | -0.07 | 281 | 120.62 | 1.13 |
| 0.02% | S&P (MES) | 182 | 42.26 | 0.75 | 66 | 31.07 | 1.51 | 23 | -3.93 | -0.49 | 271 | 69.40 | 0.82 |

## Dollars for 1 contract (real costs: MNQ 1.12 pts a round trip at $2/pt; MES 0.75 pts at $5/pt)

| market | trades | total | per_year_avg | worst_month | max_drop | longest_losing_streak | worst_trade | avg_trade | win | without_top1pct |
|---|---|---|---|---|---|---|---|---|---|---|
| MNQ | 281 | 21,122 | 1,615 | -3,859 | 3,884 | 4 | -2,840 | 75.17 | 0.75 | 17,719 |
| MES | 271 | 10,660 | 814.89 | -1,902 | 2,878 | 3 | -1,231 | 39.34 | 0.73 | 8,318 |

Long only, so there are no sells (buys = all trades). `without_top1pct` = total $ after removing the best 1% of trades. There are no profit-target limit orders, so the touch-only target variant does not apply.

## Per year

| year | MNQ $ | MES $ | Nasdaq Sharpe | trades |
|---|---|---|---|---|
| 2012 | 91.78 | 86.25 |  | 3 |
| 2013 | 639.66 | 618.75 | 4.55 | 16 |
| 2014 | 908.96 | 515.00 | 2.16 | 21 |
| 2015 | 706.02 | 796.25 | 1.08 | 27 |
| 2016 | 718.98 | 502.50 | 1.07 | 23 |
| 2017 | 1,853 | 971.25 | 3.72 | 21 |
| 2018 | -1,415 | -1,754 | -1.12 | 17 |
| 2019 | 2,185 | 1,454 | 1.67 | 24 |
| 2020 | 2,202 | -530.00 | 1.04 | 22 |
| 2021 | 6,054 | 3,916 | 2.71 | 25 |
| 2022 | -1,628 | 1,119 | -0.36 | 19 |
| 2023 | 3,605 | 931.25 | 1.72 | 22 |
| 2024 | 5,887 | 2,214 | 1.91 | 23 |
| 2025 | -686.82 | -180.00 | -0.26 | 18 |

## Against the baselines (same data, same costs, Nasdaq Sharpe; $ for 1 contract)

| rule | Sharpe p1 | Sharpe p2 | Sharpe p3 | Sharpe all | MNQ $/yr | worst month $ | worst drop $ | worst trade $ | trades | MES $/yr | MES Sharpe all |
|---|---|---|---|---|---|---|---|---|---|---|---|
| THIS PICK | 1.31 | 1.26 | -0.04 | 1.14 | 1,615 | -3,859 | 3,884 | -2,840 | 281 | 814.89 | 0.80 |
| B1 round-3 Dip buy + VIX stretch | 1.21 | 1.33 | 1.13 | 1.21 | 1,712 | -2,217 | 2,217 | -1,572 | 161 | 947.69 | 0.74 |
| B2 plain IBS < 0.2 | 1.84 | 1.03 | 1.92 | 1.60 | 3,450 | -2,735 | 3,966 | -3,552 | 388 | 1,489 | 0.87 |
| round-4 MFI rule (x10, no filter, cap 10) | 1.18 | 1.17 | 0.65 | 1.10 | 2,030 | -3,032 | 3,884 | -2,840 | 311 | 1,258 | 0.99 |

Holding the Nasdaq (close to close, same days): whole-span Sharpe 0.95.

## The user's MFI worry: does it lose less when it loses? (vs the round-4 MFI rule, 1 MNQ)

Worst trade cut 0%, worst month cut -27%, worst drop cut 0%; average trade -12%. Round-4 rule here: worst trade $-2,840, worst month $-3,032, worst drop $3,884. Bar (>= 30% cut on all three, average trade no more than 20% lower): no.

## What the filters remove / add (Nasdaq, 1 MNQ, real cost)

**Trades shared with plain IBS < 0.2 vs trades only this rule takes**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| also IBS<0.2 | p1 | 38 | 119.13 | 4,527 |
| also IBS<0.2 | p2+p3 | 29 | 163.43 | 4,740 |
| only this rule | p1 | 155 | 42.93 | 6,654 |
| only this rule | p2+p3 | 59 | 88.16 | 5,201 |

**Regime filter R2: trades it removes (skip days) vs keeps (twin without the filter)**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| kept | p1 | 193 | 57.93 | 11,181 |
| kept | p2+p3 | 87 | 107.57 | 9,359 |
| removed | p1 | 14 | 114.76 | 1,607 |
| removed | p2+p3 | 17 | 259.20 | 4,406 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 281, t 4.08, p 5.8e-05; Bonferroni x284,764 (all lab trials) p 1; x624 (this family) p 0.0362.
- Trade-order Monte Carlo (10,000): real drop 9.5 R; reshuffled median 10.3, 5-95% 7.2-16.3, worst 30.8 R.
- Deflated Sharpe probability 0.233 (threshold Sharpe 1.37 for 284,764 trials).
- Day-shuffle market-structure null: real p2+p3 Sharpe (daily-bar sim) 0.87; single p 0.188; family-wise p over all 624 versions 0.955 (1000 shuffles).
- Day-shift placebo: single p 0.356; family-wise p 0.997 (626 shifts).
- Random walk: the whole family on driftless random-walk bars shows no edge (tests/test_r6_t1b_rw.py; ../RANDOM_WALK.md).

## Verdict checks

- Sharpe >= 0.5 in p2 and p3 (real cost): no
- profitable in p2 and p3 (real cost): no
- profitable at 0.02% (whole span): yes
- luck test: family-wise day-shuffle p <= 0.05: no
- MFI extra bar: worst trade/month/drop cut >= 30%, avg trade <= 20% lower: no

Also reported (not part of the pass bar):
- >= 30 trades in each period: no
- Bonferroni t-test p <= 0.05 (x284,764 trials): no
- Bonferroni t-test p <= 0.05 (x624, this family): yes
- deflated Sharpe probability >= 0.95: no
- day-shift placebo family-wise p <= 0.05: no
- beats holding the Nasdaq (whole-span Sharpe): yes
- works on the S&P too (MES p2 and p3 profitable): no
- beats B1 (VIX stretch) on whole-span Sharpe: no
- beats B2 (plain IBS) on whole-span Sharpe: no
