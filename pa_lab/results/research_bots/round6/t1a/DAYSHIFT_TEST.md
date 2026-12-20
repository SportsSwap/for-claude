# R6-T1a day-shift placebo (long-only luck test)

609 shifts of every version's setup days (s = 63..3103 lab days, step 5, circular inside Dec 2012 - Dec 2025; NQ and ES shifted together); orders/exits re-simulated on daily bars at real cost. Family-wise over ALL 774 versions of the five ideas: the max of each shift has median 1.26, 95th percentile 1.67.

| idea | unit | pick | real_daily_bar_sharpe | placebo_median | placebo_p95 | p_single | p_familywise_all_774 |
|---|---|---|---|---|---|---|---|
| fear_curve | - | g=0.9,T=T3,exit=pdh,H=10,k=3.0 | 0.922 | 0.421 | 0.906 | 0.046 | 0.951 |
| vix_rsi | 2a | sub=2a,v=85,idx=ibs20,trend=1,exit=ma5,H=10,k=6.0 | 0.654 | 0.373 | 0.888 | 0.210 | 0.997 |
| vix_rsi | 2b | sub=2b,s=0.15,R=R2,exit=rsi65,H=10,k=6.0 | 0.915 | 0.389 | 0.969 | 0.077 | 0.952 |
| stretch_limit | - | E=E0,s=0.08,exit=ma5,k=6.0 | 1.267 | 0.564 | 1.048 | 0.011 | 0.480 |
| smash_day | - | type=both,N=5,trend=0,exit=bailC,k=3.0 | 0.671 | 0.385 | 0.908 | 0.195 | 0.997 |
