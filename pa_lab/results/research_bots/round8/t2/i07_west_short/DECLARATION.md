# Idea 7 - Short gold's Western session after an Asian run-up (P-G1) - DECLARATION
Written 2026-12-24 before any gold price data was read. Shared rules: ../COMMON_DECLARATION.md.
Source: scout_papers.md G1 ("New York sells what Asia bought"; Blose & Gondhalekar 2014/2018, CBS 2019, the AM-fix ->
PM-fix series). Mirror of idea 6's conditional leg.

## Rules (gold, New York times)
- Day d = a COMEX weekday with a previous COMEX day (Monday's previous day = Friday). S = previous COMEX settle
  (13:29 bar close of the previous COMEX day). ATR = ATR14 of completed gold days before d.
- Entry (short, market at the bar close): E1 = the 08:20 bar close (first COMEX minute closed); E2 = the 03:00 bar
  close (London open). Run-up R = (close of the bar just before the entry bar - S) / ATR (E1: the 08:19 bar close;
  E2: the 02:59 bar close).
- Gate r: r = 0 means NO gate (short every day: the plain Western-hours drift); r = 0.5 or 1.0 means R >= r.
- Exit: X1 = 13:29 bar close (settle); X2 = 16:59 bar close (flat before the daily break); X3 = buy-back LIMIT at S
  (the run-up fully undone; strict = traded one tick through), else X1. If the entry price is already at or below S
  (possible only with r = 0), X3 = X1.
- Stop: none, or entry + 1.0 x ATR (wide, the lab's "no tight stops on reversion" lesson).
- Grid: r {0, 0.5, 1.0} x entry {E1, E2} x exit {X1, X2, X3} x stop {none, 1 ATR} = 36 versions.
- Mirror (long the Western session; r = 0 every day, r = 0.5 / 1.0 after an Asian DROP R <= -r) x entry {E1, E2},
  exit X1, no stop = 6 rows: reported and counted, never picked (the r = 0 mirror is the "long in Western hours" view).
- Skip a day by the thin-data rule (window from the previous settle to the exit < 80% real, the 17:00-18:00 break
  excluded from that count).

## Pick, reports, luck
- Robust p1 pick over the 36 (neighbours on r, entry, exit, stop). Report the r = 0 rows by YEAR (does the plain
  Western-hours fall exist 2013-2025?); Mondays vs other days; US-data days (an 08:30 NFP/CPI release inside the trade)
  vs not; 2019-2025 gold bull years apart; buys vs sells is all sells here (the mirror gives the long side).
- Luck null: gated rows (r > 0) = day-shift placebo of the gate (1,000 draws, family-wise over the 24 gated rows);
  r = 0 rows = placebo clock windows (25 shifts, family-wise over the 12 r = 0 rows). Bonferroni = 36 + 6.
- First screen, pass bar: common declaration.

## Placing it from Sydney
E2 = 03:00 NY = 19:00 Sydney (summer) / 17:00 (winter): by hand, with a resting buy-back limit (X3) and the wide stop
as a bracket; the 13:29 time exit (05:29 / 03:29 Sydney) needs a broker time exit or an alert. E1 (08:20 NY = 00:20 /
22:20 Sydney) is by hand in winter only.
