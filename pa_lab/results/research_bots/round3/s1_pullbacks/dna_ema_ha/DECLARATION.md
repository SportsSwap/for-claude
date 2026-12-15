# Idea 13: Trader DNA 10/30 EMA pullback with Heikin-Ashi trigger and higher-timeframe trend (declared 2026-12-15,
# before any market data was read)

Sources: scout_social.md section 6; Trader's Second Brain coding (traderssecondbrain.com/strategies/ema-heiken-ashi-
pullback-trend, read 2026-12-15: 15m chart, 1h 10 EMA > 30 EMA, chart 10 EMA > 30 EMA, a candle dips into the 10 EMA
and closes back beyond it, first Heikin-Ashi candle of the trend colour, stop below the last swing low, 2R target,
invalid if the 10 EMA crosses back). Shared rules: ../COMMON_DECLARATION.md (all apply).

Why it might work: intraday/swing trend persistence on the Nasdaq (the lab's Supertrend 15m survivor); pullbacks
inside an agreed two-timeframe trend are where short-term mean-reversion sellers supply liquidity to trend buyers.

## Rule (long; short mirror)
- Heikin-Ashi on the trading bar size: haC = (o+h+l+c)/4, haO[i] = (haO[i-1]+haC[i-1])/2 (started at (o+c)/2),
  bullish if haC > haO. HA is used ONLY as a trigger; all fills are at real prices.
- Signal bar i: EMA10[i] > EMA30[i]; HA bullish at i and HA not bullish at i-1 (a new HA candle of the trend colour);
  close[i] > EMA10[i]; and a dip into the 10 EMA: low <= EMA10 on bar i (A on) or on any of bars i-2..i (A off).
- Entry: at the close of bar i (close entry).
- HTF bias is the source's own rule ("on" = source); "off" is tested as a version as declared in common.
- Invalidation "10 EMA crosses back" is covered by the trend condition at the signal; open trades exit only by the
  exit grid (not by the cross).
- Vague part A: off = dip within the last 3 bars; on = dip on the trigger bar itself.
- Time stop N = 10 bars. Source's exit = swing stop + 2R target (in the grid).
- Versions: 17,280.
