# Bot B: rules shared by every idea (declared 2026-12-14, before any data was looked at)

Every idea's DECLARATION.md points here. Code: scripts/research_bots/bot_b/levels.py (one simulator for all ideas).

## Stage 1: daily screen (Yahoo daily, never mined)
- QQQ 1999-03-10 .. 2012-11-30 and SPY 1993-01-29 .. 2012-11-30 (raw daily open/high/low/close, split-adjusted).
  ^NDX / ^GSPC 1993-2012 also reported if Yahoo lets them download (rate-limited on 2026-12-14).
- An order is worked out from completed days only and lives for the next day (unfilled = cancelled at the close).
- Fills on daily bars, always assuming the worse order of events when the bar cannot tell:
  stop-entry (buy-stop at E): open >= E fills at the open, else high >= E fills at E;
  limit-entry (buy-limit at E): open < E fills at the open, else low < E (strictly through) fills at E;
  protective stop: on the entry day the stop is hit if the day's low reaches it at all (even if the low may have come
  before the entry); on later days an open beyond the stop fills at the open, else a touch fills at the stop;
  target (limit): needs price strictly through it; on the entry day of a STOP entry a high above the target counts
  (everything before the entry was below the entry); on the entry day of a LIMIT entry only a close beyond the target
  counts (the extreme may have come before the entry); later days: open beyond = fill at open, else through = at target;
  stop and target both possible in one bar = stop first.
  Two-sided (OCO) orders where both sides are touched in one day: both orders of events are worked out and the worse
  one is taken. A fill at or beyond the protective stop exits at once at the fill price.
- Time exit: "H days" = at the close of the H-th day, the entry day counting as day 1. One trade at a time.
- Cost 0.02% of price a round trip (the brief's daily stand-in for real costs). 0.005% also shown.
- Dies if the declared MAIN version loses money at 0.02% on QQQ 1999-2012 OR on SPY 1993-2012, or if fewer than
  half of the idea's versions make money at 0.02% on QQQ. No filters are added to rescue anything.

## Stage 2: minute data (only for survivors), the full CLAUDE.md checklist
- Dukascopy USATECHIDXUSD 1-minute bars (Nasdaq-100 CFD), Dec 2012 .. 6 Nov 2026, prices on the 0.25 tick, read under
  the logged unlock (LAB_UNLOCK=final_test). Confirmation: USA500IDXUSD (S&P), and DAX / Nikkei / Russell once complete.
- Daily levels come from regular-hours bars built from minutes (09:30-15:59 New York; open = 09:30 bar open,
  close = 15:59 bar close; ATR(14) = 14-day average true range of these bars, from completed days only).
- Orders are placed at 08:00 New York on the trading day (before bed in Sydney all year) and live until 16:00.
  Exits run on every minute bar, day and night (the futures trade ~23 hours). Stops fill on a touch, or at the bar's
  open if it gaps through; targets and limit entries need price 1 tick THROUGH (a touch-only variant is reported);
  stop and target in the same minute = stop; no target in the entry minute; a stop touched in the entry minute = stopped.
  Time exits at the 15:59 bar close (needs a timed flatten, or automation).
- Costs: 0.005% and 0.02% a round trip; real MNQ 1.12 index points a round trip, $2 a point (1 contract).
- Periods p1 Dec 2012-Sep 2021 (pick only here, by the robust score = own p1 Sharpe at MNQ cost averaged with its grid
  neighbours), p2 Oct 2021-Jul 2024, p3 Aug 2024-6 Nov 2026; nothing after 6 Nov 2026 is read.
- First screen: p1 Sharpe < 0.3 at MNQ cost for the pick = dead.
- Pass bar = the brief's: Sharpe >= 0.5 and profitable in p2 and p3 at MNQ cost, profitable at 0.02%, >= 30 trades
  per period, slot-shuffle family-wise p <= 0.05 over all trials, 2 of 3 confirmation markets, beats holding MNQ
  (risk-adjusted), independent re-run by the lab assistant.
- Sharpe = daily pnl % (pnl booked on the exit day; zero on other days), sqrt(252).
- Every version run is logged in results/research_bots/TRIALS.csv.

## Addendum 2026-12-14 (after the random-walk check, BEFORE any real data was read)
The random-walk run of the daily simulator showed the entry-day rule above ("the stop is hit if the day's low reaches
it at all, even if the low may have come before the entry") costs up to ~0.5R a trade on data with no edge (Turtle
Soup -0.44R gross on average, Oops k=0.5 -0.2R to -0.6R), so it would kill every stop-entry idea whatever its edge.
The verdict therefore uses "path" fills: on the day of a fill that is not at the open, the day is taken to run
open -> the nearer extreme -> the farther extreme -> close (the usual OHLC path), and only prices after the fill
count for the stop and the target. Everything else is unchanged and still cautious: stop before target whenever both
are reachable after the fill, targets need a trade through, gaps fill at the open, later days as declared.
The fully pessimistic numbers are still reported next to them (not judged). Versions, main versions and the
survival rule are unchanged.

## Addendum 2026-12-14 (lab assistant's next step): ideas that only minute data can test (9, 10, 11)
These have no faithful daily version, so their FIRST screen is the minute data p1 (Dec 2012 - Sep 2021) at real MNQ
cost, declared before any minute bar is read. For the p1 screen ONLY p1 days are loaded (p2/p3 are read only for a
survivor). Stage-2 rules above apply (fills, costs, periods, Sharpe, one trade at a time), plus:
- Robust score: own p1 Sharpe (MNQ cost) averaged with the +/-1-step neighbours on each ordered setting; NOT across
  "mode" (break vs fade, fade vs follow are opposite bets, each mode is its own small grid). The pick is the best
  robust score over the whole idea. Dead if the pick's p1 Sharpe < 0.3 or it has fewer than 30 p1 trades.
  Also reported: how many versions are positive in p1.
- "market" entries fill at the open of the bar after the decision bar (never earlier than a close).
- A random-walk run (lab_checks.random_walk_bars, 24h) of the same code must show no edge.
