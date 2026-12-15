# pension_rebalance: p1 screen on minute data (Dec 2012 - Sep 2021 ONLY)

Generated 2026-12-15 by run_d2.py screen. Rules: DECLARATION.md, ../COMMON_RULES.md. Daily 16:00 New York bars from Dukascopy minutes; exits on minutes; Sharpe from all p1 days at REAL cost (MNQ 1.12 pts, MES 0.75 pts a round trip). Pick = best robust (neighbour-averaged) p1 Sharpe per market. p2/p3 not read.

**Screen verdict: at least one market passes.**

## NQ (MNQ)

- Pick: **B:x=0.015,stop=2,tgt=None**: robust score 0.86, own p1 Sharpe 0.87 at real cost (0.87 at 0.005%, 0.87 at 0.02%), 15 trades, $935 a year on 1 contract. **DEAD at the screen** (< 30 trades)
- Main (paper) version A:W=5,last=hold,rev=off,mag=off,stop=None,tgt=None: p1 Sharpe 0.22 at real cost, 100 trades, $315 a year, cost = 7% of the average gross trade.
- Versions with p1 Sharpe > 0 at real cost: 178 of 186; >= 0.3: 136; >= 0.5: 81; median 0.46.

| fam | versions | median_sharpe | best_sharpe | positive |
|---|---|---|---|---|
| A | 144 | 0.433 | 0.911 | 136 |
| B | 18 | 0.844 | 0.923 | 18 |
| C | 24 | 0.568 | 0.771 | 24 |

Top 10 by robust score:

| version | robust | real_sharpe | real_trades | real_sum_pct | real_dd_pct | usd_per_year | hi_sharpe | cost_share |
|---|---|---|---|---|---|---|---|---|
| B:x=0.015,stop=2,tgt=2 | 0.863 | 0.865 | 15 | 51.242 | 3.931 | 934.587 | 0.865 | 0.004 |
| B:x=0.015,stop=2,tgt=None | 0.863 | 0.865 | 15 | 51.242 | 3.931 | 934.587 | 0.865 | 0.004 |
| B:x=0.015,stop=None,tgt=None | 0.843 | 0.864 | 15 | 51.195 | 3.979 | 934.134 | 0.864 | 0.004 |
| B:x=0.015,stop=None,tgt=2 | 0.843 | 0.864 | 15 | 51.195 | 3.979 | 934.134 | 0.864 | 0.004 |
| B:x=0.01,stop=2,tgt=2 | 0.841 | 0.923 | 60 | 62.034 | 5.857 | 1078.065 | 0.922 | 0.014 |
| B:x=0.01,stop=2,tgt=None | 0.840 | 0.923 | 60 | 62.034 | 5.857 | 1078.065 | 0.922 | 0.014 |
| B:x=0.015,stop=3,tgt=None | 0.836 | 0.799 | 15 | 48.784 | 6.390 | 911.200 | 0.799 | 0.004 |
| B:x=0.015,stop=3,tgt=2 | 0.836 | 0.799 | 15 | 48.784 | 6.390 | 911.200 | 0.799 | 0.004 |
| B:x=0.01,stop=3,tgt=None | 0.809 | 0.851 | 60 | 58.457 | 10.930 | 1059.241 | 0.850 | 0.014 |
| B:x=0.01,stop=3,tgt=2 | 0.809 | 0.851 | 60 | 58.457 | 10.930 | 1059.241 | 0.850 | 0.014 |

## ES (MES)

- Pick: **A:W=5,last=hold,rev=on,mag=on,stop=None,tgt=None**: robust score 0.82, own p1 Sharpe 0.85 at real cost (0.88 at 0.005%, 0.86 at 0.02%), 88 trades, $683 a year on 1 contract. **passes the screen**
- Main (paper) version A:W=5,last=hold,rev=off,mag=off,stop=None,tgt=None: p1 Sharpe 0.63 at real cost, 99 trades, $561 a year, cost = 7% of the average gross trade.
- Versions with p1 Sharpe > 0 at real cost: 176 of 186; >= 0.3: 149; >= 0.5: 96; median 0.50.

| fam | versions | median_sharpe | best_sharpe | positive |
|---|---|---|---|---|
| A | 144 | 0.520 | 0.958 | 134 |
| B | 18 | 0.582 | 0.663 | 18 |
| C | 24 | 0.391 | 0.583 | 24 |

Top 10 by robust score:

| version | robust | real_sharpe | real_trades | real_sum_pct | real_dd_pct | usd_per_year | hi_sharpe | cost_share |
|---|---|---|---|---|---|---|---|---|
| A:W=5,last=hold,rev=on,mag=on,stop=None,tgt=None | 0.817 | 0.846 | 88 | 46.663 | 9.884 | 682.616 | 0.862 | 0.052 |
| A:W=5,last=hold,rev=on,mag=on,stop=3,tgt=None | 0.809 | 0.846 | 88 | 46.663 | 9.884 | 682.616 | 0.862 | 0.052 |
| A:W=5,last=hold,rev=on,mag=on,stop=None,tgt=2 | 0.808 | 0.856 | 88 | 47.351 | 9.884 | 695.498 | 0.872 | 0.051 |
| A:W=5,last=hold,rev=on,mag=off,stop=None,tgt=None | 0.807 | 0.958 | 197 | 68.134 | 11.333 | 990.232 | 0.988 | 0.078 |
| A:W=5,last=hold,rev=on,mag=off,stop=3,tgt=None | 0.806 | 0.901 | 197 | 64.007 | 11.333 | 942.687 | 0.931 | 0.082 |
| A:W=5,last=hold,rev=on,mag=on,stop=3,tgt=2 | 0.805 | 0.846 | 88 | 46.663 | 9.884 | 682.616 | 0.862 | 0.052 |
| A:W=5,last=hold,rev=on,mag=on,stop=2,tgt=None | 0.787 | 0.823 | 88 | 45.297 | 9.788 | 665.891 | 0.839 | 0.053 |
| A:W=4,last=hold,rev=on,mag=on,stop=3,tgt=None | 0.785 | 0.917 | 82 | 47.090 | 7.385 | 678.794 | 0.932 | 0.049 |
| A:W=4,last=hold,rev=on,mag=on,stop=3,tgt=2 | 0.785 | 0.917 | 82 | 47.090 | 7.385 | 678.794 | 0.932 | 0.049 |
| A:W=5,last=hold,rev=on,mag=on,stop=2,tgt=2 | 0.778 | 0.834 | 88 | 45.984 | 9.788 | 678.774 | 0.849 | 0.052 |

