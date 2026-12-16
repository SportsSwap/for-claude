# Idea 7: xlp weekly rsi2 - R4-E results (data to 31 Dec 2025)

Rules and versions: ../DECLARATION.md. Costs: ETFs 0.02% a side (stress 0.05% a side); MNQ 1.12 points a round trip, $2/point (stress 0.02% a round trip). Sharpe = daily, yearly-scaled. Train <= 2022, test 2023-2025; p1 Dec 2012-Sep 2021, p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025.

## XLP

11 versions; positive Sharpe in train: 11/11. Video rule (MAIN): `entry<15 exit>20 stop=0`. Train robust pick: `entry<10 exit>50 stop=0`. p1-only pick: `entry<15 exit>50 stop=0`.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades | win % | Sharpe at stress cost |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN (video) | 0.57 | -0.42 | 1.14 | 0.77 | -0.27 | 3.39 | 20.53 | 97.00 | 76.29 | 0.47 |
| train pick | 0.64 | -0.07 | 1.15 | 0.89 | 0.13 | 3.88 | 21.91 | 61.00 | 86.89 | 0.57 |
| buy and hold | 0.50 | 0.41 | 0.78 | 0.58 | 0.27 | 6.53 | 35.89 | 1.00 | 100.00 | 0.49 |
| MACD 12/144/9 | 0.26 | -0.02 | 0.67 | 1.35 | -0.82 | 1.74 | 39.41 | 219.00 | 37.90 | 0.18 |

Per year (MAIN vs buy and hold):

| year | MAIN % | B&H % |
|---|---|---|
| 1998 | 0.0 | 2.5 |
| 1999 | 0.1 | -14.3 |
| 2000 | -2.1 | 25.5 |
| 2001 | 13.0 | -9.9 |
| 2002 | -4.6 | -20.1 |
| 2003 | -0.5 | 11.2 |
| 2004 | 4.7 | 7.6 |
| 2005 | 1.1 | 2.8 |
| 2006 | 0.0 | 14.5 |
| 2007 | 2.0 | 12.7 |
| 2008 | -5.6 | -15.0 |
| 2009 | -3.3 | 14.3 |
| 2010 | 9.5 | 13.8 |
| 2011 | 6.8 | 14.1 |
| 2012 | 3.2 | 10.7 |
| 2013 | 4.8 | 26.3 |
| 2014 | -0.5 | 15.7 |
| 2015 | 4.2 | 6.9 |
| 2016 | 5.6 | 5.0 |
| 2017 | 2.2 | 13.0 |
| 2018 | 14.0 | -8.1 |
| 2019 | 6.4 | 27.4 |
| 2020 | 19.7 | 10.1 |
| 2021 | 5.8 | 17.2 |
| 2022 | 16.3 | -0.8 |
| 2023 | -5.5 | -0.8 |
| 2024 | 1.3 | 12.2 |
| 2025 | -1.8 | 1.5 |

Beats both baselines in the test period (Sharpe): no.
