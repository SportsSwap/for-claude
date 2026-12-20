# Idea 5 (SHORTLIST 5): Larry Williams Smash Day (long side only)

Declared 2026-12-20 by R6-T1a BEFORE any data was read for it. Shared rules: ../COMMON_RULES.md.
Sources: scout_social S3 (Williams 2011; Rogue Quant 2014-2024 test; Oxfordstrat).

## Rules
- Setup at the 16:00 close of day i (type, categorical):
  naked(N): the close is below the lowest low of the N days before day i;
  hidden: an up close (close > prior close) with IBS < 0.25;
  both(N): naked(N) or hidden.
  Optional trend filter (trend = 1): close > SMA200.
- Order: buy stop one tick (0.25) above day i's high, valid to the next 16:00 close; a new setup re-places it.
- Stop: fill - k x ATR14 (signal-day ATR), resting.
- Exit (categorical): bailO = the first session OPEN (09:30) above the fill price (Williams' "first profitable
  open"); bailC = the first 16:00 close above the fill; ma5 = first close above SMA5; t3 = the close of the 3rd day
  after the fill day. Time cap 10 closes for bailO/bailC/ma5.
## Versions (144)
setup {naked N in 1,3,5,8; both N in 1,3,5,8; hidden} (9) x trend {0, 1} x exit (4) x k {6, 3}.
Ordered: N, trend, k. Categorical: type, exit. Judged on NQ.
## Main version (gate): naked N = 1, trend 0, bailO, k = 6.
## Extra report: setups whose stop never triggered (what buying them at the close would have earned).
