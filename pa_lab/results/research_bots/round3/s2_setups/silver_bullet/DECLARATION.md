# Idea 19 - ICT Silver Bullet, JadeCap version (declared 2026-12-15, before any market data was read)

Source: scout_social.md section 10 (JadeCap / TSB coding; the "25,000-version" study: only the liquidity sweep added
edge; the hour was not special). Shared rules: ../COMMON_RULES.md. Day trade: flat by 16:00 New York.
Reason claimed: a sweep of a known high/low runs the resting stops (liquidity), large players fill against them and
price reverses; the gap (FVG) marks the displacement. Prior evidence is split (TSB +, most other versions -).

## Exact rules
- Bars of `bar` minutes aligned to the New York clock. FVG at candle 3: bullish if low3 > high1 (gap high1..low3),
  bearish if high3 < low1. All three candles inside the window (candle 1 opens at/after the window start, candle 3
  closes by the window end); the three bars must be consecutive with no missing bar.
- Window: AM 10:00-11:00 (JadeCap), PM 14:00-15:00 (the other Silver Bullet hour).
- Min gap: gap size >= `mingap` x price.
- Liquidity pools (sweep = a minute trading beyond the level after the pool is complete, up to candle 3's close):
  PDH/PDL = prior session day's 09:30-16:00 high/low (sweep counted from 00:00 NY); overnight = 18:00-09:30 high/low
  (sweep from 09:30); London = 02:00-05:00 high/low (sweep from 05:00); any = any of Asia (20:00-00:00, sweep from
  00:00), London, PDH/PDL. A low swept allows longs (bullish gap); a high swept allows shorts. `none` = no sweep needed.
- Trade the FIRST FVG in the window whose direction is allowed at its completion; one setup a day.
- Entry: LIMIT at the gap's near edge (bullish: low3; bearish: high3) or at its middle (CE 50%), live from the minute
  after candle 3 until the window end; fills only if traded through (touch variant reported).
- Stops: candle-1 = beyond candle 1's low (long) / high (short) by 1 tick; sweep extreme = beyond the lowest low
  (long) / highest high (short) since 00:00 NY up to candle 3, 1 tick; k x ATR14 of the `bar` bars at candle 3.
- Flat at 16:00 (the 15:59 minute's close).

## Grid (28,800 versions; dimension order as listed)
- bar: 1m, 3m, 5m
- sweep: none, PDH/PDL, overnight, London, any   (with vs without the sweep is the key comparison)
- mingap: 0, 0.02% of price
- entry: near edge, CE 50%
- window: AM 10-11, PM 14-15
- target: 1, 1.5, 2, 3, 4 R, none (16:00)
- stop: candle 1, sweep extreme, 1, 1.5, 2 ATR
- break-even at 1R: off, on
- trailing 1R: off, on
- time stop: 60 minutes, none (16:00)
Expected ~150-250 setups a year. Luck test uses the time-of-day slot shuffle (strategy_search round 7 style).
