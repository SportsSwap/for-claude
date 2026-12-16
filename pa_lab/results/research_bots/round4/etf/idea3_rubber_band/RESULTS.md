# Idea 3: rubber band - R4-E results (data to 31 Dec 2025)

Rules and versions: ../DECLARATION.md. Costs: ETFs 0.02% a side (stress 0.05% a side); MNQ 1.12 points a round trip, $2/point (stress 0.02% a round trip). Sharpe = daily, yearly-scaled. Train <= 2022, test 2023-2025; p1 Dec 2012-Sep 2021, p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025.

## SPY

15 versions; positive Sharpe in train: 15/15. Video rule (MAIN): `x=2.5 stop=0 tgt=0`. Train robust pick: `x=2.0 stop=0 tgt=0`. p1-only pick: `x=2.0 stop=3 tgt=0`.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades | win % | Sharpe at stress cost |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN (video) | 0.56 | 0.74 | 0.48 | 0.86 | 0.71 | 5.18 | 23.75 | 281.00 | 77.22 | 0.53 |
| train pick | 0.71 | 0.90 | 0.75 | 0.81 | 0.98 | 7.98 | 23.75 | 478.00 | 75.52 | 0.65 |
| buy and hold | 0.58 | 1.43 | 0.96 | 0.67 | 1.00 | 10.67 | 55.19 | 1.00 | 100.00 | 0.64 |
| MACD 12/144/9 | 0.26 | 1.40 | 0.71 | 0.67 | 0.98 | 3.14 | 49.43 | 278.00 | 42.09 | 0.30 |

Per year (MAIN vs buy and hold):

| year | MAIN % | B&H % |
|---|---|---|
| 1993 | 8.1 | 8.7 |
| 1994 | 3.7 | 0.4 |
| 1995 | 5.0 | 38.0 |
| 1996 | 5.4 | 22.5 |
| 1997 | 14.9 | 33.5 |
| 1998 | 14.8 | 28.7 |
| 1999 | 6.6 | 20.4 |
| 2000 | 17.0 | -9.7 |
| 2001 | -9.5 | -11.8 |
| 2002 | 4.4 | -21.6 |
| 2003 | 1.6 | 28.2 |
| 2004 | 1.7 | 10.7 |
| 2005 | 4.8 | 4.8 |
| 2006 | 5.1 | 15.8 |
| 2007 | 4.4 | 5.1 |
| 2008 | 5.6 | -36.8 |
| 2009 | -2.8 | 26.4 |
| 2010 | 7.9 | 15.1 |
| 2011 | 3.1 | 1.9 |
| 2012 | 7.6 | 16.0 |
| 2013 | 0.3 | 32.3 |
| 2014 | 6.4 | 13.5 |
| 2015 | 1.0 | 1.2 |
| 2016 | -0.9 | 12.0 |
| 2017 | 4.0 | 21.7 |
| 2018 | -5.5 | -4.6 |
| 2019 | 9.7 | 31.2 |
| 2020 | 9.7 | 18.3 |
| 2021 | 14.5 | 28.7 |
| 2022 | 6.1 | -18.2 |
| 2023 | 0.3 | 26.2 |
| 2024 | 13.4 | 24.9 |
| 2025 | 6.9 | 17.7 |

Beats both baselines in the test period (Sharpe): no.

## MNQ

15 versions; positive Sharpe in train: 15/15. Video rule (MAIN): `x=2.5 stop=0 tgt=0`. Train robust pick: `x=3.0 stop=3 tgt=0`. p1-only pick: `x=2.0 stop=2 tgt=0`.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades | win % | Sharpe at stress cost |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN (video) | 0.51 | 0.89 | 0.47 | 0.65 | 1.14 | 5.87 | 14.25 | 112.00 | 72.32 | 0.60 |
| train pick | 0.64 | 0.93 | 0.57 | 0.99 | 0.93 | 4.94 | 11.42 | 62.00 | 80.65 | 0.71 |
| buy and hold | 0.79 | 1.52 | 1.11 | 0.53 | 0.96 | 18.74 | 35.55 | 1.00 | 100.00 | 0.95 |
| MACD 12/144/9 | 0.59 | 1.12 | 0.87 | 0.57 | 0.35 | 7.88 | 21.57 | 104.00 | 41.35 | 0.72 |

Dollars for 1 MNQ contract (Dec 2012 - Dec 2025). Long only, so there are no sells.

| version | $/yr full | $/yr test | worst month $ | worst drop $ | longest losing streak | total $ without best 1% of trades | total $ |
|---|---|---|---|---|---|---|---|
| MAIN (video) | 1,433 | 3,792 | -2,376 | 5,889 | 3 | 15,552 | 18,743 |
| train pick | 1,135 | 2,683 | -1,954 | 2,135 | 2 | 11,390 | 14,844 |
| buy and hold | 3,453 | 9,564 | -4,022 | 11,784 | 0 | 0 | 45,150 |
| MACD 12/144/9 | 1,624 | 3,942 | -3,690 | 6,451 | 7 | 9,281 | 21,232 |

Per year (MAIN vs buy and hold):

| year | MAIN % | MAIN $ | B&H % | B&H $ |
|---|---|---|---|---|
| 2012 | 0.8 | 43.8 | -0.4 | -24.0 |
| 2013 | 5.1 | 313.1 | 35.0 | 1,860.5 |
| 2014 | 8.8 | 661.8 | 19.2 | 1,375.5 |
| 2015 | 3.1 | 303.1 | 8.7 | 744.0 |
| 2016 | -2.2 | -176.9 | 4.6 | 431.5 |
| 2017 | 7.1 | 773.6 | 31.5 | 3,062.5 |
| 2018 | -10.6 | -1,492.2 | -1.0 | -131.5 |
| 2019 | 6.0 | 885.3 | 37.8 | 4,790.0 |
| 2020 | 14.8 | 2,074.1 | 47.6 | 8,300.0 |
| 2021 | 6.7 | 1,786.3 | 26.8 | 6,907.5 |
| 2022 | 10.8 | 2,222.7 | -33.0 | -10,785.0 |
| 2023 | -0.4 | -334.7 | 53.9 | 11,787.0 |
| 2024 | 15.3 | 5,470.9 | 24.9 | 8,366.5 |
| 2025 | 14.5 | 6,212.4 | 20.1 | 8,465.8 |

Beats both baselines in the test period (Sharpe): no.
