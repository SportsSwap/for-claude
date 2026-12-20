# Idea 21 - Trend-day pullback (declared 2026-12-20, before any data; shared rules in ../COMMON_DECLARATION.md)

Source: scout_social.md card 11 (IRB / 50-EMA touch only after the open has declared a trend day; Brooks "trend
from the open"; outside tests: opening moves pay on wide-range days). Combines two lab near-misses (IRB, Chew)
with a day-type read known BEFORE the trade. Intraday only.

## Day direction, fixed at 10:30 NY (from the 5-minute bars 09:30-10:30)
- TWAP = mean of the typical price (h+l+c)/3 of the 5-minute bars 09:30-10:30 (no real volume - TWAP, not VWAP).
- "OR" definition: up day if the 10:30 close > the 09:30-09:45 high AND > TWAP; down day if < the 09:30-09:45 low
  AND < TWAP; else no trade that day.
- "noise" definition: move = 10:30 close / 09:30 open - 1. Up day if move > 0, |move| > the mean |move| of the
  prior 14 sessions (same clock times) AND close > TWAP; down day mirrors; else no trade.
## Pullback trigger (bar size tf), only in the day's direction, setup bars ending after 10:30 and by 14:30
- "irb": Hoffman IRB with the round-3 A rule (EMA20 slope >= 0.5 ATR14 over 5 bars, wick >= 0.45 x range); stop
  entry 1 tick beyond the bar, live 3 bars, cancel on a break of its other extreme.
- "chew": Chew A rule - at least 2 of the last 5 bars touched EMA50 (low <= EMA50 for longs), bullish engulfing
  (close > open, prior bar red, close >= prior open, open <= prior close, body > prior body), close > EMA50;
  enter at the close. Shorts mirror.
## Exits: stop {2 x ATR14 from the fill; structure = setup-bar low - 1 tick (irb) / lowest low of the last 5 bars
- 1 tick (chew)}; exit {target 1R; target 2R; no target with EMA20 trail}; flat at 16:00.
## Grid (48): daydef {OR, noise} x trigger {irb, chew} x tf {5m, 15m} x stop {2ATR, structure} x exit {1R, 2R, trail}.
Filter check: the same triggers on NON-trend days (and against the day direction) are reported as removed trades.
Hold: minutes to hours (same day).
