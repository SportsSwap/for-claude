# Idea 8: volatility filter on the combined dip signal (SHORTLIST 8; scout_papers A6, scout_sites 10)

Declared 2026-12-15 by tester R3-D1 BEFORE any market data was read for it. Shared rules (data, fills, costs, exit grid E71/E83, gate, pick, pass bar, luck tests): ../COMMON_RULES.md.

Who pays us: when fear is high, hedgers overpay for protection and dip-buyers who supply liquidity are paid more
(variance risk premium; Connors' VIX stretch). Evidence that mean reversion is stronger when volatility is high
is mixed, so the opposite (calm) filter is run too as a check.

## Rules
Idea 7's entries (m in {1,2,3} x trend filter {on, off}), allowed only when the volatility filter is on:
- F1 implied high: implied vol (Nasdaq: ^VXN, ^VIX before VXN exists; S&P: ^VIX), PRIOR day's close, above the
  median of its prior 252 closes.
- F2 VIX stretch: implied vol prior close >= 5% above the SMA(10) of its prior closes (Connors).
- F3 realised-vol proxy: RV20 at the signal close above the median of its previous 252 values.
- F4 calm (opposite check): RV20 at the signal close below that median.
If no implied-vol series can be fetched, only F3 and F4 are run (versions drop to 264).

## Versions
filter {F1, F2, F3, F4} x m {1,2,3} x trend {on, off} x exits: time H 1/2/3/5/7; ma5 cap 3/5/15; pdh cap 3/5/15;
each with k in {6, 3} (22 exits) = 4 x 6 x 22 = 528. Ordered: m, trend, H, k. Categorical: filter, exit kind.
Judged pooled NQ+ES as idea 7.

## Main version for the gate
F2 (VIX stretch), m = 1, trend on, exit ma5 cap 5, k = 6.
Trades the filter removes from idea 7 are reported (CLAUDE.md item 6).
