# R7-T4 random-walk run (luck test e)

Every version of all five ideas run with the real simulator on 3 driftless tick-lattice random walks (3,300 days x 400 one-tick bars each; random implied-vol and flow series), gross points per trade (no cost). An honest simulator must show no edge: mean points per trade near 0 (|t| < ~2-3, trades overlap across versions so t is inflated).

| idea | count | mean | std | t |
|---|---|---|---|---|
| bear_rally_fade | 7572 | 0.098 | 7.508 | 1.132 |
| ibs_pension | 4682 | 0.433 | 12.410 | 2.386 |
| washout_thrust | 8318 | 0.117 | 12.005 | 0.887 |
| weekly_flush | 9646 | -0.223 | 11.827 | -1.853 |
| weekly_or | 24192 | -0.001 | 6.954 | -0.015 |

All ideas together: 54410 trades, mean 0.029 points, t 0.71.

Extra check (ibs_pension, t 2.39 above is inflated because its 8 versions take mostly the same trades): 20 fresh
independent walks (seeds 500-519), main FILTER version and the SIZE2 pick: mean points per trade over the 20 walks
-0.04 (t over walks -0.27) and -0.06 (t -0.34). No edge. Verdict: the simulator shows no edge on random walks.
