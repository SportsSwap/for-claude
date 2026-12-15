# Idea 12: Linda Raschke "Holy Grail" (declared 2026-12-15, before any market data was read)

Sources: scout_social.md section 1, scout_sites.md section 12 (Raschke & Connors, Street Smarts 1995; pineify spec).
Shared rules, exit grid, costs, periods, pick and pass bar: ../COMMON_DECLARATION.md (all apply).

Why it might work (who pays): strong trends (high ADX) persist because trend followers / vol-targeting funds keep
adding; the first pullback to the 20 EMA is where late buyers come in and short-term faders give up.

## Rule (long; short is the mirror with -DI > +DI, high >= EMA, sell stop)
- Indicators on the trading bar size: ADX(14), +DI(14), -DI(14) (Wilder), EMA(20).
- Setup bar i: ADX(14)[i] > 30, +DI[i] > -DI[i], low[i] <= EMA20[i] (the bar touches the 20 EMA) and
  low[i-1] > EMA20[i-1] (it is the bar that arrives at the EMA, not a bar already below it).
- Entry: buy stop 1 tick above high[i], live for the next 3 bars (fixed level; the source's "move the stop to the
  next bar's high" is simplified to a fixed level), cancelled if price trades below low[i] first or a newer setup
  appears.
- Vague part A: off = any touch while ADX > 30; on = FIRST touch only (the first touching bar within the current
  unbroken run of bars with ADX > 30).
- "ADX rising" is NOT required (ADX falls during the pullback; sources disagree).
- Time stop N = 5 bars (pineify spec). Exit grid as in the common declaration. The source's exit (prior swing high or
  trail under the 20 EMA) is closest to target none + EMA trail; a swing-high target is not in the grid.
- Versions: 17,280 (6 bar sizes x A x HTF x session x 360 exits).
