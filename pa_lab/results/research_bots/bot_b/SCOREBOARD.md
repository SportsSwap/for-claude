# Bot B scoreboard: higher-timeframe levels (2026-12-14)

Result: **nothing passed. 7 ideas (57 versions) were tested and all 7 died at the first gate, the never-mined
Yahoo daily data 1993-2012.** No idea reached the minute data, so Bot B read no Dukascopy minutes and the
2013-2026 minute data stays unused for these rules. No Pine script was written (nothing passed).

Gate (declared before the data, COMMON_RULES.md): the declared MAIN version must make money at 0.02% a round trip
on QQQ 1999-2012 AND on SPY 1993-2012, and at least half the versions must make money on QQQ. Fills: "path" mode
(addendum written after the random-walk check and before any real data; the fully pessimistic numbers are in each
daily_screen.md too; they would not save any idea: every main version that fails under "path" also fails under them).

| # | Idea (folder) | Versions | Main version: QQQ 1999-2012 | Main version: SPY 1993-2012 | Versions positive (QQQ / SPY) | Fate |
|---|---|---|---|---|---|---|
| 1 | Turtle Soup Plus One, failed 20-day break (turtle_soup) | 12 | 97 trades, -0.39R avg, -33.6%, Sharpe -0.44 | 148 trades, -0.08R, -17.4%, Sharpe -0.27 | 0 / 1 of 12 | dead |
| 2 | NR7 / inside-day OCO bracket (nr7_bracket) | 12 | 529 trades, -0.08R, -21.2%, Sharpe -0.17 | 777 trades, -0.04R, -14.6%, Sharpe -0.14 | 6 / 5 of 12 | dead |
| 3 | Oops, gap beyond yesterday's extreme reclaimed (oops) | 8 | 765 trades, +0.01R, +62.0%, Sharpe 0.34 | 1231 trades, -0.03R, -89.8%, Sharpe -0.55 | 4 / 0 of 8 | dead (loses on SPY) |
| 4 | Fade yesterday's high/low with limits (pdhl_fade) | 8 | 2974 trades, -0.22R, -831%, Sharpe -4.48 | 4123 trades, -0.20R, -579%, Sharpe -3.70 | 1 / 0 of 8 | dead |
| 6 | Lab's Daily FVG, reference (fvg_reference) | 1 | 369 trades, +0.04R, -0.3%, Sharpe -0.00 | 550 trades, -0.11R, -44.3%, Sharpe -0.32 | 0 / 0 of 1 | dead |
| 7 | Break of yesterday's high/low, stop orders (pdhl_break; data-inspired, flagged) | 8 | 3106 trades, -0.05R, -222%, Sharpe -0.75 | 4445 trades, -0.05R, -182%, Sharpe -0.67 | 0 / 0 of 8 | dead |
| 8 | Narrow week, bracket for the next week (week_nr) | 8 | 186 trades, +0.05R, -21.5%, Sharpe -0.13 | 260 trades, -0.04R, -52.6%, Sharpe -0.37 | 4 / 0 of 8 | dead |

Not run (reasons in IDEAS.md): 5 round numbers (contested for indices; limit fades already lost), 52-week-high
anchoring (market timing, already covered by the lab's trend-timing rounds), options-expiry pinning (too few trades
for the 30-per-period rule), overnight drift (lab round 2; the authors report it vanished 2021-25), gap fade to
yesterday's close (lab round 1, F10).

## Notes
- Even at the cheaper 0.005% cost the verdicts do not change: only Oops on QQQ (Sharpe 0.40) and the FVG on QQQ
  (0.03) are positive, and both lose on SPY.
- The Daily FVG made nothing on QQQ 1999-2012 and lost on SPY 1993-2012, so its strong 2024-26 looks like the odd
  period, not its weak 2013-21.
- Both fading and breaking yesterday's high/low lose before costs, so on these markets yesterday's extremes have not
  been a level that pays either way.
- Simulator checks: 39 unit tests (tests/test_bot_b_levels.py); random-walk runs pooled over 10 series show no edge
  (synthetic_daily.md, synthetic_daily_pdhl_break_week_nr.md); four Turtle Soup trades checked by hand against raw prices.
