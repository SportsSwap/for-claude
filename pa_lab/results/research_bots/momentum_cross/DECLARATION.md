# Momentum threshold cross (from the EA ForexLab reel) - DECLARATION

Written 2026-12-26, BEFORE any market data was loaded for this idea. Later changes only as dated addenda below.

## Source
Instagram reel, EA ForexLab, "Momentum Trading: The Logic Behind the Strategy" (sent by the user as a screen
recording; described to the lab from its frames). The reel says "Illustrative signals, not backtested results" and
gives no values for k or the threshold.
- Momentum M_t = P_t / P_(t-k) - 1 (close now vs close k bars ago).
- Two lines +theta and -theta. BUY when M crosses above +theta; SELL when M crosses below -theta.
- "Momentum fades": M falls back toward 0 while price still rises. "False signal": a buy that reversed and was
  closed by the sell.

## Exact rules (all versions)
- Bars: built from Dukascopy minutes over the whole trading day the CFD trades (like a TradingView MNQ1! chart with
  extended hours): 15-minute, 1-hour, 4-hour (bars anchored at 18:00 New York) and daily (18:00-17:00 New York day).
- M_t = close_t / close_(t-k) - 1.
- Threshold (so one rule works on any symbol and timeframe): theta_t = z x the standard deviation of M over the 200
  bars ending at t-1 (completed bars only). Fixed-percent thresholds would need re-tuning for every symbol and
  timeframe, so they are not in the grid.
- Cross above: M_(t-1) <= +theta_(t-1) and M_t > +theta_t. Cross below: M_(t-1) >= -theta_(t-1) and M_t < -theta_t.
- Orders: at the CLOSE of the bar where the cross is confirmed (market-on-close), filled at that close.
- Direction:
  - LS (the reel): cross above -> go long (closing any short); cross below -> go short (closing any long).
  - L: cross above -> buy; cross below -> sell to flat; never short.
- Exit:
  - opp: only the opposite signal closes a position.
  - fade ("momentum fades"): also close when M crosses back through 0 (long: M_t < 0; short: M_t > 0); then wait for
    a new cross.
- No stop and no target in the main grid (the reel has none). Report-only on the pick: a 3 x ATR(14) stop (fills on
  a touch, or at the open if price gaps through).
- Positions are held overnight and over weekends, as a TradingView strategy would. Any position is closed at the
  last close before a data gap longer than 5 days (DATA_HOLE_NOTE.md: Feb-May 2013).
- 1 contract, no pyramiding.

## Versions (144) and pick
Timeframe {15m, 1h, 4h, 1D} x k {10, 20, 50} x z {0.5, 1.0, 1.5} x direction {LS, L} x exit {opp, fade}.
- Pick on p1 only (Dec 2012 - Sep 2021) by the robust score: own Sharpe averaged with its grid neighbours
  (k one step either way, z one step either way, timeframe one step either way; same direction and exit).
  At least 30 p1 trades. Report how many of the 144 versions are positive in p1, p2, p3 and in all three.
- Baselines side by side (report only): buy and hold; plain momentum sign (theta = 0, same k, same exits) - this also
  shows what the threshold filter removes (rule 6: trades the theta filter skips vs keeps).

## Markets and costs
- Main: Nasdaq-100 (Dukascopy USATECHIDXUSD) at real MNQ cost 1.12 points a round trip ($2/pt). A reversal (LS)
  pays one round trip per position.
- Second market: S&P 500 (USA500IDXUSD) at MES cost 0.75 points ($5/pt), the pick unchanged.
- Also unchanged, report only: DAX, Nikkei, Russell 2000 (confirmation markets), gold (MGC 0.324 pts) and ASX 200
  (SPI AP 2.24 pts) from the round 8 data.
- Cost checks: 0.005% and 0.02% a round trip, 2x real cost, "bad fills" (+2 ticks a side on every market order),
  NNQ view (0.5-point tick).
- Fills: there are no limits or targets, so the TradingView-way count and the strict lab count are the same;
  this is said in the results.

## Periods
p1 Dec 2012 - Sep 2021 (pick here only), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - 31 Dec 2025. 2026 is never read:
it is the user's own TradingView test. Per-year results too.

## Reports
Real-cost Sharpe p1/p2/p3 (daily P&L), $ per year / per trade / worst month / worst drop / longest losing streak on
1 MNQ, without the best 1% of trades, buys vs sells, hold time, trades per year, how it would be placed from Sydney.

## Luck tests
Bonferroni t-test on points per trade (144 versions), 10,000 trade-order reshuffles for the drawdown range,
slot-shuffle market null (shuffle bar returns within blocks of the same time of day; family-wise max over all 144
versions), deflated Sharpe over all lab trials, and a random-walk run of the simulator that must show no edge.

## Pass bar (CLAUDE.md item 8)
First screen: p1 robust Sharpe < 0.3 at real cost = dead, no rescue filters.
Holds up: Sharpe >= 0.5 and positive in p2 and p3, positive at 0.02% cost, shuffle p <= 0.05. Failing only the luck
test is reported as "passed all but the luck test" and still gets a full write-up and script.

## Script
candidate.pine for the pick if it passes the first screen (else for the best version, labelled with its fate):
Pine v6, any symbol and timeframe, the vol-scaled threshold, inputs for k, z, direction and exit, title with the lab
status and "UNTESTED - needs to be backtested", MARKETS_GOLD_ASX.md and NNQ header rules, margin 0, Position size
Auto = 1 contract on futures.

## Addendum 2026-12-26 (before results): MNQ only
The user said the other markets do not need to be tested ("You don't have to run the tests on the others I think it
should be fine"). So the unchanged-pick runs on ES/MES, DAX, Nikkei, Russell, gold and the ASX are dropped. The
"second market" item of the pass bar is therefore not tested and is reported as "not run (user's choice)".
Everything else is unchanged.
