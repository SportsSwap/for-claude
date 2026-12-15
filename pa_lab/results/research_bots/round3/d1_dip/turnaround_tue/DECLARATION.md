# Idea 5: Turnaround Tuesday with an IBS filter (SHORTLIST 5; scout_sites 8)

Declared 2026-12-15 by tester R3-D1 BEFORE any market data was read for it. Shared rules (data, fills, costs, exit grid E71/E83, gate, pick, pass bar, luck tests): ../COMMON_RULES.md.

Who pays us: weekend news is sold on Monday by retail and institutional sellers; liquidity returns on Tuesday.

## Rules
Signal day = a Monday (weekday 0) that is a trading day. Monday close below the prior trading day's close by more
than d. Version "ibs": also Monday close < Monday open AND Monday IBS < 0.2 (source V2). Long only.

## Versions
d in {0, 0.5%, 1.0%} x filter {none, ibs} x E71 = 6 x 71 = 426. Ordered: d, filter, H, k, R. Categorical: exit kind.

## Main (source) version for the gate
d = 0, filter none, exit time H = 1 (sell at Tuesday's close), emergency stop k = 6.
