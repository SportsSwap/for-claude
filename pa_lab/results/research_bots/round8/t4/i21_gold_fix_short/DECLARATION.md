# Idea 21 - Short gold before the London fixes (papers G6) - DECLARATION

Declared 2026-12-23 by R8-T4 BEFORE any market price data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
Sources: Caminschi & Heaney (JFM 2014) fix-window leakage, mostly downward 2004-2013; Aspris (weaker after the
20 Mar 2015 ICE auction). Cheap check (score 1).

## Rules (London time with real DST, gold days Mon-Fri with data, UK bank holidays = days without fix: skipped if
## the minutes around the window are missing)
- AM: short at price(10:00 London) (close of the 09:59 bar); cover at {10:30 = auction start (close of the 10:29
  bar), 10:35 = 5 minutes after (close of the 10:34 bar)}.
- PM: short at price(14:30); cover at {15:00 (close of the 14:59 bar), 15:05}.
- Windows {AM, PM, both (two trades a day)} x exit {start, +5 min} = 6 versions. No stop.
- Pick on p1 (robust over the two axes; windows ordered AM, both, PM). Report pre / post 20 Mar 2015 separately.
## Luck
Placebo clock windows: the same short at other half-hour starts of the London day (07:00 .. 16:00 starts, windows not
touching 10:00-10:35 or 14:30-15:05), every ordered pair (AM stand-in, PM stand-in) as one draw, all 6 versions per
draw, family-wise max. Bonferroni t; deflated Sharpe; MC; random walk.
## Hold, Sydney
30-35 minutes. AM window 21:00 Sydney (summer) / 19:00 (winter) by hand; PM 01:30 / 23:30 (automation in summer).
