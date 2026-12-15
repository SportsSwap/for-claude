# pension_rebalance: full results p1-p3 and luck tests (screen survivors only)

Generated 2026-12-15 by run_d2.py full. Rules: DECLARATION.md, ../COMMON_RULES.md. Real cost = MNQ 1.12 pts ($2/pt) / MES 0.75 pts ($5/pt) a round trip. Sharpe from all days' mark-to-market pnl.

Markets passing the p1 screen: ES.

## ES (MES): pick A:W=5,last=hold,rev=on,mag=on,stop=None,tgt=None

| period | bh_sharpe | trades | sharpe_real | sum_pct_real | dd_pct_real | avg_gross_pct | sharpe_0.005% | sum_pct_0.005% | sharpe_0.02% | sum_pct_0.02% |
|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 0.849 | 88 | 0.846 | 46.663 | 9.884 | 0.556 | 0.885 | 48.876 | 0.862 | 47.556 |
| p2 | 0.589 | 34 | 0.756 | 12.727 | 5.706 | 0.392 | 0.780 | 13.135 | 0.750 | 12.625 |
| p3 | 0.877 | 28 | 0.308 | 3.233 | 4.482 | 0.131 | 0.325 | 3.416 | 0.285 | 2.996 |
| all | 0.798 | 150 | 0.755 | 62.622 | 9.884 | 0.439 | 0.787 | 65.427 | 0.761 | 63.177 |

Versions positive at real cost: p1 176, p2 156, p3 112 of 186; with Sharpe >= 0.5 in both p2 and p3: 16.

### Dollars, 1 contract, real cost

| period | trades | total_usd | usd_per_year | worst_year | worst_month | max_drop_usd | longest_losing_streak | without_best_1pct | buys_n | buys_usd | sells_n | sells_usd | cost_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 | 88 | 6027.5 | 901.2 | -212.5 | -467.5 | 1455.0 | 3 | 5070.0 | 44 | 4795.0 | 44 | 1232.5 | 0.1 |
| p2 | 34 | 2698.8 | 1032.2 | -472.5 | -495.0 | 578.8 | 3 | 1766.2 | 17 | 3521.2 | 17 | -822.5 | 0.0 |
| p3 | 28 | 1026.2 | 507.2 | -340.0 | -747.5 | 1336.2 | 3 | -485.0 | 14 | 1760.0 | 14 | -733.8 | 0.1 |
| all | 150 | 9752.5 | 788.9 | -340.0 | -747.5 | 1455.0 | 3 | 7283.8 | 75 | 10076.2 | 75 | -323.8 | 0.1 |

### Per year (real cost, $ on 1 contract)

| exit_date | trades | usd | win |
|---|---|---|---|
| 2014 | 2 | 73.75 | 1.00 |
| 2015 | 18 | 1020.00 | 0.67 |
| 2016 | 9 | 178.75 | 0.67 |
| 2017 | 14 | 497.50 | 0.64 |
| 2018 | 18 | 2098.75 | 0.72 |
| 2019 | 11 | -212.50 | 0.45 |
| 2020 | 14 | 1470.00 | 0.57 |
| 2021 | 5 | 428.75 | 0.60 |
| 2022 | 14 | 1765.00 | 0.57 |
| 2023 | 9 | 892.50 | 0.56 |
| 2024 | 12 | 795.00 | 0.58 |
| 2025 | 12 | 1085.00 | 0.50 |
| 2026 | 12 | -340.00 | 0.50 |

### What the filter removes (CLAUDE.md item 6)

Filter `mag=on` vs `mag=off` (same other settings, real cost):

| period | trades | n | usd | avg_usd | win |
|---|---|---|---|---|---|
| p1 | kept | 88 | 6027.5 | 68.5 | 0.6 |
| p1 | removed | 109 | 2716.2 | 24.9 | 0.5 |
| p2 | kept | 34 | 2698.8 | 79.4 | 0.5 |
| p2 | removed | 34 | -2702.5 | -79.5 | 0.3 |
| p3 | kept | 28 | 1026.2 | 36.7 | 0.5 |
| p3 | removed | 27 | 421.2 | 15.6 | 0.5 |

One hour late (entries and exits at the 16:59 NY minute close, no stops): 150 trades, $8,489 total vs $9,752 at the 16:00 closes without stops.

### Luck tests

- t-test on net R per trade (1R = ATR(14)), all periods: t 3.17, p 0.0019, Bonferroni x1116 p 1.000; p2+p3 only: t 1.03, p 0.3061, Bonferroni p 1.000.
- Trade-order reshuffle (10,000): drawdown in R real 5.2, median 5.3, 95% 8.5, worst 15.9; final 39.2 R over 150 trades.
- Deflated Sharpe of the p1 pick (trials 372, sd of p1 Sharpe across versions 0.23): probability the true Sharpe > 0 = 0.678 (expected best-of-trials Sharpe from luck 0.69).
- Slot shuffle (1000 shuffles of the daily bars from Oct 2021 on; stat = p2+p3 Sharpe at real cost, daily-bar exits): pick real 0.58, shuffle median -0.11, 95% 0.68; single p 0.073; family-wise p (max over all 186 versions) 0.745.

**Verdict ES: FAILS: Sharpe >= 0.5 in p3; >= 30 trades p3; family-wise shuffle p <= 0.05; beats holding the index p2+p3 (Sharpe).**

