# Idea 6: NR7 long, hold a few days (Crabel 1990; QuantifiedStrategies swing version) (SHORTLIST 6; scout_sites 9 V1)

Declared 2026-12-15 by tester R3-D1 BEFORE any market data was read for it. Shared rules (data, fills, costs, exit grid E71/E83, gate, pick, pass bar, luck tests): ../COMMON_RULES.md.

Who pays us: volatility clusters and mean-reverts; a quiet day is often followed by a range expansion, which in an
up-drifting index is more often up. (Bot B's NR7 OCO bracket died at its gate; this is the different, long-only
close-to-close swing version V1.)

## Rules
Today's high-low range is the smallest of the last N days (today included, ties count as smallest) -> buy at the
close. Source exit: first close above the prior day's high (= pdh). Trend filter (version): close > SMA(200).

## Versions
N in {5, 7, 10} x filter {off, on} x E71 = 6 x 71 = 426. Ordered: N, filter, H, k, R. Categorical: exit kind.

## Main (source) version for the gate
N = 7, filter off, exit pdh cap 15, emergency stop k = 6.
