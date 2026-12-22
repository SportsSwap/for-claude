# R7-T4 day-shift placebo (luck test c)

609 draws. Draw j shifts every version's setup days by 63 + 5j lab days (circular inside Dec 2012 - Dec 2025, NQ and ES together; the orders use the levels of the day the setup lands on), and for weekly_or the weekly trade direction by 13 + j weeks (orders stay on real Mondays). Re-simulated on the Dukascopy DAILY bars (3-piece path) at real cost; statistic = whole-window Sharpe (pooled NQ+ES or NQ, as judged). Family-wise over ALL 136 versions of the five ideas (incl. washout_thrust, dead at the gate): the max of each draw has median 1.06, 95th percentile 1.45.

| idea | pick | real (daily-bar sim) | placebo median | placebo 95% | p single | p family-wise (idea's own versions) | p family-wise (all 136 t4 versions) |
|---|---|---|---|---|---|---|---|
| weekly_flush | theta=0.25|z=0.0|exit=SMA5|stop=none|T=0 | 1.117 | 0.696 | 1.260 | 0.121 | 0.213 | 0.407 |
| bear_rally_fade | R=R1|q=0.9|exit=SMA5|k=3|T=0 | 0.238 | -0.207 | 0.236 | 0.051 | 0.170 | 1.000 |
| weekly_or | stop=M1|m=1.0|sides=TREND | 0.593 | 0.421 | 0.663 | 0.125 | 0.320 | 0.993 |
| ibs_pension | mode=SIZE2|s=0.0|k=6 | 1.373 | 0.892 | 1.368 | 0.052 | 0.075 | 0.123 |
