# Idea 10 Three-index washout vote - results (R6-T1b, data to 31 Dec 2025)

**Status: PASSED all but luck test.**

Rules: ../DECLARATION.md. Pick (best robust p1 score on Nasdaq at real cost): `V=3,size=flat,kind=ma5,H=7,k=6.0`.
Hold time: average 2.8 trading days, median 2, longest 7 (entries and exits at the 16:00 New York close; stops rest overnight).

Versions with positive Nasdaq Sharpe at real cost: p1 24/24, p2 24/24, p3 24/24 (control versions not counted).

## Periods (pnl in % of price, Sharpe from daily pnl)

| cost | market | p1 trades | p1 sum % | p1 Sharpe | p2 trades | p2 sum % | p2 Sharpe | p3 trades | p3 sum % | p3 Sharpe | all trades | all sum % | all Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real | Nasdaq (MNQ) | 209 | 116.63 | 1.23 | 97 | 47.94 | 1.12 | 36 | 17.53 | 1.47 | 342 | 182.09 | 1.20 |
| real | S&P (MES) | 221 | 77.14 | 0.90 | 96 | 33.22 | 0.97 | 36 | 11.87 | 1.31 | 353 | 122.23 | 0.94 |
| 0.005% | Nasdaq (MNQ) | 209 | 119.87 | 1.26 | 97 | 48.23 | 1.13 | 36 | 17.53 | 1.47 | 342 | 185.63 | 1.22 |
| 0.005% | S&P (MES) | 221 | 83.03 | 0.97 | 96 | 34.40 | 1.00 | 36 | 12.15 | 1.34 | 353 | 129.58 | 0.99 |
| 0.02% | Nasdaq (MNQ) | 209 | 116.73 | 1.23 | 97 | 46.78 | 1.09 | 36 | 16.99 | 1.43 | 342 | 180.50 | 1.19 |
| 0.02% | S&P (MES) | 221 | 79.72 | 0.93 | 96 | 32.96 | 0.96 | 36 | 11.61 | 1.28 | 353 | 124.28 | 0.95 |

## Dollars for 1 contract (real costs: MNQ 1.12 pts a round trip at $2/pt; MES 0.75 pts at $5/pt)

| market | trades | total | per_year_avg | worst_month | max_drop | longest_losing_streak | worst_trade | avg_trade | win | without_top1pct |
|---|---|---|---|---|---|---|---|---|---|---|
| MNQ | 342 | 35,033 | 2,678 | -2,733 | 3,552 | 4 | -3,552 | 102.43 | 0.74 | 29,678 |
| MES | 353 | 19,567 | 1,496 | -2,220 | 3,036 | 4 | -2,220 | 55.43 | 0.75 | 16,053 |

Long only, so there are no sells (buys = all trades). `without_top1pct` = total $ after removing the best 1% of trades. There are no profit-target limit orders, so the touch-only target variant does not apply.

## Per year

| year | MNQ $ | MES $ | Nasdaq Sharpe | trades |
|---|---|---|---|---|
| 2012 | 64.02 | 2.50 |  | 2 |
| 2013 | 809.64 | 1,079 | 1.73 | 14 |
| 2014 | 1,391 | 517.50 | 2.55 | 26 |
| 2015 | 459.92 | 631.96 | 0.45 | 28 |
| 2016 | 917.83 | 1,098 | 0.92 | 26 |
| 2017 | 1,595 | 1,188 | 2.98 | 15 |
| 2018 | -706.70 | -1,818 | -0.37 | 30 |
| 2019 | 357.68 | 548.04 | 0.46 | 18 |
| 2020 | 6,830 | 3,354 | 2.27 | 29 |
| 2021 | 4,555 | 3,760 | 2.02 | 29 |
| 2022 | 1,095 | 1,611 | 0.37 | 40 |
| 2023 | 6,473 | 2,230 | 3.01 | 32 |
| 2024 | 6,242 | 2,978 | 2.23 | 30 |
| 2025 | 4,948 | 2,389 | 1.39 | 23 |

## Against the baselines (same data, same costs, Nasdaq Sharpe; $ for 1 contract)

| rule | Sharpe p1 | Sharpe p2 | Sharpe p3 | Sharpe all | MNQ $/yr | worst month $ | worst drop $ | worst trade $ | trades | MES $/yr | MES Sharpe all |
|---|---|---|---|---|---|---|---|---|---|---|---|
| THIS PICK | 1.23 | 1.12 | 1.47 | 1.20 | 2,678 | -2,733 | 3,552 | -3,552 | 342 | 1,496 | 0.94 |
| B1 round-3 Dip buy + VIX stretch | 1.21 | 1.33 | 1.13 | 1.21 | 1,712 | -2,217 | 2,217 | -1,572 | 161 | 947.69 | 0.74 |
| B2 plain IBS < 0.2 | 1.84 | 1.03 | 1.92 | 1.60 | 3,450 | -2,735 | 3,966 | -3,552 | 388 | 1,489 | 0.87 |

Holding the Nasdaq (close to close, same days): whole-span Sharpe 0.95.

## What the filters remove / add (Nasdaq, 1 MNQ, real cost)

**Trades shared with plain IBS < 0.2 vs trades only this rule takes**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| also IBS<0.2 | p1 | 163 | 101.10 | 16,479 |
| also IBS<0.2 | p2+p3 | 110 | 135.31 | 14,884 |
| only this rule | p1 | 46 | -25.33 | -1,165 |
| only this rule | p2+p3 | 23 | 210.19 | 4,834 |

**Breadth: all three indices closed near the low (v1, v2, v3) vs not**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| all three | p1 | 164 | 87.34 | 14,324 |
| all three | p2+p3 | 107 | 133.09 | 14,240 |
| not all three | p1 | 45 | 21.99 | 989.63 |
| not all three | p2+p3 | 26 | 210.70 | 5,478 |

**VIX-stretch vote v6 on vs off**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| v6 on | p1 | 58 | 48.53 | 2,815 |
| v6 on | p2+p3 | 20 | 350.96 | 7,019 |
| v6 off | p1 | 151 | 82.78 | 12,499 |
| v6 off | p2+p3 | 113 | 112.38 | 12,699 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 342, t 4.32, p 2.1e-05; Bonferroni x284,764 (all lab trials) p 1; x624 (this family) p 0.013.
- Trade-order Monte Carlo (10,000): real drop 9.8 R; reshuffled median 12.3, 5-95% 8.5-19.4, worst 38.8 R.
- Deflated Sharpe probability 0.303 (threshold Sharpe 1.37 for 284,764 trials).
- Day-shuffle market-structure null: real p2+p3 Sharpe (daily-bar sim) 1.16; single p 0.079; family-wise p over all 624 versions 0.764 (1000 shuffles).
- Day-shift placebo: single p 0.116; family-wise p 0.922 (626 shifts).
- Random walk: the whole family on driftless random-walk bars shows no edge (tests/test_r6_t1b_rw.py; ../RANDOM_WALK.md).

## Verdict checks

- Sharpe >= 0.5 in p2 and p3 (real cost): yes
- profitable in p2 and p3 (real cost): yes
- profitable at 0.02% (whole span): yes
- luck test: family-wise day-shuffle p <= 0.05: no

Also reported (not part of the pass bar):
- >= 30 trades in each period: yes
- Bonferroni t-test p <= 0.05 (x284,764 trials): no
- Bonferroni t-test p <= 0.05 (x624, this family): yes
- deflated Sharpe probability >= 0.95: no
- day-shift placebo family-wise p <= 0.05: no
- beats holding the Nasdaq (whole-span Sharpe): yes
- works on the S&P too (MES p2 and p3 profitable): yes
- beats B1 (VIX stretch) on whole-span Sharpe: no
- beats B2 (plain IBS) on whole-span Sharpe: no
