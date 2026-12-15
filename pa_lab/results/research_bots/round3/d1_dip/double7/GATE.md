# double7: gate on Yahoo daily 1993-01-04 .. 2012-11-30

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/gate.py. Rules: DECLARATION.md, ../COMMON_RULES.md. NQ = ^NDX, ES = ^GSPC (index data, entries 1993-01-04 on; earlier days only warm up the indicators). pnl % of price per position net of 0.02% a round trip unless marked; Sharpe from daily pnl booked on exit days, sqrt(252). avg_R_gross = gross points / ATR14 at entry.

**double7: SURVIVES.** Versions positive at 0.02%: ^NDX 498 of 498, ^GSPC 498 of 498.

## Main (source) version(s) at 0.02%

| unit | main | npos_NQ | nversions | npos_ES | NQ_trades | NQ_win | NQ_avg_pct | NQ_sum_pct | NQ_sharpe | NQ_dd_pct | NQ_sum_pct_1.12pts | ES_trades | ES_win | ES_avg_pct | ES_sum_pct | ES_sharpe | ES_dd_pct | ES_sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| - | side=1,sub=-,N=7,trend=1,kind=src,H=15,k=6.0,R=0.0 | 498 | 498 | 498 | 200 | 0.755 | 0.904 | 180.753 | 0.719 | 26.893 | 162.434 | 201 | 0.771 | 0.591 | 118.831 | 0.839 | 10.673 | 97.552 |

## NQ: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ibs | 72 | 72 | 0.508 | 0.730 |
| - | ma5 | 72 | 72 | 0.393 | 0.822 |
| - | pdh | 72 | 72 | 0.417 | 0.865 |
| - | rsi | 72 | 72 | 0.435 | 0.777 |
| - | rt | 48 | 48 | 0.280 | 0.562 |
| - | src | 72 | 72 | 0.409 | 0.780 |
| - | time | 90 | 90 | 0.388 | 0.800 |

## NQ: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=-,N=7,trend=0,kind=pdh,H=15,k=6.0,R=0.0 | 374 | 0.703 | 0.651 | 243.325 | 0.865 | 28.412 | 0.307 | 248.935 | 210.751 |
| side=1,sub=-,N=7,trend=0,kind=pdh,H=7,k=6.0,R=0.0 | 394 | 0.703 | 0.625 | 246.182 | 0.832 | 22.094 | 0.280 | 252.092 | 212.213 |
| side=1,sub=-,N=10,trend=0,kind=pdh,H=15,k=6.0,R=0.0 | 295 | 0.708 | 0.752 | 221.907 | 0.830 | 25.121 | 0.323 | 226.332 | 197.580 |
| side=1,sub=-,N=7,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 376 | 0.689 | 0.630 | 236.781 | 0.822 | 46.691 | 0.287 | 242.421 | 204.664 |
| side=1,sub=-,N=10,trend=0,kind=ma5,H=7,k=6.0,R=0.0 | 308 | 0.698 | 0.736 | 226.726 | 0.815 | 28.185 | 0.293 | 231.346 | 201.897 |
| side=1,sub=-,N=10,trend=0,kind=pdh,H=7,k=6.0,R=0.0 | 313 | 0.706 | 0.723 | 226.193 | 0.809 | 18.802 | 0.291 | 230.888 | 200.547 |
| side=1,sub=-,N=10,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 296 | 0.693 | 0.747 | 221.164 | 0.802 | 34.623 | 0.313 | 225.604 | 197.037 |
| side=1,sub=-,N=7,trend=1,kind=time,H=7,k=6.0,R=0.0 | 222 | 0.590 | 0.947 | 210.172 | 0.800 | 23.756 | 0.459 | 213.502 | 189.484 |
| side=1,sub=-,N=7,trend=0,kind=ma5,H=7,k=6.0,R=0.0 | 389 | 0.692 | 0.602 | 234.001 | 0.798 | 40.999 | 0.261 | 239.836 | 201.140 |
| side=1,sub=-,N=7,trend=1,kind=src,H=7,k=6.0,R=0.0 | 225 | 0.667 | 0.778 | 174.943 | 0.780 | 17.444 | 0.381 | 178.318 | 154.036 |

## ES: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ibs | 72 | 72 | 0.415 | 0.717 |
| - | ma5 | 72 | 72 | 0.459 | 0.796 |
| - | pdh | 72 | 72 | 0.475 | 0.848 |
| - | rsi | 72 | 72 | 0.459 | 0.841 |
| - | rt | 48 | 48 | 0.496 | 0.770 |
| - | src | 72 | 72 | 0.457 | 0.839 |
| - | time | 90 | 90 | 0.429 | 0.706 |

## ES: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=-,N=10,trend=1,kind=pdh,H=7,k=2.0,R=0.0 | 192 | 0.729 | 0.455 | 87.454 | 0.848 | 6.305 | 0.415 | 90.334 | 66.864 |
| side=1,sub=-,N=10,trend=1,kind=rsi,H=15,k=3.0,R=0.0 | 170 | 0.765 | 0.548 | 93.094 | 0.841 | 8.656 | 0.548 | 95.644 | 74.692 |
| side=1,sub=-,N=7,trend=1,kind=src,H=15,k=6.0,R=0.0 | 201 | 0.771 | 0.591 | 118.831 | 0.839 | 10.673 | 0.546 | 121.846 | 97.552 |
| side=1,sub=-,N=10,trend=1,kind=pdh,H=15,k=2.0,R=0.0 | 188 | 0.729 | 0.448 | 84.208 | 0.817 | 6.305 | 0.416 | 87.028 | 63.933 |
| side=1,sub=-,N=10,trend=1,kind=pdh,H=5,k=2.0,R=0.0 | 197 | 0.695 | 0.426 | 83.964 | 0.811 | 8.282 | 0.402 | 86.919 | 62.966 |
| side=1,sub=-,N=10,trend=1,kind=rsi,H=15,k=2.0,R=0.0 | 182 | 0.731 | 0.488 | 88.868 | 0.805 | 9.116 | 0.484 | 91.598 | 69.214 |
| side=1,sub=-,N=10,trend=1,kind=ma5,H=7,k=2.0,R=0.0 | 193 | 0.725 | 0.411 | 79.419 | 0.796 | 8.394 | 0.392 | 82.314 | 58.905 |
| side=1,sub=-,N=10,trend=1,kind=ma5,H=15,k=2.0,R=0.0 | 193 | 0.725 | 0.411 | 79.419 | 0.796 | 8.394 | 0.392 | 82.314 | 58.905 |
| side=1,sub=-,N=7,trend=1,kind=src,H=15,k=3.0,R=0.0 | 215 | 0.744 | 0.507 | 108.979 | 0.770 | 10.869 | 0.480 | 112.204 | 86.311 |
| side=1,sub=-,N=10,trend=1,kind=rt,H=10,k=1.0,R=1.5 | 198 | 0.540 | 0.373 | 73.823 | 0.770 | 13.371 | 0.350 | 76.793 | 52.631 |

Full table: gate.csv.
