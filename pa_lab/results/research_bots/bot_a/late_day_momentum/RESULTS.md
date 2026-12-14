# Idea 1, late-day momentum: DEAD at the first screen (2026-12-14)

Code: scripts/research_bots/bot_a/late_day_momentum.py (tests: tests/test_bot_a_late_day.py, incl. a random-walk
run with no edge). Numbers: screen.csv. Nasdaq-100 CFD, daily Sharpe (all trading days), real MNQ cost 1.12 points.

| Version | p1 Sharpe real MNQ | p2 | p3 | p1 before-cost-ish (0.005%) | trades p1 |
|---|---|---|---|---|---|
| 15:30, all days (the paper) | -0.56 | 0.22 | -1.45 | 0.17 | 2087 |
| 15:30, move >= 0.5 sigma | -0.43 | -0.05 | -1.32 | 0.03 | 1118 |
| 15:30, move >= 1 sigma | -0.46 | 0.18 | -0.80 | -0.20 | 576 |
| 15:00, all days | -0.20 | 1.18 | -0.49 | 0.41 | 2088 |
| 15:00, >= 0.5 sigma | -0.01 | 1.50 | -0.38 | 0.37 | 1114 |
| 15:00, >= 1 sigma | **0.11** (robust pick) | 1.02 | 0.01 | 0.39 | 579 |

Pick (p1 robust score at real cost): 15:00, >= 1 sigma, p1 Sharpe 0.11 < 0.3 -> dead. 1 of 6 versions positive in
p1 at real cost. Every version lost money in p3 (Aug 2024 - Nov 2026): in recent years the last hour has tended to
REVERSE the day's move, not extend it (consistent with dealers now often being long gamma from 0DTE options).
Only 2021-24 looked like the paper. No rescue filters added.
