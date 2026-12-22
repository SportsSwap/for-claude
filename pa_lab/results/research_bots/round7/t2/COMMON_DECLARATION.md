# R7-T2 common declaration (written 2026-12-22, BEFORE any market data was read for these ideas)

Tester R7-T2, round 7. Ideas = round7/SHORTLIST.md items 8-14 (intraday session engine, flat by 16:00 New York).
Each idea has its own DECLARATION.md in its folder; this file holds what is shared. Rules followed: CLAUDE.md
(10-point checklist), research_bots/BRIEF.md, round3/BRIEF.md addendum, round6/BRIEF.md, round7/BRIEF.md,
round7/COMMON_RULES_TESTERS.md incl. the round 6 and round 7 additions.

## Data (ONLY Dec 2012 - 31 Dec 2025; nothing from 2026 is read, used or logged)
- Nasdaq-100: Dukascopy USATECHIDXUSD 1-minute CFD bars; S&P 500: USA500IDXUSD. Read through the round-5 parquet
  copies (already cut at 1 Jan 2026 00:00 New York, cut again on load) inside lab.guard.unlock("final_test") with
  LAB_UNLOCK=final_test (logged).
- Regular-hours grid (ideas 8-11, 13, 14): the round-5 grid (09:30-15:59 New York, 390 minutes; a day is kept if
  >= 370 minutes with 09:30 and 15:59 present; missing minutes flat at the last close; 13:00 early-close days are
  not in it). Bar b is the minute starting 09:30 + b; its close is the price at 09:31 + b. "16:00 close" = close of
  bar 389. "Prior close" = the previous grid day's 16:00 close.
- Extended grid (idea 12, and the shared luck null): for every regular-hours grid day D, the 1,320 minutes from
  18:00 New York on the previous calendar day (Sunday evening for Mondays) to 15:59 on D; missing minutes flat at the
  last close. Overnight windows must have >= 80% of their minutes present or that day trades nothing for idea 12.
- Two-market ideas (9, 14): only days present in BOTH the NQ and the ES grid.
- Daily values (ATR14, SMA50, 20/40/60-day averages, betas) come only from COMPLETED days before the trading day,
  built from the 09:30-16:00 sessions of the grid; long warm-ups (SMA50) use Yahoo ^NDX/^GSPC days before the first
  grid day scaled to the first grid close (as round 6 T2). VXN / VIX: Yahoo, the PRIOR day's close only.
- No real volume in Dukascopy: VWAP (idea 9 exit, as round 5) uses tick counts as the volume (a proxy, labelled).
- Data hole 22 Feb - 22 May 2013: all ideas are flat by 16:00 each day, so no position spans it (checked in code:
  no trade's exit day differs from its entry day). Rolling look-backs simply skip the missing days.

## Periods
p1 Dec 2012 - Sep 2021 (the ONLY period used to pick), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - 31 Dec 2025.
Per-year results shown.

## Costs (a round trip, index points; MNQ $2/pt, MES $5/pt, tick 0.25)
- MAIN (pick, screen and pass bar): $0.62/side commission + 1 tick/side = 1.12 pts MNQ, 0.75 pts MES.
- 2x MAIN: 2.24 pts MNQ, 1.50 pts MES. Also 0.005% and 0.02% of price a round trip.
- BAD FILLS: MAIN plus 2 extra ticks (0.5 pt) on each side that is a stop or market order (stop entries, entries at a
  bar close, protective stops, time exits). Limit entries and resting targets get no extra.
- NNQ view (E-nano Nasdaq, $0.20/pt, 0.5-pt tick): 1 tick slippage a side = 1.0 pt + commission, declared as
  2.25 pts a round trip; reported as $ per trade and $ a year at $0.20/pt.
- Two-leg trades (idea 14) pay the cost on every leg (four sides).

## Fills (CLAUDE.md item 2)
Entries at a bar's close happen at that close. Stop orders (entry and protective) fill on a touch at the level, or at
the minute's open if price gaps through it. Limit entries and targets fill only if price trades THROUGH the level
(high > sell level / low < buy level; at the minute's open if it opens beyond), with a touch-fill variant reported.
If a stop and a target fall inside one minute, the stop is taken (worst case). An entry minute can also stop out on
that same minute only when the stop lies inside that minute's range after the fill (worst case).

## Sharpe, dollars, hold
Sharpe = daily pnl in % of price (0 on no-trade days), annualised sqrt(252), at MAIN cost. Dollars per 1 contract:
per year, worst month, worst drop, longest losing streak, without the best 1% of trades, buys vs sells, average $
per trade at MAIN / 2x / bad fills / NNQ, versus holding 1 contract. Hold time in minutes.

## Pick, first screen, pass bar
Every declared version is run on NQ (MNQ) and unchanged on ES (MES). Pick = best robust score on p1 (own p1 Sharpe at
MAIN cost averaged with its +/-1 grid neighbours, lab_checks.robust, dimensions in the declared order). Ideas with
sub-grids pick each sub-grid and take the better robust score. First screen: the pick's p1 Sharpe < 0.3 at MAIN
cost -> dead, no rescue filters, report still written. Holds up: Sharpe >= 0.5 in p2 and in p3 at MAIN, positive at
0.02% cost and at 2x cost, slot-shuffle family-wise p <= 0.05; then the confirmation markets and beating buy-and-hold
risk-adjusted. Failing ONLY the luck test -> "PASSED all but luck test" with a labelled candidate.pine.
candidate.pine is written for EVERY idea whose pick passes the first screen.

## Luck tests
(a) t-test on R per trade (net % per trade where R is not fixed), Bonferroni over the idea's versions and over all
R7-T2 versions; (b) trade-order Monte Carlo 10,000 (R and $); (c) slot-shuffle market null: one JOINT shuffle of the
NQ and ES extended grids (18:00-15:59) per simulation, the SAME random source minute for both markets (so their link
survives), each day's first minute keeping its real gap, moves taken from the same minute-of-session slot on random
days (lab_checks.slot_shuffle logic, with a shared permutation); ALL versions of ALL seven ideas re-run on each
shuffled market (daily features rebuilt from the shuffled bars, VXN/VIX stay real); statistic = whole-window Sharpe
at MAIN cost; family-wise p = share of shuffles whose max over every R7-T2 version >= the pick's real value; per-idea
family-wise p also shown. Target 300 shuffles (the count is reported). (d) random-walk run of every simulator shows
no edge (pytest, tests/test_r7_t2_*.py). (e) deflated Sharpe counting ALL rows of research_bots/TRIALS.csv.
Touch-rate claims (idea 13) get a random baseline (the slot-shuffled markets' touch rates).
Every version is logged to TRIALS.csv (bot R7-T2) in one append.

## Sydney note
All seven trade (at least partly) in the New York session. Each RESULTS.md states which orders can rest (set ahead),
which need a TradingView alert to a broker bridge, and the hand-placeable months.

## Addendum 2026-12-22 (before any strategy result was computed; only day counts were seen)
The ES grid has fewer days (2,807 from 23 May 2013) than the NQ grid (3,142 from 3 Dec 2012), so one joint shuffle
would drop NQ days from the single-market ideas. The slot-shuffle null is therefore run as two coupled parts in every
simulation (same simulation number, seeds derived from it): (1) an NQ-only extended-grid shuffle on all NQ days for
ideas 8, 10, 11, 12, 13; (2) the joint NQ+ES shuffle (same source minute for both) on the days both have, for ideas
9 and 14. The family-wise p uses the max over ALL versions of both parts in each simulation (more conservative than
one coupled market). Report-only versions (controls, ES-traded idea 9, mirrors, the pick-dependent report lines) are
also re-run in the shuffles and count in the family-wise max.
