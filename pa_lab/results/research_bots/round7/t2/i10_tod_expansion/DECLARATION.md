# Idea 10 - Time-of-day expansion bar (C-D8) - DECLARATION
Written 2026-12-22 BEFORE any data was read. Shared rules: ../COMMON_DECLARATION.md.

Reason: a bar far bigger than that half hour usually is shows a large order (or news) starting; split orders keep
pushing. Normalising by time of day removes the routine U-shape (open/close bars are always big).

## Rules
- Bars of 15 or 30 minutes from 09:30 on the regular-hours grid. For each slot s (bar position in the day),
  TR_s = median high-low range of slot s over the previous 40 grid days (prior days only).
- Expansion bar: a bar ENDING 10:30-14:30 (30m: bars 10:00-10:30 ... 14:00-14:30; 15m: bars 10:15-10:30 ...
  14:15-14:30) with range >= e x TR_s that closes in its top quarter (close >= low + 0.75 x range) -> long, or bottom
  quarter (close <= low + 0.25 x range) -> short.
- Entry at that bar's close in its direction; one trade a day (the first qualifying bar).
- Stop: the far end of the expansion bar (low for longs, high for shorts), resting (touch / gap).
- Exit: "close" = 16:00 close; or "2R" = resting target at entry +/- 2 x (entry - stop distance), traded through.
- Trend option: none / SMA50 = longs only if the prior 16:00 close > SMA50 of daily closes, shorts only if below.
- Grid (declared order): e {2.0, 2.5} x exit {close, 2R} x trend {none, SMA50} x bar {15m, 30m} = 16.
- Report-only (counted): the opening bar included (bars ending from 09:45/10:00), pick's other settings.
- Report: expansion trades on Fed-announcement and 08:30-release days are not separated (no event calendar is used
  by this tester; stated as a limitation).

## Pick, screen, pass bar
Robust p1 score at MAIN cost. Screen/pass bar as COMMON. Touch-fill variant for 2R picks.
