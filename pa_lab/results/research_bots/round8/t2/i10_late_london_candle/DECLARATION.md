# Idea 10 - Krueger late-London 15-minute reference candle, first break only (S-6) - DECLARATION
Written 2026-12-24 before any gold price data was read. Shared rules: ../COMMON_DECLARATION.md.
Source: scout_social.md card 6 (Krueger Algorithms "Reference candles on FX and gold": gold 05:00-07:00 NY cell
+0.26 R net on their older chain, which also booked positive R on a random market; on their corrected chain no
breakout beat a random market). The random-walk baseline is the key check here.

## Rules (gold minutes, New York times)
- Reference candle: one 15-minute candle starting at C in {05:00, 05:45, 06:30} NY (minute bars C .. C+14).
- After it closes: buy stop at its high and sell stop at its low (OCO), first break of the day only (one trade),
  no entry later than 3 hours after the candle close. Skip the day if the candle's high equals its low.
- Stop: the other side of the candle (R = candle range, plus any gap at the fill).
- Exit: T1 = Krueger's trail: once price has reached entry + 0.5R the stop moves to break-even; the stop then trails
  at entry + floor((best - entry) / 0.5R) x 0.5R - 1.0R (only up for a long, mirrored for a short; best = the best
  high / low of completed bars; a new stop applies from the next bar), and anything still open is closed at midnight
  New York (price at 00:00 NY). T2 = no trail, exit at 16:00 NY (price at). T3 = target at 2R (strict: traded
  through), else exit at 16:00 NY.
- Grid: C 3 x exit 3 = 9 versions.

## Pick, reports, luck
- Robust p1 pick over the 9 (neighbours on C and exit). Report R per trade (Krueger's unit) and $ per trade; buys vs
  sells; per year; how much of R the cost eats (candle size vs 0.324 points).
- RANDOM WALK (mandatory): all 9 versions on 40 random-walk seeds (lab_checks.random_walk_bars, 24h, gold-like
  volatility, 260 days each): the mean R per trade before costs must be ~0 (|t| < 2 over the pooled trades), and the
  table is reported next to the real result.
- Control, reported only: the pick's fill times and exits with a random side (20 seeds).
- Luck null: slot shuffle, 200 draws, family-wise over the 9. Bonferroni: 9 versions, and also 270 (9 x the 30 cells
  Krueger scanned before reporting this one).
- First screen, pass bar: common declaration.

## Placing it from Sydney
The candle closes 05:15-06:45 NY = 21:15-22:45 Sydney (summer) / 19:15-20:45 (winter): the OCO is set by hand in the
evening with its stop. T2/T3 exit at 16:00 NY = 08:00 Sydney (summer, by hand) / 06:00 (winter, time exit). The
trailing version T1 needs automation.
