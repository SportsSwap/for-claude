# fomc_cycle: full results p1-p3 and luck tests (screen survivors only)

Generated 2026-12-15 by run_d2.py full. Rules: DECLARATION.md, ../COMMON_RULES.md. Real cost = MNQ 1.12 pts ($2/pt) / MES 0.75 pts ($5/pt) a round trip. Sharpe from all days' mark-to-market pnl.

Markets passing the p1 screen: NQ, ES.

## NQ (MNQ): pick F:weeks=246,trend=none,stop=None,tgt=2

| period | bh_sharpe | trades | sharpe_real | sum_pct_real | dd_pct_real | avg_gross_pct | sharpe_0.005% | sum_pct_0.005% | sharpe_0.02% | sum_pct_0.02% |
|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 1.096 | 141 | 1.024 | 87.996 | 11.415 | 0.636 | 1.049 | 90.182 | 1.025 | 88.067 |
| p2 | 0.528 | 48 | 0.181 | 6.046 | 10.443 | 0.118 | 0.185 | 6.182 | 0.164 | 5.462 |
| p3 | 0.775 | 37 | -0.079 | -1.882 | 18.786 | -0.040 | -0.080 | -1.890 | -0.103 | -2.445 |
| all | 0.906 | 226 | 0.643 | 92.160 | 19.793 | 0.415 | 0.659 | 94.474 | 0.635 | 91.084 |

Versions positive at real cost: p1 40, p2 28, p3 16 of 48; with Sharpe >= 0.5 in both p2 and p3: 0.

### Dollars, 1 contract, real cost

| period | trades | total_usd | usd_per_year | worst_year | worst_month | max_drop_usd | longest_losing_streak | without_best_1pct | buys_n | buys_usd | sells_n | sells_usd | cost_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 141 | 9460.2 | 1084.9 | 111.9 | -1416.5 | 1565.2 | 4 | 7290.6 | 141 | 9460.2 | 0 | 0.0 | 0.0 |
| p2 | 48 | 320.0 | 114.9 | -3118.9 | -1126.5 | 3487.6 | 4 | -1124.3 | 48 | 320.0 | 0 | 0.0 | 0.3 |
| p3 | 37 | -804.9 | -368.4 | -2057.1 | -4779.5 | 6323.5 | 4 | -3298.1 | 37 | -804.9 | 0 | 0.0 |  |
| all | 226 | 8975.3 | 649.5 | -2057.1 | -4779.5 | 6459.0 | 4 | 2457.0 | 226 | 8975.3 | 0 | 0.0 | 0.1 |

### Per year (real cost, $ on 1 contract)

| exit_date | trades | usd | win |
|---|---|---|---|
| 2013 | 12 | 396.12 | 0.58 |
| 2014 | 16 | 686.66 | 0.75 |
| 2015 | 16 | 1689.16 | 0.69 |
| 2016 | 17 | 1392.42 | 0.71 |
| 2017 | 17 | 196.42 | 0.53 |
| 2018 | 17 | 684.92 | 0.59 |
| 2019 | 17 | 2079.92 | 0.76 |
| 2020 | 16 | 2222.66 | 0.81 |
| 2021 | 17 | 774.42 | 0.53 |
| 2022 | 17 | 1710.42 | 0.53 |
| 2023 | 17 | 1065.92 | 0.53 |
| 2024 | 17 | -1625.58 | 0.41 |
| 2025 | 17 | -2057.08 | 0.65 |
| 2026 | 13 | -241.12 | 0.46 |

Touch-fill target variant ("price stopped on the line"): all-period Sharpe 0.64 vs 0.64; targets hit 0 (through) / 0 (touch).

One hour late (entries and exits at the 16:59 NY minute close, no stops): 226 trades, $9,379 total vs $8,975 at the 16:00 closes without stops.

### Luck tests

- t-test on net R per trade (1R = ATR(14)), all periods: t 2.71, p 0.0072, Bonferroni x288 p 1.000; p2+p3 only: t 0.13, p 0.8970, Bonferroni p 1.000.
- Trade-order reshuffle (10,000): drawdown in R real 11.6, median 10.4, 95% 16.6, worst 30.7; final 53.4 R over 226 trades.
- Deflated Sharpe of the p1 pick (trials 96, sd of p1 Sharpe across versions 0.35): probability the true Sharpe > 0 = 0.670 (expected best-of-trials Sharpe from luck 0.87).
- Slot shuffle (1000 shuffles of the daily bars from Oct 2021 on; stat = p2+p3 Sharpe at real cost, daily-bar exits): pick real 0.07, shuffle median 0.33, 95% 1.14; single p 0.711; family-wise p (max over all 48 versions) 0.924.
- Placebo FOMC calendar (meetings from Oct 2021 on moved by the same random -15..+15 trading days): single p 0.776, family-wise p 0.962.

### Average 5-day return (%) by FOMC-cycle week (reported, not judged)

| period | wk-1 | wk0 | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | wk7 |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 0.097 | 0.176 | 0.286 | 0.844 | 0.780 | 0.602 | 0.215 | -0.633 |  |
| p2 | -0.491 | 1.026 | 0.831 | 0.209 | 0.164 | -0.198 | -0.748 | 3.511 |  |
| p3 | 1.017 | 0.133 | 0.216 | 0.149 | 0.870 | -0.349 | -0.013 | 4.900 |  |

**Verdict NQ: FAILS: Sharpe >= 0.5 in p2; Sharpe >= 0.5 in p3; profit p3; family-wise shuffle p <= 0.05; beats holding the index p2+p3 (Sharpe).**

## ES (MES): pick F:weeks=246,trend=none,stop=None,tgt=2

| period | bh_sharpe | trades | sharpe_real | sum_pct_real | dd_pct_real | avg_gross_pct | sharpe_0.005% | sum_pct_0.005% | sharpe_0.02% | sum_pct_0.02% |
|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 0.849 | 141 | 0.831 | 58.569 | 10.369 | 0.440 | 0.883 | 62.287 | 0.853 | 60.172 |
| p2 | 0.589 | 48 | 0.419 | 10.514 | 7.488 | 0.227 | 0.442 | 11.096 | 0.413 | 10.376 |
| p3 | 0.877 | 37 | -0.107 | -2.021 | 17.912 | -0.038 | -0.094 | -1.775 | -0.124 | -2.330 |
| all | 0.798 | 226 | 0.586 | 67.062 | 17.912 | 0.316 | 0.625 | 71.607 | 0.596 | 68.217 |

Versions positive at real cost: p1 30, p2 36, p3 20 of 48; with Sharpe >= 0.5 in both p2 and p3: 0.

### Dollars, 1 contract, real cost

| period | trades | total_usd | usd_per_year | worst_year | worst_month | max_drop_usd | longest_losing_streak | without_best_1pct | buys_n | buys_usd | sells_n | sells_usd | cost_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 141 | 6401.4 | 734.1 | 205.0 | -1250.0 | 1250.0 | 3 | 5340.5 | 141 | 6401.4 | 0 | 0.0 | 0.1 |
| p2 | 48 | 1957.5 | 703.0 | -497.5 | -701.2 | 1111.2 | 4 | 957.5 | 48 | 1957.5 | 0 | 0.0 | 0.1 |
| p3 | 37 | -340.0 | -155.6 | -2125.0 | -3371.2 | 4451.2 | 4 | -1706.2 | 37 | -340.0 | 0 | 0.0 |  |
| all | 226 | 8018.9 | 580.3 | -2125.0 | -3371.2 | 4451.2 | 4 | 4353.9 | 226 | 8018.9 | 0 | 0.0 | 0.1 |

### Per year (real cost, $ on 1 contract)

| exit_date | trades | usd | win |
|---|---|---|---|
| 2013 | 12 | 205.00 | 0.58 |
| 2014 | 16 | 561.25 | 0.56 |
| 2015 | 16 | 1267.50 | 0.69 |
| 2016 | 17 | 1157.14 | 0.65 |
| 2017 | 17 | 675.00 | 0.65 |
| 2018 | 17 | 213.04 | 0.65 |
| 2019 | 17 | 1655.00 | 0.76 |
| 2020 | 16 | 335.00 | 0.69 |
| 2021 | 17 | 1138.75 | 0.65 |
| 2022 | 17 | 1297.50 | 0.59 |
| 2023 | 17 | 351.25 | 0.59 |
| 2024 | 17 | 388.75 | 0.35 |
| 2025 | 17 | -2125.00 | 0.65 |
| 2026 | 13 | 898.75 | 0.46 |

Touch-fill target variant ("price stopped on the line"): all-period Sharpe 0.59 vs 0.59; targets hit 2 (through) / 2 (touch).

One hour late (entries and exits at the 16:59 NY minute close, no stops): 226 trades, $8,070 total vs $7,861 at the 16:00 closes without stops.

### Luck tests

- t-test on net R per trade (1R = ATR(14)), all periods: t 2.52, p 0.0125, Bonferroni x288 p 1.000; p2+p3 only: t 0.49, p 0.6284, Bonferroni p 1.000.
- Trade-order reshuffle (10,000): drawdown in R real 9.2, median 11.1, 95% 17.6, worst 30.0; final 49.4 R over 226 trades.
- Deflated Sharpe of the p1 pick (trials 96, sd of p1 Sharpe across versions 0.36): probability the true Sharpe > 0 = 0.424 (expected best-of-trials Sharpe from luck 0.90).
- Slot shuffle (1000 shuffles of the daily bars from Oct 2021 on; stat = p2+p3 Sharpe at real cost, daily-bar exits): pick real 0.19, shuffle median 0.36, 95% 1.11; single p 0.637; family-wise p (max over all 48 versions) 0.864.
- Placebo FOMC calendar (meetings from Oct 2021 on moved by the same random -15..+15 trading days): single p 0.625, family-wise p 0.973.

### Average 5-day return (%) by FOMC-cycle week (reported, not judged)

| period | wk-1 | wk0 | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | wk7 |
|---|---|---|---|---|---|---|---|---|---|
| p1 | 0.020 | -0.108 | 0.518 | 0.597 | 0.405 | 0.389 | 0.231 | -0.439 |  |
| p2 | -0.298 | 0.514 | 0.865 | 0.211 | -0.000 | 0.081 | -0.930 | 3.028 |  |
| p3 | 0.675 | 0.081 | 0.209 | 0.065 | 0.940 | -0.190 | -0.140 | 0.858 |  |

**Verdict ES: FAILS: Sharpe >= 0.5 in p2; Sharpe >= 0.5 in p3; profit p3; family-wise shuffle p <= 0.05; beats holding the index p2+p3 (Sharpe).**

