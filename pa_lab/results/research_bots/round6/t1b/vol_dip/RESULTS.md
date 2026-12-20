# Idea 6 Volume-confirmed dip - results (R6-T1b, data to 31 Dec 2025)

**Status: NEAR-MISS - failed Sharpe >= 0.5 in p2 and p3 (real cost); luck test: family-wise day-shuffle p <= 0.05.**

Rules: ../DECLARATION.md. Pick (best robust p1 score on Nasdaq at real cost): `sig=ibs0.2,r=1.2,gate=off,ctrl=0,kind=ma5,H=10,k=6.0`.
Hold time: average 3.4 trading days, median 3, longest 10 (entries and exits at the 16:00 New York close; stops rest overnight).

Versions with positive Nasdaq Sharpe at real cost: p1 142/162, p2 124/162, p3 162/162 (control versions not counted).

## Periods (pnl in % of price, Sharpe from daily pnl)

| cost | market | p1 trades | p1 sum % | p1 Sharpe | p2 trades | p2 sum % | p2 Sharpe | p3 trades | p3 sum % | p3 Sharpe | all trades | all sum % | all Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real | Nasdaq (MNQ) | 89 | 75.33 | 1.18 | 31 | 0.18 | 0.00 | 14 | 7.50 | 0.84 | 134 | 83.01 | 0.82 |
| real | S&P (MES) | 86 | 17.02 | 0.21 | 35 | 0.96 | 0.04 | 12 | 10.36 | 1.96 | 133 | 28.35 | 0.26 |
| 0.005% | Nasdaq (MNQ) | 89 | 76.74 | 1.20 | 31 | 0.26 | 0.01 | 14 | 7.50 | 0.84 | 134 | 84.50 | 0.83 |
| 0.005% | S&P (MES) | 86 | 19.37 | 0.24 | 35 | 1.38 | 0.06 | 12 | 10.45 | 1.97 | 133 | 31.20 | 0.28 |
| 0.02% | Nasdaq (MNQ) | 89 | 75.40 | 1.18 | 31 | -0.20 | -0.01 | 14 | 7.29 | 0.82 | 134 | 82.49 | 0.81 |
| 0.02% | S&P (MES) | 86 | 18.08 | 0.22 | 35 | 0.86 | 0.03 | 12 | 10.27 | 1.95 | 133 | 29.21 | 0.26 |

## Dollars for 1 contract (real costs: MNQ 1.12 pts a round trip at $2/pt; MES 0.75 pts at $5/pt)

| market | trades | total | per_year_avg | worst_month | max_drop | longest_losing_streak | worst_trade | avg_trade | win | without_top1pct |
|---|---|---|---|---|---|---|---|---|---|---|
| MNQ | 134 | 13,790 | 1,054 | -3,416 | 4,457 | 3 | -3,552 | 102.91 | 0.75 | 11,054 |
| MES | 133 | 4,979 | 380.64 | -1,914 | 4,053 | 3 | -2,552 | 37.44 | 0.71 | 3,467 |

Long only, so there are no sells (buys = all trades). `without_top1pct` = total $ after removing the best 1% of trades. There are no profit-target limit orders, so the touch-only target variant does not apply.

## Per year

| year | MNQ $ | MES $ | Nasdaq Sharpe | trades |
|---|---|---|---|---|
| 2012 | 0.00 | 0.00 |  | 0 |
| 2013 | 401.32 | 695.00 | 2.82 | 7 |
| 2014 | 640.88 | 550.00 | 1.36 | 13 |
| 2015 | 416.24 | 446.96 | 0.45 | 10 |
| 2016 | 733.34 | 427.50 | 2.27 | 9 |
| 2017 | 1,296 | 652.50 | 2.44 | 11 |
| 2018 | -1,259 | -1,479 | -0.91 | 12 |
| 2019 | 1,009 | 246.61 | 1.86 | 7 |
| 2020 | 5,603 | -1,634 | 2.55 | 12 |
| 2021 | 1,851 | 1,996 | 2.16 | 10 |
| 2022 | -3,639 | 92.50 | -0.81 | 10 |
| 2023 | 1,549 | -383.75 | 1.15 | 11 |
| 2024 | 4,194 | 2,132 | 1.95 | 11 |
| 2025 | 993.86 | 1,236 | 0.33 | 11 |

## Against the baselines (same data, same costs, Nasdaq Sharpe; $ for 1 contract)

| rule | Sharpe p1 | Sharpe p2 | Sharpe p3 | Sharpe all | MNQ $/yr | worst month $ | worst drop $ | worst trade $ | trades | MES $/yr | MES Sharpe all |
|---|---|---|---|---|---|---|---|---|---|---|---|
| THIS PICK | 1.18 | 0.00 | 0.84 | 0.82 | 1,054 | -3,416 | 4,457 | -3,552 | 134 | 380.64 | 0.26 |
| B1 round-3 Dip buy + VIX stretch | 1.21 | 1.33 | 1.13 | 1.21 | 1,712 | -2,217 | 2,217 | -1,572 | 161 | 947.69 | 0.74 |
| B2 plain IBS < 0.2 | 1.84 | 1.03 | 1.92 | 1.60 | 3,450 | -2,735 | 3,966 | -3,552 | 388 | 1,489 | 0.87 |

Holding the Nasdaq (close to close, same days): whole-span Sharpe 0.95.

## What the filters remove / add (Nasdaq, 1 MNQ, real cost)

**Trades shared with plain IBS < 0.2 vs trades only this rule takes**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| also IBS<0.2 | p1 | 89 | 118.98 | 10,589 |
| also IBS<0.2 | p2+p3 | 45 | 71.12 | 3,200 |
| only this rule | p1 | 0 |  | 0.00 |
| only this rule | p2+p3 | 0 |  | 0.00 |

**The same dip without the volume condition, split by relative volume >= 1.2 (kept) vs below (removed)**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| loud (kept) | p1 | 71 | 120.15 | 8,531 |
| loud (kept) | p2+p3 | 36 | 1.50 | 53.93 |
| removed | p1 | 153 | 99.75 | 15,262 |
| removed | p2+p3 | 86 | 186.78 | 16,063 |

**Quiet-dip control (relative volume < 0.8, otherwise the same rule): whole span**

| trades | avg $ | $ a year | worst drop $ |
|---|---|---|---|
| 92 | 41.32 | 290.60 | 3,177 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 134, t 3.31, p 0.0012; Bonferroni x284,764 (all lab trials) p 1; x624 (this family) p 0.75.
- Trade-order Monte Carlo (10,000): real drop 8.6 R; reshuffled median 9.4, 5-95% 6.3-14.9, worst 25.2 R.
- Deflated Sharpe probability 0.046 (threshold Sharpe 1.37 for 284,764 trials).
- Day-shuffle market-structure null: real p2+p3 Sharpe (daily-bar sim) 0.20; single p 0.599; family-wise p over all 624 versions 0.999 (1000 shuffles).
- Day-shift placebo: single p 0.737; family-wise p 1.000 (626 shifts).
- Random walk: the whole family on driftless random-walk bars shows no edge (tests/test_r6_t1b_rw.py; ../RANDOM_WALK.md).

## Verdict checks

- Sharpe >= 0.5 in p2 and p3 (real cost): no
- profitable in p2 and p3 (real cost): yes
- profitable at 0.02% (whole span): yes
- luck test: family-wise day-shuffle p <= 0.05: no

Also reported (not part of the pass bar):
- >= 30 trades in each period: no
- Bonferroni t-test p <= 0.05 (x284,764 trials): no
- Bonferroni t-test p <= 0.05 (x624, this family): no
- deflated Sharpe probability >= 0.95: no
- day-shift placebo family-wise p <= 0.05: no
- beats holding the Nasdaq (whole-span Sharpe): no
- works on the S&P too (MES p2 and p3 profitable): yes
- beats B1 (VIX stretch) on whole-span Sharpe: no
- beats B2 (plain IBS) on whole-span Sharpe: no
