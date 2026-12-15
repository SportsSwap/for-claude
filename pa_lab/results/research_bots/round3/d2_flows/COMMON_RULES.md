# Round 3, tester R3-D2 (flows and calendar, daily): rules shared by ideas 9-11

Declared 2026-12-15 BEFORE any market data for these ideas was read (only the Fed's meeting calendar, which is not
market data, was downloaded). Every idea's DECLARATION.md points here. Applies on top of /home/user/for-claude/CLAUDE.md,
../../BRIEF.md and ../BRIEF.md (incl. the 2026-12-15 addendum). Code: scripts/research_bots/round3/d2_flows/.

## Daily bars
- Stage 1 (gate): Yahoo daily bars 1993-01 .. 2012-11-30 (idea 10: 1994-01-03 .. 2012-11-30), never mined by this lab.
  Markets: QQQ (1999-03-10 on) and SPY (1993-01-29 on) as the judged pair, ^NDX and ^GSPC (from 1993, if Yahoo
  serves them) also reported. Raw open/high/low/close (no dividend adjustment; futures do not get dividends).
- Stage 2: Dukascopy 1-minute CFDs USATECHIDXUSD (Nasdaq-100, for MNQ) and USA500IDXUSD (S&P 500, for MES), Dec 2012 ..
  6 Nov 2026, read inside `with lab.guard.unlock("final_test")` (LAB_UNLOCK=final_test, logged). Nothing after 6 Nov 2026.
  Daily bar of trading day d = all minutes after the 16:00 bar-close of the previous trading day up to the 15:59 bar of
  day d (New York time): close = close of the last minute bar at or before 15:59 on day d (the 16:00 price; on half days
  the last bar), high/low over that span, open = first minute of the span. A trading day is a New York weekday with at
  least 60 minute bars between 09:30 and 15:59.
- ATR(14) = 14-day simple average of true range of these daily bars, using completed days only (the ATR used at an
  entry on the close of day d includes day d, which is complete at that close).

## Positions, fills, exits
- Every rule produces planned trades (entry at the close of day a, exit at the close of day b > a, side +1/-1), decided
  from information known at the close of day a (the FOMC schedule and the trading-day calendar are known in advance).
  Planned trades of the same side where one exits at the close the next enters are merged into one trade (the position
  is simply held; no cost). One position at a time; 1 contract.
- Exit grid (BRIEF addendum), the same 6 combinations for every idea unless the idea says otherwise:
  stop in {none, 3 x ATR(14), 2 x ATR(14)} from the entry price  x  target in {none, 2R}, where R = the stop distance,
  and with no stop R = 2 x ATR(14) (a declared nominal risk) so "no stop + 2R target" = a 4 x ATR target.
  Ordered for the neighbour score: stop none -> 3 -> 2 ATR; target none -> 2R. After a stop or target exit the rest of
  that planned trade is skipped (flat until the next planned trade starts).
- Stage 2 exits run on the 1-minute bars after the entry minute (the 15:59 bar of day a): a stop fills on a touch, or at
  the minute's open if that open is already beyond the stop (gaps, weekend reopen); a target needs a trade 1 tick
  (0.25) THROUGH it (touch-fill variant reported: "price stopped on the line"), or fills at the open if the open is beyond
  it; stop and target in the same minute = stop. Otherwise exit at the close of day b.
- Stage 1 (Yahoo) and the shuffle null use daily bars: the whole day after the entry close is after the entry, so:
  open beyond the stop = fill at the open, else low/high touching the stop = fill at the stop; target only if the open is
  beyond it (fill at open) or the high/low goes strictly beyond it; stop and target both reachable in one day = stop.

## Costs and money
- Stage 1: 0.02% of price a round trip (the brief's daily stand-in), 0.005% also shown.
- Stage 2 main number: real costs, MNQ 1.12 index points a round trip at $2/point (Nasdaq), MES 0.75 points at $5/point
  (S&P). Also 0.005% and the 0.02% stress cost. Cost is charged once per (merged) trade, on its exit day.
- Daily pnl = mark-to-market close to close in % of the previous close (fill price on a stop/target day), so Sharpe =
  mean/sd of ALL trading days' pnl x sqrt(252). Per trade: net % and R in ATR units (net points / ATR(14) at entry).
- Dollars per 1 contract: per year, worst month, worst drop, longest losing streak, without the best 1% of trades,
  buys vs sells. Also cost as a share of the average gross trade, per period.

## Periods, pick, screen
- p1 Dec 2012 - Sep 2021 (pick only here), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - 6 Nov 2026; per-year tables.
- Gate (stage 1): an idea dies if its MAIN (paper) version loses money at 0.02% on QQQ or on SPY, or if fewer than half
  of its versions make money at 0.02% on QQQ. No rescue filters.
- Stage 2: for each market separately the pick = best robust score on p1 (own p1 Sharpe at real cost averaged with the
  +/-1-step neighbours on every grid dimension, lab_checks.robust), over all versions of the idea. Dead if the pick's p1
  Sharpe < 0.3 at real cost, or fewer than 30 p1 trades. Reported: how many versions are positive in p1 (and p2, p3).
- Luck tests for a pick that passes the screen: Bonferroni t-test on net R per trade (n = all versions of the idea x 2
  markets + the gate versions); trade-order reshuffle (10,000) for the drawdown range; slot-shuffle null on daily bars
  (each day from Oct 2021 on takes the moves - gap and open-to-high/low/close - of a random day from Oct 2021 on; stat =
  p2+p3 Sharpe at real cost; family-wise = max over ALL versions of the idea in that market; 1,000 shuffles; for idea 9
  the bond series stays real); deflated Sharpe counting all versions; random-walk run of the same code must show no edge.
- Holds up only if: Sharpe >= 0.5 and profitable in p2 AND p3 at real cost, profitable at 0.02%, >= 30 trades per period
  (or the idea's natural count if lower, stated in its declaration), family-wise shuffle p <= 0.05, then unchanged on
  >= 2 of 3 confirmation markets (results/confirmation_markets/DECLARATION.md), beats holding the index risk-adjusted.
- Every version run is appended to results/research_bots/TRIALS.csv (bot R3-D2).

## Can the user (Sydney) do it?
All three ideas trade at the New York 16:00 close = 08:00 Sydney (Nov-Mar), 07:00 (the few weeks when only one country
is on daylight saving) and 06:00 (Apr-Oct, while the user is still asleep). MNQ/MES keep trading until 17:00 New York.
Reported check for each pick (not a grid version): the same trades done one hour late, at the 16:59 New York minute
close (= 07:00 Sydney in Apr-Oct), with exits also an hour late. Each RESULTS.md says how hard placing it is.
