# turnaround_tue: gate on Yahoo daily 1993-01-04 .. 2012-11-30

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/gate.py. Rules: DECLARATION.md, ../COMMON_RULES.md. NQ = ^NDX, ES = ^GSPC (index data, entries 1993-01-04 on; earlier days only warm up the indicators). pnl % of price per position net of 0.02% a round trip unless marked; Sharpe from daily pnl booked on exit days, sqrt(252). avg_R_gross = gross points / ATR14 at entry.

**turnaround_tue: SURVIVES.** Versions positive at 0.02%: ^NDX 426 of 426, ^GSPC 426 of 426.

## Main (source) version(s) at 0.02%

| unit | main | npos_NQ | nversions | npos_ES | NQ_trades | NQ_win | NQ_avg_pct | NQ_sum_pct | NQ_sharpe | NQ_dd_pct | NQ_sum_pct_1.12pts | ES_trades | ES_win | ES_avg_pct | ES_sum_pct | ES_sharpe | ES_dd_pct | ES_sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| - | side=1,sub=-,d=0.0,filt_on=0,kind=time,H=1,k=6.0,R=0.0 | 426 | 426 | 426 | 431 | 0.552 | 0.292 | 125.690 | 0.633 | 18.271 | 87.726 | 435 | 0.526 | 0.138 | 59.852 | 0.427 | 27.525 | 17.276 |

## NQ: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ibs | 72 | 72 | 0.962 | 1.261 |
| - | ma5 | 72 | 72 | 0.977 | 1.540 |
| - | pdh | 72 | 72 | 0.845 | 1.462 |
| - | rsi | 72 | 72 | 0.850 | 1.322 |
| - | rt | 48 | 48 | 0.538 | 0.690 |
| - | time | 90 | 90 | 0.789 | 1.057 |

## NQ: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=-,d=0.01,filt_on=0,kind=ma5,H=15,k=6.0,R=0.0 | 200 | 0.790 | 1.552 | 310.415 | 1.540 | 10.006 | 0.557 | 313.415 | 295.239 |
| side=1,sub=-,d=0.01,filt_on=0,kind=pdh,H=15,k=6.0,R=0.0 | 194 | 0.773 | 1.690 | 327.865 | 1.462 | 13.807 | 0.615 | 330.775 | 312.936 |
| side=1,sub=-,d=0.005,filt_on=0,kind=ma5,H=15,k=6.0,R=0.0 | 282 | 0.752 | 1.070 | 301.718 | 1.430 | 19.379 | 0.424 | 305.948 | 278.545 |
| side=1,sub=-,d=0.01,filt_on=1,kind=ma5,H=15,k=6.0,R=0.0 | 142 | 0.824 | 1.718 | 243.902 | 1.397 | 10.380 | 0.603 | 246.032 | 232.784 |
| side=1,sub=-,d=0.005,filt_on=0,kind=pdh,H=15,k=6.0,R=0.0 | 269 | 0.743 | 1.189 | 319.712 | 1.357 | 12.561 | 0.459 | 323.747 | 297.201 |
| side=1,sub=-,d=0.01,filt_on=0,kind=ma5,H=7,k=6.0,R=0.0 | 200 | 0.785 | 1.420 | 283.906 | 1.330 | 14.459 | 0.511 | 286.906 | 268.730 |
| side=1,sub=-,d=0.005,filt_on=1,kind=ma5,H=15,k=6.0,R=0.0 | 181 | 0.796 | 1.369 | 247.815 | 1.329 | 17.175 | 0.509 | 250.530 | 232.260 |
| side=1,sub=-,d=0.01,filt_on=1,kind=rsi,H=15,k=6.0,R=0.0 | 135 | 0.815 | 1.972 | 266.255 | 1.322 | 12.491 | 0.704 | 268.280 | 255.651 |
| side=1,sub=-,d=0.01,filt_on=1,kind=pdh,H=15,k=6.0,R=0.0 | 140 | 0.807 | 1.842 | 257.854 | 1.320 | 10.434 | 0.680 | 259.954 | 246.844 |
| side=1,sub=-,d=0.01,filt_on=0,kind=rsi,H=15,k=6.0,R=0.0 | 184 | 0.799 | 1.651 | 303.859 | 1.289 | 24.341 | 0.624 | 306.619 | 289.763 |

## ES: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ibs | 72 | 72 | 0.795 | 1.094 |
| - | ma5 | 72 | 72 | 0.672 | 0.954 |
| - | pdh | 72 | 72 | 0.712 | 0.992 |
| - | rsi | 72 | 72 | 0.681 | 0.988 |
| - | rt | 48 | 48 | 0.532 | 0.781 |
| - | time | 90 | 90 | 0.630 | 0.994 |

## ES: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=-,d=0.01,filt_on=0,kind=ibs,H=15,k=6.0,R=0.0 | 115 | 0.757 | 1.070 | 123.012 | 1.094 | 6.631 | 0.520 | 124.737 | 112.378 |
| side=1,sub=-,d=0.01,filt_on=0,kind=ibs,H=7,k=6.0,R=0.0 | 115 | 0.757 | 1.043 | 119.914 | 1.059 | 6.631 | 0.503 | 121.639 | 109.280 |
| side=1,sub=-,d=0.01,filt_on=1,kind=ibs,H=15,k=6.0,R=0.0 | 87 | 0.759 | 1.134 | 98.637 | 1.007 | 6.631 | 0.503 | 99.942 | 90.671 |
| side=1,sub=-,d=0.005,filt_on=1,kind=time,H=7,k=6.0,R=0.0 | 123 | 0.650 | 1.662 | 204.433 | 0.994 | 19.890 | 0.907 | 206.278 | 192.349 |
| side=1,sub=-,d=0.0,filt_on=1,kind=pdh,H=5,k=6.0,R=0.0 | 186 | 0.742 | 0.775 | 144.094 | 0.992 | 15.423 | 0.444 | 146.884 | 125.640 |
| side=1,sub=-,d=0.0,filt_on=0,kind=rsi,H=15,k=6.0,R=0.0 | 384 | 0.742 | 0.537 | 206.078 | 0.988 | 17.941 | 0.317 | 211.838 | 168.504 |
| side=1,sub=-,d=0.0,filt_on=1,kind=ibs,H=15,k=2.0,R=0.0 | 182 | 0.720 | 0.643 | 117.065 | 0.985 | 9.683 | 0.340 | 119.795 | 99.005 |
| side=1,sub=-,d=0.005,filt_on=1,kind=ibs,H=15,k=2.0,R=0.0 | 137 | 0.730 | 0.782 | 107.129 | 0.973 | 7.981 | 0.379 | 109.184 | 93.956 |
| side=1,sub=-,d=0.0,filt_on=1,kind=ibs,H=15,k=6.0,R=0.0 | 179 | 0.726 | 0.661 | 118.305 | 0.971 | 11.693 | 0.351 | 120.990 | 100.467 |
| side=1,sub=-,d=0.01,filt_on=1,kind=ibs,H=7,k=6.0,R=0.0 | 87 | 0.759 | 1.098 | 95.540 | 0.967 | 6.631 | 0.481 | 96.845 | 87.573 |

Full table: gate.csv.
