# smash_day: gate on Yahoo daily (^NDX, ^GSPC)

Generated 2026-12-20 by r6t1a_gate.py. Window 1993-01-04 .. 2012-11-30 (entries); daily-bar fills, conservative same-bar stop rule. % of price per position; Sharpe from daily pnl booked on exit days.

**smash_day: SURVIVES.** Positive at 0.02%: ^NDX 138 of 144, ^GSPC 140.

## Main version(s)

| unit | main | NQ_pos | versions | ES_pos | NQ_trades | NQ_sum_0.02% | NQ_sh_0.02% | NQ_sum_pts | NQ_hold_days | ES_trades | ES_sum_0.02% | ES_sh_0.02% | ES_sum_pts | ES_hold_days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| - | type=naked,N=1,trend=0,exit=bailO,k=6.0 | 138 | 144 | 140 | 246 | 86.004 | 0.463 | 66.296 | 4.159 | 220 | 29.052 | 0.203 | 16.021 | 3.714 |

## NQ: top 8 by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1)

| unit | version | trades | sum_0.02% | sh_0.02% | sum_0.005% | sh_0.005% | sum_pts | sh_pts | avg_R_gross | hold_days |
|---|---|---|---|---|---|---|---|---|---|---|
| - | type=both,N=1,trend=0,exit=ma5,k=6.0 | 297 | 126.854 | 0.859 | 131.309 | 0.887 | 103.895 | 0.708 | 0.158 | 1.993 |
| - | type=naked,N=1,trend=0,exit=ma5,k=6.0 | 272 | 122.564 | 0.842 | 126.644 | 0.868 | 101.187 | 0.699 | 0.170 | 2.085 |
| - | type=both,N=1,trend=0,exit=ma5,k=3.0 | 299 | 118.083 | 0.784 | 122.568 | 0.813 | 95.030 | 0.635 | 0.146 | 1.923 |
| - | type=naked,N=1,trend=0,exit=ma5,k=3.0 | 274 | 113.793 | 0.766 | 117.903 | 0.793 | 92.322 | 0.625 | 0.157 | 2.007 |
| - | type=both,N=8,trend=1,exit=bailO,k=6.0 | 67 | 38.959 | 0.760 | 39.964 | 0.776 | 33.706 | 0.671 | 0.279 | 3.612 |
| - | type=naked,N=8,trend=1,exit=bailO,k=6.0 | 44 | 32.599 | 0.754 | 33.259 | 0.765 | 28.993 | 0.688 | 0.410 | 3.727 |
| - | type=both,N=5,trend=1,exit=bailC,k=3.0 | 89 | 43.427 | 0.746 | 44.762 | 0.766 | 35.945 | 0.626 | 0.257 | 2.180 |
| - | type=both,N=3,trend=0,exit=ma5,k=6.0 | 195 | 101.306 | 0.745 | 104.231 | 0.765 | 86.426 | 0.639 | 0.197 | 2.097 |

## ES: top 8 by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1)

| unit | version | trades | sum_0.02% | sh_0.02% | sum_0.005% | sh_0.005% | sum_pts | sh_pts | avg_R_gross | hold_days |
|---|---|---|---|---|---|---|---|---|---|---|
| - | type=both,N=1,trend=0,exit=ma5,k=6.0 | 244 | 69.659 | 0.727 | 73.319 | 0.763 | 55.210 | 0.581 | 0.152 | 1.770 |
| - | type=naked,N=1,trend=0,exit=ma5,k=6.0 | 229 | 64.105 | 0.675 | 67.540 | 0.710 | 50.496 | 0.536 | 0.147 | 1.817 |
| - | type=both,N=3,trend=0,exit=ma5,k=3.0 | 138 | 51.106 | 0.658 | 53.176 | 0.683 | 42.952 | 0.558 | 0.203 | 1.826 |
| - | type=both,N=5,trend=0,exit=ma5,k=3.0 | 108 | 46.365 | 0.646 | 47.985 | 0.666 | 40.039 | 0.563 | 0.225 | 1.778 |
| - | type=both,N=1,trend=0,exit=ma5,k=3.0 | 244 | 62.751 | 0.634 | 66.411 | 0.670 | 48.302 | 0.491 | 0.133 | 1.627 |
| - | type=both,N=3,trend=0,exit=ma5,k=6.0 | 138 | 49.558 | 0.601 | 51.628 | 0.625 | 41.403 | 0.507 | 0.195 | 1.964 |
| - | type=both,N=8,trend=0,exit=ma5,k=3.0 | 85 | 40.762 | 0.600 | 42.037 | 0.618 | 35.593 | 0.530 | 0.254 | 1.776 |
| - | type=naked,N=3,trend=0,exit=ma5,k=3.0 | 122 | 45.077 | 0.589 | 46.907 | 0.611 | 37.801 | 0.498 | 0.197 | 1.926 |
