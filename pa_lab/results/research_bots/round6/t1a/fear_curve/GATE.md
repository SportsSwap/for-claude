# fear_curve: gate on Yahoo daily (^NDX, ^GSPC)

Generated 2026-12-20 by r6t1a_gate.py. Window 2007-01-03 .. 2012-11-30 (entries); daily-bar fills, conservative same-bar stop rule. % of price per position; Sharpe from daily pnl booked on exit days.

**fear_curve: SURVIVES.** Positive at 0.02%: ^NDX 141 of 144, ^GSPC 134.

## Main version(s)

| unit | main | NQ_pos | versions | ES_pos | NQ_trades | NQ_sum_0.02% | NQ_sh_0.02% | NQ_sum_pts | NQ_hold_days | ES_trades | ES_sum_0.02% | ES_sh_0.02% | ES_sum_pts | ES_hold_days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| - | g=1.0,T=T1,exit=ma5,H=10,k=6.0 | 141 | 144 | 134 | 47 | 36.088 | 0.811 | 33.768 | 2.936 | 49 | 33.157 | 0.609 | 30.813 | 2.959 |

## Information only (not binding): 1993-2006 with the stand-in curve (VIX / SMA63 of VIX, scaled)

Versions positive at 0.02%: ^NDX 144 of 144, ^GSPC 143.

| unit | main | NQ_pos | versions | ES_pos | NQ_trades | NQ_sum_0.02% | NQ_sh_0.02% | NQ_sum_pts | NQ_hold_days | ES_trades | ES_sum_0.02% | ES_sh_0.02% | ES_sum_pts | ES_hold_days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| - | g=1.0,T=T1,exit=ma5,H=10,k=6.0 | 144 | 144 | 143 | 197 | 145.405 | 0.824 | 124.653 | 3.071 | 180 | 67.922 | 0.653 | 55.131 | 3.039 |

## NQ: top 8 by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1)

| unit | version | trades | sum_0.02% | sh_0.02% | sum_0.005% | sh_0.005% | sum_pts | sh_pts | avg_R_gross | hold_days |
|---|---|---|---|---|---|---|---|---|---|---|
| - | g=0.9,T=T2,exit=ma5,H=10,k=6.0 | 158 | 100.212 | 1.349 | 102.582 | 1.379 | 93.460 | 1.265 | 0.288 | 2.981 |
| - | g=0.95,T=T2,exit=ma5,H=10,k=6.0 | 110 | 87.596 | 1.338 | 89.246 | 1.361 | 82.602 | 1.270 | 0.328 | 3.000 |
| - | g=0.9,T=T2,exit=ma5,H=5,k=6.0 | 175 | 100.735 | 1.124 | 103.360 | 1.153 | 93.256 | 1.045 | 0.256 | 2.543 |
| - | g=0.9,T=T1,exit=pdh,H=10,k=6.0 | 131 | 85.614 | 1.077 | 87.579 | 1.100 | 80.043 | 1.011 | 0.294 | 3.832 |
| - | g=0.9,T=T2,exit=pdh,H=10,k=6.0 | 141 | 88.668 | 1.050 | 90.783 | 1.074 | 82.623 | 0.982 | 0.300 | 3.801 |
| - | g=0.9,T=T1,exit=ma5,H=10,k=6.0 | 141 | 76.524 | 1.042 | 78.639 | 1.070 | 70.533 | 0.965 | 0.249 | 3.078 |
| - | g=0.95,T=T2,exit=ma5,H=5,k=6.0 | 118 | 81.114 | 1.035 | 82.884 | 1.056 | 75.683 | 0.970 | 0.273 | 2.661 |
| - | g=0.9,T=T2,exit=ma5,H=5,k=3.0 | 174 | 95.739 | 1.023 | 98.349 | 1.050 | 88.286 | 0.947 | 0.243 | 2.483 |

## ES: top 8 by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1)

| unit | version | trades | sum_0.02% | sh_0.02% | sum_0.005% | sh_0.005% | sum_pts | sh_pts | avg_R_gross | hold_days |
|---|---|---|---|---|---|---|---|---|---|---|
| - | g=0.95,T=T1,exit=pdh,H=10,k=6.0 | 102 | 82.042 | 1.060 | 83.572 | 1.078 | 77.367 | 1.003 | 0.358 | 3.608 |
| - | g=0.95,T=T2,exit=pdh,H=10,k=6.0 | 103 | 76.937 | 0.994 | 78.482 | 1.013 | 72.199 | 0.936 | 0.316 | 3.728 |
| - | g=0.9,T=T3,exit=pdh,H=5,k=6.0 | 93 | 63.503 | 0.990 | 64.898 | 1.010 | 59.432 | 0.930 | 0.314 | 3.183 |
| - | g=0.9,T=T3,exit=ma5,H=5,k=6.0 | 93 | 63.282 | 0.975 | 64.677 | 0.995 | 59.210 | 0.916 | 0.326 | 3.000 |
| - | g=0.95,T=T3,exit=pdh,H=5,k=6.0 | 66 | 56.247 | 0.938 | 57.237 | 0.953 | 53.281 | 0.892 | 0.353 | 3.152 |
| - | g=0.9,T=T3,exit=cool,H=5,k=6.0 | 103 | 75.576 | 0.906 | 77.121 | 0.924 | 71.095 | 0.855 | 0.332 | 4.010 |
| - | g=1.0,T=T2,exit=pdh,H=10,k=6.0 | 51 | 56.202 | 0.890 | 56.967 | 0.901 | 53.709 | 0.854 | 0.357 | 3.471 |
| - | g=1.0,T=T1,exit=pdh,H=10,k=6.0 | 49 | 55.366 | 0.889 | 56.101 | 0.900 | 52.979 | 0.854 | 0.411 | 3.367 |
