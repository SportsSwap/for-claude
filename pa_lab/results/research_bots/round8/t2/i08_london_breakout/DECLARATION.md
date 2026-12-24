# Idea 8 - Gold Asian-range -> London breakout (S-1) + London first-30-minute breakout (S-5) - DECLARATION
Written 2026-12-24 before any gold price data was read. Shared rules: ../COMMON_DECLARATION.md.
Sources: scout_social.md card 1 (S-1: Rene Balke time-range breakout as tested by TSB; the MQL5 "London breakout on
gold" EA) and card 5 (S-5: London 30-minute breakout family). One idea, two families. Round 7 found the NQ Asian-range
breakout dead (p1 0.12); gold is a fresh test, judged on its own.

All clock times here are LONDON time (Europe/London), converted per day from UTC. 5-minute candles are aligned to the
London clock (:00, :05, ...). Price at hh:mm = close of the minute bar before hh:mm.

## Family S1 - Asian range -> London breakout (32 versions)
- Range: A = high/low of 01:05-04:05 London (the 36 five-minute candles 01:05 ... 04:00); B = high/low of
  01:00-06:00 London. Orders are live from the range end until the exit time.
- Order rule (goes with the range): A = one buy and one sell a day at most, one position at a time (after the first
  trade ends, the other side's order stays live); B = levels 1 tick (0.10) beyond the range, OCO, one trade a day.
- Entry: "touch" = buy stop at the long level / sell stop at the short level (stop-entry fills of the common
  declaration); "close5" = market at the close of the first 5-minute candle that closes beyond the level.
- Stop (goes with its own skip rule): stopA = 1% of the entry price from entry, and skip the day if the range is
  wider than 1% of the price at the range end; stopB = the other side of the range, capped at 0.6% of the entry price
  from entry, and skip the day if the range is < 0.30% or > 1.60% of the price at the range end.
- Target: none; or 2.5R with the stop moved to break-even once price has reached entry + 1.5R (R = entry-to-stop
  distance; the new stop applies from the next bar).
- Exit: 16:55 London or 19:00 London (market, price at that time).
- Grid: range {A, B} x entry {touch, close5} x stop {A, B} x target {none, 2.5R+BE} x exit {16:55, 19:00} = 32.

## Family S5 - London first-30-minute breakout (8 versions)
- Range = high/low of 08:00-08:30 London. Buy stop at its high, sell stop at its low, OCO, one trade a day, live from
  08:30 until the exit time. Skip the day if the range > 0.5 x ATR14.
- Stop: the other side of the range, or 0.5 x ATR14 from entry. Target: none or 2R. Exit: 12:55 or 16:00 London.
- Grid: stop 2 x target 2 x exit 2 = 8.

## Pick, reports, luck
- One robust p1 pick over all 40 (neighbours inside each family on its own axes). Report both families' best.
- Report: buys vs sells (bull-market risk), per year (outside tests are all 2021+; "gold breakouts lost in
  2016-2021"), the correlation of daily pnl between the S1 and S5 picks, fill-model gap (strict vs TradingView way),
  days skipped by the range-size rules, average range size vs cost.
- Control, reported only: the pick's exact fill times and exits with a RANDOM side (20 seeds averaged) - a breakout
  has to beat "random bars with the same exits" (the 400-variant tester's lesson).
- Luck null: slot shuffle, 200 draws, family-wise over all 40. Bonferroni 40. Random-walk run of the simulator.
- First screen, pass bar: common declaration.

## Placing it from Sydney
Range A ends 04:05 London = 15:05 Sydney (summer) / 13:05 (winter); B ends 06:00 London = 17:00 / 15:00 Sydney:
the OCO is set by hand in the afternoon. S5's OCO at 08:30 London = 19:30 / 17:30 Sydney. Exits at 16:55-19:00
London fall at 03:55-06:00 Sydney (asleep): the bracket (stop, target) rests, and the time exit needs an alert to a
broker or a broker time exit. close5 entries need an alert (not hand-placeable).
