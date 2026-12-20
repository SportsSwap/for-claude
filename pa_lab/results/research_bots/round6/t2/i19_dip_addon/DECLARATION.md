# Idea 19 - Dip + morning add-on (declared 2026-12-20, before reading data)

Source: scout_combos 7 (IBS dip + noise-area / Chew confirmation add-on). Common rules: ../COMMON_DECLARATION.md.

## Leg 1 (the round-3 IBS rule, unchanged)
IBS = (close - low) / (high - low) of the 09:30-16:00 session < 0.2 -> buy 1 at the 16:00 close. Exit at the close
of the first day whose close > SMA5 of closes (incl. that day), or at the close of the 15th day; stop 6 x ATR14
below the entry (resting, touch; overnight gap -> that open). One leg-1 position at a time.

## Leg 2 (the add-on; one per leg-1 position)
- Only on the first A sessions after the leg-1 entry while leg 1 is still open.
- Trigger TR: NB(m) = at a :00/:30 check 10:00-15:00, close > the upper noise band (VM m, L 20) AND > session VWAP
  -> buy 1 more at that close; CH = at the close of a 15-minute bar (aligned 09:30) from 10:00 to 15:00: bullish
  engulfing (green bar, prior 15m bar red, close >= prior open, open <= prior close) and close > EMA50 of 15-minute
  closes -> buy 1 more.
- Leg-2 exit L: L1 = exit at a :00/:30 check whose close is below max(VWAP, upper band) (CH: below VWAP), else at
  16:00 (day trade); L2 = exit at a :00/:30 check below VWAP during the entry session; if it survives to 16:00 it
  is held and leaves with leg 1 (leg 1's exit and stop).
- Grid (12 versions), order: A {1, 2} x L {L1, L2} x TR {NB 1.0, NB 1.5, CH}.

## Picking and checks
Pick on leg-2 trades alone (p1 Sharpe at MAIN cost); leg 1 alone and the combination are reported. Control: the
leg-2 rules on every day with NO leg-1 position (does the dip context add anything?), plus a placebo: random
non-dip days with the same count per year. Hold: leg 1 1-15 days, leg 2 hours (L1) or days (L2). Leg 1 can be
placed at the close; leg 2 needs automation.
