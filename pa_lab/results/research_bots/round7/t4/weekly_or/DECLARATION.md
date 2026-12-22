# Idea 24 - Weekly Opening Range, trend side only (SHORTLIST 24, scout_designs.md C-S4) - DECLARATION

Declared 2026-12-22 by R7-T4 before any market data was read. Family rules: ../COMMON_RULES.md.

## Reason (who pays us)
Monday's session sets where the week's buyers and sellers meet; a break beyond it later in the week pulls in
weekly-option hedgers and trend funds acting on weekly levels. Only the break in the direction of the 1/3/12-month
trend score (the "compass" of the round-6 Compass IRB) is taken, to sit out most counter-trend false breaks.

## Rules
- "Monday" = the first session of the calendar week (Tuesday after a Monday holiday). Its regular-hours high H, low
  L, range = H - L, midpoint M = (H + L) / 2, ATR14 at its close.
- Compass at Monday's close = mean of sign(return over 21, 63 and 252 sessions). > 0: trend side = long; < 0: short.
- Orders placed after Monday's close, live from Monday's evening session to the week's last session close (later
  sessions of the same week only; not over the next weekend):
  long: buy stop at H + 0.1 x ATR14; short: sell stop at L - 0.1 x ATR14.
- Stop (grid): M1 = Monday midpoint; M2 = Monday's other extreme (L for longs, H for shorts).
- Exit (grid): FRI = the week's last 15:59 close; or a resting target at entry level +/- m x range, m in {1.0, 1.5,
  2.0} (out at the week's last close if not reached). Entry level = the stop-order price (also when the fill gaps).
- Sides (grid): TREND = trend side only; BOTH = both stops as a one-cancels-other bracket (control). In BOTH, if one
  1-minute bar reaches both levels, the long is taken (rare; reported).
- One trade per week; after a stop-out or target no new order that week.

## Grid (16 versions)
stop {M1, M2} x exit {1.0, 1.5, 2.0 x range, FRI} x sides {TREND, BOTH}.
Ordered: exit (1.0 < 1.5 < 2.0 < FRI). Categorical: stop, sides.
The pick is made among the TREND versions only (BOTH rows are the control; all 16 count as trials).
Main version (gate rule): M1, 1.5 x range, TREND. Judged on NQ (enough trades); ES runs the pick unchanged.
Report the counter-trend breaks the TREND rule skips (from BOTH): count and $ in p1 and p2+p3.
Luck (c): the weekly trade direction is shifted by k weeks (orders stay on real Mondays) - see ../COMMON_RULES.md.

## Expected
30-40 fills a year; hold 1-4 days. Fully placeable from Sydney: the order goes in Tuesday 08:00 Sydney (summer) /
06:00 (winter) and rests all week. How it could fail: weekly levels may be no better than daily ones (which lost
both ways); the compass part may simply be "long the market in up-trends".

## Pass bar
../COMMON_RULES.md "Holds up".
