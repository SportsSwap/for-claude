# ibs: gate on Yahoo daily 1993-01-04 .. 2012-11-30

Generated 2026-12-15 by scripts/research_bots/round3/d1_dip/gate.py. Rules: DECLARATION.md, ../COMMON_RULES.md. NQ = ^NDX, ES = ^GSPC (index data, entries 1993-01-04 on; earlier days only warm up the indicators). pnl % of price per position net of 0.02% a round trip unless marked; Sharpe from daily pnl booked on exit days, sqrt(252). avg_R_gross = gross points / ATR14 at entry.

**ibs: SURVIVES.** Versions positive at 0.02%: ^NDX 611 of 632, ^GSPC 604 of 632.

## Main (source) version(s) at 0.02%

| unit | main | npos_NQ | nversions | npos_ES | NQ_trades | NQ_win | NQ_avg_pct | NQ_sum_pct | NQ_sharpe | NQ_dd_pct | NQ_sum_pct_1.12pts | ES_trades | ES_win | ES_avg_pct | ES_sum_pct | ES_sharpe | ES_dd_pct | ES_sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| - | side=1,sub=long,theta=0.2,trend=0,kind=ibs,H=15,k=6.0,R=0.0 | 611 | 632 | 604 | 714 | 0.672 | 0.379 | 270.490 | 0.766 | 49.222 | 210.617 | 668 | 0.653 | 0.174 | 116.423 | 0.530 | 43.448 | 50.187 |

## NQ: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ibs | 112 | 110 | 0.561 | 0.846 |
| - | ma5 | 96 | 96 | 0.406 | 0.835 |
| - | pdh | 96 | 96 | 0.485 | 0.857 |
| - | pdl | 16 | 11 | 0.090 | 0.563 |
| - | rsi | 96 | 96 | 0.509 | 0.868 |
| - | rt | 64 | 59 | 0.344 | 0.725 |
| - | time | 152 | 143 | 0.445 | 0.765 |

## NQ: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=long,theta=0.1,trend=1,kind=rsi,H=15,k=6.0,R=0.0 | 347 | 0.726 | 0.576 | 200.038 | 0.868 | 18.237 | 0.272 | 205.243 | 170.307 |
| side=1,sub=long,theta=0.1,trend=0,kind=rsi,H=15,k=6.0,R=0.0 | 482 | 0.720 | 0.611 | 294.445 | 0.858 | 77.078 | 0.285 | 301.675 | 254.769 |
| side=1,sub=long,theta=0.1,trend=0,kind=pdh,H=15,k=6.0,R=0.0 | 506 | 0.698 | 0.563 | 284.632 | 0.857 | 62.412 | 0.265 | 292.222 | 242.940 |
| side=1,sub=long,theta=0.1,trend=0,kind=ibs,H=7,k=6.0,R=0.0 | 591 | 0.694 | 0.480 | 283.630 | 0.846 | 34.767 | 0.206 | 292.495 | 235.517 |
| side=1,sub=long,theta=0.15,trend=0,kind=pdh,H=15,k=6.0,R=0.0 | 578 | 0.687 | 0.494 | 285.385 | 0.838 | 67.903 | 0.254 | 294.055 | 237.666 |
| side=1,sub=long,theta=0.1,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 539 | 0.718 | 0.481 | 259.513 | 0.835 | 49.484 | 0.211 | 267.598 | 215.648 |
| side=1,sub=long,theta=0.15,trend=1,kind=rsi,H=15,k=6.0,R=0.0 | 399 | 0.702 | 0.496 | 197.960 | 0.830 | 22.387 | 0.247 | 203.945 | 163.571 |
| side=1,sub=long,theta=0.2,trend=0,kind=ibs,H=7,k=6.0,R=0.0 | 738 | 0.679 | 0.399 | 294.638 | 0.818 | 47.920 | 0.181 | 305.708 | 232.786 |
| side=1,sub=long,theta=0.15,trend=0,kind=rsi,H=15,k=6.0,R=0.0 | 548 | 0.704 | 0.511 | 280.296 | 0.812 | 77.396 | 0.261 | 288.516 | 234.951 |
| side=1,sub=long,theta=0.1,trend=0,kind=pdh,H=7,k=6.0,R=0.0 | 532 | 0.697 | 0.542 | 288.221 | 0.807 | 63.960 | 0.251 | 296.201 | 244.574 |

## ES: versions positive by exit kind

| gate_unit | kind | versions | positive | median_sharpe | best_sharpe |
|---|---|---|---|---|---|
| - | ibs | 112 | 106 | 0.434 | 0.747 |
| - | ma5 | 96 | 96 | 0.445 | 0.848 |
| - | pdh | 96 | 96 | 0.533 | 0.864 |
| - | pdl | 16 | 8 | 0.031 | 0.292 |
| - | rsi | 96 | 96 | 0.527 | 0.958 |
| - | rt | 64 | 64 | 0.434 | 0.742 |
| - | time | 152 | 138 | 0.491 | 0.853 |

## ES: top 10 versions by Sharpe (shown only; the pick is made on Dukascopy p1, never here)

| version | trades | win | avg_pct | sum_pct | sharpe | dd_pct | avg_R_gross | sum_pct_0.005% | sum_pct_1.12pts |
|---|---|---|---|---|---|---|---|---|---|
| side=1,sub=long,theta=0.15,trend=1,kind=rsi,H=15,k=6.0,R=0.0 | 322 | 0.742 | 0.380 | 122.240 | 0.958 | 12.980 | 0.384 | 127.070 | 89.191 |
| side=1,sub=long,theta=0.2,trend=1,kind=rsi,H=15,k=6.0,R=0.0 | 378 | 0.738 | 0.328 | 123.805 | 0.906 | 12.980 | 0.345 | 129.475 | 84.428 |
| side=1,sub=long,theta=0.1,trend=1,kind=rsi,H=15,k=6.0,R=0.0 | 263 | 0.757 | 0.403 | 105.939 | 0.886 | 14.828 | 0.426 | 109.884 | 79.010 |
| side=1,sub=long,theta=0.15,trend=1,kind=pdh,H=15,k=6.0,R=0.0 | 328 | 0.713 | 0.338 | 110.904 | 0.864 | 12.980 | 0.344 | 115.824 | 77.262 |
| side=1,sub=long,theta=0.1,trend=1,kind=time,H=7,k=6.0,R=0.0 | 229 | 0.677 | 0.614 | 140.717 | 0.853 | 14.129 | 0.592 | 144.152 | 117.867 |
| side=1,sub=long,theta=0.1,trend=1,kind=ma5,H=15,k=6.0,R=0.0 | 285 | 0.737 | 0.307 | 87.539 | 0.848 | 10.733 | 0.321 | 91.814 | 58.350 |
| side=1,sub=long,theta=0.1,trend=1,kind=pdh,H=15,k=6.0,R=0.0 | 265 | 0.732 | 0.383 | 101.402 | 0.844 | 13.410 | 0.396 | 105.377 | 74.215 |
| side=1,sub=long,theta=0.1,trend=1,kind=time,H=7,k=3.0,R=0.0 | 232 | 0.668 | 0.583 | 135.323 | 0.838 | 15.367 | 0.581 | 138.803 | 112.241 |
| side=1,sub=long,theta=0.1,trend=1,kind=time,H=7,k=2.0,R=0.0 | 235 | 0.643 | 0.548 | 128.712 | 0.831 | 19.298 | 0.574 | 132.237 | 105.287 |
| side=1,sub=long,theta=0.1,trend=0,kind=pdh,H=7,k=6.0,R=0.0 | 452 | 0.717 | 0.398 | 179.989 | 0.814 | 25.895 | 0.309 | 186.769 | 136.205 |

Full table: gate.csv.
