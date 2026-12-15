# Idea 7: combined dip signal, NQ + ES pooled (SHORTLIST 7; scout_sites shortlist 2)

Declared 2026-12-15 by tester R3-D1 BEFORE any market data was read for it. Shared rules (data, fills, costs, exit grid E71/E83, gate, pick, pass bar, luck tests): ../COMMON_RULES.md.

One declared rule set pooling ideas 1-4 (Quantpedia 2026: pooled weak dip edges Sharpe ~0.95 vs 0.1-0.2 alone).

## Rules
Four component signals at the close (each WITHOUT its own trend filter):
c1 IBS < 0.2; c2 close is the lowest close of the last 7 bars; c3 3DHL or MDD (idea 3 patterns, incl. close <
SMA5); c4 RSI(4) < 25. count = c1 + c2 + c3 + c4. Buy at the close when count >= m. Trend filter (version):
close > SMA(200). Run on Nasdaq (1 MNQ) and S&P (1 MES) with the same rule; the idea is JUDGED on the pooled
equal-weight portfolio (daily % pnl = average of the NQ and ES daily % pnl; dollars = 1 MNQ + 1 MES).

## Versions
m in {1, 2, 3} x filter {on, off} x E71 = 6 x 71 = 426. Ordered: m, filter, H, k, R. Categorical: exit kind.

## Main version for the gate
m = 1, filter on, exit ma5 cap 5 (the scout's 5-day time stop), emergency stop k = 6.
Gate: the main version must make money on ^NDX and on ^GSPC, and half the versions on ^NDX (common rule).
