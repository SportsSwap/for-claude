# rsi25_tps: gate on Yahoo daily 1993-01-04 .. 2012-11-30

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/gate.py. Rules: DECLARATION.md, ../COMMON_RULES.md. NQ = ^NDX, ES = ^GSPC (index data, entries 1993-01-04 on; earlier days only warm up the indicators). pnl % of price per position net of 0.02% a round trip unless marked; Sharpe from daily pnl booked on exit days, sqrt(252). avg_R_gross = gross points / ATR14 at entry.

**4a: SURVIVES.** Versions positive at 0.02%: ^NDX 474 of 474, ^GSPC 474 of 474.
**4b: SURVIVES.** Versions positive at 0.02%: ^NDX 126 of 126, ^GSPC 126 of 126.

## Main (source) version(s) at 0.02%

| unit | main | npos_NQ | nversions | npos_ES | NQ_trades | NQ_win | NQ_avg_pct | NQ_sum_pct | NQ_sharpe | NQ_dd_pct | NQ_sum_pct_1.12pts | ES_trades | ES_win | ES_avg_pct | ES_sum_pct | ES_sharpe | ES_dd_pct | ES_sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4a | side=1,sub=4a,x=25,units=2,kind=src,H=15,k=6.0,R=0.0 | 474 | 474 | 474 | 123 | 0.862 | 1.981 | 243.614 | 0.974 | 19.929 | 225.284 | 121 | 0.876 | 1.315 | 159.161 | 0.890 | 17.448 | 140.301 |
| 4b | side=1,sub=4b,ladder=1-1-2,kind=rsi,H=15,k=6.0,R=0.0 | 126 | 126 | 126 | 176 | 0.915 | 3.298 | 580.451 | 1.218 | 42.206 | 539.450 | 173 | 0.896 | 1.675 | 289.814 | 1.056 | 34.743 | 249.613 |

## NQ: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| 4a | ibs | 72 | 72 | 0.697 | 0.944 |
| 4a | ma5 | 72 | 72 | 0.751 | 0.970 |
| 4a | pdh | 72 | 72 | 0.708 | 0.906 |
| 4a | rsi | 72 | 72 | 0.709 | 1.114 |
| 4a | rt | 24 | 24 | 0.517 | 0.778 |
| 4a | src | 72 | 72 | 0.678 | 1.121 |
| 4a | time | 90 | 90 | 0.580 | 0.851 |
| 4b | ibs | 24 | 24 | 0.781 | 1.214 |
| 4b | ma5 | 24 | 24 | 0.873 | 1.180 |
| 4b | pdh | 24 | 24 | 0.824 | 1.079 |
| 4b | rsi | 24 | 24 | 0.896 | 1.259 |
| 4b | time | 30 | 30 | 0.513 | 1.081 |

## NQ: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=4b,ladder=1-1,kind=rsi,H=15,k=6.0,R=0.0 | 176 | 0.886 | 1.988 | 349.827 | 1.259 | 19.295 | 0.961 | 354.242 | 322.306 |
| side=1,sub=4b,ladder=1-1-2,kind=rsi,H=15,k=6.0,R=0.0 | 176 | 0.915 | 3.298 | 580.451 | 1.218 | 42.206 | 1.562 | 586.916 | 539.450 |
| side=1,sub=4b,ladder=1-1-2,kind=ibs,H=3,k=6.0,R=0.0 | 220 | 0.805 | 1.330 | 292.673 | 1.214 | 21.860 | 0.663 | 298.727 | 253.416 |
| side=1,sub=4b,ladder=1-1,kind=ma5,H=15,k=6.0,R=0.0 | 183 | 0.842 | 1.537 | 281.262 | 1.180 | 19.342 | 0.747 | 285.752 | 252.803 |
| side=1,sub=4b,ladder=1-1,kind=ibs,H=3,k=6.0,R=0.0 | 220 | 0.768 | 1.010 | 222.172 | 1.171 | 16.535 | 0.509 | 227.113 | 190.508 |
| side=1,sub=4b,ladder=1-1-2,kind=ma5,H=15,k=6.0,R=0.0 | 183 | 0.913 | 2.528 | 462.695 | 1.128 | 40.197 | 1.177 | 469.030 | 421.760 |
| side=1,sub=4b,ladder=1-1-2,kind=rsi,H=3,k=6.0,R=0.0 | 211 | 0.763 | 1.444 | 304.647 | 1.124 | 21.088 | 0.703 | 310.731 | 265.343 |
| side=1,sub=4a,x=30,units=2,kind=src,H=15,k=6.0,R=0.0 | 170 | 0.835 | 1.878 | 319.191 | 1.121 | 22.049 | 0.940 | 323.189 | 293.871 |
| side=1,sub=4a,x=20,units=1,kind=rsi,H=15,k=6.0,R=0.0 | 81 | 0.840 | 1.640 | 132.857 | 1.114 | 7.810 | 0.791 | 134.072 | 125.130 |
| side=1,sub=4b,ladder=1-1-2,kind=rsi,H=15,k=3.0,R=0.0 | 180 | 0.878 | 2.753 | 495.518 | 1.112 | 34.847 | 1.414 | 501.901 | 454.683 |

## ES: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| 4a | ibs | 72 | 72 | 0.652 | 0.888 |
| 4a | ma5 | 72 | 72 | 0.720 | 0.944 |
| 4a | pdh | 72 | 72 | 0.702 | 0.912 |
| 4a | rsi | 72 | 72 | 0.748 | 1.152 |
| 4a | rt | 24 | 24 | 0.696 | 0.834 |
| 4a | src | 72 | 72 | 0.755 | 1.024 |
| 4a | time | 90 | 90 | 0.688 | 0.932 |
| 4b | ibs | 24 | 24 | 0.561 | 0.871 |
| 4b | ma5 | 24 | 24 | 0.666 | 0.915 |
| 4b | pdh | 24 | 24 | 0.507 | 0.789 |
| 4b | rsi | 24 | 24 | 0.599 | 1.056 |
| 4b | time | 30 | 30 | 0.430 | 0.748 |

## ES: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=4a,x=25,units=1,kind=rsi,H=15,k=3.0,R=0.0 | 131 | 0.817 | 0.860 | 112.601 | 1.152 | 9.789 | 0.772 | 114.566 | 98.648 |
| side=1,sub=4a,x=25,units=2,kind=rsi,H=15,k=3.0,R=0.0 | 131 | 0.870 | 1.251 | 163.940 | 1.120 | 14.617 | 1.080 | 166.812 | 143.790 |
| side=1,sub=4a,x=25,units=1,kind=rsi,H=15,k=6.0,R=0.0 | 126 | 0.817 | 0.870 | 109.592 | 1.094 | 10.550 | 0.774 | 111.482 | 96.050 |
| side=1,sub=4a,x=25,units=1,kind=rsi,H=7,k=6.0,R=0.0 | 131 | 0.794 | 0.790 | 103.449 | 1.064 | 10.595 | 0.709 | 105.414 | 89.553 |
| side=1,sub=4b,ladder=1-1-2,kind=rsi,H=15,k=6.0,R=0.0 | 173 | 0.896 | 1.675 | 289.814 | 1.056 | 34.743 | 1.510 | 295.565 | 249.613 |
| side=1,sub=4b,ladder=1-1,kind=rsi,H=15,k=6.0,R=0.0 | 173 | 0.850 | 1.053 | 182.138 | 1.055 | 20.531 | 0.997 | 186.265 | 152.744 |
| side=1,sub=4a,x=25,units=1,kind=src,H=15,k=3.0,R=0.0 | 128 | 0.812 | 0.872 | 111.642 | 1.024 | 10.668 | 0.772 | 113.562 | 97.898 |
| side=1,sub=4a,x=25,units=1,kind=src,H=15,k=6.0,R=0.0 | 121 | 0.818 | 0.925 | 111.897 | 1.017 | 9.806 | 0.801 | 113.712 | 98.776 |
| side=1,sub=4a,x=25,units=2,kind=rsi,H=15,k=6.0,R=0.0 | 126 | 0.881 | 1.254 | 158.017 | 0.999 | 18.615 | 1.060 | 160.769 | 138.567 |
| side=1,sub=4a,x=25,units=1,kind=src,H=7,k=6.0,R=0.0 | 129 | 0.783 | 0.808 | 104.209 | 0.995 | 10.226 | 0.720 | 106.144 | 90.440 |

Full table: gate.csv.
