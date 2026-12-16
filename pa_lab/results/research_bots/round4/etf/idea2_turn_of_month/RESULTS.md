# Idea 2: turn of month - R4-E results (data to 31 Dec 2025)

Rules and versions: ../DECLARATION.md. Costs: ETFs 0.02% a side (stress 0.05% a side); MNQ 1.12 points a round trip, $2/point (stress 0.02% a round trip). Sharpe = daily, yearly-scaled. Train <= 2022, test 2023-2025; p1 Dec 2012-Sep 2021, p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025.

## SPY

11 versions; positive Sharpe in train: 11/11. Video rule (MAIN): `entry=5th-last exit=day3 stop=0`. Train robust pick: `entry=5th-last exit=day3 stop=2`. p1-only pick: `entry=5th-last exit=day4 stop=0`.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades | win % | Sharpe at stress cost |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN (video) | 0.65 | 0.51 | 0.74 | 0.66 | -0.49 | 6.45 | 21.85 | 395.00 | 61.77 | 0.58 |
| train pick | 0.60 | 0.41 | 0.64 | 0.42 | -0.62 | 5.39 | 22.37 | 395.00 | 57.47 | 0.51 |
| buy and hold | 0.58 | 1.43 | 0.96 | 0.67 | 1.00 | 10.67 | 55.19 | 1.00 | 100.00 | 0.64 |
| MACD 12/144/9 | 0.26 | 1.40 | 0.71 | 0.67 | 0.98 | 3.14 | 49.43 | 278.00 | 42.09 | 0.30 |

Per year (MAIN vs buy and hold):

| year | MAIN % | B&H % |
|---|---|---|
| 1993 | 4.3 | 8.7 |
| 1994 | 3.2 | 0.4 |
| 1995 | 15.5 | 38.0 |
| 1996 | 6.8 | 22.5 |
| 1997 | 24.9 | 33.5 |
| 1998 | -13.5 | 28.7 |
| 1999 | 13.1 | 20.4 |
| 2000 | 4.8 | -9.7 |
| 2001 | 1.2 | -11.8 |
| 2002 | -13.8 | -21.6 |
| 2003 | 22.1 | 28.2 |
| 2004 | 11.7 | 10.7 |
| 2005 | 5.4 | 4.8 |
| 2006 | 9.1 | 15.8 |
| 2007 | -1.3 | 5.1 |
| 2008 | 14.6 | -36.8 |
| 2009 | 6.8 | 26.4 |
| 2010 | 11.6 | 15.1 |
| 2011 | 14.0 | 1.9 |
| 2012 | 11.0 | 16.0 |
| 2013 | 7.2 | 32.3 |
| 2014 | 1.1 | 13.5 |
| 2015 | 0.7 | 1.2 |
| 2016 | 3.5 | 12.0 |
| 2017 | 7.7 | 21.7 |
| 2018 | 6.7 | -4.6 |
| 2019 | 6.5 | 31.2 |
| 2020 | 27.6 | 18.3 |
| 2021 | -1.0 | 28.7 |
| 2022 | 0.9 | -18.2 |
| 2023 | 14.2 | 26.2 |
| 2024 | -5.4 | 24.9 |
| 2025 | 3.6 | 17.7 |

Beats both baselines in the test period (Sharpe): no.

## MNQ

11 versions; positive Sharpe in train: 11/11. Video rule (MAIN): `entry=5th-last exit=day3 stop=0`. Train robust pick: `entry=4th-last exit=day4 stop=0`. p1-only pick: `entry=5th-last exit=day4 stop=0`.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades | win % | Sharpe at stress cost |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN (video) | 0.69 | 0.88 | 0.88 | 0.71 | -0.17 | 8.27 | 16.91 | 153.00 | 63.40 | 0.73 |
| train pick | 0.77 | 0.31 | 0.85 | 0.99 | -1.05 | 7.52 | 24.01 | 153.00 | 67.97 | 0.66 |
| buy and hold | 0.79 | 1.52 | 1.11 | 0.53 | 0.96 | 18.74 | 35.55 | 1.00 | 100.00 | 0.95 |
| MACD 12/144/9 | 0.59 | 1.12 | 0.87 | 0.57 | 0.35 | 7.88 | 21.57 | 104.00 | 41.35 | 0.72 |

Dollars for 1 MNQ contract (Dec 2012 - Dec 2025). Long only, so there are no sells.

| version | $/yr full | $/yr test | worst month $ | worst drop $ | longest losing streak | total $ without best 1% of trades | total $ |
|---|---|---|---|---|---|---|---|
| MAIN (video) | 1,429 | 2,989 | -2,786 | 6,955 | 4 | 13,678 | 18,689 |
| train pick | 1,115 | 487 | -3,503 | 10,314 | 3 | 9,446 | 14,574 |
| buy and hold | 3,453 | 9,564 | -4,022 | 11,784 | 0 | 0 | 45,150 |
| MACD 12/144/9 | 1,624 | 3,942 | -3,690 | 6,451 | 7 | 9,281 | 21,232 |

Per year (MAIN vs buy and hold):

| year | MAIN % | MAIN $ | B&H % | B&H $ |
|---|---|---|---|---|
| 2012 | -0.2 | -9.0 | -0.4 | -24.0 |
| 2013 | 29.2 | 1,548.6 | 35.0 | 1,860.5 |
| 2014 | 1.1 | 114.1 | 19.2 | 1,375.5 |
| 2015 | -0.4 | -40.4 | 8.7 | 744.0 |
| 2016 | -2.8 | -312.9 | 4.6 | 431.5 |
| 2017 | 10.7 | 1,132.1 | 31.5 | 3,062.5 |
| 2018 | 11.2 | 1,368.1 | -1.0 | -131.5 |
| 2019 | 9.1 | 1,279.6 | 37.8 | 4,790.0 |
| 2020 | 40.8 | 7,292.1 | 47.6 | 8,300.0 |
| 2021 | -6.7 | -1,974.9 | 26.8 | 6,907.5 |
| 2022 | -2.9 | -654.4 | -33.0 | -10,785.0 |
| 2023 | 26.9 | 6,565.1 | 53.9 | 11,787.0 |
| 2024 | -4.3 | -1,394.9 | 24.9 | 8,366.5 |
| 2025 | 7.7 | 3,775.4 | 20.1 | 8,465.8 |

Beats both baselines in the test period (Sharpe): no.
