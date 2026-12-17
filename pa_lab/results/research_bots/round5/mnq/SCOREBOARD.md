# R5-M scoreboard (round 5, Nasdaq-100 / MNQ) - 2026-12-17

All data stops at 31 Dec 2025. Main cost = $1.50 a side + 1 tick a side ($4 a round trip = 2 Nasdaq points).
Sharpe at main cost, p1 = Dec 2012-Sep 2021 (picked here only), p2 = Oct 2021-Jul 2024, p3 = Aug 2024-Dec 2025.
84 versions logged in results/research_bots/TRIALS.csv (bot R5-M). Details: each folder's RESULTS.md + summary.json.

| Rank | Idea | Pick (p1) | Sharpe p1/p2/p3 | 1 MNQ $/yr | Luck test | Fate |
|---|---|---|---|---|---|---|
| 1 | 3 Multi-horizon trend (daily) | weekly, 20-day vol, long-only | 0.84 / 0.92 / 0.77 | ~$3,100 | day-shift p 0.25 (fam 0.43) - FAIL | PASSED all but luck test; does not beat holding at the same volatility |
| 2 | 1 Noise area (intraday) | band 1.5x, 20 days, stop at checks | -0.07 / 1.31 / 1.13 | ~$1,070 | slot-shuffle p 0.001 - PASS | DEAD at first screen (p1 costs); loses on the S&P - best near-miss |
| 3 | 7 ORB 5-minute (CONTROL) | first-candle direction, full stop, no target | -0.18 / 0.39 / 0.89 | ~$800 | shuffle fam p 0.07 | DEAD - control behaves as expected (about zero after costs) |
| 4 | 6 Turtle S1 / S2 | S2 1.5N 1 unit; S1 1.5N 1 unit skip | S2 -0.04 / 0.34 / 0.39; S1 0.08 / 0.02 / -0.42 | S2 ~$970, S1 ~$70 | day-shift p 0.89 / 0.96 | DEAD at first screen |
| 5 | 2 Last-30-minute momentum | 1-sigma filter, no stop | -0.88 / 0.01 / -0.67 | -$445 | shuffle p 0.47 | DEAD (as Bot A found) |

Control check (idea 7): no big edge after costs, and the shuffled market shows none either (median gross Sharpe
~0.1), so the fill and cost model shows no sign of a bug.
Candidate scripts (folder only, NOT on PA Lab): i3_multi_trend/candidate.pine (passed all but luck test),
i1_noise_area/candidate.pine (NEAR-MISS).
