# Idea 1: connors rsi2 - R4-E results (data to 31 Dec 2025)

Rules and versions: ../DECLARATION.md. Costs: ETFs 0.02% a side (stress 0.05% a side); MNQ 1.12 points a round trip, $2/point (stress 0.02% a round trip). Sharpe = daily, yearly-scaled. Train <= 2022, test 2023-2025; p1 Dec 2012-Sep 2021, p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025.

## QQQ

15 versions; positive Sharpe in train: 15/15. Video rule (MAIN): `x=10 stop=0 tgt=0`. Train robust pick: `x=15 stop=0 tgt=0`. p1-only pick: `x=15 stop=0 tgt=0`.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades | win % | Sharpe at stress cost |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN (video) | 0.35 | 0.95 | 0.34 | 0.44 | 0.95 | 3.07 | 15.71 | 203.00 | 68.97 | 0.36 |
| train pick | 0.43 | 1.10 | 0.63 | 0.74 | 0.89 | 4.38 | 15.71 | 281.00 | 68.68 | 0.43 |
| buy and hold | 0.41 | 1.53 | 1.14 | 0.55 | 0.97 | 10.41 | 82.96 | 1.00 | 100.00 | 0.50 |
| MACD 12/144/9 | 0.12 | 1.08 | 0.90 | 0.58 | 0.27 | 2.03 | 65.36 | 217.00 | 35.94 | 0.18 |

Per year (MAIN vs buy and hold):

| year | MAIN % | B&H % |
|---|---|---|
| 1999 | 0.0 | 78.9 |
| 2000 | 7.2 | -36.1 |
| 2001 | 0.0 | -33.3 |
| 2002 | 0.0 | -37.4 |
| 2003 | 12.6 | 49.7 |
| 2004 | 6.2 | 10.5 |
| 2005 | -2.0 | 1.6 |
| 2006 | 4.7 | 7.1 |
| 2007 | 2.6 | 19.0 |
| 2008 | -3.1 | -41.7 |
| 2009 | 10.7 | 54.7 |
| 2010 | 4.9 | 20.1 |
| 2011 | -4.3 | 3.5 |
| 2012 | 6.7 | 18.1 |
| 2013 | 6.9 | 36.6 |
| 2014 | 4.2 | 19.2 |
| 2015 | 9.3 | 9.4 |
| 2016 | -5.3 | 7.1 |
| 2017 | 6.1 | 32.7 |
| 2018 | -2.0 | -0.1 |
| 2019 | -0.3 | 39.0 |
| 2020 | -3.2 | 48.4 |
| 2021 | 8.1 | 27.4 |
| 2022 | -4.1 | -32.6 |
| 2023 | 5.9 | 54.9 |
| 2024 | 13.0 | 25.6 |
| 2025 | 1.3 | 20.7 |

Filter check (CLAUDE.md 6): trades the SMA(200) filter removes vs keeps (threshold 10, main exit):

| trades | n | win | avg % per trade | sum % |
|---|---|---|---|---|
| kept (close above SMA200) | 203 | 0.69 | 0.42 | 84.44 |
| removed (close below SMA200) | 110 | 0.75 | 1.13 | 123.88 |

Beats both baselines in the test period (Sharpe): no.

## MNQ

15 versions; positive Sharpe in train: 15/15. Video rule (MAIN): `x=10 stop=0 tgt=0`. Train robust pick: `x=5 stop=2 tgt=0`. p1-only pick: `x=15 stop=2 tgt=0`.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades | win % | Sharpe at stress cost |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN (video) | 0.49 | 0.94 | 0.55 | 0.54 | 0.94 | 4.27 | 9.41 | 112.00 | 68.75 | 0.58 |
| train pick | 0.53 | 0.65 | 0.45 | 1.02 | 0.44 | 2.63 | 16.59 | 58.00 | 74.14 | 0.55 |
| buy and hold | 0.79 | 1.52 | 1.11 | 0.53 | 0.96 | 18.74 | 35.55 | 1.00 | 100.00 | 0.95 |
| MACD 12/144/9 | 0.59 | 1.12 | 0.87 | 0.57 | 0.35 | 7.88 | 21.57 | 104.00 | 41.35 | 0.72 |

Dollars for 1 MNQ contract (Dec 2012 - Dec 2025). Long only, so there are no sells.

| version | $/yr full | $/yr test | worst month $ | worst drop $ | longest losing streak | total $ without best 1% of trades | total $ |
|---|---|---|---|---|---|---|---|
| MAIN (video) | 811 | 2,239 | -1,632 | 2,663 | 3 | 8,499 | 10,598 |
| train pick | 607 | 1,012 | -511 | 2,599 | 2 | 6,482 | 7,931 |
| buy and hold | 3,453 | 9,564 | -4,022 | 11,784 | 0 | 0 | 45,150 |
| MACD 12/144/9 | 1,624 | 3,942 | -3,690 | 6,451 | 7 | 9,281 | 21,232 |

Per year (MAIN vs buy and hold):

| year | MAIN % | MAIN $ | B&H % | B&H $ |
|---|---|---|---|---|
| 2012 | 0.0 | 0.0 | -0.4 | -24.0 |
| 2013 | 15.4 | 834.3 | 35.0 | 1,860.5 |
| 2014 | 7.5 | 534.8 | 19.2 | 1,375.5 |
| 2015 | 8.4 | 703.1 | 8.7 | 744.0 |
| 2016 | -2.9 | -242.2 | 4.6 | 431.5 |
| 2017 | 5.8 | 640.1 | 31.5 | 3,062.5 |
| 2018 | -1.9 | -287.9 | -1.0 | -131.5 |
| 2019 | 1.4 | 223.1 | 37.8 | 4,790.0 |
| 2020 | -1.9 | -377.2 | 47.6 | 8,300.0 |
| 2021 | 10.6 | 3,047.6 | 26.8 | 6,907.5 |
| 2022 | -4.0 | -1,177.0 | -33.0 | -10,785.0 |
| 2023 | 5.5 | 1,488.8 | 53.9 | 11,787.0 |
| 2024 | 13.5 | 4,866.6 | 24.9 | 8,366.5 |
| 2025 | 0.7 | 343.8 | 20.1 | 8,465.8 |

Filter check (CLAUDE.md 6): trades the SMA(200) filter removes vs keeps (threshold 10, main exit):

| trades | n | win | avg % per trade | sum % |
|---|---|---|---|---|
| kept (close above SMA200) | 112 | 0.69 | 0.50 | 56.43 |
| removed (close below SMA200) | 31 | 0.74 | 1.04 | 32.22 |

Beats both baselines in the test period (Sharpe): no.

## SURVIVORSHIP-BIASED check: 4 positions across today's Nasdaq-100 members (NOT the result)

Point-in-time member prices are not available (Yahoo has no prices for removed/delisted members), so this uses only the companies in the index in late 2026 - the winners that survived. It flatters any buy-the-dip rule and must not be read as what the strategy would have made.

| version | Sharpe train | Sharpe test | Sharpe p1 | Sharpe p2 | Sharpe p3 | CAGR full % | worst drop % | trades |
|---|---|---|---|---|---|---|---|---|
| x=10 stop=0 tgt=0 max4 | 0.92 | 1.89 | 1.02 | 1.48 | 1.37 | 21.70 | 48.92 | 4,574.00 |
| x=15 stop=0 tgt=0 max4 | 1.05 | 1.39 | 1.02 | 1.45 | 0.61 | 24.67 | 45.18 | 5,264.00 |
| x=5 stop=0 tgt=0 max4 | 0.90 | 1.10 | 1.15 | 0.82 | 0.64 | 16.49 | 37.69 | 3,268.00 |
