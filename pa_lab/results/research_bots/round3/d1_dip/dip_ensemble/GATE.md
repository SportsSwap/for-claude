# dip_ensemble: gate on Yahoo daily 1993-01-04 .. 2012-11-30

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/gate.py. Rules: DECLARATION.md, ../COMMON_RULES.md. NQ = ^NDX, ES = ^GSPC (index data, entries 1993-01-04 on; earlier days only warm up the indicators). pnl % of price per position net of 0.02% a round trip unless marked; Sharpe from daily pnl booked on exit days, sqrt(252). avg_R_gross = gross points / ATR14 at entry.

**dip_ensemble: SURVIVES.** Versions positive at 0.02%: ^NDX 425 of 426, ^GSPC 426 of 426.

## Main (source) version(s) at 0.02%

| unit | main | npos_NQ | nversions | npos_ES | NQ_trades | NQ_win | NQ_avg_pct | NQ_sum_pct | NQ_sharpe | NQ_dd_pct | NQ_sum_pct_1.12pts | ES_trades | ES_win | ES_avg_pct | ES_sum_pct | ES_sharpe | ES_dd_pct | ES_sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| - | side=1,sub=-,m=1,trend=1,kind=ma5,H=5,k=6.0,R=0.0 | 425 | 426 | 426 | 586 | 0.679 | 0.199 | 116.341 | 0.414 | 28.112 | 63.938 | 502 | 0.695 | 0.118 | 59.299 | 0.393 | 22.100 | 7.860 |

## NQ: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ibs | 72 | 72 | 0.626 | 0.959 |
| - | ma5 | 72 | 72 | 0.576 | 1.066 |
| - | pdh | 72 | 72 | 0.590 | 1.132 |
| - | rsi | 72 | 72 | 0.581 | 1.004 |
| - | rt | 48 | 47 | 0.313 | 0.595 |
| - | time | 90 | 90 | 0.510 | 0.808 |

## NQ: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=-,m=3,trend=0,kind=pdh,H=15,k=6.0,R=0.0 | 250 | 0.752 | 1.163 | 290.699 | 1.132 | 25.121 | 0.438 | 294.449 | 268.699 |
| side=1,sub=-,m=3,trend=0,kind=pdh,H=7,k=6.0,R=0.0 | 261 | 0.743 | 1.135 | 296.264 | 1.120 | 18.802 | 0.413 | 300.179 | 273.454 |
| side=1,sub=-,m=3,trend=0,kind=pdh,H=7,k=3.0,R=0.0 | 267 | 0.745 | 1.112 | 296.897 | 1.071 | 18.097 | 0.413 | 300.902 | 273.844 |
| side=1,sub=-,m=3,trend=0,kind=pdh,H=15,k=3.0,R=0.0 | 262 | 0.756 | 1.140 | 298.805 | 1.069 | 18.426 | 0.427 | 302.735 | 276.022 |
| side=1,sub=-,m=3,trend=0,kind=ma5,H=7,k=6.0,R=0.0 | 254 | 0.728 | 1.101 | 279.560 | 1.066 | 20.335 | 0.394 | 283.370 | 257.845 |
| side=1,sub=-,m=3,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 246 | 0.732 | 1.117 | 274.780 | 1.059 | 26.654 | 0.414 | 278.470 | 253.479 |
| side=1,sub=-,m=3,trend=0,kind=ma5,H=7,k=3.0,R=0.0 | 261 | 0.732 | 1.088 | 284.029 | 1.031 | 18.097 | 0.397 | 287.944 | 261.756 |
| side=1,sub=-,m=3,trend=0,kind=pdh,H=5,k=6.0,R=0.0 | 278 | 0.694 | 0.973 | 270.371 | 1.023 | 24.396 | 0.343 | 274.541 | 245.872 |
| side=1,sub=-,m=3,trend=0,kind=ma5,H=15,k=3.0,R=0.0 | 258 | 0.736 | 1.102 | 284.374 | 1.009 | 18.097 | 0.405 | 288.244 | 262.285 |
| side=1,sub=-,m=3,trend=1,kind=rsi,H=15,k=6.0,R=0.0 | 136 | 0.765 | 1.176 | 159.989 | 1.004 | 11.189 | 0.559 | 162.029 | 147.238 |

## ES: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ibs | 72 | 72 | 0.587 | 1.056 |
| - | ma5 | 72 | 72 | 0.521 | 1.066 |
| - | pdh | 72 | 72 | 0.589 | 1.009 |
| - | rsi | 72 | 72 | 0.598 | 1.187 |
| - | rt | 48 | 48 | 0.537 | 0.804 |
| - | time | 90 | 90 | 0.534 | 0.992 |

## ES: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=-,m=3,trend=1,kind=rsi,H=15,k=3.0,R=0.0 | 142 | 0.803 | 0.829 | 117.693 | 1.187 | 6.855 | 0.733 | 119.823 | 102.643 |
| side=1,sub=-,m=3,trend=1,kind=rsi,H=15,k=6.0,R=0.0 | 138 | 0.804 | 0.850 | 117.281 | 1.179 | 9.585 | 0.750 | 119.351 | 102.490 |
| side=1,sub=-,m=3,trend=1,kind=rsi,H=7,k=6.0,R=0.0 | 141 | 0.780 | 0.756 | 106.601 | 1.097 | 9.630 | 0.673 | 108.716 | 91.440 |
| side=1,sub=-,m=3,trend=1,kind=ma5,H=5,k=6.0,R=0.0 | 151 | 0.742 | 0.585 | 88.320 | 1.066 | 7.435 | 0.531 | 90.585 | 72.339 |
| side=1,sub=-,m=3,trend=1,kind=rsi,H=5,k=6.0,R=0.0 | 150 | 0.707 | 0.675 | 101.213 | 1.065 | 6.639 | 0.615 | 103.463 | 85.319 |
| side=1,sub=-,m=3,trend=1,kind=ibs,H=7,k=6.0,R=0.0 | 162 | 0.772 | 0.479 | 77.587 | 1.056 | 7.199 | 0.450 | 80.017 | 60.354 |
| side=1,sub=-,m=3,trend=1,kind=pdh,H=5,k=6.0,R=0.0 | 152 | 0.743 | 0.585 | 88.866 | 1.009 | 5.815 | 0.527 | 91.146 | 72.733 |
| side=1,sub=-,m=3,trend=1,kind=ibs,H=15,k=6.0,R=0.0 | 158 | 0.778 | 0.476 | 75.188 | 1.003 | 7.880 | 0.447 | 77.558 | 58.423 |
| side=1,sub=-,m=3,trend=1,kind=ma5,H=15,k=6.0,R=0.0 | 143 | 0.748 | 0.610 | 87.261 | 1.001 | 9.795 | 0.532 | 89.406 | 72.085 |
| side=1,sub=-,m=3,trend=1,kind=time,H=5,k=6.0,R=0.0 | 149 | 0.611 | 0.761 | 113.409 | 0.992 | 7.887 | 0.663 | 115.644 | 97.582 |

Full table: gate.csv.
