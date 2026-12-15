# mac_reversal: p1 screen on minute data (Dec 2012 - Sep 2021 ONLY)

Generated 2026-12-15 by run_d2.py screen. Rules: DECLARATION.md, ../COMMON_RULES.md. Daily 16:00 New York bars from Dukascopy minutes; exits on minutes; Sharpe from all p1 days at REAL cost (MNQ 1.12 pts, MES 0.75 pts a round trip). Pick = best robust (neighbour-averaged) p1 Sharpe per market. p2/p3 not read.

**Screen verdict: at least one market passes.**

## NQ (MNQ)

- Pick: **M:k=0.0,dir=long,regime=rv_high,H=1,stop=2**: robust score 0.83, own p1 Sharpe 1.08 at real cost (1.10 at 0.005%, 1.08 at 0.02%), 136 trades, $1,489 a year on 1 contract. **passes the screen**
- Main (paper) version M:k=0.0,dir=both,regime=none,H=1,stop=None: p1 Sharpe 0.42 at real cost, 526 trades, $648 a year, cost = 17% of the average gross trade.
- Versions with p1 Sharpe > 0 at real cost: 126 of 144; >= 0.3: 100; >= 0.5: 62; median 0.45.

| fam | versions | median_sharpe | best_sharpe | positive |
|---|---|---|---|---|
| M | 144 | 0.448 | 1.077 | 126 |

Top 10 by robust score:

| version | robust | real_sharpe | real_trades | real_sum_pct | real_dd_pct | usd_per_year | hi_sharpe | cost_share |
|---|---|---|---|---|---|---|---|---|
| M:k=0.0,dir=long,regime=rv_high,H=1,stop=2 | 0.825 | 1.077 | 136 | 94.118 | 11.776 | 1489.169 | 1.076 | 0.023 |
| M:k=0.0,dir=long,regime=rv_high,H=1,stop=None | 0.802 | 0.954 | 136 | 105.737 | 20.527 | 1586.337 | 0.953 | 0.021 |
| M:k=0.0,dir=long,regime=none,H=1,stop=None | 0.788 | 0.989 | 263 | 127.829 | 20.527 | 1676.544 | 0.991 | 0.038 |
| M:k=1.0,dir=long,regime=none,H=1,stop=None | 0.788 | 1.023 | 149 | 83.543 | 11.174 | 1358.125 | 1.024 | 0.027 |
| M:k=0.0,dir=long,regime=none,H=3,stop=None | 0.781 | 0.937 | 203 | 130.338 | 23.710 | 1739.896 | 0.938 | 0.029 |
| M:k=0.0,dir=long,regime=rv_high,H=1,stop=3 | 0.781 | 0.894 | 136 | 84.125 | 17.153 | 1339.953 | 0.892 | 0.025 |
| M:k=1.0,dir=long,regime=none,H=1,stop=3 | 0.756 | 1.001 | 149 | 73.421 | 8.584 | 1240.122 | 1.002 | 0.030 |
| M:k=0.0,dir=long,regime=none,H=1,stop=2 | 0.738 | 0.909 | 263 | 92.788 | 16.054 | 1113.334 | 0.911 | 0.057 |
| M:k=0.0,dir=long,regime=vix_high,H=1,stop=2 | 0.736 | 0.886 | 157 | 77.827 | 15.403 | 1255.432 | 0.885 | 0.031 |
| M:k=0.0,dir=long,regime=none,H=1,stop=3 | 0.735 | 0.787 | 263 | 86.471 | 21.326 | 1097.717 | 0.789 | 0.057 |

## ES (MES)

- Pick: **M:k=1.0,dir=long,regime=none,H=3,stop=2**: robust score 0.64, own p1 Sharpe 0.71 at real cost (0.75 at 0.005%, 0.73 at 0.02%), 119 trades, $712 a year on 1 contract. **passes the screen**
- Main (paper) version M:k=0.0,dir=both,regime=none,H=1,stop=None: p1 Sharpe 0.23 at real cost, 552 trades, $463 a year, cost = 34% of the average gross trade.
- Versions with p1 Sharpe > 0 at real cost: 117 of 144; >= 0.3: 83; >= 0.5: 33; median 0.38.

| fam | versions | median_sharpe | best_sharpe | positive |
|---|---|---|---|---|
| M | 144 | 0.383 | 0.730 | 117 |

Top 10 by robust score:

| version | robust | real_sharpe | real_trades | real_sum_pct | real_dd_pct | usd_per_year | hi_sharpe | cost_share |
|---|---|---|---|---|---|---|---|---|
| M:k=1.0,dir=long,regime=none,H=3,stop=2 | 0.636 | 0.711 | 119 | 54.685 | 16.519 | 712.365 | 0.729 | 0.066 |
| M:k=1.0,dir=long,regime=vix_high,H=3,stop=2 | 0.617 | 0.726 | 93 | 50.420 | 14.346 | 836.940 | 0.740 | 0.045 |
| M:k=1.0,dir=long,regime=none,H=3,stop=3 | 0.601 | 0.636 | 119 | 59.173 | 19.245 | 794.784 | 0.651 | 0.060 |
| M:k=1.0,dir=long,regime=none,H=3,stop=None | 0.600 | 0.700 | 119 | 71.453 | 18.805 | 927.661 | 0.713 | 0.052 |
| M:k=1.0,dir=long,regime=rv_high,H=3,stop=2 | 0.594 | 0.678 | 60 | 44.502 | 14.346 | 608.963 | 0.689 | 0.040 |
| M:k=1.0,dir=long,regime=vix_high,H=1,stop=2 | 0.578 | 0.730 | 113 | 44.193 | 11.249 | 616.183 | 0.748 | 0.072 |
| M:k=1.0,dir=long,regime=none,H=1,stop=None | 0.568 | 0.679 | 145 | 54.346 | 9.851 | 693.092 | 0.699 | 0.082 |
| M:k=1.0,dir=long,regime=none,H=1,stop=2 | 0.564 | 0.698 | 145 | 43.940 | 12.572 | 512.619 | 0.723 | 0.107 |
| M:k=1.0,dir=long,regime=none,H=1,stop=3 | 0.559 | 0.642 | 145 | 45.658 | 12.214 | 568.355 | 0.665 | 0.098 |
| M:k=1.0,dir=long,regime=rv_high,H=1,stop=2 | 0.547 | 0.490 | 73 | 28.215 | 11.026 | 327.334 | 0.503 | 0.087 |

