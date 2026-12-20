# Idea 4 (SHORTLIST 4): dip reclaim buy-stop (confirmation entry placed before bed)

Declared 2026-12-20 by R6-T1a BEFORE any data was read for it. Shared rules: ../COMMON_RULES.md. Source: scout_combos C5.

## Rules
- Setup at the 16:00 close of day i (categorical): ibs = IBS < 0.2; low7 = the close is the lowest of 7 closes;
  either = ibs or low7. Optional VIX filter (vix = 1): implied vol close(i-1) >= 1.05 x SMA10 of its closes to i-1.
- Order: buy stop at close + b x ATR14, valid to the next 16:00 close; re-placed from a new setup close, else cancelled.
- Protective stop at fill: min(signal-day low, lows of the completed path bars after the signal close and before
  the fill bar) - 0.25 x ATR14, but never more than 3 x ATR14 below the fill.
- Exit (categorical): ma5 / pdh close exits; 1R / 1.5R = resting sell limit at fill + R x (fill - stop) (traded
  through). All with time cap 5 closes after the fill day.
## Versions (72)
b {0, 0.25, 0.5} x vix {0, 1} x exit {ma5, pdh, 1R, 1.5R} x setup {ibs, low7, either}.
Ordered: b, vix. Categorical: exit, setup. Judged on NQ (S&P runs the pick unchanged).
## Main version (gate): setup either, b = 0.25, vix 0, ma5.
## Extra report: setups that never filled - what buying them at the close would have earned (same exit).
