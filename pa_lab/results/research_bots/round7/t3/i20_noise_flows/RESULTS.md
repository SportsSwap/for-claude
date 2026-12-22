# Idea 20 - Noise-area momentum only in the direction of rebalancing flows - RESULTS (R7-T3, 2026-12-22)

**Fate: DEAD at the first screen on MES (the declared pick market).** The best MES version's p1 Sharpe was -0.18 (needs
0.3). On MNQ the same rules looked better (see below), but the pick was declared on MES before the data was read, so
that is reported only as information.

Rules: DECLARATION.md and ../COMMON_DECLARATION.md. Tables: full.md (MES pick). All versions: all_versions.csv.
Filter report: filter_removed_trades.md.

## The idea in plain words
Use the round-5 noise-area day trade (follow a break out of the "normal noise" band from the open, checks every half
hour, out by 16:00), but on days when pension rebalancing should push the market one way (60/40 drift signals from SPY
vs IEF), only take trades in that direction.

## Results (real cost)
- MES versions positive: p1 0 of 8, p2 7, p3 6, all three 0. Pick (by the neighbour score, MES p1): s 0.5%, signal
  "both", normal noise area on non-flow days: MES -0.18 / 1.55 / 0.07 (p1 / p2 / p3). Versions that trade only on flow
  days: MES p1 -0.21 to -0.57.
- MNQ (information only, not a pick): 4 of 8 versions positive in all three periods; the same pick on MNQ 0.40 / 1.80 /
  0.60; best MNQ p1 version (s 1%, both, normal elsewhere) 0.46 / 1.93 / 0.56. This is close to the plain noise area on
  MNQ (round 6 found about 0.31 / 1.44 / 1.19 at the same cost): the filter helped 2013-2024 and hurt in p3.
- Dollars of the MES pick: about $428 a year on 1 MES but average only $2.90 a trade (cost-sensitive: bad fills and
  NES cost turn p1 to -1.4 / -1.6).

## Filter check (does the flow filter remove losers?)
On flow days (signal "both", s 0.5%), noise-area trades WITH the flow vs AGAINST it (avg net % per trade):
- MES p1: with -0.037%, against -0.033% (no difference); 2021-2025: with +0.091%, against -0.034%.
- MNQ p1: with -0.014%, against -0.024%; 2021-2025: with +0.086%, against -0.003%.
So in the pick years (2013-2021) the filter did not separate winners from losers; it only did after 2021.

## Why it dies
MES p1 Sharpe < 0.3 (declared screen). No luck tests run. Random walk: no edge (mean Sharpe +0.06).

## Sydney
Intraday, entries 10:00-15:30 New York: needs automation.
