# nr7: gate on Yahoo daily 1993-01-04 .. 2012-11-30

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/gate.py. Rules: DECLARATION.md, ../COMMON_RULES.md. NQ = ^NDX, ES = ^GSPC (index data, entries 1993-01-04 on; earlier days only warm up the indicators). pnl % of price per position net of 0.02% a round trip unless marked; Sharpe from daily pnl booked on exit days, sqrt(252). avg_R_gross = gross points / ATR14 at entry.

**nr7: SURVIVES.** Versions positive at 0.02%: ^NDX 315 of 426, ^GSPC 416 of 426.

## Main (source) version(s) at 0.02%

| unit | main | npos_NQ | nversions | npos_ES | NQ_trades | NQ_win | NQ_avg_pct | NQ_sum_pct | NQ_sharpe | NQ_dd_pct | NQ_sum_pct_1.12pts | ES_trades | ES_win | ES_avg_pct | ES_sum_pct | ES_sharpe | ES_dd_pct | ES_sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| - | side=1,sub=-,N=7,trend=0,kind=pdh,H=15,k=6.0,R=0.0 | 315 | 426 | 416 | 603 | 0.725 | 0.260 | 156.940 | 0.501 | 36.344 | 107.469 | 610 | 0.743 | 0.159 | 97.107 | 0.452 | 30.781 | 36.061 |

## NQ: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ibs | 72 | 56 | 0.227 | 0.538 |
| - | ma5 | 72 | 49 | 0.134 | 0.418 |
| - | pdh | 72 | 52 | 0.179 | 0.536 |
| - | rsi | 72 | 52 | 0.169 | 0.516 |
| - | rt | 48 | 41 | 0.168 | 0.472 |
| - | time | 90 | 65 | 0.112 | 0.480 |

## NQ: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=-,N=5,trend=1,kind=ibs,H=5,k=2.0,R=0.0 | 599 | 0.661 | 0.209 | 125.284 | 0.538 | 27.680 | 0.118 | 134.269 | 74.208 |
| side=1,sub=-,N=5,trend=1,kind=pdh,H=15,k=6.0,R=0.0 | 566 | 0.731 | 0.239 | 135.408 | 0.536 | 38.122 | 0.135 | 143.898 | 86.937 |
| side=1,sub=-,N=5,trend=1,kind=ibs,H=5,k=6.0,R=0.0 | 599 | 0.666 | 0.217 | 129.965 | 0.530 | 39.003 | 0.118 | 138.950 | 78.862 |
| side=1,sub=-,N=5,trend=1,kind=ibs,H=15,k=6.0,R=0.0 | 560 | 0.671 | 0.234 | 131.054 | 0.522 | 43.584 | 0.140 | 139.454 | 82.998 |
| side=1,sub=-,N=7,trend=1,kind=rsi,H=15,k=6.0,R=0.0 | 478 | 0.715 | 0.208 | 99.197 | 0.516 | 25.370 | 0.113 | 106.367 | 57.930 |
| side=1,sub=-,N=7,trend=0,kind=pdh,H=15,k=6.0,R=0.0 | 603 | 0.725 | 0.260 | 156.940 | 0.501 | 36.344 | 0.129 | 165.985 | 107.469 |
| side=1,sub=-,N=7,trend=0,kind=rsi,H=15,k=6.0,R=0.0 | 634 | 0.721 | 0.238 | 150.829 | 0.501 | 61.580 | 0.119 | 160.339 | 98.823 |
| side=1,sub=-,N=5,trend=1,kind=ibs,H=7,k=2.0,R=0.0 | 588 | 0.668 | 0.196 | 115.180 | 0.482 | 29.545 | 0.119 | 124.000 | 65.120 |
| side=1,sub=-,N=5,trend=1,kind=ibs,H=5,k=3.0,R=0.0 | 599 | 0.664 | 0.198 | 118.610 | 0.481 | 29.698 | 0.113 | 127.595 | 67.508 |
| side=1,sub=-,N=5,trend=1,kind=ibs,H=15,k=2.0,R=0.0 | 582 | 0.668 | 0.198 | 115.425 | 0.481 | 26.190 | 0.120 | 124.155 | 65.590 |

## ES: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ibs | 72 | 72 | 0.302 | 0.645 |
| - | ma5 | 72 | 71 | 0.336 | 0.924 |
| - | pdh | 72 | 72 | 0.376 | 0.769 |
| - | rsi | 72 | 72 | 0.413 | 0.972 |
| - | rt | 48 | 47 | 0.290 | 0.550 |
| - | time | 90 | 82 | 0.234 | 0.637 |

## ES: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=-,N=5,trend=1,kind=rsi,H=15,k=6.0,R=0.0 | 591 | 0.729 | 0.219 | 129.637 | 0.972 | 12.206 | 0.229 | 138.502 | 69.658 |
| side=1,sub=-,N=5,trend=1,kind=ma5,H=15,k=6.0,R=0.0 | 661 | 0.637 | 0.167 | 110.607 | 0.924 | 12.989 | 0.182 | 120.522 | 43.259 |
| side=1,sub=-,N=5,trend=1,kind=ma5,H=5,k=6.0,R=0.0 | 672 | 0.634 | 0.154 | 103.167 | 0.835 | 14.232 | 0.170 | 113.247 | 34.228 |
| side=1,sub=-,N=5,trend=1,kind=ma5,H=7,k=6.0,R=0.0 | 663 | 0.638 | 0.154 | 101.904 | 0.803 | 17.233 | 0.175 | 111.849 | 34.376 |
| side=1,sub=-,N=5,trend=1,kind=pdh,H=15,k=6.0,R=0.0 | 549 | 0.770 | 0.212 | 116.342 | 0.769 | 17.722 | 0.226 | 124.577 | 59.514 |
| side=1,sub=-,N=5,trend=1,kind=rsi,H=7,k=6.0,R=0.0 | 606 | 0.734 | 0.183 | 110.731 | 0.760 | 15.220 | 0.197 | 119.821 | 49.437 |
| side=1,sub=-,N=5,trend=1,kind=pdh,H=15,k=2.0,R=0.0 | 580 | 0.760 | 0.184 | 106.918 | 0.752 | 11.344 | 0.196 | 115.618 | 47.072 |
| side=1,sub=-,N=5,trend=1,kind=pdh,H=7,k=6.0,R=0.0 | 566 | 0.760 | 0.198 | 111.799 | 0.747 | 12.479 | 0.210 | 120.289 | 53.177 |
| side=1,sub=-,N=5,trend=1,kind=ma5,H=5,k=3.0,R=0.0 | 671 | 0.633 | 0.136 | 91.419 | 0.733 | 16.303 | 0.153 | 101.484 | 22.716 |
| side=1,sub=-,N=7,trend=1,kind=rsi,H=15,k=6.0,R=0.0 | 456 | 0.728 | 0.194 | 88.479 | 0.732 | 12.104 | 0.205 | 95.319 | 42.508 |

Full table: gate.csv.
