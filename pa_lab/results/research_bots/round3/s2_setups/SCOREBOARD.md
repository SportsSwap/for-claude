# R3-S2 scoreboard - other intraday-bar setups (ideas 17-19), 2026-12-15

All three FAILED. Nothing to trade from this group. Details: each idea's RESULTS.md; rules: COMMON_RULES.md and each
DECLARATION.md (written before any data was read). 83,328 versions per market were run (Nasdaq with MNQ costs, S&P
with MES costs), all logged in ../../TRIALS.csv (bot R3-S2). Exits were walked minute by minute with honest fills.

| idea | versions | p1 pick (chosen on 2013-Sep 2021 only) | Sharpe p1 / p2 / p3 (real MNQ cost) | $ per year, 1 MNQ | fate |
|---|---|---|---|---|---|
| 17 TTM Squeeze swing | 27,648 | 2h bars, squeeze >= 3 bars, rising + daily agreement, 1.5 ATR stop, 3R target | 0.71 / -0.19 / -0.55 | +$144 avg (2013-21 +$550/yr, Aug 2024-Nov 2026 -$1,550/yr) | FAILED: lost money after 2021; luck tests fail |
| 18 Brooks H2/L2 | 26,880 | 2h bars, H2, EMA touch, strong signal bar, leg-low stop, 1R target, break-even | 0.81 / -0.70 / 1.04 | +$339 avg (p1 +$350/yr, p2 -$710/yr, p3 +$1,600/yr) | FAILED: p2 loss, p2+p3 Sharpe -0.01; S&P negative; luck tests fail. Best near-miss |
| 19 ICT Silver Bullet | 28,800 | 5m, overnight sweep, CE entry, 2 ATR stop, 3R, BE + trail, 60-min time stop | 0.27 / 0.60 / -0.55 | +$20 avg | DEAD at the first screen (p1 < 0.3) |

Pass bar (unchanged): p2+p3 Sharpe >= 0.5 and positive in p2 and p3 at real cost, positive at 0.02%, family-wise
slot-shuffle p <= 0.05, 2 of 3 confirmation markets, beats buy-and-hold. Buy-and-hold Nasdaq p2+p3 Sharpe: 0.63.

## Share of versions that made money at real cost
| idea | p1 | p2 | p3 | all three | p1 at 0.005% cost |
|---|---|---|---|---|---|
| 17 TTM (Nasdaq) | 42% | 57% | 38% | 8.7% | 65% |
| 18 Brooks (Nasdaq) | 14% | 51% | 56% | 4.1% | 47% |
| 19 Silver Bullet (Nasdaq) | 2.7% | 38% | 22% | 0.2% | 22% |
| 17 / 18 / 19 on S&P (MES) | 15% / 3% / 0.7% | 22% / 24% / 15% | 17% / 26% / 21% | 1.1% / 0.7% / 0.1% | |

## Luck tests for the two that passed the p1 screen
| | t-test p (raw / Bonferroni 83,328) | deflated Sharpe (chance true Sharpe > 0) | slot shuffle, family-wise over all versions |
|---|---|---|---|
| 17 TTM pick | 0.58 / 1.0 | 1% | p = 1.0 (20 shuffles; pick p2+p3 Sharpe -0.34 vs shuffled max 0.78-1.5) |
| 18 Brooks pick | 0.13 / 1.0 | ~0% | p = 1.0 (20 shuffles; pick -0.01 vs shuffled max 0.89-1.8) |
Random-walk run of the simulator: no edge (tests/test_r3_s2_grid.py::test_random_walk_shows_no_edge). Confirmation
markets were not used (nothing reached that step), so results/confirmation_markets/TRIALS.md is unchanged.

## What the exit / risk-to-reward grid taught (same in all three ideas)
- Wider is better: bigger targets (3R, 4R or none) beat 1R-1.5R on average; 2 ATR stops beat 1 ATR; for the Silver
  Bullet the stop beyond the sweep extreme was by far the best stop.
- Break-even at 1R: no measurable effect. Trailing by 1R: hurts in all three. Time stops: hurt in all three.
- Longer bars beat shorter bars: costs (1.12 points a round trip) eat 15m and 1-5m setups in 2013-2019.
- Brooks' "second entry beats first entry" was confirmed (H2 > H1 in every period), but not enough to pay.
- The Silver Bullet "liquidity sweep first" helped a little in 2013-2021 (66-80% of matched versions improved) but
  not reliably after 2021.

## Can the user place them (asleep 00:30-07:00 Sydney = New York morning)?
17 and 18: orders at 2-hour bar closes round the clock - need automation/alerts (the bracket can sit overnight).
19: needs action 10:00-11:00 New York (01:00-03:00 Sydney) - needs automation. All moot: none passed.

## Files
- Code: scripts/research_bots/round3/s2_setups/ (s2_engine.py minute-level fills, s2_data.py, s2_setups.py, s2_grid.py,
  run_s2.py, shuffle_s2.py). Tests: tests/test_r3_s2_engine.py, test_r3_s2_data.py, test_r3_s2_setups.py,
  test_r3_s2_grid.py (31 tests, incl. no-look-ahead and random-walk).
- Per idea: DECLARATION.md, RESULTS.md, report.json, grid_USATECHIDXUSD.parquet, grid_USA500IDXUSD.parquet,
  pick_trades.csv; shuffle/ for 17 and 18; shuffle_summary.json.
- Near-miss Pine (not for trading, not added to PA Lab): brooks_h2/candidate.pine.

Note on the shuffle: even the single BEST p2+p3 result among all versions on the real data (TTM 1.28, Brooks 1.52) is
no better than the best version on shuffled (structure-free) data (average 1.26 / 1.28). In other words, the good
out-of-sample versions one can find after the fact are what luck alone produces from a grid this size. Only 20
shuffles were run because the picks' own out-of-sample Sharpes were already at or below zero (p cannot be small).
Note for the lab assistant: running the whole tests/ folder in one pytest process gives collection/import errors in
other testers' new files (test_r3_s1_*, test_r3_d1_minute, test_r3_d2_ideas: module-name clashes such as `ind`,
`bars`); each passes when run on its own. The S2 files use unique module names (s2_*) and pass alone and together.
