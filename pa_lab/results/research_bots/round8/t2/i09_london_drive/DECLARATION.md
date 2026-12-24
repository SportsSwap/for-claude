# Idea 9 - Gold London-morning drive, noise-area style (C-D6) - DECLARATION
Written 2026-12-24 before any gold price data was read. Shared rules: ../COMMON_DECLARATION.md.
Source: scout_designs.md D6 (noise area anchored at the London open, flat before the COMEX open). The lab's noise
area (Zarattini-style, NQ from 09:30 NY) is the only live intraday follow rule; gold and a London anchor are new.

## Rules (gold minutes, LONDON times converted per day from UTC)
- Anchor O = price at 08:00 London (close of the 07:59 London bar). For each minute tau after 08:00 London,
  move(tau) = mean over the prior N gold days (with a valid anchor and that minute) of |P(tau) / O - 1|, where P(tau)
  is the close of the bar at tau minutes after 08:00. Bands: upper = O x (1 + m x move(tau)), lower = O x (1 - m x
  move(tau)). Only prior days are used (no look-ahead).
- Checks at :00 and :30 London from 08:30 to 12:30 (entry checks; the price checked is the close of the bar before
  the check time, and the fill is at that close): price > upper -> long; price < lower -> short. One position at a
  time; at an entry check, a position flips if the other band is broken.
- Side: "both", or "long only" (where "both" would go short, long only goes flat / stays flat).
- Exit E1: at any :00/:30 check from 09:00 London to the session end, a long exits if price <= upper band (back inside
  the band on its side), a short if price >= lower band; it may re-enter at a later entry check. E2: no inside-band
  exit (hold, flip only at an entry check).
- Session end T (everything flat, market at the price at T): 13:00 London (before the COMEX open and the 08:30 NY
  data on most days), or 11:00 New York.
- No stop (as designed).
- Grid: m {1.0, 1.5} x N {14, 20} x exit {E1, E2} x T {13:00 London, 11:00 NY} x side {both, long only} = 32.
- A day trades only if its 07:00-T window is >= 80% real minutes and N earlier valid days exist.

## Pick, reports, luck
- Robust p1 pick over the 32. Report: average trade in gold points vs the 0.324-point cost by period (2013-2019 gold
  ~$1,250 is the hard test); buys vs sells; trades with the 10:30 London AM auction inside vs not; trades per day.
- Luck null: slot shuffle, 200 draws, family-wise over all 32. Bonferroni 32. Random-walk run of the simulator.
- First screen, pass bar: common declaration.

## Placing it from Sydney
08:30-12:30 London = 19:30-23:30 Sydney (summer) / 17:30-21:30 (winter): by hand with TradingView alerts at the
:00/:30 checks; T = 13:00 London is 00:00 / 22:00 Sydney; the 11:00 NY end (03:00 / 01:00 Sydney) needs a time exit.
