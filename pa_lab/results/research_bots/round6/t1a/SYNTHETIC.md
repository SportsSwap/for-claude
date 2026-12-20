# R6-T1a simulator on RANDOM-WALK minute paths (no edge may appear)

Generated 2026-12-20. 8 driftless tick-lattice random walks x 2,500 days x 400 bars (r6t1a_core.random_walk_path) with random VIX/VIX3M; every declared version of every idea, no costs. avg R gross = points / ATR14 per trade, pooled over versions (versions overlap heavily, so the naive t overstates significance).

| idea | versions | series | trades | avg_R_gross | t_naive |
|---|---|---|---|---|---|
| fear_curve | 144 | 8 | 120704 | 0.0435 | 12.1789 |
| vix_rsi | 288 | 8 | 51108 | 0.0224 | 3.9882 |
| stretch_limit | 126 | 8 | 115014 | 0.0334 | 7.6169 |
| reclaim_stop | 72 | 8 | 126683 | 0.0009 | 0.4401 |
| smash_day | 144 | 8 | 55224 | 0.0314 | 6.9086 |

## Independent-series check (30 new random walks, every 4th version; one mean per series, t-test across series)
The pooled table above repeats the same trades in many overlapping versions, so its t is not meaningful. Treating
each random-walk series as one independent sample:

| idea | series | mean R per trade (mean of series means) | t | p |
|---|---|---|---|---|
| fear_curve | 30 | -0.009 | -0.74 | 0.47 |
| vix_rsi | 30 | -0.055 | -2.29 | 0.03 |
| stretch_limit | 30 | -0.049 | -2.89 | 0.007 |
| reclaim_stop | 30 | -0.012 | -2.60 | 0.014 |
| smash_day | 30 | -0.020 | -1.08 | 0.29 |

No idea shows a positive edge on random data; the small negatives fit the deliberately conservative fill rules
(only the stop is checked in a fill bar; no target in the bar where a second unit fills). Verdict: the simulator
does not create an edge. (Script: the check is reproducible with r6t1a_synth.fake_vol and seeds 2000-2029.)
