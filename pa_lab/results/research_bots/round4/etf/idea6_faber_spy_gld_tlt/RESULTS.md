# Idea 6: faber spy gld tlt - R4-E results (data to 31 Dec 2025)

Rules and versions: ../DECLARATION.md. Costs: ETFs 0.02% a side (stress 0.05% a side); MNQ 1.12 points a round trip, $2/point (stress 0.02% a round trip). Sharpe = daily, yearly-scaled. Train <= 2022, test 2023-2025; p1 Dec 2012-Sep 2021, p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025.

## SPY+GLD+TLT

9 versions; positive Sharpe in train: 9/9. Video rule (MAIN): `fast=3m slow=10m`. Train robust pick: `fast=2m slow=8m`. p1-only pick: `fast=2m slow=8m`.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades | win % | Sharpe at stress cost |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN (video) | 0.80 | 1.35 | 0.73 | 0.40 | 1.61 | 6.71 | 14.39 | 41.00 | 43.90 | 0.88 |
| train pick | 0.91 | 1.52 | 0.87 | 0.79 | 1.78 | 7.45 | 14.39 | 51.00 | 54.90 | 0.99 |
| buy and hold | 0.81 | 1.70 | 0.85 | 0.39 | 1.89 | 8.95 | 23.05 |  |  | 0.95 |
| MACD 12/144/9 | 0.62 | 0.76 | 0.61 | 0.29 | 0.69 | 4.11 | 15.23 |  |  | 0.57 |

Per year (MAIN vs buy and hold):

| year | MAIN % | B&H % |
|---|---|---|
| 2004 | 0.0 | 0.4 |
| 2005 | 5.1 | 10.7 |
| 2006 | 11.9 | 13.2 |
| 2007 | 13.3 | 15.2 |
| 2008 | 9.0 | -2.2 |
| 2009 | 3.3 | 8.4 |
| 2010 | 9.9 | 18.6 |
| 2011 | 12.5 | 16.1 |
| 2012 | 5.0 | 8.9 |
| 2013 | 6.8 | -5.6 |
| 2014 | 5.8 | 12.6 |
| 2015 | -2.6 | -3.2 |
| 2016 | -1.4 | 7.6 |
| 2017 | 8.8 | 14.6 |
| 2018 | -4.7 | -2.2 |
| 2019 | 15.2 | 21.6 |
| 2020 | 14.9 | 21.8 |
| 2021 | 7.8 | 6.1 |
| 2022 | -9.3 | -17.1 |
| 2023 | 2.1 | 13.9 |
| 2024 | 13.4 | 13.8 |
| 2025 | 20.0 | 26.9 |

Beats both baselines in the test period (Sharpe): no.
