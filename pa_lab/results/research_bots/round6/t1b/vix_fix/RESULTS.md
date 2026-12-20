# Idea 9 Williams VIX Fix dip - results (R6-T1b, data to 31 Dec 2025)

**Status: NEAR-MISS - failed Sharpe >= 0.5 in p2 and p3 (real cost); luck test: family-wise day-shuffle p <= 0.05.**

Rules: ../DECLARATION.md. Pick (best robust p1 score on Nasdaq at real cost): `ent=signal,ibsf=ibs0.3,kind=pdh,H=10,k=3.0`.
Hold time: average 3.3 trading days, median 3, longest 9 (entries and exits at the 16:00 New York close; stops rest overnight).

Versions with positive Nasdaq Sharpe at real cost: p1 44/48, p2 45/48, p3 33/48 (control versions not counted).

## Periods (pnl in % of price, Sharpe from daily pnl)

| cost | market | p1 trades | p1 sum % | p1 Sharpe | p2 trades | p2 sum % | p2 Sharpe | p3 trades | p3 sum % | p3 Sharpe | all trades | all sum % | all Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real | Nasdaq (MNQ) | 72 | 69.35 | 0.95 | 28 | 7.46 | 0.44 | 12 | 17.01 | 0.97 | 112 | 93.81 | 0.85 |
| real | S&P (MES) | 73 | 64.82 | 1.01 | 30 | 11.81 | 0.92 | 12 | 12.75 | 1.02 | 115 | 89.37 | 0.98 |
| 0.005% | Nasdaq (MNQ) | 72 | 70.51 | 0.97 | 28 | 7.55 | 0.45 | 12 | 17.02 | 0.97 | 112 | 95.08 | 0.86 |
| 0.005% | S&P (MES) | 73 | 66.76 | 1.03 | 30 | 12.19 | 0.94 | 12 | 12.84 | 1.03 | 115 | 91.79 | 1.01 |
| 0.02% | Nasdaq (MNQ) | 72 | 69.43 | 0.96 | 28 | 7.13 | 0.42 | 12 | 16.84 | 0.96 | 112 | 93.40 | 0.85 |
| 0.02% | S&P (MES) | 73 | 65.67 | 1.02 | 30 | 11.74 | 0.91 | 12 | 12.66 | 1.02 | 115 | 90.07 | 0.99 |

## Dollars for 1 contract (real costs: MNQ 1.12 pts a round trip at $2/pt; MES 0.75 pts at $5/pt)

| market | trades | total | per_year_avg | worst_month | max_drop | longest_losing_streak | worst_trade | avg_trade | win | without_top1pct |
|---|---|---|---|---|---|---|---|---|---|---|
| MNQ | 112 | 16,959 | 1,296 | -1,772 | 3,287 | 5 | -2,612 | 151.42 | 0.76 | 11,691 |
| MES | 115 | 14,603 | 1,116 | -905.00 | 1,703 | 3 | -1,237 | 126.98 | 0.77 | 11,571 |

Long only, so there are no sells (buys = all trades). `without_top1pct` = total $ after removing the best 1% of trades. There are no profit-target limit orders, so the touch-only target variant does not apply.

## Per year

| year | MNQ $ | MES $ | Nasdaq Sharpe | trades |
|---|---|---|---|---|
| 2012 | 104.76 | 0.00 |  | 1 |
| 2013 | 276.78 | 256.25 | 1.74 | 3 |
| 2014 | 828.14 | 104.82 | 1.78 | 14 |
| 2015 | 274.87 | 1,055 | 0.36 | 8 |
| 2016 | 799.84 | 321.25 | 2.29 | 9 |
| 2017 | 668.06 | 631.25 | 1.90 | 6 |
| 2018 | 1,667 | 95.00 | 1.76 | 9 |
| 2019 | -1,047 | 119.64 | -1.03 | 5 |
| 2020 | 2,246 | 3,582 | 1.00 | 9 |
| 2021 | 3,331 | 3,118 | 2.39 | 9 |
| 2022 | -1,087 | 33.30 | -0.44 | 15 |
| 2023 | 2,200 | 1,641 | 1.80 | 8 |
| 2024 | 909.73 | 259.91 | 0.26 | 9 |
| 2025 | 5,788 | 3,385 | 1.21 | 7 |

## Against the baselines (same data, same costs, Nasdaq Sharpe; $ for 1 contract)

| rule | Sharpe p1 | Sharpe p2 | Sharpe p3 | Sharpe all | MNQ $/yr | worst month $ | worst drop $ | worst trade $ | trades | MES $/yr | MES Sharpe all |
|---|---|---|---|---|---|---|---|---|---|---|---|
| THIS PICK | 0.95 | 0.44 | 0.97 | 0.85 | 1,296 | -1,772 | 3,287 | -2,612 | 112 | 1,116 | 0.98 |
| B1 round-3 Dip buy + VIX stretch | 1.21 | 1.33 | 1.13 | 1.21 | 1,712 | -2,217 | 2,217 | -1,572 | 161 | 947.69 | 0.74 |
| B2 plain IBS < 0.2 | 1.84 | 1.03 | 1.92 | 1.60 | 3,450 | -2,735 | 3,966 | -3,552 | 388 | 1,489 | 0.87 |

Holding the Nasdaq (close to close, same days): whole-span Sharpe 0.95.

## What the filters remove / add (Nasdaq, 1 MNQ, real cost)

**Trades shared with plain IBS < 0.2 vs trades only this rule takes**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| also IBS<0.2 | p1 | 57 | 164.19 | 9,359 |
| also IBS<0.2 | p2+p3 | 31 | 329.71 | 10,221 |
| only this rule | p1 | 15 | -73.49 | -1,102 |
| only this rule | p2+p3 | 9 | -168.70 | -1,518 |

**Without the IBS < 0.3 filter**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| kept | p1 | 43 | 87.80 | 3,775 |
| kept | p2+p3 | 26 | 272.46 | 7,084 |
| removed | p1 | 86 | 7.93 | 681.93 |
| removed | p2+p3 | 48 | 51.04 | 2,450 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 112, t 2.88, p 0.0047; Bonferroni x284,764 (all lab trials) p 1; x624 (this family) p 1.
- Trade-order Monte Carlo (10,000): real drop 11.8 R; reshuffled median 8.9, 5-95% 6.0-14.4, worst 23.4 R.
- Deflated Sharpe probability 0.031 (threshold Sharpe 1.37 for 284,764 trials).
- Day-shuffle market-structure null: real p2+p3 Sharpe (daily-bar sim) 0.61; single p 0.228; family-wise p over all 624 versions 0.998 (1000 shuffles).
- Day-shift placebo: single p 0.236; family-wise p 1.000 (626 shifts).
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
