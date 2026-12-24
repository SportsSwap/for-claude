# R8-T1 random-walk check (synthetic driftless 24-hour minutes, lab_checks.random_walk_bars, 1,100 days each)

Idea 2 (OCO), the 24 G0 versions (the stretch gate uses real VIX dates, so G1 is the same orders on fewer days) on three
random-walk markets. A working engine must show mean R ~ 0 and no |t| far above 2 (one market's versions share trades).

| seed | versions | trades | mean_R | max_abs_t | avg_net |
|---|---|---|---|---|---|
| 1 | 24 | 274.750 | -0.028 | 1.628 | -3.410 |
| 2 | 24 | 267.750 | 0.003 | 0.562 | 0.570 |
| 3 | 24 | 303.500 | -0.027 | 1.579 | -4.430 |

Result: no edge: mean gross R per trade -0.03 to +0.00, no |t| above 1.7; average net after the 1.12-point cost -4.4 to +0.6 points.
The swing helpers (ideas 3-5, gates) are checked on random-walk daily bars in tests/test_r8_t1_ideas.py (|t| < 3).
Idea 1's engine is the round-7 R7-T1 engine (its random-walk tests: tests/test_r7_t1_*.py).

## Swing family on random-walk minutes (ideas 3-5, added 2026-12-24)
Same engine and order tables as stage 2 (r8t1_stage2.close_table / sim: entry at a session close, exit at a later
close, optional resting stop), on lab_checks random-walk minutes (r7t1_data.synthetic_market, 900 days, 120 warm-up).
Gross R per trade (points / ATR14). Test: tests/test_r8_t1_stage2.py::test_swing_rules_show_no_edge_on_random_walk_minutes.

| seed | rule | trades | mean_R | t |
|---|---|---|---|---|
| 11 | IBS dip, exit close > prior high (S1 X1 / Epdh) | 98 | 0.282 | 2.13 |
| 11 | IBS dip, exit close > SMA5, 2.5 ATR stop (S1 X2 S1) | 114 | 0.147 | 1.43 |
| 11 | every close, hold 5 (H2 baseline) | 156 | 0.129 | 1.08 |
| 11 | weekly flush, exit close > SMA5 (idea 3 legs) | 37 | 0.195 | 1.01 |
| 12 | IBS dip, exit close > prior high | 99 | -0.043 | -0.28 |
| 12 | IBS dip, exit close > SMA5, stop | 117 | -0.042 | -0.40 |
| 12 | every close, hold 5 | 156 | -0.085 | -0.68 |
| 12 | weekly flush | 41 | 0.015 | 0.07 |
| 13 | IBS dip, exit close > prior high | 90 | -0.108 | -0.71 |
| 13 | IBS dip, exit close > SMA5, stop | 117 | 0.023 | 0.23 |
| 13 | every close, hold 5 | 156 | 0.010 | 0.08 |
| 13 | weekly flush | 37 | -0.083 | -0.48 |

Result: no edge. Seed 11's random path happened to drift up, so every rule - including buying every close - is
positive there by the same amount; seeds 12-13 are flat or negative. No |t| above 2.2; pooled over the three seeds
and four rules the test's |t| is below 3 (it is asserted).
