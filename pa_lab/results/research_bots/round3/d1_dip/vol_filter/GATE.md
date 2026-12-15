# vol_filter: gate on Yahoo daily 1993-01-04 .. 2012-11-30

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/gate.py. Rules: DECLARATION.md, ../COMMON_RULES.md. NQ = ^NDX, ES = ^GSPC (index data, entries 1993-01-04 on; earlier days only warm up the indicators). pnl % of price per position net of 0.02% a round trip unless marked; Sharpe from daily pnl booked on exit days, sqrt(252). avg_R_gross = gross points / ATR14 at entry.

**vol_filter: SURVIVES.** Versions positive at 0.02%: ^NDX 524 of 528, ^GSPC 528 of 528.

## Main (source) version(s) at 0.02%

| unit | main | npos_NQ | nversions | npos_ES | NQ_trades | NQ_win | NQ_avg_pct | NQ_sum_pct | NQ_sharpe | NQ_dd_pct | NQ_sum_pct_1.12pts | ES_trades | ES_win | ES_avg_pct | ES_sum_pct | ES_sharpe | ES_dd_pct | ES_sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| - | side=1,sub=-,filt=F2,m=1,trend=1,kind=ma5,H=5,k=6.0,R=0.0 | 524 | 528 | 528 | 162 | 0.716 | 0.385 | 62.410 | 0.378 | 18.268 | 47.781 | 159 | 0.761 | 0.316 | 50.316 | 0.502 | 12.034 | 33.847 |

## NQ: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ma5 | 144 | 143 | 0.490 | 1.019 |
| - | pdh | 144 | 143 | 0.503 | 1.079 |
| - | time | 240 | 238 | 0.368 | 0.771 |

## NQ: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=-,filt=F3,m=3,trend=0,kind=pdh,H=15,k=6.0,R=0.0 | 132 | 0.750 | 1.610 | 212.498 | 1.079 | 12.866 | 0.494 | 214.478 | 199.002 |
| side=1,sub=-,filt=F3,m=3,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 130 | 0.731 | 1.582 | 205.660 | 1.019 | 14.088 | 0.454 | 207.610 | 192.762 |
| side=1,sub=-,filt=F1,m=3,trend=0,kind=pdh,H=15,k=6.0,R=0.0 | 148 | 0.777 | 1.396 | 206.664 | 0.955 | 16.551 | 0.432 | 208.884 | 193.000 |
| side=1,sub=-,filt=F1,m=3,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 150 | 0.773 | 1.359 | 203.911 | 0.921 | 16.388 | 0.401 | 206.161 | 190.081 |
| side=1,sub=-,filt=F3,m=3,trend=0,kind=pdh,H=5,k=6.0,R=0.0 | 146 | 0.705 | 1.354 | 197.707 | 0.916 | 18.282 | 0.394 | 199.897 | 182.718 |
| side=1,sub=-,filt=F4,m=3,trend=1,kind=ma5,H=15,k=3.0,R=0.0 | 80 | 0.738 | 0.909 | 72.683 | 0.907 | 5.604 | 0.530 | 73.883 | 65.733 |
| side=1,sub=-,filt=F3,m=2,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 187 | 0.679 | 1.031 | 192.713 | 0.866 | 15.669 | 0.326 | 195.518 | 175.809 |
| side=1,sub=-,filt=F1,m=3,trend=0,kind=pdh,H=5,k=6.0,R=0.0 | 166 | 0.735 | 1.207 | 200.333 | 0.865 | 18.282 | 0.354 | 202.823 | 184.820 |
| side=1,sub=-,filt=F1,m=3,trend=0,kind=pdh,H=15,k=3.0,R=0.0 | 156 | 0.776 | 1.336 | 208.477 | 0.855 | 18.097 | 0.413 | 210.817 | 194.421 |
| side=1,sub=-,filt=F3,m=2,trend=0,kind=pdh,H=15,k=6.0,R=0.0 | 189 | 0.698 | 1.019 | 192.535 | 0.852 | 21.466 | 0.360 | 195.370 | 174.751 |

## ES: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ma5 | 144 | 144 | 0.433 | 1.074 |
| - | pdh | 144 | 144 | 0.484 | 1.011 |
| - | time | 240 | 240 | 0.422 | 0.931 |

## ES: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=-,filt=F4,m=3,trend=1,kind=ma5,H=5,k=6.0,R=0.0 | 86 | 0.779 | 0.647 | 55.609 | 1.074 | 3.816 | 0.642 | 56.899 | 47.743 |
| side=1,sub=-,filt=F4,m=3,trend=1,kind=ma5,H=15,k=6.0,R=0.0 | 81 | 0.778 | 0.673 | 54.548 | 1.046 | 3.899 | 0.665 | 55.763 | 47.286 |
| side=1,sub=-,filt=F4,m=3,trend=1,kind=pdh,H=5,k=6.0,R=0.0 | 87 | 0.782 | 0.626 | 54.428 | 1.011 | 3.816 | 0.641 | 55.733 | 46.410 |
| side=1,sub=-,filt=F4,m=3,trend=1,kind=pdh,H=15,k=6.0,R=0.0 | 79 | 0.785 | 0.667 | 52.656 | 0.996 | 3.899 | 0.675 | 53.841 | 45.490 |
| side=1,sub=-,filt=F1,m=3,trend=0,kind=time,H=5,k=6.0,R=0.0 | 173 | 0.659 | 1.099 | 190.173 | 0.931 | 12.470 | 0.622 | 192.768 | 171.281 |
| side=1,sub=-,filt=F1,m=3,trend=0,kind=pdh,H=5,k=6.0,R=0.0 | 178 | 0.753 | 0.758 | 134.845 | 0.899 | 10.629 | 0.449 | 137.515 | 115.525 |
| side=1,sub=-,filt=F1,m=3,trend=1,kind=time,H=5,k=6.0,R=0.0 | 77 | 0.714 | 1.022 | 78.665 | 0.878 | 4.802 | 0.832 | 79.820 | 69.305 |
| side=1,sub=-,filt=F4,m=3,trend=1,kind=ma5,H=3,k=6.0,R=0.0 | 100 | 0.710 | 0.469 | 46.863 | 0.877 | 4.821 | 0.456 | 48.363 | 37.712 |
| side=1,sub=-,filt=F4,m=3,trend=1,kind=pdh,H=3,k=6.0,R=0.0 | 100 | 0.720 | 0.467 | 46.727 | 0.854 | 4.821 | 0.459 | 48.227 | 37.577 |
| side=1,sub=-,filt=F2,m=3,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 150 | 0.767 | 0.757 | 113.488 | 0.851 | 11.199 | 0.493 | 115.738 | 98.369 |

Full table: gate.csv.
