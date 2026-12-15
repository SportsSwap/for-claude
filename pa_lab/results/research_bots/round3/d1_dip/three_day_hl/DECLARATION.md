# Idea 3: 3-Day High/Low and Multiple Days Down (Connors & Alvarez) (SHORTLIST 3; scout_sites 3)

Declared 2026-12-15 by tester R3-D1 BEFORE any market data was read for it. Shared rules (data, fills, costs, exit grid E71/E83, gate, pick, pass bar, luck tests): ../COMMON_RULES.md.

A declared variation of the lab's round-2 down-streak test: lower highs AND lower lows, "4 of 5" down closes,
and the SMA(5) exit. Who pays us: a stretched pullback below a short average in an uptrend is bought back by dip
buyers and rebalancing flows.

## Rules (two patterns, each judged separately at the gate)
- 3DHL: close < SMA(5) and the last 3 days each made a lower high AND a lower low than the day before
  (H[t] < H[t-1] < H[t-2] < H[t-3] and the same for lows).
- MDD: close < SMA(5) and at least 4 of the last 5 closes were down closes (close < prior close).
- Trend filter (version): close > SMA(200) (source: on). Source exit: first close > SMA(5) = the ma5 kind.
The book's optional "aggressive" second unit is not used here (idea 4 tests scaling in).

## Versions
pattern {3DHL, MDD} x filter {on, off} x E71 = 4 x 71 = 284. Ordered: filter, H, k, R. Categorical: pattern, exit kind.

## Main (source) versions for the gate (one per pattern)
filter on, exit ma5 with cap 15, emergency stop k = 6.
