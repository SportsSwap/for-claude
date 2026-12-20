# Idea 22 - EMA 34/55/200 ribbon pullback (declared 2026-12-20, before any data; shared rules in ../COMMON_DECLARATION.md)

Source: scout_combos.md design 9 (the user saw potential in EMA 34/55/200 on 1h; + Chew "touch then strong
candle" + close location + wide ATR stop + daily trend). Not the round-4 EMA cross.

## Rules (1-hour main; 30m as a grid axis), signal bars ending 10:00-16:00 NY (bars end on the hour / half hour)
- Long trend: EMA34 > EMA55 > EMA200, EMA55 > EMA55[5 bars], and the prior daily close > daily SMA50.
- Trigger: low <= EMA34 AND close > EMA55 AND close location (C-L)/(H-L) >= q. Enter at the trigger close.
  Re-arm: after a trigger, no new trigger until a bar's low is fully above EMA34 again.
- Stop: min(trigger low, EMA55) - j x ATR14. Exits: target R x risk (through-fill; "none" = no target), a bar close
  below EMA55 (exit at that close), 20 bars, 10 sessions.
- Shorts (sides = both only): mirror (EMA34 < EMA55 < EMA200, EMA55 falling, prior daily close < SMA50,
  high >= EMA34, close < EMA55, close location <= 1 - q; stop max(high, EMA55) + j ATR; exit on a close above EMA55).
## Grid (64): q {0.6, 0.7} x j {0.5, 1.0} x R {1.5, 2, 3, none} x sides {long, both} x tf {60m, 30m}.
Hold: hours to ~3 days. Luck family counts Chew-like ideas together (all six R6-T3 ideas).
