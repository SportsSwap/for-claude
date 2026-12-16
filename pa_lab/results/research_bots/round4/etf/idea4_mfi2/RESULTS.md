# Idea 4: mfi2 - R4-E results (data to 31 Dec 2025)

Rules and versions: ../DECLARATION.md. Costs: ETFs 0.02% a side (stress 0.05% a side); MNQ 1.12 points a round trip, $2/point (stress 0.02% a round trip). Sharpe = daily, yearly-scaled. Train <= 2022, test 2023-2025; p1 Dec 2012-Sep 2021, p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025.

## QQQ

15 versions; positive Sharpe in train: 15/15. Video rule (MAIN): `x=10 stop=0 tgt=0`. Train robust pick: `x=10 stop=0 tgt=0`. p1-only pick: `x=5 stop=0 tgt=0`.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades | win % | Sharpe at stress cost |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN (video) | 0.54 | 1.10 | 0.92 | 0.78 | 0.65 | 9.73 | 37.97 | 665.00 | 70.38 | 0.51 |
| train pick | 0.54 | 1.10 | 0.92 | 0.78 | 0.65 | 9.73 | 37.97 | 665.00 | 70.38 | 0.51 |
| buy and hold | 0.41 | 1.53 | 1.14 | 0.55 | 0.97 | 10.41 | 82.96 | 1.00 | 100.00 | 0.50 |
| MACD 12/144/9 | 0.12 | 1.08 | 0.90 | 0.58 | 0.27 | 2.03 | 65.36 | 217.00 | 35.94 | 0.18 |

Per year (MAIN vs buy and hold):

| year | MAIN % | B&H % |
|---|---|---|
| 1999 | 26.2 | 78.9 |
| 2000 | 14.7 | -36.1 |
| 2001 | -1.4 | -33.3 |
| 2002 | -2.2 | -37.4 |
| 2003 | 32.6 | 49.7 |
| 2004 | -0.5 | 10.5 |
| 2005 | -3.2 | 1.6 |
| 2006 | 9.3 | 7.1 |
| 2007 | 4.6 | 19.0 |
| 2008 | 20.4 | -41.7 |
| 2009 | 14.7 | 54.7 |
| 2010 | 3.4 | 20.1 |
| 2011 | 1.8 | 3.5 |
| 2012 | 4.0 | 18.1 |
| 2013 | 17.2 | 36.6 |
| 2014 | 12.5 | 19.2 |
| 2015 | 5.2 | 9.4 |
| 2016 | 3.0 | 7.1 |
| 2017 | 15.6 | 32.7 |
| 2018 | -12.7 | -0.1 |
| 2019 | 21.6 | 39.0 |
| 2020 | 30.0 | 48.4 |
| 2021 | 22.7 | 27.4 |
| 2022 | -7.2 | -32.6 |
| 2023 | 13.8 | 54.9 |
| 2024 | 17.1 | 25.6 |
| 2025 | 13.2 | 20.7 |

Beats both baselines in the test period (Sharpe): no.

## MNQ

15 versions; positive Sharpe in train: 15/15. Video rule (MAIN): `x=10 stop=0 tgt=0`. Train robust pick: `x=10 stop=0 tgt=0`. p1-only pick: `x=5 stop=0 tgt=0`.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades | win % | Sharpe at stress cost |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN (video) | 0.83 | 1.08 | 0.97 | 0.85 | 0.55 | 11.35 | 18.42 | 312.00 | 75.00 | 0.88 |
| train pick | 0.83 | 1.08 | 0.97 | 0.85 | 0.55 | 11.35 | 18.42 | 312.00 | 75.00 | 0.88 |
| buy and hold | 0.79 | 1.52 | 1.11 | 0.53 | 0.96 | 18.74 | 35.55 | 1.00 | 100.00 | 0.95 |
| MACD 12/144/9 | 0.59 | 1.12 | 0.87 | 0.57 | 0.35 | 7.88 | 21.57 | 104.00 | 41.35 | 0.72 |

Dollars for 1 MNQ contract (Dec 2012 - Dec 2025). Long only, so there are no sells.

| version | $/yr full | $/yr test | worst month $ | worst drop $ | longest losing streak | total $ without best 1% of trades | total $ |
|---|---|---|---|---|---|---|---|
| MAIN (video) | 2,073 | 4,375 | -1,851 | 4,474 | 4 | 20,012 | 27,104 |
| train pick | 2,073 | 4,375 | -1,851 | 4,474 | 4 | 20,012 | 27,104 |
| buy and hold | 3,453 | 9,564 | -4,022 | 11,784 | 0 | 0 | 45,150 |
| MACD 12/144/9 | 1,624 | 3,942 | -3,690 | 6,451 | 7 | 9,281 | 21,232 |

Per year (MAIN vs buy and hold):

| year | MAIN % | MAIN $ | B&H % | B&H $ |
|---|---|---|---|---|
| 2012 | 1.7 | 91.8 | -0.4 | -24.0 |
| 2013 | 13.0 | 759.7 | 35.0 | 1,860.5 |
| 2014 | 13.7 | 923.0 | 19.2 | 1,375.5 |
| 2015 | 4.9 | 426.0 | 8.7 | 744.0 |
| 2016 | 5.2 | 492.5 | 4.6 | 431.5 |
| 2017 | 15.9 | 1,694.7 | 31.5 | 3,062.5 |
| 2018 | -12.5 | -1,822.5 | -1.0 | -131.5 |
| 2019 | 22.1 | 2,821.0 | 37.8 | 4,790.0 |
| 2020 | 32.4 | 4,669.7 | 47.6 | 8,300.0 |
| 2021 | 23.2 | 5,848.0 | 26.8 | 6,907.5 |
| 2022 | -6.3 | -1,892.2 | -33.0 | -10,785.0 |
| 2023 | 14.8 | 3,308.0 | 53.9 | 11,787.0 |
| 2024 | 14.8 | 4,896.7 | 24.9 | 8,366.5 |
| 2025 | 13.3 | 4,887.7 | 20.1 | 8,465.8 |

Beats both baselines in the test period (Sharpe): no.
