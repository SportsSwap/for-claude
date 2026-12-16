# Idea 5: iwm june - R4-E results (data to 31 Dec 2025)

Rules and versions: ../DECLARATION.md. Costs: ETFs 0.02% a side (stress 0.05% a side); MNQ 1.12 points a round trip, $2/point (stress 0.02% a round trip). Sharpe = daily, yearly-scaled. Train <= 2022, test 2023-2025; p1 Dec 2012-Sep 2021, p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025.

## IWM

9 versions; positive Sharpe in train: 9/9. Video rule (MAIN): `entry_off=0 exit=July day1`. Train robust pick: `entry_off=1 exit=July day1`. p1-only pick: `entry_off=1 exit=July day1`.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades | win % | Sharpe at stress cost |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN (video) | 0.47 | 0.92 | 0.49 | 0.26 | 0.61 | 1.47 | 6.15 | 26.00 | 69.23 | 0.48 |
| train pick | 0.45 | 1.13 | 0.59 | 0.01 | 1.23 | 1.29 | 7.93 | 26.00 | 69.23 | 0.47 |
| buy and hold | 0.42 | 0.71 | 0.71 | 0.21 | 0.46 | 8.20 | 58.64 | 1.00 | 100.00 | 0.45 |
| MACD 12/144/9 | 0.38 | 0.41 | 0.63 | 0.31 | -0.20 | 4.58 | 50.44 | 199.00 | 40.20 | 0.35 |

Per year (MAIN vs buy and hold):

| year | MAIN % | B&H % |
|---|---|---|
| 2000 | 1.7 | 5.6 |
| 2001 | 3.1 | 1.8 |
| 2002 | -2.8 | -20.4 |
| 2003 | 2.1 | 47.9 |
| 2004 | 0.5 | 18.1 |
| 2005 | 2.8 | 4.5 |
| 2006 | 4.5 | 18.3 |
| 2007 | 1.9 | -1.8 |
| 2008 | -2.3 | -34.1 |
| 2009 | 4.5 | 28.5 |
| 2010 | -4.5 | 26.9 |
| 2011 | 5.1 | -4.4 |
| 2012 | 6.0 | 16.7 |
| 2013 | 4.0 | 38.7 |
| 2014 | 2.8 | 5.0 |
| 2015 | -2.1 | -4.5 |
| 2016 | 2.6 | 21.6 |
| 2017 | 0.7 | 14.6 |
| 2018 | -0.1 | -11.1 |
| 2019 | 2.6 | 25.4 |
| 2020 | 2.5 | 20.0 |
| 2021 | -0.3 | 14.5 |
| 2022 | -2.1 | -20.5 |
| 2023 | 3.8 | 16.8 |
| 2024 | -0.1 | 11.4 |
| 2025 | 1.6 | 12.6 |

Beats both baselines in the test period (Sharpe): YES.

Luck tests:

| kind | version | sharpe_full | trades | t | p | p_bonf_idea | p_bonf_all_trials | null_p_single | null_p_familywise | deflated_sharpe_prob | mc_dd_real_pct | mc_dd_median_pct | mc_dd_p95_pct | mc_dd_worst_pct | null_sims |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main | entry_off=0 exit=July day1 | 0.501 | 26 | 2.818 | 0.009 | 0.084 | 1.000 | 0.015 | 0.041 | 0.288 | 4.541 | 5.092 | 9.410 | 14.377 | 1000 |
| pick | entry_off=1 exit=July day1 | 0.492 | 26 | 2.272 | 0.032 | 0.288 | 1.000 | 0.012 | 0.044 | 0.272 | 7.982 | 6.881 | 11.364 | 16.687 | 1000 |

## Full money picture of the MAIN rule (IWM, 2000-2025, 26 trades, held about 5 trading days each)
- Per $10,000: about +$148 a trade-year on average (one trade a year), total +1.5% of capital a year when invested only ~2% of the time.
- Approximate 1 micro Russell (M2K, ~IWM x $50 notional, ~$3.50 a round trip): about $69 a year; total $1,782 over 26 years;
  worst single trade -$188 (2022); worst drop -$216; longest losing streak 2 years; without the best trade $1,441.
- Winning years 18 of 26. Test years: 2023 +3.8%, 2024 -0.1%, 2025 +1.6%.
- Stress cost (0.05% a side): Sharpe 0.48, still positive.

## Verdict
Passes periods (positive in train, test, p1, p2, p3), costs (positive at stress), and beats both baselines in the test
period (Sharpe 0.92 vs buy-and-hold 0.71 and MACD 0.41). It FAILS the luck tests that allow for the versions tried:
t-test with allowance p = 0.08 (bar 0.05), deflated Sharpe probability 0.29; it passes the shuffled-market test
(family-wise p = 0.04). Only 26 trades, 3 of them in the test years, and full-period Sharpe 0.50 / p1 0.49 sits right on
the 0.5 bar. Following the user's 2026-12-16 rule (failing only the luck test is not a reason to scrap), it is kept as
"PASSED all but luck test" with candidate.pine - but the dollars are tiny (about $69 a year on 1 M2K contract), so it is
a small seasonal add-on at most, not a strategy to live on.
