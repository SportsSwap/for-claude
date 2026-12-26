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
