# Idea 20 - Compass IRB (declared 2026-12-20, before any data; shared rules in ../COMMON_DECLARATION.md)

Source: round-6 scout_combos.md design 8 (Hoffman IRB 30m, the user: "good to use" + the daily 1/3/12-month trend
score used only as a compass). Not a copy: round 3 used a 2-hour EMA10/30 bias instead.

## Rules (30-minute bars main)
- IRB long bar: range > 0, high - max(open, close) >= 0.45 x range, and EMA20 - EMA20[5 bars ago] >= 0.5 x ATR14
  (round-3 "A on"). Short IRB mirrors (min(open, close) - low >= 0.45 x range, EMA20 falling by >= 0.5 ATR).
- Setup bars end 10:00-15:00 NY. Buy stop 1 tick above the setup high (sell stop 1 tick below the low), live 3 bars,
  cancelled if price breaks the other extreme by a tick first; fills only 09:30-16:00.
- Compass from completed daily closes: score = mean(sign(21-day return), sign(63-day), sign(252-day)).
  Longs only if score >= c. Shorts (when on) only if score <= -c, and in "on with VXN" also VXN prior close >=
  its 10-day average.
- Stop: s x ATR14(30m) from the fill. Exit: target T x risk (through-fill) and/or trail (stop moved to EMA20 -/+ 1
  tick at each 30m close), out after 10 sessions.

## Grid (72): c {1/3, 1} x shorts {off, on with VXN, on without VXN} x T {1, 1.5, 2} R x trail {EMA20, none}
x s {1.5, 2}. Order of axes as listed (for the neighbour score).
Extra, reported only (not re-picked): the 30m pick's settings on 15m and 60m bars (2 versions).
Hold: hours to ~2 days. Luck family: all six R6-T3 ideas.
