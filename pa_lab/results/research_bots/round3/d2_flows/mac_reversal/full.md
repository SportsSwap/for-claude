# mac_reversal: full results p1-p3 and luck tests (screen survivors only)

Generated 2026-12-15 by run_d2.py full. Rules: DECLARATION.md, ../COMMON_RULES.md. Real cost = MNQ 1.12 pts ($2/pt) / MES 0.75 pts ($5/pt) a round trip. Sharpe from all days' mark-to-market pnl.

Markets passing the p1 screen: NQ, ES.

## NQ (MNQ): pick M:k=0.0,dir=long,regime=rv_high,H=1,stop=2

| period | bh_sharpe | trades | sharpe_real | sum_pct_real | dd_pct_real | avg_gross_pct | sharpe_0.005% | sum_pct_0.005% | sharpe_0.02% | sum_pct_0.02% |
|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 1.096 | 136 | 1.077 | 94.118 | 11.776 | 0.710 | 1.097 | 96.030 | 1.076 | 93.990 |
| p2 | 0.528 | 47 | -0.365 | -12.589 | 34.154 | -0.255 | -0.361 | -12.442 | -0.382 | -13.147 |
| p3 | 0.775 | 50 | -0.309 | -7.656 | 20.658 | -0.151 | -0.309 | -7.664 | -0.339 | -8.414 |
| all | 0.906 | 233 | 0.502 | 73.873 | 34.154 | 0.331 | 0.515 | 75.925 | 0.493 | 72.430 |

Versions positive at real cost: p1 126, p2 116, p3 113 of 144; with Sharpe >= 0.5 in both p2 and p3: 32.

### Dollars, 1 contract, real cost

| period | trades | total_usd | usd_per_year | worst_year | worst_month | max_drop_usd | longest_losing_streak | without_best_1pct | buys_n | buys_usd | sells_n | sells_usd | cost_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 136 | 13149.4 | 1890.1 | -482.9 | -777.3 | 1657.2 | 2 | 10982.3 | 136 | 13149.4 | 0 | 0.0 | 0.0 |
| p2 | 47 | -3415.9 | -1211.3 | -7021.0 | -2376.4 | 9529.1 | 3 | -5004.2 | 47 | -3415.9 | 0 | 0.0 |  |
| p3 | 50 | -2448.6 | -1090.7 | -6880.4 | -4672.9 | 8406.7 | 3 | -3866.3 | 50 | -2448.6 | 0 | 0.0 |  |
| all | 233 | 7284.9 | 580.3 | -7021.0 | -4672.9 | 11218.2 | 3 | 2931.1 | 233 | 7284.9 | 0 | 0.0 | 0.1 |

### Per year (real cost, $ on 1 contract)

| exit_date | trades | usd | win |
|---|---|---|---|
| 2014 | 10 | 791.60 | 0.80 |
| 2015 | 28 | 447.35 | 0.75 |
| 2016 | 14 | 640.00 | 0.79 |
| 2017 | 13 | 946.38 | 0.77 |
| 2018 | 26 | -482.88 | 0.62 |
| 2019 | 14 | 2941.85 | 0.93 |
| 2020 | 28 | 6720.28 | 0.82 |
| 2021 | 9 | 1306.98 | 0.89 |
| 2022 | 32 | -7020.97 | 0.56 |
| 2023 | 2 | 715.02 | 1.00 |
| 2024 | 17 | 2436.28 | 0.71 |
| 2025 | 19 | -6880.42 | 0.58 |
| 2026 | 21 | 4723.39 | 0.81 |

### What the filter removes (CLAUDE.md item 6)

Filter `regime=rv_high` vs `regime=none` (same other settings, real cost):

| period | trades | n | usd | avg_usd | win |
|---|---|---|---|---|---|
| p1 | kept | 120 | 10978.4 | 91.5 | 0.8 |
| p1 | removed | 143 | -1147.7 | -8.0 | 0.7 |
| p2 | kept | 42 | -3363.7 | -80.1 | 0.6 |
| p2 | removed | 52 | 2175.3 | 41.8 | 0.7 |
| p3 | kept | 43 | -2471.7 | -57.5 | 0.7 |
| p3 | removed | 26 | -4165.6 | -160.2 | 0.6 |

One hour late (entries and exits at the 16:59 NY minute close, no stops): 233 trades, $18,652 total vs $21,333 at the 16:00 closes without stops.

### Luck tests

- t-test on net R per trade (1R = ATR(14)), all periods: t 1.89, p 0.0596, Bonferroni x864 p 1.000; p2+p3 only: t -0.70, p 0.4844, Bonferroni p 1.000.
- Trade-order reshuffle (10,000): drawdown in R real 13.6, median 10.8, 95% 17.4, worst 31.4; final 32.3 R over 233 trades.
- Deflated Sharpe of the p1 pick (trials 288, sd of p1 Sharpe across versions 0.32): probability the true Sharpe > 0 = 0.660 (expected best-of-trials Sharpe from luck 0.94).
- Slot shuffle (1000 shuffles of the daily bars from Oct 2021 on; stat = p2+p3 Sharpe at real cost, daily-bar exits): pick real -0.34, shuffle median 0.26, 95% 0.99; single p 0.919; family-wise p (max over all 144 versions) 1.000.

**Verdict NQ: FAILS: Sharpe >= 0.5 in p2; Sharpe >= 0.5 in p3; profit p2; profit p3; family-wise shuffle p <= 0.05; beats holding the index p2+p3 (Sharpe).**

## ES (MES): pick M:k=1.0,dir=long,regime=none,H=3,stop=2

| period | bh_sharpe | trades | sharpe_real | sum_pct_real | dd_pct_real | avg_gross_pct | sharpe_0.005% | sum_pct_0.005% | sharpe_0.02% | sum_pct_0.02% |
|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 0.849 | 119 | 0.695 | 53.562 | 16.519 | 0.496 | 0.737 | 56.772 | 0.714 | 54.987 |
| p2 | 0.589 | 44 | -0.023 | -0.513 | 24.131 | -0.016 | 0.001 | 0.029 | -0.028 | -0.631 |
| p3 | 0.877 | 40 | 1.429 | 23.490 | 5.744 | 0.601 | 1.444 | 23.747 | 1.409 | 23.147 |
| all | 0.798 | 203 | 0.657 | 76.539 | 24.131 | 0.406 | 0.692 | 80.549 | 0.666 | 77.504 |

Versions positive at real cost: p1 117, p2 98, p3 98 of 144; with Sharpe >= 0.5 in both p2 and p3: 15.

### Dollars, 1 contract, real cost

| period | trades | total_usd | usd_per_year | worst_year | worst_month | max_drop_usd | longest_losing_streak | without_best_1pct | buys_n | buys_usd | sells_n | sells_usd | cost_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 119 | 6290.2 | 733.3 | -775.4 | -1130.7 | 2246.4 | 4 | 3600.2 | 119 | 6290.2 | 0 | 0.0 | 0.1 |
| p2 | 44 | -188.2 | -66.4 | -4531.6 | -1607.9 | 5039.1 | 4 | -1178.2 | 44 | -188.2 | 0 | 0.0 |  |
| p3 | 40 | 8370.2 | 3710.2 | 430.0 | -1034.5 | 1515.4 | 2 | 6968.9 | 40 | 8370.2 | 0 | 0.0 | 0.0 |
| all | 203 | 14472.1 | 1056.3 | -4531.6 | -1607.9 | 5039.1 | 4 | 10000.9 | 203 | 14472.1 | 0 | 0.0 | 0.0 |

### Per year (real cost, $ on 1 contract)

| exit_date | trades | usd | win |
|---|---|---|---|
| 2013 | 8 | 833.75 | 0.62 |
| 2014 | 18 | 166.96 | 0.67 |
| 2015 | 18 | 1535.89 | 0.83 |
| 2016 | 12 | -653.57 | 0.25 |
| 2017 | 11 | 802.50 | 0.91 |
| 2018 | 16 | -775.36 | 0.50 |
| 2019 | 13 | 316.07 | 0.62 |
| 2020 | 13 | 2771.61 | 0.69 |
| 2021 | 14 | 2312.32 | 0.79 |
| 2022 | 17 | -4531.61 | 0.29 |
| 2023 | 15 | 2125.36 | 0.60 |
| 2024 | 14 | 1628.04 | 0.86 |
| 2025 | 14 | 2619.64 | 0.71 |
| 2026 | 20 | 5320.54 | 0.75 |

One hour late (entries and exits at the 16:59 NY minute close, no stops): 203 trades, $20,070 total vs $20,844 at the 16:00 closes without stops.

### Luck tests

- t-test on net R per trade (1R = ATR(14)), all periods: t 2.81, p 0.0055, Bonferroni x864 p 1.000; p2+p3 only: t 2.26, p 0.0262, Bonferroni p 1.000.
- Trade-order reshuffle (10,000): drawdown in R real 12.9, median 10.1, 95% 16.0, worst 27.0; final 64.2 R over 203 trades.
- Deflated Sharpe of the p1 pick (trials 288, sd of p1 Sharpe across versions 0.29): probability the true Sharpe > 0 = 0.350 (expected best-of-trials Sharpe from luck 0.83).
- Slot shuffle (1000 shuffles of the daily bars from Oct 2021 on; stat = p2+p3 Sharpe at real cost, daily-bar exits): pick real 0.59, shuffle median 0.23, 95% 0.94; single p 0.210; family-wise p (max over all 144 versions) 0.863.

**Verdict ES: FAILS: Sharpe >= 0.5 in p2; profit p2; family-wise shuffle p <= 0.05; beats holding the index p2+p3 (Sharpe).**

