# Idea 3 - Four-market weekly flush, sized by breadth, + US->ASX Monday relay (SHORTLIST 3, C-S2) - DECLARATION

Declared 2026-12-23 by R8-T1 before any market data was read for it. Shared rules: ../COMMON_RULES.md (family SWING).

## Who pays
Funds de-risking into the last close of a bad week (round-7 weekly_flush: near-miss, $162 a trade on 1 MNQ, one trade
short of 30 in p3). More markets give more trades; several markets flushing in the same week = broad de-risking =
the strongest forced-selling case, used as a SIZE.

## Per-market rule (fixed at the round-7 pick, unchanged)
Week = calendar week of each market's own sessions (US 09:30-16:00 NY; gold 24h days ending 17:00 NY; ASX SPI days
09:50-16:30 Sydney); weekly bar = first session open .. last session close of the week. Weekly IBS < 0.25 -> buy 1 at
that week's last close. Exit at the first later daily close above the daily SMA5, or the 10th close after entry. No
stop, no target. One position at a time per market.
## Book settings
- Breadth B = number of the 4 markets (NQ, ES, gold, ASX; always all four counted) whose week flushed in the same
  calendar week (ASX's week counts with the same Monday-Friday calendar week). Size: Z0 off (1 contract);
  Z3 = 2 contracts per signal when B >= 3; Z2 = 2 when B >= 2.
- Gold G: in (gold traded) / out.
- Relay R: off / on = when ES's week flushes, also buy SPI at the Monday 10:10 Sydney price (close of the 10:09 bar of
  the next ASX session after that US Friday), same exit rule (SMA5 of ASX daily closes, 10th close), its own slot
  (may overlap the ASX's own weekly trade).
## Grid
breadth {Z0, Z3, Z2} x gold {in, out} x relay {off, on} = 12. Ordered: breadth (Z0 < Z3 < Z2). Categorical: gold, relay.
Book Sharpe = equal-weight mean of the traded markets' daily % (contracts included); pick on p1 robust (>= 30 book
trades in p1). Main version: Z0 | gold in | relay off.
## Gate (Yahoo daily)
Per-market weekly flush on ^NDX, ^GSPC (1993-2012), GC=F (2000-08 .. 2012-11), ^AXJO (1993-2012); book versions on
2000-08 .. 2012-11 (all four available); relay = buy ^AXJO at the Monday open (no 10:10 price on daily data).
## Report extra
Per-market weekly flush unchanged (gold and ASX legs = "run passing US ideas on gold/ASX"); trades per period (the
30-trade check); overlap with each market's daily IBS < 0.2 closes; relay trades alone; B >= 2 / 3 weeks alone.
Hold: days.
