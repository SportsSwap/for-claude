# Idea 12 - Asian 3-hour range breakout, resting OCO stops, flat at the NY close (S-4, Rene Balke / TSB) - DECLARATION
Written 2026-12-22 BEFORE any data was read. Shared rules: ../COMMON_DECLARATION.md (extended grid).

Reason (weak, stated honestly): an early-Asia range on gold broke into a trend that ran into London/NY (TSB: 50 of 51
variants positive on gold, platinum lost). On NQ the overnight is thin; London/NY flows may extend a break of the
quiet Asian range. Never tested on NQ in this lab (the lab's overnight-range break at 09:30 used the whole night).

## Rules (trading day D = 18:00 New York the evening before, to 16:00 on D)
- Range window (grid): "tokyo" 20:05-23:04 (the evening before D; 36 five-minute candles); "asia" 18:00-01:59;
  "prelondon" 02:30-02:59 (on D). Range = high/low of the window's minutes (>= 80% present, else no trade).
- After the window ends, until the exit time: buy stop at range high, sell stop at range low.
  Entry "touch": stop orders fill on a touch (gap = the minute's open). Entry "close5": first 5-minute candle
  (aligned to the window clock, e.g. 23:05-23:09) CLOSING beyond the level; enter at that candle's close.
  At most one buy and one sell a day, one position at a time (after an exit, the other side's order is live from the
  next minute).
- Stop (grid): "far" = the other side of the range; "a05" / "a10" = 0.5 / 1.0 x ATR14 (daily 09:30-16:00 sessions,
  completed days) from the entry. Skip rule for the ATR stops (gold rule): no trade that day when the range width is
  already larger than the stop distance.
- Target (grid): none, 2R, 3R (resting, through-fill).
- Exit time (grid): "16:00" close of the regular session; "11:30" close of the 11:29 minute.
- Grid (declared order): window {tokyo, asia, prelondon} x entry {touch, close5} x stop {far, a05, a10} x
  target {none, 2R, 3R} x exit {16:00, 11:30} = 108.

## Pick, screen, pass bar
Robust p1 score at MAIN cost over the 108 versions. Screen/pass bar as COMMON. Touch-fill variant for target picks.
Note: Dukascopy overnight CFD quotes may differ from Globex MNQ overnight trading (spread, thin hours).
