# Idea 8 - First-hour width switch (C-D3) + narrow first-hour breakout (P-D7) - DECLARATION
Written 2026-12-22 BEFORE any data was read. Shared rules: ../COMMON_DECLARATION.md. Merged card: both sub-grids are
versions of ONE idea and all count for the luck test.

Reason: a first hour much wider than usual = information arrived / dealers short gamma -> follow the break; a much
narrower one = balance day where edges hold -> fade stretched pokes (the risky half; reported separately). P-D7:
compression inside the day (first hour vs daily ATR) followed by range extension (Crabel, Dalton).

## Common
FH high/low/width = 09:30-10:29 (bars 0-59). One trade a day. Flat at the 16:00 close (bar 389). Tick 0.25.

## Sub-grid A: C-D3 width switch (16 versions)
- W = FH width / mean FH width of the previous 20 grid days.
- Wide day (W >= w_hi): from 10:30 (bar 60) to 15:30 (bar 359 last minute an entry may trigger) an OCO pair:
  buy stop FH high + 1 tick, sell stop FH low - 1 tick (first triggered wins; the other is cancelled).
  Protective stop at the FH midpoint. Exit: "close" = 16:00 close; or "1FH" = resting target entry +/- 1.0 x FH
  width (traded through), else 16:00.
- Narrow day (W <= w_lo), only when narrow arm = on: from 10:30 to 15:30, OCO limits: sell limit FH high + 0.25 x FH,
  buy limit FH low - 0.25 x FH (through-fill). Stop 0.75 x FH beyond the entry; target the FH midpoint (through);
  else 16:00.
- Medium days: no trade.
- Grid (declared order): w_hi {1.3, 1.6} x wide exit {close, 1FH} x w_lo {0.6, 0.75} x narrow arm {on, off} = 16
  (arm off makes w_lo irrelevant: those pairs are identical runs, still counted).
- Control (1 version, reported, counted): the wide-day break rule on EVERY day (Bot B all-days break), exit close.
- Removed-trades report: what the wide-day break rule (pick's exit) did on medium and narrow days.
- Wide and narrow halves of the pick reported separately.

## Sub-grid B: P-D7 narrow first-hour breakout (8 versions)
- Condition: FH width <= c x ATR14 (daily 09:30-16:00 sessions, Wilder, completed days only), c {0.25, 0.35}.
- 10:30-14:30 (bars 60-299): OCO buy stop FH high + 1 tick / sell stop FH low - 1 tick (first touch).
- Stop: {opposite FH side ("opp"), FH midpoint ("mid")}. Target: {none, 1 x FH width (through)}. Out 16:00.
- Grid (declared order): c {0.25, 0.35} x stop {opp, mid} x target {none, 1FH} = 8.
- Removed-trades report: the same break rule on days with FH > c x ATR14.

## Pick, screen, pass bar
Pick each sub-grid by the robust p1 score at MAIN cost (lab_checks.robust over the declared dimensions); the idea's
pick is the sub-grid pick with the higher robust score. Screen/pass bar as COMMON. Touch-fill variant for any pick
with a target or limit. Same versions on ES (MES) reported.
