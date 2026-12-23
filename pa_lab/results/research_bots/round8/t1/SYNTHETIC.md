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
