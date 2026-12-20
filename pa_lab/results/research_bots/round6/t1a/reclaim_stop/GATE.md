# reclaim_stop: gate on Yahoo daily (^NDX, ^GSPC)

Generated 2026-12-20 by r6t1a_gate.py. Window 1993-01-04 .. 2012-11-30 (entries); daily-bar fills, conservative same-bar stop rule. % of price per position; Sharpe from daily pnl booked on exit days.

**reclaim_stop: DIES (main loses on NQ; only 12/72 positive).** Positive at 0.02%: ^NDX 12 of 72, ^GSPC 69.

## Main version(s)

| unit | main | NQ_pos | versions | ES_pos | NQ_trades | NQ_sum_0.02% | NQ_sh_0.02% | NQ_sum_pts | NQ_hold_days | ES_trades | ES_sum_0.02% | ES_sh_0.02% | ES_sum_pts | ES_hold_days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| - | b=0.25,vix=0,exit=ma5,setup=either | 12 | 72 | 69 | 867 | -138.144 | -0.495 | -208.610 | 1.422 | 811 | 62.817 | 0.369 | 15.845 | 1.476 |

## NQ: top 8 by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1)

| unit | version | trades | sum_0.02% | sh_0.02% | sum_0.005% | sh_0.005% | sum_pts | sh_pts | avg_R_gross | hold_days |
|---|---|---|---|---|---|---|---|---|---|---|
| - | b=0.0,vix=0,exit=1.5R,setup=either | 925 | 55.795 | 0.197 | 69.670 | 0.246 | -23.565 | -0.083 | 0.026 | 1.830 |
| - | b=0.0,vix=0,exit=pdh,setup=either | 964 | 55.895 | 0.196 | 70.355 | 0.247 | -26.774 | -0.094 | 0.035 | 1.523 |
| - | b=0.0,vix=0,exit=pdh,setup=low7 | 549 | 49.524 | 0.196 | 57.759 | 0.228 | 4.535 | 0.018 | 0.038 | 1.565 |
| - | b=0.0,vix=0,exit=ma5,setup=either | 993 | 49.892 | 0.182 | 64.787 | 0.236 | -34.343 | -0.125 | 0.027 | 1.346 |
| - | b=0.0,vix=1,exit=pdh,setup=low7 | 207 | 23.917 | 0.142 | 27.022 | 0.161 | 7.540 | 0.045 | 0.040 | 1.647 |
| - | b=0.0,vix=0,exit=ma5,setup=low7 | 547 | 27.924 | 0.112 | 36.129 | 0.145 | -16.706 | -0.067 | 0.024 | 1.543 |
| - | b=0.0,vix=1,exit=pdh,setup=either | 253 | 18.940 | 0.106 | 22.735 | 0.127 | -2.223 | -0.012 | 0.032 | 1.625 |
| - | b=0.0,vix=1,exit=ma5,setup=ibs | 198 | 12.961 | 0.089 | 15.931 | 0.110 | -3.567 | -0.025 | 0.022 | 1.333 |

## ES: top 8 by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1)

| unit | version | trades | sum_0.02% | sh_0.02% | sum_0.005% | sh_0.005% | sum_pts | sh_pts | avg_R_gross | hold_days |
|---|---|---|---|---|---|---|---|---|---|---|
| - | b=0.0,vix=0,exit=pdh,setup=either | 899 | 258.570 | 1.329 | 272.055 | 1.396 | 205.897 | 1.064 | 0.220 | 1.606 |
| - | b=0.0,vix=0,exit=ma5,setup=either | 933 | 235.553 | 1.317 | 249.548 | 1.392 | 180.953 | 1.017 | 0.200 | 1.394 |
| - | b=0.0,vix=0,exit=pdh,setup=ibs | 759 | 191.617 | 1.097 | 203.002 | 1.160 | 148.022 | 0.851 | 0.190 | 1.582 |
| - | b=0.0,vix=0,exit=1.5R,setup=either | 887 | 177.119 | 1.050 | 190.424 | 1.127 | 125.268 | 0.746 | 0.157 | 1.749 |
| - | b=0.0,vix=0,exit=ma5,setup=ibs | 789 | 158.371 | 1.021 | 170.206 | 1.096 | 113.081 | 0.733 | 0.160 | 1.312 |
| - | b=0.0,vix=0,exit=pdh,setup=low7 | 541 | 162.868 | 1.016 | 170.983 | 1.064 | 131.010 | 0.821 | 0.224 | 1.734 |
| - | b=0.0,vix=0,exit=ma5,setup=low7 | 548 | 151.975 | 0.989 | 160.195 | 1.041 | 119.646 | 0.782 | 0.212 | 1.617 |
| - | b=0.0,vix=0,exit=1R,setup=either | 901 | 157.519 | 0.987 | 171.034 | 1.069 | 104.771 | 0.659 | 0.142 | 1.650 |
