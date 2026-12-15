# Idea 13b: Trader DNA sister - CCI +/-100 cross on a 10/30 EMA pullback (declared 2026-12-15, before any data)

Source: Trader's Second Brain coding (traderssecondbrain.com/strategies/cci-100-pullback-10-30-ema, read 2026-12-15:
15m, trend = 10 EMA beyond the 30 EMA, a candle dips into the 10 EMA and closes back beyond it, longs when CCI goes
below -100 and rises back above it (shorts: crosses back below +100), stop beyond the last swing, 2R; CCI length not
stated). Shared rules: ../COMMON_DECLARATION.md (all apply).

## Rule (long; short mirror with CCI crossing back below +100)
- CCI(20) (TradingView default length; the source does not give one) on typical price (h+l+c)/3 with mean deviation.
- Signal bar i: EMA10[i] > EMA30[i]; CCI[i-1] < -100 and CCI[i] >= -100; close[i] > EMA10[i]; dip into the 10 EMA
  (low <= EMA10) on bar i (A on) or on any of bars i-2..i (A off).
- Entry at the close of bar i. Time stop N = 10 bars. HTF bias off/on as in common (the source has no HTF filter).
- Versions: 17,280.
