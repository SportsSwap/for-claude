# fomc_cycle: p1 screen on minute data (Dec 2012 - Sep 2021 ONLY)

Generated 2026-12-15 by run_d2.py screen. Rules: DECLARATION.md, ../COMMON_RULES.md. Daily 16:00 New York bars from Dukascopy minutes; exits on minutes; Sharpe from all p1 days at REAL cost (MNQ 1.12 pts, MES 0.75 pts a round trip). Pick = best robust (neighbour-averaged) p1 Sharpe per market. p2/p3 not read.

**Screen verdict: at least one market passes.**

## NQ (MNQ)

- Pick: **F:weeks=246,trend=none,stop=None,tgt=2**: robust score 0.89, own p1 Sharpe 1.02 at real cost (1.05 at 0.005%, 1.02 at 0.02%), 141 trades, $1,071 a year on 1 contract. **passes the screen**
- Main (paper) version F:weeks=246,trend=none,stop=None,tgt=None: p1 Sharpe 1.02 at real cost, 141 trades, $1,071 a year, cost = 3% of the average gross trade.
- Versions with p1 Sharpe > 0 at real cost: 40 of 48; >= 0.3: 28; >= 0.5: 16; median 0.35.

| fam | versions | median_sharpe | best_sharpe | positive |
|---|---|---|---|---|
| F | 48 | 0.349 | 1.024 | 40 |

Top 10 by robust score:

| version | robust | real_sharpe | real_trades | real_sum_pct | real_dd_pct | usd_per_year | hi_sharpe | cost_share |
|---|---|---|---|---|---|---|---|---|
| F:weeks=246,trend=none,stop=None,tgt=2 | 0.889 | 1.024 | 141 | 87.996 | 11.415 | 1071.366 | 1.025 | 0.032 |
| F:weeks=246,trend=none,stop=None,tgt=None | 0.877 | 1.024 | 141 | 87.996 | 11.415 | 1071.366 | 1.025 | 0.032 |
| F:weeks=246,trend=none,stop=3,tgt=None | 0.812 | 0.908 | 141 | 76.300 | 13.798 | 901.240 | 0.909 | 0.038 |
| F:weeks=246,trend=none,stop=3,tgt=2 | 0.812 | 0.908 | 141 | 76.300 | 13.798 | 901.240 | 0.909 | 0.038 |
| F:weeks=246,trend=none,stop=2,tgt=2 | 0.747 | 0.844 | 141 | 68.000 | 11.691 | 780.062 | 0.845 | 0.044 |
| F:weeks=0246,trend=none,stop=None,tgt=2 | 0.739 | 0.957 | 209 | 104.391 | 21.390 | 1335.656 | 0.958 | 0.038 |
| F:weeks=246,trend=none,stop=2,tgt=None | 0.734 | 0.844 | 141 | 68.000 | 11.691 | 780.062 | 0.845 | 0.044 |
| F:weeks=0246,trend=none,stop=None,tgt=None | 0.728 | 0.898 | 209 | 98.099 | 21.390 | 1164.421 | 0.899 | 0.044 |
| F:weeks=0246,trend=none,stop=3,tgt=2 | 0.679 | 0.807 | 209 | 85.030 | 23.158 | 946.022 | 0.808 | 0.053 |
| F:weeks=0246,trend=none,stop=3,tgt=None | 0.666 | 0.807 | 209 | 85.030 | 23.158 | 946.022 | 0.808 | 0.053 |

## ES (MES)

- Pick: **F:weeks=246,trend=none,stop=None,tgt=2**: robust score 0.68, own p1 Sharpe 0.83 at real cost (0.88 at 0.005%, 0.85 at 0.02%), 141 trades, $725 a year on 1 contract. **passes the screen**
- Main (paper) version F:weeks=246,trend=none,stop=None,tgt=None: p1 Sharpe 0.81 at real cost, 141 trades, $707 a year, cost = 8% of the average gross trade.
- Versions with p1 Sharpe > 0 at real cost: 30 of 48; >= 0.3: 24; >= 0.5: 9; median 0.20.

| fam | versions | median_sharpe | best_sharpe | positive |
|---|---|---|---|---|
| F | 48 | 0.202 | 0.831 | 30 |

Top 10 by robust score:

| version | robust | real_sharpe | real_trades | real_sum_pct | real_dd_pct | usd_per_year | hi_sharpe | cost_share |
|---|---|---|---|---|---|---|---|---|
| F:weeks=246,trend=none,stop=None,tgt=2 | 0.678 | 0.831 | 141 | 58.569 | 10.369 | 724.964 | 0.853 | 0.076 |
| F:weeks=246,trend=none,stop=None,tgt=None | 0.670 | 0.811 | 141 | 57.171 | 10.369 | 707.106 | 0.833 | 0.078 |
| F:weeks=246,trend=none,stop=3,tgt=2 | 0.626 | 0.728 | 141 | 48.933 | 11.105 | 576.323 | 0.751 | 0.094 |
| F:weeks=246,trend=none,stop=3,tgt=None | 0.619 | 0.728 | 141 | 48.933 | 11.105 | 576.323 | 0.751 | 0.094 |
| F:weeks=246,trend=none,stop=2,tgt=2 | 0.576 | 0.643 | 141 | 40.539 | 9.510 | 489.039 | 0.669 | 0.109 |
| F:weeks=246,trend=none,stop=2,tgt=None | 0.567 | 0.620 | 141 | 39.141 | 9.510 | 471.182 | 0.646 | 0.113 |
| F:weeks=246,trend=sma200,stop=None,tgt=2 | 0.510 | 0.472 | 111 | 24.623 | 7.707 | 334.998 | 0.492 | 0.123 |
| F:weeks=246,trend=sma200,stop=None,tgt=None | 0.499 | 0.466 | 111 | 24.327 | 7.707 | 330.266 | 0.486 | 0.125 |
| F:weeks=246,trend=sma200,stop=2,tgt=2 | 0.443 | 0.390 | 111 | 17.054 | 7.132 | 237.421 | 0.414 | 0.166 |
| F:weeks=246,trend=sma200,stop=3,tgt=2 | 0.439 | 0.361 | 111 | 17.122 | 8.505 | 216.268 | 0.384 | 0.179 |

