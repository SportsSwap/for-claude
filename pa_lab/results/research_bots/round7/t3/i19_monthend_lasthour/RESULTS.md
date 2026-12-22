# Idea 19 - Month-end last-hour pension flow - RESULTS (R7-T3, 2026-12-22)

**Fate: DEAD at the first screen.** All 8 versions lost money in p1 (Dec 2012 - Sep 2021) at real cost on both
markets (best pooled p1 Sharpe -0.04). Curiously, 7 of 8 made money in p2 and p3 (2021-2025), so the effect may have
appeared only recently - but a rule picked on 2013-2021 would never have chosen it, so it is not taken forward.

Rules: DECLARATION.md and ../COMMON_DECLARATION.md. Tables: full.md (for the p1 pick). All versions: all_versions.csv.

## The idea in plain words
On the last trading day of the month, if stocks beat bonds (SPY vs IEF) by at least 1% or 2% month-to-date (to the
day before), sell at 14:30 or 15:00 New York and buy back at 16:00 - pension funds must sell stocks into the close to
get back to 60/40 (and the reverse when bonds beat stocks). Disaster stop half an ATR.

## Results (pooled MES + MNQ, real cost)
- Versions positive: p1 0 of 8, p2 7 of 8, p3 7 of 8, all three 0 of 8.
- p1 pick (c 2%, 14:30, all month-ends): pooled Sharpe -0.04 / -0.12 / 0.92 (p1 / p2 / p3); 53-54 trades per market in
  p1. Dollars: MES about $15 a year, MNQ about $25 a year (average $2-4 a trade - about the same size as the cost).
- The plain version (c 1%, 15:00): -0.97 / 0.34 / 1.61. Quarter-ends only: no better.
- Hold: 1-1.5 hours.

## Why it dies
p1 real-cost Sharpe < 0.3 for every version (the declared screen; no rescue filters). No luck tests run (only for
ideas that pass the screen). Random walk on this code: no edge (mean Sharpe -0.05).

## Sydney
15:00 ET = 07:00 Sydney Nov-Mar (by hand), 05:00 Apr-Oct (automation). Not recommended.
