# Idea 15 - Noise fade on "long-gamma" days (declared 2026-12-20, before reading data)

Source: the mirror of the noise area (Zarattini et al. RSI(5) beta; Adams et al. dealer gamma); scout_papers P9.
Common rules: ../COMMON_DECLARATION.md.

## Rules
- Regime (prior close only): RSI(5) daily > R AND VXN prior close < its Q-quantile of the last 252 closes.
- Bands: noise area VM 1.0, L 14 (source). Checks at :00/:30 from 10:00 to the window end W.
- Signal: close above the upper band -> SELL at that close; below the lower band -> BUY. One trade a day (the first).
- Target T: T1 = the day's 09:30 open; T2 = halfway between the entry and the open. Traded through (touch variant
  reported).
- Stop S: S1 = 1 x A30 beyond the entry (A30 = mean 30-minute block high-low range over the prior 14 days, 13 blocks
  a day); S2 = the day's extreme so far (09:30 to the entry minute; high for a short) + 0.1 x ATR14 (daily).
- Exit at 16:00 at the latest.

## Grid (32 versions), order: R {60, 70} x Q {0.5, 0.33} x T {T1, T2} x S {S1, S2} x W {12:00, 14:30}.
Filter report: the same rules with NO regime (control, logged) and on the days the regime removes; placebo day
filter on the regime. Hold: 30 minutes to hours. Needs automation.
