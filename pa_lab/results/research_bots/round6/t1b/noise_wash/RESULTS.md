# Idea 11 Noise-band washout - results (R6-T1b, data to 31 Dec 2025)

**Status: PASSED all but luck test.**

Rules: ../DECLARATION.md. Pick (best robust p1 score on Nasdaq at real cost): `N=14,z=2.0,vix=off,kind=ma5,H=5,k=3.0`.
Hold time: average 2.8 trading days, median 3, longest 5 (entries and exits at the 16:00 New York close; stops rest overnight).

Versions with positive Nasdaq Sharpe at real cost: p1 48/48, p2 48/48, p3 48/48 (control versions not counted).

## Periods (pnl in % of price, Sharpe from daily pnl)

| cost | market | p1 trades | p1 sum % | p1 Sharpe | p2 trades | p2 sum % | p2 Sharpe | p3 trades | p3 sum % | p3 Sharpe | all trades | all sum % | all Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real | Nasdaq (MNQ) | 125 | 99.52 | 1.32 | 33 | 12.74 | 0.53 | 23 | 16.85 | 0.96 | 181 | 129.11 | 1.10 |
| real | S&P (MES) | 115 | 75.38 | 1.25 | 37 | 10.24 | 0.51 | 21 | 10.61 | 0.76 | 173 | 96.23 | 1.02 |
| 0.005% | Nasdaq (MNQ) | 125 | 101.58 | 1.34 | 33 | 12.83 | 0.54 | 23 | 16.86 | 0.96 | 181 | 131.27 | 1.12 |
| 0.005% | S&P (MES) | 115 | 78.48 | 1.29 | 37 | 10.68 | 0.54 | 21 | 10.77 | 0.77 | 173 | 99.93 | 1.05 |
| 0.02% | Nasdaq (MNQ) | 125 | 99.71 | 1.32 | 33 | 12.33 | 0.52 | 23 | 16.52 | 0.94 | 181 | 128.56 | 1.10 |
| 0.02% | S&P (MES) | 115 | 76.75 | 1.27 | 37 | 10.12 | 0.51 | 21 | 10.46 | 0.75 | 173 | 97.33 | 1.03 |

## Dollars for 1 contract (real costs: MNQ 1.12 pts a round trip at $2/pt; MES 0.75 pts at $5/pt)

| market | trades | total | per_year_avg | worst_month | max_drop | longest_losing_streak | worst_trade | avg_trade | win | without_top1pct |
|---|---|---|---|---|---|---|---|---|---|---|
| MNQ | 181 | 20,573 | 1,573 | -1,642 | 3,661 | 2 | -2,612 | 113.66 | 0.75 | 15,503 |
| MES | 173 | 14,158 | 1,082 | -1,165 | 2,039 | 3 | -1,237 | 81.84 | 0.76 | 11,464 |

Long only, so there are no sells (buys = all trades). `without_top1pct` = total $ after removing the best 1% of trades. There are no profit-target limit orders, so the touch-only target variant does not apply.

## Per year

| year | MNQ $ | MES $ | Nasdaq Sharpe | trades |
|---|---|---|---|---|
| 2012 | 0.00 | 0.00 |  | 0 |
| 2013 | 1,003 | 1,309 | 2.21 | 11 |
| 2014 | 880.96 | -260.18 | 1.79 | 21 |
| 2015 | 1,313 | 1,738 | 1.31 | 19 |
| 2016 | 578.62 | 153.75 | 1.16 | 12 |
| 2017 | 718.34 | 638.75 | 1.43 | 9 |
| 2018 | 911.68 | 744.64 | 0.84 | 18 |
| 2019 | 1,171 | 276.34 | 1.90 | 9 |
| 2020 | 4,259 | 3,585 | 1.72 | 18 |
| 2021 | 155.75 | 939.46 | 0.06 | 11 |
| 2022 | 685.17 | 237.32 | 0.36 | 13 |
| 2023 | 1,912 | 508.04 | 1.22 | 10 |
| 2024 | 1,775 | 1,697 | 0.48 | 16 |
| 2025 | 5,209 | 2,592 | 1.13 | 14 |

## Against the baselines (same data, same costs, Nasdaq Sharpe; $ for 1 contract)

| rule | Sharpe p1 | Sharpe p2 | Sharpe p3 | Sharpe all | MNQ $/yr | worst month $ | worst drop $ | worst trade $ | trades | MES $/yr | MES Sharpe all |
|---|---|---|---|---|---|---|---|---|---|---|---|
| THIS PICK | 1.32 | 0.53 | 0.96 | 1.10 | 1,573 | -1,642 | 3,661 | -2,612 | 181 | 1,082 | 1.02 |
| B1 round-3 Dip buy + VIX stretch | 1.21 | 1.33 | 1.13 | 1.21 | 1,712 | -2,217 | 2,217 | -1,572 | 161 | 947.69 | 0.74 |
| B2 plain IBS < 0.2 | 1.84 | 1.03 | 1.92 | 1.60 | 3,450 | -2,735 | 3,966 | -3,552 | 388 | 1,489 | 0.87 |

Holding the Nasdaq (close to close, same days): whole-span Sharpe 0.95.

## What the filters remove / add (Nasdaq, 1 MNQ, real cost)

**Trades shared with plain IBS < 0.2 vs trades only this rule takes**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| also IBS<0.2 | p1 | 95 | 113.08 | 10,743 |
| also IBS<0.2 | p2+p3 | 46 | 220.37 | 10,137 |
| only this rule | p1 | 30 | 4.96 | 148.91 |
| only this rule | p2+p3 | 10 | -45.65 | -456.51 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 181, t 3.84, p 0.00017; Bonferroni x284,764 (all lab trials) p 1; x624 (this family) p 0.106.
- Trade-order Monte Carlo (10,000): real drop 5.3 R; reshuffled median 9.2, 5-95% 6.3-14.6, worst 24.7 R.
- Deflated Sharpe probability 0.171 (threshold Sharpe 1.37 for 284,764 trials).
- Day-shuffle market-structure null: real p2+p3 Sharpe (daily-bar sim) 0.68; single p 0.214; family-wise p over all 624 versions 0.994 (1000 shuffles).
- Day-shift placebo: single p 0.241; family-wise p 1.000 (626 shifts).
- Random walk: the whole family on driftless random-walk bars shows no edge (tests/test_r6_t1b_rw.py; ../RANDOM_WALK.md).

## Verdict checks

- Sharpe >= 0.5 in p2 and p3 (real cost): yes
- profitable in p2 and p3 (real cost): yes
- profitable at 0.02% (whole span): yes
- luck test: family-wise day-shuffle p <= 0.05: no

Also reported (not part of the pass bar):
- >= 30 trades in each period: no
- Bonferroni t-test p <= 0.05 (x284,764 trials): no
- Bonferroni t-test p <= 0.05 (x624, this family): no
- deflated Sharpe probability >= 0.95: no
- day-shift placebo family-wise p <= 0.05: no
- beats holding the Nasdaq (whole-span Sharpe): yes
- works on the S&P too (MES p2 and p3 profitable): yes
- beats B1 (VIX stretch) on whole-span Sharpe: no
- beats B2 (plain IBS) on whole-span Sharpe: no
