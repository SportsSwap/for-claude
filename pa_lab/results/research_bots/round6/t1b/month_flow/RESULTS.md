# Idea 12 Month-end flow dip - results (R6-T1b, data to 31 Dec 2025)

**Status: PASSED all but luck test.**

Rules: ../DECLARATION.md. Pick (best robust p1 score on Nasdaq at real cost): `win=3-2,a_in=0.5,kind=ma5,H=5,k=6.0`.
Hold time: average 2.3 trading days, median 2, longest 5 (entries and exits at the 16:00 New York close; stops rest overnight).

Versions with positive Nasdaq Sharpe at real cost: p1 24/24, p2 24/24, p3 15/24 (control versions not counted).

## Periods (pnl in % of price, Sharpe from daily pnl)

| cost | market | p1 trades | p1 sum % | p1 Sharpe | p2 trades | p2 sum % | p2 Sharpe | p3 trades | p3 sum % | p3 Sharpe | all trades | all sum % | all Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real | Nasdaq (MNQ) | 191 | 122.98 | 1.65 | 61 | 30.54 | 1.06 | 26 | 7.67 | 0.50 | 278 | 161.19 | 1.36 |
| real | S&P (MES) | 197 | 34.56 | 0.47 | 68 | 28.21 | 1.53 | 27 | 8.67 | 0.28 | 292 | 71.44 | 0.67 |
| 0.005% | Nasdaq (MNQ) | 191 | 126.05 | 1.69 | 61 | 30.72 | 1.06 | 26 | 7.68 | 0.50 | 278 | 164.45 | 1.38 |
| 0.005% | S&P (MES) | 197 | 39.74 | 0.54 | 68 | 29.04 | 1.57 | 27 | 8.88 | 0.30 | 292 | 77.66 | 0.73 |
| 0.02% | Nasdaq (MNQ) | 191 | 123.19 | 1.66 | 61 | 29.80 | 1.03 | 26 | 7.29 | 0.48 | 278 | 160.28 | 1.35 |
| 0.02% | S&P (MES) | 197 | 36.79 | 0.50 | 68 | 28.02 | 1.52 | 27 | 8.47 | 0.26 | 292 | 73.28 | 0.69 |

## Dollars for 1 contract (real costs: MNQ 1.12 pts a round trip at $2/pt; MES 0.75 pts at $5/pt)

| market | trades | total | per_year_avg | worst_month | max_drop | longest_losing_streak | worst_trade | avg_trade | win | without_top1pct |
|---|---|---|---|---|---|---|---|---|---|---|
| MNQ | 278 | 27,397 | 2,094 | -3,130 | 4,547 | 3 | -1,909 | 98.55 | 0.73 | 20,944 |
| MES | 292 | 12,906 | 986.61 | -1,515 | 3,303 | 7 | -1,761 | 44.20 | 0.72 | 10,489 |

Long only, so there are no sells (buys = all trades). `without_top1pct` = total $ after removing the best 1% of trades. There are no profit-target limit orders, so the touch-only target variant does not apply.

## Per year

| year | MNQ $ | MES $ | Nasdaq Sharpe | trades |
|---|---|---|---|---|
| 2012 | 54.02 | 77.50 |  | 2 |
| 2013 | 525.18 | 668.75 | 3.70 | 18 |
| 2014 | 858.70 | 131.25 | 2.12 | 20 |
| 2015 | 1,337 | 616.96 | 2.24 | 25 |
| 2016 | -240.00 | -456.25 | -0.16 | 25 |
| 2017 | 740.40 | 518.75 | 1.93 | 15 |
| 2018 | 1,639 | -181.07 | 1.23 | 30 |
| 2019 | 1,217 | 843.04 | 1.08 | 16 |
| 2020 | 8,896 | -141.43 | 3.63 | 24 |
| 2021 | 3,454 | 3,451 | 2.01 | 19 |
| 2022 | 5,224 | 4,711 | 1.71 | 23 |
| 2023 | 1,965 | 1,361 | 1.32 | 21 |
| 2024 | -1,383 | 337.50 | -0.45 | 22 |
| 2025 | 3,109 | 967.50 | 0.69 | 18 |

## Against the baselines (same data, same costs, Nasdaq Sharpe; $ for 1 contract)

| rule | Sharpe p1 | Sharpe p2 | Sharpe p3 | Sharpe all | MNQ $/yr | worst month $ | worst drop $ | worst trade $ | trades | MES $/yr | MES Sharpe all |
|---|---|---|---|---|---|---|---|---|---|---|---|
| THIS PICK | 1.65 | 1.06 | 0.50 | 1.36 | 2,094 | -3,130 | 4,547 | -1,909 | 278 | 986.61 | 0.67 |
| B1 round-3 Dip buy + VIX stretch | 1.21 | 1.33 | 1.13 | 1.21 | 1,712 | -2,217 | 2,217 | -1,572 | 161 | 947.69 | 0.74 |
| B2 plain IBS < 0.2 | 1.84 | 1.03 | 1.92 | 1.60 | 3,450 | -2,735 | 3,966 | -3,552 | 388 | 1,489 | 0.87 |

Holding the Nasdaq (close to close, same days): whole-span Sharpe 0.95.

## What the filters remove / add (Nasdaq, 1 MNQ, real cost)

**Trades shared with plain IBS < 0.2 vs trades only this rule takes**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| also IBS<0.2 | p1 | 110 | 130.05 | 14,305 |
| also IBS<0.2 | p2+p3 | 50 | 186.09 | 9,304 |
| only this rule | p1 | 81 | 38.81 | 3,144 |
| only this rule | p2+p3 | 37 | 17.38 | 643.12 |

**Inside the month-end window vs outside**

| group | period | trades | avg $ | total $ |
|---|---|---|---|---|
| in window | p1 | 145 | 73.36 | 10,638 |
| in window | p2+p3 | 66 | 126.69 | 8,362 |
| outside | p1 | 46 | 148.08 | 6,811 |
| outside | p2+p3 | 21 | 75.52 | 1,586 |

## Luck tests

- t-test on R per trade (net points / ATR14): n 278, t 4.49, p 1e-05; Bonferroni x284,764 (all lab trials) p 1; x624 (this family) p 0.00643.
- Trade-order Monte Carlo (10,000): real drop 8.1 R; reshuffled median 9.4, 5-95% 6.6-15.0, worst 24.5 R.
- Deflated Sharpe probability 0.492 (threshold Sharpe 1.37 for 284,764 trials).
- Day-shuffle market-structure null: real p2+p3 Sharpe (daily-bar sim) 0.86; single p 0.141; family-wise p over all 624 versions 0.962 (1000 shuffles).
- Day-shift placebo: single p 0.159; family-wise p 0.998 (626 shifts).
- Random walk: the whole family on driftless random-walk bars shows no edge (tests/test_r6_t1b_rw.py; ../RANDOM_WALK.md).

## Verdict checks

- Sharpe >= 0.5 in p2 and p3 (real cost): yes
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
- beats B1 (VIX stretch) on whole-span Sharpe: yes
- beats B2 (plain IBS) on whole-span Sharpe: no
