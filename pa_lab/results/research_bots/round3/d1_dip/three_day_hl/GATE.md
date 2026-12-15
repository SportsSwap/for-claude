# three_day_hl: gate on Yahoo daily 1993-01-04 .. 2012-11-30

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/gate.py. Rules: DECLARATION.md, ../COMMON_RULES.md. NQ = ^NDX, ES = ^GSPC (index data, entries 1993-01-04 on; earlier days only warm up the indicators). pnl % of price per position net of 0.02% a round trip unless marked; Sharpe from daily pnl booked on exit days, sqrt(252). avg_R_gross = gross points / ATR14 at entry.

**3DHL: SURVIVES.** Versions positive at 0.02%: ^NDX 142 of 142, ^GSPC 142 of 142.
**MDD: SURVIVES.** Versions positive at 0.02%: ^NDX 141 of 142, ^GSPC 142 of 142.

## Main (source) version(s) at 0.02%

| unit | main | npos_NQ | nversions | npos_ES | NQ_trades | NQ_win | NQ_avg_pct | NQ_sum_pct | NQ_sharpe | NQ_dd_pct | NQ_sum_pct_1.12pts | ES_trades | ES_win | ES_avg_pct | ES_sum_pct | ES_sharpe | ES_dd_pct | ES_sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3DHL | side=1,sub=3DHL,trend=1,kind=ma5,H=15,k=6.0,R=0.0 | 142 | 142 | 142 | 125 | 0.736 | 0.810 | 101.238 | 0.725 | 13.552 | 89.614 | 99 | 0.828 | 0.561 | 55.518 | 0.777 | 11.453 | 44.595 |
| MDD | side=1,sub=MDD,trend=1,kind=ma5,H=15,k=6.0,R=0.0 | 141 | 142 | 142 | 145 | 0.738 | 0.757 | 109.708 | 0.785 | 14.817 | 96.207 | 149 | 0.779 | 0.418 | 62.228 | 0.752 | 9.737 | 46.091 |

## NQ: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| 3DHL | ibs | 24 | 24 | 0.677 | 0.895 |
| 3DHL | ma5 | 24 | 24 | 0.535 | 0.872 |
| 3DHL | pdh | 24 | 24 | 0.631 | 0.912 |
| 3DHL | rsi | 24 | 24 | 0.631 | 0.963 |
| 3DHL | rt | 16 | 16 | 0.355 | 0.771 |
| 3DHL | time | 30 | 30 | 0.406 | 0.928 |
| MDD | ibs | 24 | 24 | 0.733 | 0.965 |
| MDD | ma5 | 24 | 24 | 0.728 | 1.112 |
| MDD | pdh | 24 | 24 | 0.779 | 1.117 |
| MDD | rsi | 24 | 24 | 0.724 | 1.001 |
| MDD | rt | 16 | 15 | 0.234 | 0.477 |
| MDD | time | 30 | 30 | 0.605 | 0.794 |

## NQ: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=MDD,trend=0,kind=pdh,H=15,k=3.0,R=0.0 | 252 | 0.738 | 1.137 | 286.606 | 1.117 | 18.426 | 0.395 | 290.386 | 264.458 |
| side=1,sub=MDD,trend=0,kind=ma5,H=7,k=3.0,R=0.0 | 253 | 0.747 | 1.102 | 278.790 | 1.112 | 21.427 | 0.368 | 282.585 | 257.014 |
| side=1,sub=MDD,trend=0,kind=pdh,H=7,k=3.0,R=0.0 | 259 | 0.734 | 1.108 | 286.963 | 1.112 | 21.427 | 0.381 | 290.848 | 264.374 |
| side=1,sub=MDD,trend=0,kind=ma5,H=15,k=3.0,R=0.0 | 249 | 0.743 | 1.116 | 277.908 | 1.091 | 17.630 | 0.374 | 281.643 | 256.388 |
| side=1,sub=MDD,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 242 | 0.736 | 1.082 | 261.895 | 1.090 | 21.931 | 0.372 | 265.525 | 241.054 |
| side=1,sub=MDD,trend=0,kind=pdh,H=15,k=6.0,R=0.0 | 245 | 0.735 | 1.083 | 265.372 | 1.088 | 21.931 | 0.381 | 269.047 | 243.905 |
| side=1,sub=MDD,trend=0,kind=ma5,H=7,k=6.0,R=0.0 | 249 | 0.739 | 1.024 | 255.085 | 1.052 | 21.770 | 0.343 | 258.820 | 233.930 |
| side=1,sub=MDD,trend=0,kind=pdh,H=5,k=3.0,R=0.0 | 268 | 0.705 | 1.025 | 274.786 | 1.043 | 21.893 | 0.346 | 278.806 | 251.392 |
| side=1,sub=MDD,trend=0,kind=pdh,H=7,k=6.0,R=0.0 | 256 | 0.730 | 1.017 | 260.357 | 1.036 | 21.770 | 0.349 | 264.197 | 238.089 |
| side=1,sub=MDD,trend=0,kind=ma5,H=5,k=3.0,R=0.0 | 263 | 0.726 | 0.997 | 262.333 | 1.025 | 21.893 | 0.332 | 266.278 | 239.678 |

## ES: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| 3DHL | ibs | 24 | 24 | 0.780 | 0.988 |
| 3DHL | ma5 | 24 | 24 | 0.767 | 0.961 |
| 3DHL | pdh | 24 | 24 | 0.729 | 0.929 |
| 3DHL | rsi | 24 | 24 | 0.774 | 1.020 |
| 3DHL | rt | 16 | 16 | 0.497 | 0.613 |
| 3DHL | time | 30 | 30 | 0.570 | 0.892 |
| MDD | ibs | 24 | 24 | 0.653 | 0.990 |
| MDD | ma5 | 24 | 24 | 0.613 | 0.795 |
| MDD | pdh | 24 | 24 | 0.703 | 0.892 |
| MDD | rsi | 24 | 24 | 0.673 | 0.976 |
| MDD | rt | 16 | 16 | 0.432 | 0.609 |
| MDD | time | 30 | 30 | 0.621 | 0.891 |

## ES: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=3DHL,trend=1,kind=rsi,H=15,k=3.0,R=0.0 | 102 | 0.873 | 0.814 | 83.043 | 1.020 | 7.013 | 0.739 | 84.573 | 71.909 |
| side=1,sub=MDD,trend=1,kind=ibs,H=15,k=6.0,R=0.0 | 182 | 0.747 | 0.428 | 77.935 | 0.990 | 9.509 | 0.378 | 80.665 | 58.150 |
| side=1,sub=3DHL,trend=1,kind=ibs,H=15,k=6.0,R=0.0 | 114 | 0.737 | 0.538 | 61.328 | 0.988 | 7.422 | 0.497 | 63.038 | 48.862 |
| side=1,sub=MDD,trend=1,kind=ibs,H=7,k=6.0,R=0.0 | 186 | 0.737 | 0.416 | 77.426 | 0.986 | 9.509 | 0.367 | 80.216 | 57.172 |
| side=1,sub=MDD,trend=1,kind=rsi,H=15,k=6.0,R=0.0 | 142 | 0.810 | 0.618 | 87.825 | 0.976 | 7.871 | 0.526 | 89.955 | 72.456 |
| side=1,sub=3DHL,trend=1,kind=ma5,H=5,k=6.0,R=0.0 | 102 | 0.804 | 0.579 | 59.012 | 0.961 | 5.356 | 0.507 | 60.542 | 47.881 |
| side=1,sub=3DHL,trend=1,kind=ibs,H=5,k=6.0,R=0.0 | 117 | 0.718 | 0.490 | 57.280 | 0.959 | 6.320 | 0.449 | 59.035 | 44.616 |
| side=1,sub=MDD,trend=1,kind=rsi,H=15,k=3.0,R=0.0 | 150 | 0.807 | 0.582 | 87.232 | 0.949 | 8.177 | 0.500 | 89.482 | 70.984 |
| side=1,sub=3DHL,trend=1,kind=ma5,H=3,k=6.0,R=0.0 | 107 | 0.729 | 0.496 | 53.079 | 0.933 | 6.208 | 0.428 | 54.684 | 41.475 |
| side=1,sub=3DHL,trend=0,kind=ibs,H=15,k=6.0,R=0.0 | 220 | 0.700 | 0.602 | 132.377 | 0.929 | 11.982 | 0.365 | 135.677 | 110.035 |

Full table: gate.csv.
