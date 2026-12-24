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

## Addendum 2026-12-24 (look-ahead fix, found AFTER the first stage-2 run had been computed and seen)
The declared breadth B ("number of the 4 markets whose week flushed in the same calendar week") used each market's
week close regardless of WHEN it happens. On Friday the ASX week closes first (16:29 Sydney = about 00:30-01:30 New
York), the US weeks at 16:00 New York, gold's at 16:59 New York. So the first run sized the ASX leg with US and gold
closes that come ~15 hours AFTER its entry, and the US legs with gold's close 59 minutes after theirs: look-ahead
(CLAUDE.md item 2). Fix (a correctness fix, not a tuning): a leg's B counts only the markets whose week's last close
(UTC time of that session's close bar) is at or before that leg's entry (its own close counts; NQ and ES closing at
the same 16:00 bar count for each other). In practice: ASX leg B = ASX alone (so Z3 / Z2 never size it up), US legs
B = NQ + ES + ASX, gold leg B = all four. The relay is unchanged (it enters on the Sydney Monday, after all closes).
All 12 versions are re-run and the pick is re-made on the corrected run; the first run is kept for the record only
(stage2_versions_LOOKAHEAD_not_used.csv) and is NOT used for any pick, report or luck test. Both runs count in TRIALS.
The Yahoo gate had the same flaw (daily bars); it was only a survival screen and the Z0 versions (no breadth) passed it.
Implementation details fixed before the first stage-2 run (written down here 2026-12-24): the relay trade is 1
contract in every Z version (as the gate ran it); its entry session's own close counts as close no. 1 of 10 (as the
gate ran it); the relay keeps its own slot next to the ASX's weekly trade.
