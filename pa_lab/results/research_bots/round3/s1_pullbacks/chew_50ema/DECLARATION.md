# Idea 14: Ezekiel Chew 50 EMA pullback with engulfing candle (declared 2026-12-15, before any market data was read)

Sources: scout_social.md section 7; Trader's Second Brain coding (traderssecondbrain.com/strategies/50-ema-pullback-
engulfing, read 2026-12-15: 1h, close above the 50 EMA, a touch of the 50 EMA in the last 2 candles, a candle whose
body engulfs the previous opposite body, entry at its close, stop beyond the last swing, 2R, held overnight).
Shared rules: ../COMMON_DECLARATION.md (all apply).

Why it might work: the 50 EMA is a widely watched level; a test of it followed by a strong engulfing bar marks
buyers absorbing the pullback (the source's claim; the scout found it weak: PF 1.18 on 107 NQ trades).

## Rule (long; short mirror)
- Signal bar i: close[i] > open[i] and close[i-1] < open[i-1] (opposite colours); body engulfing: close[i] >= open[i-1]
  and open[i] <= close[i-1], and body[i] > body[i-1]; close[i] > EMA50[i].
- Touches (low <= EMA50 of that bar): A off = at least 1 touch on bars i-1..i (TSB's coding); A on = at least 2
  touching bars among i-4..i (the video's "two touches").
- Entry at the close of bar i. Time stop N = 20 bars. Source exit = swing stop + 2R (in the grid).
- Versions: 17,280.
