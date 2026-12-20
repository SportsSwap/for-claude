# Idea 1 (SHORTLIST 1): fear-curve dip - buy a weak close only when the VIX curve is flat or inverted

Declared 2026-12-20 by R6-T1a BEFORE any data was read for it. Shared rules: ../COMMON_RULES.md.
Sources: scout_papers P3 (Fassas & Hourvouliades 2019; Johnson 2017), scout_combos C2, scout_social S8.

Who pays us: when spot VIX is at or above 3-month VIX, hedgers pay panic prices for near-term protection and
dealers are short gamma; selling is forced and overdone, and the buyer of index futures is paid as it normalises.

## Rules (decided at the 16:00 close of day i; long only, 1 contract)
- Curve TS = VIX close(i-1) / VIX3M close(i-1) (both PRIOR-day closes). Gate: TS >= g.
- Trigger T (categorical): T1 IBS < 0.25; T2 IBS < 0.35 and close < prior close; T3 RSI(2) < 15.
- Buy at the close. Stop: entry - k x ATR14 (resting).
- Exit (categorical): ma5 = first close above SMA5; pdh = first close above the prior day's high;
  cool = first close of a day whose TS (prior-day closes) is below 0.92 ("curve normalised"); all with time cap H
  (out at the close of the H-th day).
## Versions (144)
g {0.90, 0.95, 1.00, 1.05} x T {T1, T2, T3} x exit {ma5, pdh, cool} x H {5, 10} x k {6, 3}.
Ordered: g, H, k. Categorical: T, exit. Judged pooled NQ+ES (VIX/VIX3M for both).
## Main version (gate): g = 1.00, T1, ma5, H = 10, k = 6.
## Gate window (VIX3M exists only from Jul 2006)
Binding gate: Yahoo ^NDX and ^GSPC 2007-01-03 .. 2012-11-30 with real VIX/VIX3M (includes 2008). Shown for
information only (not binding): 1993-2006 with a stand-in curve VIX / SMA63 of VIX's prior closes, scaled by
the 2007-2012 median ratio of the two measures.
## Filter report (CLAUDE.md item 6)
Same triggers taken in contango (TS < g) vs the gate's trades, on the same days.
