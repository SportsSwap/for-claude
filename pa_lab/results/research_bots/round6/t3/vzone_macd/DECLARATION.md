# Idea 23 - Value-zone MACD turn (declared 2026-12-20, before any data; shared rules in ../COMMON_DECLARATION.md)

Source: scout_combos.md design 10 (the user liked rolling VWAP + MACD; here a pullback INTO value instead of a cross
above it). VOLUME IS A PROXY: Dukascopy CFD volume, not CME volume - labelled "Dukascopy volume proxy".

## Rules (1-hour bars), signal bars ending 10:00-16:00 NY
- Rolling VWAP over the last W sessions (W x 23 one-hour bars, all hours) with typical price (h+l+c)/3 weighted by
  bar volume; deviation = volume-weighted standard deviation of the typical price over the same bars.
- Long: prior daily close > daily SMA50; 1h close < VWAP; MACD(12,26,9) histogram turns up (h > h[1] and
  h[1] <= h[2]) while h < 0; bar volume >= v x its 20-bar average. Enter at that close.
- Exits: limit at VWAP + d x deviation of the SIGNAL bar (fixed, through-fill), a MACD line cross below its signal
  line (exit at that close), 15 bars, 10 sessions. Stop: k x ATR14 from the entry.
- Shorts (sides = both): mirror (prior daily close < SMA50, close > VWAP, histogram turns down while > 0, target
  VWAP - d x dev, exit on MACD cross above signal).
## Grid (32): v {1.0, 1.3} x d {0, 1} x k {1.5, 2.5} x sides {long, both} x W {3, 5}.
Hold: hours to ~2 days.
