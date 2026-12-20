# Idea 25 - Chew 50 EMA on 5-15 minutes with a day-type filter (declared 2026-12-20, before any data;
shared rules in ../COMMON_DECLARATION.md)

Source: the user's note (Chew "works better on smaller timeframes") + scout_social.md lessons (a day-type read
known BEFORE the session is the change outside testers keep finding useful). Intraday, both sides.

## Rules (bar size tf), signal bars ending 09:45-15:30 NY
- Chew A rule (round 3): at least 2 of the last 5 bars touched EMA50 (low <= EMA50 for longs, high >= EMA50 for
  shorts), engulfing bar in the trade direction (bullish: close > open, prior bar red, close >= prior open,
  open <= prior close, body > prior body), close beyond EMA50. Enter at the close.
- Day-type filter (from completed days / prior closes only): "none" (control); "busy" = prior RTH day range >
  its 20-day average; "stress" = VXN (VIX for S&P) prior close > its 10-day average; "nr4" = prior RTH day range is
  the smallest of the last 4 days (quiet day before -> expansion expected).
- Stop s x ATR14(tf) from the entry; target T x risk (through-fill); time cap 20 bars; flat at 16:00.
## Grid (72): daytype {none, busy, stress, nr4} x tf {5m, 10m, 15m} x T {1.5, 2, 3} x s {1.5, 2}.
Filter check: trades on the removed days reported. Hold: minutes to hours (same day).
