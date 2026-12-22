# Idea 20 - Noise-area momentum only in the direction of predictable rebalancing flows - DECLARATION

Declared 2026-12-22 by R7-T3 BEFORE any market data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
Source: scout_papers.md D6 (Concretum 2026 "Can rebalancing flows enhance intraday trend trading?"; Harvey, Mazzoleni &
Melone 2025) + the lab's round-5 noise area. Who pays: pension / target-date funds work predictable one-way orders
during the day; intraday momentum entries that agree with that flow ride it, entries against it fight it.

## Flow signals (known at the 16:00 close of day t, used on day t+1)
- Th(t) = the idea-15 threshold signal (SPY / IEF adjusted closes, four bands 0.5-2.0%, before that close's reset).
- Cal(t) = calendar weight drift of a 60/40 portfolio reset at each month-end close: 0.6(1+Re)/(0.6(1+Re)+0.4(1+Rb))
  - 0.6 with Re, Rb month-to-date to the close of t.
- Flow day t+1, direction = -sign(signal):
  signal "threshold": |Th(t)| >= s;  "calendar": t+1 is one of the last 5 trading days of its month and |Cal(t)| >= s;
  "both": either (direction from Th when it qualifies, else from Cal).
- Note from the definitions only (no data): |Th| is about 1.25% at most and a 1% calendar weight drift needs a ~4%
  stock-bond return gap, so the scout's s = 2% would almost never fire; s in {0.5%, 1.0%}.

## Rules
- The round-5 noise-area day trade unchanged (VM 1.0, 14-day sigma, checks at :00/:30 from 10:00, check exits, flat at
  16:00, VWAP from CFD tick counts), but on a flow day only entries IN the flow direction are taken; a signal the other
  way only exits an open trade (no flip into the disallowed side).
- Non-flow days: no trade (main) or the normal two-sided noise area (version).
- Grid: s {0.5, 1.0}% x signal {threshold, calendar, both} = 6 (no trade on non-flow days) + 2 (signal "both",
  s {0.5, 1.0}%, normal trading on non-flow days) = 8 versions per market.
  Neighbour axes: s and signal (ordered threshold, both, calendar) within the 6; s within the 2.
- Filter report (item 6): on flow days, the trades the filter removes (entries against the flow) and their result, in
  p1 and in p2+p3; and the plain noise area on the same days.

## Markets and pick
MES first (pensions hold S&P-type stock): pick on MES p1 (>= 20 p1 trades). MNQ run with every version; the MES pick's
MNQ result and MNQ's own best are reported.

## Luck tests
COMMON (c): slot shuffle of the RTH minutes (200 draws, all 8 versions, family-wise) and a day-shift of the flow labels
(random 20-60 trading days, 1,000 draws, family-wise) - the second asks whether the FLOW timing matters.

## Hold, Sydney
Intraday (minutes to hours, flat by 16:00). Entries at 10:00-15:30 ET checks: automation needed (TradingView alert to a
broker); the flow direction for tomorrow is known at tonight's close.
