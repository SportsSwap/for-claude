# Bot B scoreboard: higher-timeframe levels (2026-12-14)

Result: **nothing passed. 10 ideas (97 versions) were tested and all 10 died at their first gate.** Ideas 1-4 and 6-8
died on the never-mined Yahoo daily data 1993-2012; ideas 9-11 (only testable on minutes) died on the minute data
p1 (Dec 2012 - Sep 2021) at real MNQ cost. Bot B read minute data only up to 30 Sep 2021 (p1); p2, p3 and the
holdout were never read by Bot B. No Pine script was written (nothing passed).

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

## Ideas 9-11: minute data p1 (Dec 2012 - Sep 2021), first screen = the robust pick's p1 Sharpe at MNQ cost >= 0.3

| # | Idea (folder) | Versions | Robust pick | Pick: trades, avg R gross, p1 Sharpe at MNQ cost (at 0.005%), dollars per year | Versions positive at MNQ cost | Fate |
|---|---|---|---|---|---|---|
| 9 | Overnight (18:00-07:59) range break/fade, orders at 08:00 (on_range) | 12 | break, stop 0.5 x range, out at close | 2053, +0.09R, 0.12 (0.46), +$548/yr | 1 of 12 | dead |
| 10 | First-hour range break/fade at 10:30, needs automation (ib_range) | 12 | break, stop 0.5 x range, target 1R | 2086, +0.04R, -0.12 (0.51), +$27/yr | 0 of 12 | dead |
| 11 | Weekend gap at the Sunday reopen, fade/follow (weekend_gap) | 16 | follow, gap >= 0.1 ATR, stop 0.5 ATR, out Monday 16:00 | 249, +0.07R, 0.23 (0.30), +$259/yr | 3 of 16 | dead |

The two breakouts (9, 10) earn a little before costs but real MNQ costs (1.12 points a round trip) take it all, as
happened with CE50. Fading the overnight or first-hour range loses even before costs.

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
- Simulator checks: 45 unit tests (tests/test_bot_b_levels.py, tests/test_bot_b_minute.py); random-walk runs show no
  edge (synthetic_daily.md pooled over 10 series, synthetic_daily_pdhl_break_week_nr.md, synthetic_minute.md);
  four Turtle Soup trades (daily) and two overnight-range trades (minutes, March 2019) checked by hand.
