# Idea 2: Double 7s (Connors & Alvarez 2009) (SHORTLIST 2; scout_sites 2)

Declared 2026-12-15 by tester R3-D1 BEFORE any market data was read for it. Shared rules (data, fills, costs, exit grid E71/E83, gate, pick, pass bar, luck tests): ../COMMON_RULES.md.

Who pays us: same mean-reversion liquidity reason as IBS; the exit waits for strength (an N-day high close).

## Rules
Buy at the close when the close is the lowest close of the last N bars (today included). Source exit (src): the
first close that is the highest close of the last N bars. Trend filter (version): close > SMA(200) (source: on).

## Versions
N in {5, 7, 10} x filter {on, off} x E83 (E71 + src with cap 3/5/7/15 x k 6/3/2) = 6 x 83 = 498.
Ordered dims: N, filter, H, k, R. Categorical: exit kind.

## Main (source) version for the gate
N = 7, filter on, exit src with cap 15, emergency stop k = 6.
