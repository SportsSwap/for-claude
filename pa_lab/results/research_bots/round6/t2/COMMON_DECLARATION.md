# R6-T2 common declaration (written 2026-12-20, BEFORE any market data was read for these ideas)

Tester R6-T2, round 6. Ideas = SHORTLIST 13-19 (intraday momentum family). Each idea has its own DECLARATION.md in
its folder; this file holds what is shared. (Honesty note: a file-format check printed the header and the last
row of the Yahoo csv files, which includes one 6 Nov 2026 close; no other 2026 value was read or used.)

## Data
- Nasdaq-100 (main): Dukascopy USATECHIDXUSD minutes, regular hours 09:30-16:00 New York, as the round-5 grid
  (scratchpad r5m/grid_NQ.npz built by round 5 from cache_loader, cut at 31 Dec 2025 before anything else; days
  kept if they have >= 370 of 390 minutes with the 09:30 and 15:59 minutes present; missing minutes flat). Read
  inside lab.guard.unlock("final_test") with LAB_UNLOCK=final_test (logged). S&P 500 (second market): the same
  for USA500IDXUSD. Early-close days (13:00) are not in the grid; the "prior day" is the previous grid day.
- Daily bars = the 09:30-16:00 session built from those minutes (open = 09:30 open, close = 16:00 close).
  Warm-up for long look-backs (SMA200, ATR, RSI): Yahoo ^NDX / ^GSPC days before the first grid day, scaled to
  the first grid close. All daily values used for a day's trades are from COMPLETED days (the prior day or
  earlier), except where a rule acts at the 16:00 close of the same day (idea 19 leg 1).
- VXN (Nasdaq) / VIX (S&P) from Yahoo: the PRIOR day's close only (VXN settles after our 16:00 decision), except
  idea 16's declared "overnight VXN change" which uses the day's VXN opening print (published at 09:30-09:31,
  before the earliest 09:35 entry; stale-open rule in idea 16).
- VWAP: the CFDs have no real volume; Dukascopy tick counts are the volume (a proxy, labelled as such).

## Periods
p1 Dec 2012 - Sep 2021 (the ONLY period used to pick), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - 31 Dec 2025.
Nothing in 2026 is read. Per-year results are shown.

## Costs (a round trip, index points; $2/pt MNQ, $5/pt MES, tick 0.25)
- MAIN (pick and pass bar): $0.62/side commission + 1 tick slippage/side = 1.12 pts MNQ ($2.24), 0.75 pts MES.
- HIGH broker: $1.50/side + 1 tick/side = 2.00 pts MNQ, 1.10 pts MES.
- 2x MAIN: 2.24 pts MNQ, 1.50 pts MES. Also 0.005% and 0.02% of price a round trip.

## Fills (CLAUDE.md item 2)
Entries at a bar's close happen at that close. Stop orders (entry stops and protective stops) fill on a touch, or at
the bar's open if price gaps through. Targets and limit entries fill only if price trades THROUGH the level
(a touch-fill variant is reported for picks with targets/limits). If a stop and a target are both inside one
minute, the stop is taken (worst case). Overnight holds: the next day's 09:30 open is the first price seen (the
grid has regular hours only), so a stop gapped overnight fills at that open.

## Sharpe and dollars
Sharpe = daily pnl in % of price (trades credited on their EXIT day, 0 on no-trade days), annualised sqrt(252), at
MAIN cost. Dollars per 1 contract (fixed size): per year, worst month, worst drop, longest losing streak, without the
best 1% of trades, buys vs sells, versus holding 1 contract. Hold time reported (average minutes / days).

## Pick, first screen, pass bar
Every declared version is run on NQ (and unchanged on ES). Pick = best robust score on p1 (own p1 Sharpe at MAIN
cost averaged with its +/-1 grid neighbours, lab_checks.robust, dimensions in the declared order). Ideas with two
sub-families (16 fade/go, 18 ORB/Crabel) pick each sub-family on its own grid. First screen: pick's p1 Sharpe < 0.3
at MAIN cost -> dead (no rescue filters), report still written. Holds up (CLAUDE.md 8): Sharpe >= 0.5 in p2 and in
p3, positive at 0.02% cost and at 2x cost, luck p <= 0.05. Failing ONLY the luck test -> "PASSED all but luck test"
with a labelled candidate.pine. candidate.pine is written for EVERY idea whose pick passes the first screen.

## Luck tests
(a) t-test on R per trade (net % per trade where no fixed R), Bonferroni over the idea's versions and also over all
R6-T2 versions; (b) trade-order Monte Carlo 10,000; (c) slot-shuffle market null (lab_checks.slot_shuffle on the NQ
regular-hours minutes, start bar 1, each day's first bar keeps its real gap): ALL versions of ALL seven ideas are
re-run on each shuffled market (daily features rebuilt from the shuffled bars; Yahoo VXN/VIX stay real);
statistic = whole-window (Dec 2012-Dec 2025) Sharpe at MAIN cost; family-wise p = share of shuffles whose max over
every R6-T2 version >= the pick's real value; per-idea family-wise p also shown. Target 500 shuffles (fewer only if
time runs out; the count is reported). (d) Placebo day filter for every pick with a day filter (ideas 13, 15, 18,
and the dip context of 19): the same unfiltered trades, kept on random days with the same number of days kept in
each calendar year (2,000 draws; family-wise over the idea's filters); also a circular-shift variant (the real
filter mask shifted by a random 21..N-21 days, which keeps its clustering). (e) random-walk run of every simulator
shows no edge (pytest). Deflated Sharpe counts ALL rows of results/research_bots/TRIALS.csv.
Every version is logged to TRIALS.csv (bot R6-T2) in one append.

## Automation note
All seven trade (at least partly) between 09:30 and 16:00 New York = about 01:30-08:00 Sydney (summer) - the user is
asleep. They need TradingView alerts to a broker bridge or other automation; said on every result and script.
