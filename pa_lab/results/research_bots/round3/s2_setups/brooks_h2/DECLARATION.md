# Idea 18 - Al Brooks High 2 / Low 2 second-entry pullback (declared 2026-12-15, before any market data was read)

Source: scout_social.md section 4 (Brooks Trading Course; books). Shared rules: ../COMMON_RULES.md.
Reason: in a trend, the first pullback attempt is often faded by counter-trend traders whose stops sit above the H1/L1;
the second failure (H2) traps them and the trend resumes (trend-following behaviour + trapped-trader stop flow).
Weak prior: no independent test exists; the "probabilities" are Brooks' estimates.

## Mechanical "leg" and trend definition (long; shorts are the mirror with lows / 20-bar lows / L1-L2)
- Swing high (SH): a bar whose high is the highest high of the last 20 bars (incl. itself) starts a new pullback
  watch: SH = its high, count = 0, armed = false, pullback low = +inf. Any later bar above SH does the same (reset).
- In a pullback, a bar with high <= prior bar's high sets armed = true (a leg down is under way).
- An "event" is a bar with high > prior bar's high while armed: count += 1, armed = false. Event 1 = High 1, event 2 =
  High 2. After the entry count is passed nothing more is traded until the next reset (no H3/wedge trades).
- Signal bar = a completed bar t that is armed (high_t <= high_{t-1}) with count = entry - 1. At its close a BUY STOP
  is placed at high_t + 1 tick (0.25) for the next bar only; if not filled it is cancelled (a new one may come from the
  next bar if it is again a signal bar). The fill IS the H1/H2 event.
- Trend filter at the signal bar: EMA20_t > EMA20_{t-5} (rising); `above` version also needs close_t > EMA20_t.
- `ematouch` on: some bar of the pullback (since SH) had low <= its EMA20 (the classic "pullback to the 20 EMA").
- `sigbar` strong: signal bar is a bull bar (close > open) closing in its upper half.
- Stops: signal-bar low - 1 tick; leg low = lowest low since the H1 event (H2) / since SH (H1) - 1 tick;
  k x ATR14 below the entry level.
- Targets include "swing": the SH price (prior swing high), Brooks' swing target.

## Grid (26,880 versions; dimension order as listed)
- tf: 15m, 30m, 1h, 2h   (source: 5m-1h; 2h neighbour)
- entry: H1 (first entry), H2 (second entry) - tests Brooks' core claim that second entries are better
- ematouch: off, on
- trend: rising EMA, rising EMA + close above
- sigbar: any, strong
- target: 1, 1.5, 2, 3, 4 R, none, swing (SH)
- stop: signal bar, leg low, 1, 1.5, 2 ATR
- break-even at 1R: off, on
- trailing 1R: off, on
- time stop: 5 bars, 15 bars, none (cap 100 bars)
Swing: may hold overnight. Expected ~50-150 trades a year on 30m-1h.
