# Intraday momentum threshold cross (short-timeframe version of #54) - DECLARATION

Written 2026-12-26, BEFORE any 1/5-minute results were looked at. (The 15-minute rows of the #54 grid were already
seen: long-only, opposite-signal exit, 24h, all 9 k/z settings positive in every period, Sharpe ~0.55/0.46/0.66, ~200
trades a year. That is why 15m is included and why the new parts below are aimed at costs and night-time noise.)
The user asked (2026-12-26): "is there a way you can test a new strategy like it or switch it up to get one that works
for those time frames [1, 5, 15 minutes] and add it under as a new code for the shorter time frame?"

## Base rule (as #54)
M_t = close_t / close_(t-k) - 1; theta_t = z x stdev of M over the 200 bars ending at t-1 (completed bars only);
buy at the close of the bar where M crosses above +theta; sell to flat at the close where M crosses below -theta.

## What is new (aimed at short bars; lab lessons: intraday edges that FOLLOW moves survive, fades and shorts on stock
## indices lose, costs kill small moves - round 5 noise area, round 7 opening drive, momentum_cross REGIMES.md)
1. Session: S1 = New York day trade only - signals 09:30-15:55 New York, everything flat at the 16:00 close (no
   overnight); S2 = whole futures day (as #54, positions held overnight).
2. Trend filter: F0 none; F1 only buy when the DAILY momentum is up (completed daily close / close 20 days earlier - 1
   > 0, read from the previous completed day only); F1 also allows shorts in LS mode only when daily momentum is down.
3. Direction: L long only; LS long and short (shorts only with F1 down-days, else LS = L for F0 is skipped).
4. Higher z values to cut trades (cost per trade matters more on short bars).
No stop, no target (as #54). Report-only on the pick: 1.5 x ATR(14) stop; a 15:00-cut-off for new entries.

## Versions
Timeframe {1m, 5m, 15m} x k {10, 20, 50} x z {1.0, 1.5, 2.0} x session {S1, S2} x filter {F0, F1} x dir {L, LS*}
where LS only exists with F1 -> per timeframe 3 x 3 x 2 x (F0-L, F1-L, F1-LS) = 54; total 162 versions.
Pick on p1 only by the robust neighbour score (k, z, timeframe one step; same session/filter/dir), at least 30 p1
trades. Report how many are positive per period and in all three, by timeframe.

## Costs and fills
Real MNQ 1.12 points a round trip ($2/pt) main; 0.005%, 0.02%, 2x cost, bad fills (+2 ticks a side), NNQ view.
Orders at the bar's close, filled at that close (market on close of the bar); the 16:00 exit at the 15:59 bar close.
No limits or targets: TradingView-way and strict lab fills are the same. Data hole: flat before any gap > 5 days.
Data: Dukascopy NQ minutes Dec 2012 - 31 Dec 2025 (2026 never read); note the 2015-early 2018 overnight data gap
(VERIFY.md of momentum_cross) - S1 is not affected, S2 is.

## Periods, reports, luck tests, pass bar
As momentum_cross/DECLARATION.md: p1 Dec 2012 - Sep 2021 (pick), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - Dec 2025;
$ per year / per trade / worst month / worst drop / losing streak on 1 MNQ, without best 1%, buys vs sells, hold time,
trades a year, Sydney placing; Bonferroni (162), 10,000 MC, slot-shuffle family-wise over all 162 (shuffle within the
same time-of-day slot and year), deflated Sharpe, random walk; compare with buy-and-hold MNQ and with the #54 pick.
Also report what F1 and S1 each remove (trades skipped vs kept). Pass bar CLAUDE.md item 8; first screen p1 robust
< 0.3 = dead. Failing only the luck test = full write-up and script.

## Script
candidate_intraday.pine for the pick if it passes the first screen (else the best near-miss, labelled with its fate):
Pine v6, any symbol, the chart timeframe is the bar size, inputs for session / filter / direction, title with the lab
status and "UNTESTED - needs to be backtested" (<= 120 chars), NNQ and MARKETS_GOLD_ASX.md rules (S1 = that market's
own day session on gold/ASX charts), margin 0, Position size Auto = 1 contract.

## Addendum 2026-12-26 (tester, BEFORE any grid result was run): how the wording is read in code
Reason: the declaration leaves a few mechanics open; they are fixed here before results so they cannot be tuned.
No rule, version or pass-bar item changes.
- Bars: 1m = the Dukascopy minutes themselves; 5m and 15m built from them, anchored at 18:00 New York (= clock
  aligned); minutes in the 17:00 New York hour dropped (as #54). M and theta are computed on ALL bars of the chart
  (the 24-hour series, like an MNQ1! chart), for S1 too; S1 only limits when positions may be open.
- S1 entry window: a signal bar may open a position if it STARTS at or after 09:30 and CLOSES at or before 15:55 New
  York (so the last entry bar closes 15:55 on 1m and 5m, 15:45 on 15m). Exits by the opposite cross can happen at
  any S1 bar. Everything is closed at the close of the bar that ends at 16:00 (the 15:59 / 15:55 / 15:45 bar); if a
  day's data stops earlier (half days, missing minutes), at the last bar of that day ending at or before 16:00.
- F1 daily momentum: the daily bar is #54's 18:00-17:00 futures day; for every bar of session day d the value used
  is close(d-1) / close(d-21) - 1 (trading days in the data), i.e. the previous completed day only. Up = > 0,
  down = < 0 (exactly 0 or not yet available = neither, no entry for F1).
- F1 blocks ENTRIES only: a long is opened only on an up day; in LS a short is opened only on a down day. Exits are
  never filtered (a cross below always closes a long, a cross above always closes a short); a reversal happens only
  when the new side is allowed that day, otherwise the position just goes flat.
- Robust neighbours: one step in timeframe (1m-5m-15m), k (10-20-50) or z (1.0-1.5-2.0), within the same
  session / filter / direction group (6 groups of 27). Pick needs >= 30 p1 trades.
- Slot shuffle: each 1-minute close-to-close log move is swapped with a random one from the same calendar year and
  the same minute of the 18:00-17:00 day (the move across the 2013 hole stays in place); 5m / 15m / daily closes are
  rebuilt from the shuffled 1-minute closes and F1 is recomputed from the shuffled daily closes. Only closes matter
  to the grid (no stop). Statistic: whole-span daily Sharpe at real MNQ cost; family-wise max over all 162.
  1,000 shuffles (fixed now for compute time: one shuffle re-runs 162 versions on ~3.9 million 1-minute bars).
- Random walk: the whole 162-version grid on 6 driftless 24-hour random-walk minute paths (lab_checks), zero cost.
- "Gross" (zero cost) is also run for every version to show whether costs are what kills 1m / 5m.

## Addendum 2026-12-26 (tester, after the grid and the independent check; nothing here changes the pick)
- Correction: the line above "S1 is not affected, S2 is" by the 2015-early 2018 overnight data gap is wrong. M uses
  the k bars before each candle and the threshold the 200 before that, and both reach back into the night, so the
  New York-day (S1) versions are affected too (their signals are computed on a 24-hour series with missing nights).
- Pass bar: CLAUDE.md item 8 is read as in rounds 7 and 8 (and momentum4's clarification): Sharpe >= 0.5 in BOTH p2
  and p3 at real cost (and positive), positive at 0.02%, shuffle p <= 0.05. A version failing only one non-luck item
  is a NEAR-MISS. The report-only checks (ATR stop, 15:00 cut-offs) are never used to rescue a fail.
- Slot shuffle: cut from 1,000 to 200 draws in total (over all 162 versions), to free processor time for the other
  testers; the pick's status no longer hinges on it (see the pass-bar line above). The 84 draws already done are
  kept (seeds 1-4, 21 each) and 116 more were drawn with new seeds (5-7).
- Filter reports (item 6): trades are split at ENTRY time (kept = the filter allowed the entry bar), not by whether
  the filtered version held the position at some later bar (the first report used that hindsight split).
