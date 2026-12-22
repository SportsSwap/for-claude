# R7-T1 gate on Yahoo daily ^NDX / ^GSPC (entries 1993-01-04 .. 2012-11-30)

Daily bars are the path; stops first whenever a day's range reaches them; morning exits = next 09:30 open; idea 2's W1 and W2 are the same on daily bars (W1 rows shown). % of price per trade, Sharpe from daily pnl on exit days. Survival (COMMON_RULES): MAIN version > 0 at 0.02% on ^NDX and ^GSPC, and >= half of the gateable versions > 0 at 0.02% on ^NDX.

- ^NDX: years left out of open-based versions (stale opens > 20%): [1985, 1986, 1987, 1988, 1989, 1990, 1991, 1992, 1993, 1994, 1995, 1996, 1997, 1998, 1999]
- ^GSPC: years left out of open-based versions (stale opens > 20%): [1970, 1971, 1972, 1973, 1974, 1975, 1976, 1977, 1978, 1979, 1980, 1981, 1982, 1983, 1984, 1985, 1986, 1987, 1989, 1990, 1991, 1992, 1993, 1994, 1995, 1996, 1997, 1998, 1999, 2000, 2001, 2002, 2003, 2004, 2005, 2006, 2012]

## weak_close_night: DIES

Gateable versions 224; positive at 0.02% on ^NDX 203, on ^GSPC 68. Main version `T=T2|E=E1|X=X3|S=S0|G=G0`: NQ_trades 779.000, NQ_sum_0.02% 29.200, NQ_sh_0.02% 0.238, ES_trades 265.000, ES_sum_0.02% -3.843, ES_sh_0.02% -0.239

Top 6 on ^NDX by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1):

| version | NQ_trades | NQ_sum_0.02% | NQ_sh_0.02% | ES_trades | ES_sum_0.02% | ES_sh_0.02% |
|---|---|---|---|---|---|---|
| T=T3|E=E1|X=X6|S=S0|G=G1 | 119 | 76.567 | 0.935 | 120 | 18.065 | 0.287 |
| T=T3|E=E1|X=X6|S=S1|G=G1 | 119 | 76.567 | 0.935 | 120 | 15.263 | 0.237 |
| T=T3|E=E1|X=X5|S=S1|G=G1 | 119 | 54.830 | 0.889 | 120 | 6.729 | 0.148 |
| T=T3|E=E1|X=X5|S=S0|G=G1 | 119 | 54.830 | 0.889 | 120 | 10.067 | 0.232 |
| T=T4|E=E1|X=X6|S=S1|G=G1 | 144 | 80.352 | 0.875 | 159 | 7.288 | 0.101 |
| T=T4|E=E1|X=X6|S=S0|G=G1 | 144 | 80.352 | 0.875 | 159 | 7.035 | 0.093 |

## dip_limit_day: SURVIVES

Gateable versions 312; positive at 0.02% on ^NDX 159, on ^GSPC 90. Main version `side=long|T=L1|G=G0|k=0.25|W=W1|X=X1|S=S0`: NQ_trades 698.000, NQ_sum_0.02% 129.425, NQ_sh_0.02% 0.535, ES_trades 572.000, ES_sum_0.02% 23.347, ES_sh_0.02% 0.169

Top 6 on ^NDX by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1):

| version | NQ_trades | NQ_sum_0.02% | NQ_sh_0.02% | ES_trades | ES_sum_0.02% | ES_sh_0.02% |
|---|---|---|---|---|---|---|
| side=long|T=L1|G=G0|k=0.5|W=W1|X=X1|S=S0 | 467 | 118.410 | 0.649 | 406 | 70.485 | 0.553 |
| side=long|T=L1|G=G0|k=0.75|W=W1|X=X1|S=S0 | 294 | 90.041 | 0.640 | 260 | 38.973 | 0.488 |
| side=long|T=L1|G=G1|k=0.75|W=W1|X=X1|S=S0 | 73 | 51.885 | 0.614 | 69 | 37.929 | 0.627 |
| side=long|T=L1|G=G1|k=0.75|W=W1|X=X4|S=S0 | 73 | 40.051 | 0.565 | 69 | 28.773 | 0.591 |
| side=long|T=L1|G=G1|k=0.5|W=W1|X=X1|S=S0 | 106 | 57.452 | 0.559 | 102 | 52.675 | 0.620 |
| side=long|T=L3|G=G0|k=0.25|W=W1|X=X1|S=S0 | 330 | 110.160 | 0.542 | 333 | -11.280 | -0.092 |

## close_pressure_fade: SURVIVES

Gateable versions 18; positive at 0.02% on ^NDX 18, on ^GSPC 6. Main version `z=1.5|F=off|X=X1|sides=both`: NQ_trades 504.000, NQ_sum_0.02% 50.324, NQ_sh_0.02% 0.557, ES_trades 209.000, ES_sum_0.02% 0.960, ES_sh_0.02% 0.077

Top 6 on ^NDX by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1):

| version | NQ_trades | NQ_sum_0.02% | NQ_sh_0.02% | ES_trades | ES_sum_0.02% | ES_sh_0.02% |
|---|---|---|---|---|---|---|
| z=1.5|F=off|X=X1|sides=both | 504 | 50.324 | 0.557 | 209 | 0.960 | 0.077 |
| z=1.5|F=off|X=X2|sides=both | 504 | 50.324 | 0.557 | 209 | 0.960 | 0.077 |
| z=1.5|F=off|X=X3|sides=both | 504 | 50.324 | 0.557 | 209 | 0.960 | 0.077 |
| z=1.0|F=off|X=X1|sides=both | 1051 | 67.128 | 0.494 | 391 | 2.519 | 0.153 |
| z=1.0|F=off|X=X3|sides=both | 1051 | 67.128 | 0.494 | 391 | 2.519 | 0.153 |
| z=1.0|F=off|X=X2|sides=both | 1051 | 67.128 | 0.494 | 391 | 2.519 | 0.153 |

## pre_holiday: SURVIVES

Gateable versions 6; positive at 0.02% on ^NDX 5, on ^GSPC 4. Main version `X=X2|C=C1`: NQ_trades 189.000, NQ_sum_0.02% 16.156, NQ_sh_0.02% 0.120, ES_trades 189.000, ES_sum_0.02% 15.752, ES_sh_0.02% 0.203

Top 6 on ^NDX by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1):

| version | NQ_trades | NQ_sum_0.02% | NQ_sh_0.02% | ES_trades | ES_sum_0.02% | ES_sh_0.02% |
|---|---|---|---|---|---|---|
| X=X3|C=C1 | 169 | 45.054 | 0.297 | 169 | 28.464 | 0.320 |
| X=X3|C=C2 | 86 | 36.390 | 0.286 | 81 | 25.266 | 0.384 |
| X=X2|C=C1 | 189 | 16.156 | 0.120 | 189 | 15.752 | 0.203 |
| X=X2|C=C2 | 90 | 7.734 | 0.070 | 82 | 8.405 | 0.147 |
| X=X1|C=C2 | 58 | 0.620 | 0.015 | 17 | -1.334 | -0.190 |
| X=X1|C=C1 | 127 | -6.129 | -0.121 | 49 | -2.521 | -0.305 |

