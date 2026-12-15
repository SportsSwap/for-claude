# Idea 17 - John Carter TTM Squeeze, swing (declared 2026-12-15, before any market data was read)

Source: scout_social.md section 8 (Carter, *Mastering the Trade*; LazyBear's TradingView code as the standard).
Shared rules (data, fills, costs, pick, luck tests, pass bar): ../COMMON_RULES.md.
Who loses to us (the reason to expect anything): after quiet compression, volatility expands and late
breakout-followers / stop-runs push price in the direction momentum already points (volatility clustering +
short-term trend persistence). Weak prior: no rigorous independent test exists.

## Exact rules (signal timeframe bars, completed bars only)
- Bollinger: SMA20(close) +/- 2 x population st.dev20(close). Keltner: SMA20(close) +/- 1.5 x SMA20(true range).
- Squeeze ON at bar t: BB lower > KC lower AND BB upper < KC upper.
- Momentum val = linear-regression value (last point of a 20-bar least-squares line) of
  close - ((highest high20 + lowest low20)/2 + SMA20(close))/2.
- Fire at bar t: squeeze ON at t-1, OFF at t, and ON for at least `minsq` bars in a row ending t-1.
- Long if val_t > 0, short if val_t < 0 (with `rising` on: also val_t > val_{t-1} for longs, < for shorts).
- `daily` filter on: the momentum val of the last COMPLETED session-day bar (daily bars 18:00-18:00) has the same sign.
- Entry: market at the fire bar's close.
- Structure stop: beyond the squeeze range = lowest low (long) / highest high (short) of the squeeze-on run and the
  fire bar, one tick (0.25) beyond. ATR stops: k x ATR14 (Wilder) at the fire bar from the entry.
- Carter exit (when on): close the trade at the close of the second bar in a row of fading momentum
  (long: val_t < val_{t-1} < val_{t-2}; short mirrored).

## Grid (27,648 versions; dimension order for neighbours as listed)
- tf: 30m, 1h, 2h, 4h  (1h and 4h are the source; 30m and 2h are neighbours)
- minsq: 1, 3, 6 bars
- rising: off, on
- daily: off, on
- target: 1, 1.5, 2, 3, 4 R, none
- stop: structure, 1, 1.5, 2 ATR
- break-even at 1R: off, on
- trailing 1R: off, on
- time stop: 5 bars, 15 bars, none (cap 100 bars)
- Carter fade exit: off, on
Filters (rising, daily) get removed-trade reports for the pick. Expected frequency: 1h ~40-80 fires/yr, 4h ~15-25.
