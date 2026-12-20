# Idea 7 Lower band + IBS - results (R6-T1b, data to 31 Dec 2025)

**Status: NEAR-MISS - failed Sharpe >= 0.5 in p2 and p3 (real cost); luck test: family-wise day-shuffle p <= 0.05.**

Rules: ../DECLARATION.md. Pick (best robust p1 score on Nasdaq at real cost): `n_h=10,n_r=20,m=2.0,theta=0.25,gate=off,kind=ibs,H=10,k=6.0`.
Hold time: average 3.0 trading days, median 2, longest 10 (entries and exits at the 16:00 New York close; stops rest overnight).

Versions with positive Nasdaq Sharpe at real cost: p1 192/192, p2 192/192, p3 192/192 (control versions not counted).

## Periods (pnl in % of price, Sharpe from daily pnl)

| cost | market | p1 trades | p1 sum % | p1 Sharpe | p2 trades | p2 sum % | p2 Sharpe | p3 trades | p3 sum % | p3 Sharpe | all trades | all sum % | all Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real | Nasdaq (MNQ) | 132 | 116.59 | 1.26 | 60 | 30.28 | 1.30 | 20 | 13.47 | 0.28 | 212 | 160.34 | 1.17 |
| real | S&P (MES) | 121 | 59.27 | 0.75 | 52 | 24.28 | 1.24 | 15 | 10.83 | 0.52 | 188 | 94.37 | 0.83 |
| 0.005% | Nasdaq (MNQ) | 132 | 118.66 | 1.28 | 60 | 30.47 | 1.31 | 20 | 13.48 | 0.28 | 212 | 162.60 | 1.18 |
| 0.005% | S&P (MES) | 121 | 62.53 | 0.79 | 52 | 24.93 | 1.26 | 15 | 10.94 | 0.53 | 188 | 98.40 | 0.86 |
| 0.02% | Nasdaq (MNQ) | 132 | 116.68 | 1.26 | 60 | 29.57 | 1.28 | 20 | 13.18 | 0.26 | 212 | 159.42 | 1.16 |
| 0.02% | S&P (MES) | 121 | 60.71 | 0.77 | 52 | 24.15 | 1.23 | 15 | 10.72 | 0.51 | 188 | 95.58 | 0.84 |

## Dollars for 1 contract (real costs: MNQ 1.12 pts a round trip at $2/pt; MES 0.75 pts at $5/pt)

| market | trades | total | per_year_avg | worst_month | max_drop | longest_losing_streak | worst_trade | avg_trade | win | without_top1pct |
|---|---|---|---|---|---|---|---|---|---|---|
| MNQ | 212 | 27,097 | 2,071 | -2,605 | 4,567 | 3 | -3,693 | 127.82 | 0.69 | 22,261 |
| MES | 188 | 14,273 | 1,091 | -1,477 | 3,487 | 4 | -1,658 | 75.92 | 0.71 | 12,065 |

Long only, so there are no sells (buys = all trades). `without_top1pct` = total $ after removing the best 1% of trades. There are no profit-target limit orders, so the touch-only target variant does not apply.

## Per year

| year | MNQ $ | MES $ | Nasdaq Sharpe | trades |
|---|---|---|---|---|
| 2012 | 104.76 | 72.50 |  | 1 |
| 2013 | 495.10 | 142.50 | 2.38 | 10 |
| 2014 | 633.88 | 332.50 | 1.59 | 13 |
| 2015 | 677.38 | 1,424 | 0.68 | 24 |
| 2016 | 644.36 | 735.00 | 1.67 | 11 |
| 2017 | 1,481 | 1,146 | 2.76 | 11 |
| 2018 | 1,646 | -2,631 | 1.07 | 20 |
| 2019 | 1,085 | -50.89 | 0.75 | 11 |
| 2020 | 5,733 | 4,726 | 1.69 | 17 |
| 2021 | 3,411 | 1,094 | 1.56 | 18 |
| 2022 | 4,443 | 3,665 | 1.30 | 31 |
| 2023 | 4,298 | 1,048 | 2.31 | 17 |
| 2024 | -663.76 | 1,428 | -0.10 | 13 |
| 2025 | 3,107 | 1,141 | 1.07 | 15 |

## Against the baselines (same data, same costs, Nasdaq Sharpe; $ for 1 contract)

| rule | Sharpe p1 | Sharpe p2 | Sharpe p3 | Sharpe all | MNQ $/yr | worst month $ | worst drop $ | worst trade $ | trades | MES $/yr | MES Sharpe all |
|---|---|---|---|---|---|---|---|---|---|---|---|
| THIS PICK | 1.26 | 1.30 | 0.28 | 1.17 | 2,071 | -2,605 | 4,567 | -3,693 | 212 | 1,091 | 0.83 |
| B1 round-3 Dip buy + VIX stretch | 1.21 | 1.33 | 1.13 | 1.21 | 1,712 | -2,217 | 2,217 | -1,572 | 161 | 947.69 | 0.74 |
| B2 plain IBS < 0.2 | 1.84 | 1.03 | 1.92 | 1.60 | 3,450 | -2,735 | 3,966 | -3,552 | 388 | 1,489 | 0.87 |

Holding the Nasdaq (close to close, same days): whole-span Sharpe 0.95.

## What the filters remove / add (Nasdaq, 1 MNQ, real cost)

**Trades shared with plain IBS < 0.2 vs trades only this rule takes**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| also IBS<0.2 | p1 | 113 | 153.06 | 17,296 |
| also IBS<0.2 | p2+p3 | 75 | 141.99 | 10,649 |
| only this rule | p1 | 19 | -77.14 | -1,466 |
| only this rule | p2+p3 | 5 | 123.46 | 617.30 |

**Band-only twin (no IBS condition), split by IBS < 0.25 (kept) vs not (removed)**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| kept | p1 | 79 | 69.74 | 5,509 |
| kept | p2+p3 | 44 | 197.79 | 8,703 |
| removed | p1 | 133 | 37.29 | 4,960 |
| removed | p2+p3 | 82 | 44.51 | 3,650 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 212, t 4.28, p 2.8e-05; Bonferroni x284,764 (all lab trials) p 1; x624 (this family) p 0.0174.
- Trade-order Monte Carlo (10,000): real drop 7.6 R; reshuffled median 9.8, 5-95% 6.9-15.6, worst 31.5 R.
- Deflated Sharpe probability 0.245 (threshold Sharpe 1.37 for 284,764 trials).
- Day-shuffle market-structure null: real p2+p3 Sharpe (daily-bar sim) 0.87; single p 0.160; family-wise p over all 624 versions 0.955 (1000 shuffles).
- Day-shift placebo: single p 0.270; family-wise p 0.997 (626 shifts).
- Random walk: the whole family on driftless random-walk bars shows no edge (tests/test_r6_t1b_rw.py; ../RANDOM_WALK.md).

## Verdict checks

- Sharpe >= 0.5 in p2 and p3 (real cost): no
- profitable in p2 and p3 (real cost): yes
- profitable at 0.02% (whole span): yes
- luck test: family-wise day-shuffle p <= 0.05: no

Also reported (not part of the pass bar):
- >= 30 trades in each period: no
- Bonferroni t-test p <= 0.05 (x284,764 trials): no
- Bonferroni t-test p <= 0.05 (x624, this family): yes
- deflated Sharpe probability >= 0.95: no
- day-shift placebo family-wise p <= 0.05: no
- beats holding the Nasdaq (whole-span Sharpe): yes
- works on the S&P too (MES p2 and p3 profitable): yes
- beats B1 (VIX stretch) on whole-span Sharpe: no
- beats B2 (plain IBS) on whole-span Sharpe: no
