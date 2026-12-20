# vix_rsi: gate on Yahoo daily (^NDX, ^GSPC)

Generated 2026-12-20 by r6t1a_gate.py. Window 1993-01-04 .. 2012-11-30 (entries); daily-bar fills, conservative same-bar stop rule. % of price per position; Sharpe from daily pnl booked on exit days. VIX-open rules skip flat-VIX years [1990, 1991].

**2a: SURVIVES.** Positive at 0.02%: ^NDX 144 of 144, ^GSPC 144.
**2b: SURVIVES.** Positive at 0.02%: ^NDX 110 of 144, ^GSPC 91.

## Main version(s)

| unit | main | NQ_pos | versions | ES_pos | NQ_trades | NQ_sum_0.02% | NQ_sh_0.02% | NQ_sum_pts | NQ_hold_days | ES_trades | ES_sum_0.02% | ES_sh_0.02% | ES_sum_pts | ES_hold_days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2a | sub=2a,v=90,idx=rsi30,trend=1,exit=rsi65,H=10,k=6.0 | 144 | 144 | 144 | 65 | 43.664 | 0.340 | 37.803 | 3.600 | 64 | 29.498 | 0.441 | 25.346 | 3.484 |
| 2b | sub=2b,s=0.1,R=R1,exit=ma5,H=10,k=6.0 | 110 | 144 | 91 | 42 | 56.734 | 0.443 | 54.300 | 2.833 | 44 | 20.946 | 0.219 | 18.495 | 2.727 |

## NQ: top 8 by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1)

| unit | version | trades | sum_0.02% | sh_0.02% | sum_0.005% | sh_0.005% | sum_pts | sh_pts | avg_R_gross | hold_days |
|---|---|---|---|---|---|---|---|---|---|---|
| 2a | sub=2a,v=85,idx=rsi30,trend=0,exit=pdh,H=10,k=3.0 | 149 | 198.409 | 0.968 | 200.644 | 0.978 | 185.429 | 0.910 | 0.501 | 3.141 |
| 2a | sub=2a,v=85,idx=rsi30,trend=0,exit=rsi65,H=10,k=3.0 | 150 | 200.164 | 0.915 | 202.414 | 0.925 | 187.124 | 0.860 | 0.498 | 3.553 |
| 2b | sub=2b,s=0.1,R=R0,exit=rsi65,H=10,k=6.0 | 126 | 160.488 | 0.908 | 162.378 | 0.918 | 150.947 | 0.860 | 0.494 | 3.619 |
| 2a | sub=2a,v=85,idx=rsi30,trend=0,exit=pdh,H=10,k=6.0 | 145 | 184.792 | 0.906 | 186.967 | 0.915 | 172.253 | 0.849 | 0.475 | 3.379 |
| 2a | sub=2a,v=85,idx=rsi30,trend=0,exit=rsi65,H=10,k=6.0 | 146 | 193.459 | 0.891 | 195.649 | 0.900 | 180.860 | 0.837 | 0.481 | 3.829 |
| 2a | sub=2a,v=85,idx=rsi30,trend=0,exit=pdh,H=5,k=3.0 | 151 | 178.226 | 0.866 | 180.491 | 0.875 | 165.129 | 0.806 | 0.454 | 2.881 |
| 2a | sub=2a,v=85,idx=rsi30,trend=0,exit=ma5,H=10,k=3.0 | 150 | 173.552 | 0.865 | 175.802 | 0.876 | 160.512 | 0.805 | 0.433 | 3.147 |
| 2b | sub=2b,s=0.1,R=R0,exit=ma5,H=10,k=6.0 | 126 | 142.595 | 0.850 | 144.485 | 0.860 | 133.054 | 0.798 | 0.433 | 3.198 |

## ES: top 8 by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1)

| unit | version | trades | sum_0.02% | sh_0.02% | sum_0.005% | sh_0.005% | sum_pts | sh_pts | avg_R_gross | hold_days |
|---|---|---|---|---|---|---|---|---|---|---|
| 2a | sub=2a,v=85,idx=ibs20,trend=0,exit=rsi65,H=10,k=3.0 | 71 | 106.014 | 0.996 | 107.079 | 1.003 | 101.850 | 0.967 | 0.877 | 3.521 |
| 2a | sub=2a,v=85,idx=ibs20,trend=0,exit=pdh,H=10,k=3.0 | 71 | 97.739 | 0.941 | 98.804 | 0.949 | 93.575 | 0.910 | 0.754 | 3.225 |
| 2a | sub=2a,v=85,idx=ibs20,trend=0,exit=rsi65,H=5,k=3.0 | 71 | 100.236 | 0.935 | 101.301 | 0.943 | 96.072 | 0.905 | 0.821 | 3.324 |
| 2a | sub=2a,v=85,idx=ibs20,trend=0,exit=ma5,H=10,k=3.0 | 71 | 92.086 | 0.921 | 93.151 | 0.929 | 87.922 | 0.888 | 0.713 | 3.056 |
| 2a | sub=2a,v=85,idx=rsi30,trend=0,exit=pdh,H=10,k=3.0 | 156 | 113.000 | 0.906 | 115.340 | 0.922 | 103.918 | 0.839 | 0.487 | 2.878 |
| 2a | sub=2a,v=85,idx=rsi30,trend=0,exit=rsi65,H=10,k=3.0 | 156 | 116.778 | 0.903 | 119.118 | 0.920 | 107.771 | 0.840 | 0.515 | 3.494 |
| 2a | sub=2a,v=85,idx=rsi30,trend=0,exit=pdh,H=5,k=6.0 | 156 | 112.295 | 0.897 | 114.635 | 0.914 | 103.224 | 0.831 | 0.469 | 2.776 |
| 2a | sub=2a,v=85,idx=rsi30,trend=0,exit=rsi65,H=10,k=6.0 | 152 | 119.557 | 0.891 | 121.837 | 0.906 | 110.802 | 0.831 | 0.524 | 3.711 |
