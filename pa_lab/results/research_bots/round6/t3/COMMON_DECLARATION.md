# R6-T3 common declaration (written 2026-12-20, BEFORE any market data was read for these ideas)

Tester R6-T3, round 6, SHORTLIST ideas 20-25 (pullbacks in trend on 5m-1h). Every idea folder has its own
DECLARATION.md with its exact rules and grid; this file holds what they share. Later changes only as dated addenda.

## Data (all cut at 31 Dec 2025; nothing from 2026 is read or logged)
- Dukascopy 1-minute CFDs: USATECHIDXUSD (Nasdaq-100 -> MNQ, main) and USA500IDXUSD (S&P 500 -> MES, check),
  Dec 2012 - 31 Dec 2025, read through the lab's logged unlock (LAB_UNLOCK=final_test), using the round-5 parquet
  copy that is already cut at 1 Jan 2026 00:00 New York.
- Sessions 18:00-17:00 New York, labelled by their end date, weekdays only. Base bars = 5 minutes. Bar sizes 5, 10,
  15, 30, 60 minutes are built from the base bars anchored at 18:00 NY (so 30m bars end at :00/:30 and 1h bars end
  on the hour, as TradingView shows MNQ1!/MES1!). Indicators run on the continuous 23-hour series.
- Daily values (SMA50/200, 1/3/12-month returns, daily range, NR4): the 09:30-16:00 NY day built from the minutes
  (close = the last minute before 16:00), spliced in front with Yahoo ^NDX / ^GSPC daily closes before Dec 2012
  (scaled to join), so long look-backs are defined from the start. A bar of session D only sees daily values of
  days BEFORE D (completed days; no look-ahead). VXN (Nasdaq) / VIX (S&P): Yahoo prior-day close (date < D).
- Volume: the CFD minutes carry Dukascopy's own CFD volume, NOT CME volume. Any volume rule here is a
  "Dukascopy volume proxy" and is labelled so; the user's TradingView check uses real CME volume.

## Fills (CLAUDE.md item 2; the round-3 S1 engine, re-built on 5-minute base bars)
- Entries "at the close" fill AT that bar's close. Stop entries fill on a touch (or at the open if gapped through),
  only inside 09:30-16:00 NY, live for the declared number of bars, cancelled if the setup bar's other extreme
  breaks by a tick first or a newer signal appears. A stop entry that reaches its stop in the fill bar is stopped.
- Protective stops fill on a touch, or at the open if gapped through. Targets fill only if price trades 1 tick
  THROUGH (touch-fill variant reported). Inside one base bar the stop is assumed hit before the target.
- Trailing stops, signal exits (at a bar close) and time stops act from the bar after entry. Intraday ideas are
  flat at the 16:00 close. Every trade is out after 10 sessions at most (the user: holds up to ~2 weeks).
- One position at a time per version. Tick 0.25.

## Costs and dollars
Main: real MNQ cost 1.12 Nasdaq points a round trip ($2/point; $1.24 commission + 1 tick each side) and MES
0.75 S&P points ($5/point). Also 0.005% and the 0.02% stress cost a round trip. Dollars per 1 contract: per year,
worst month, worst drop, longest losing streak, without the best 1% of trades, buys vs sells, hold time.

## Periods, pick, screen, pass bar
- p1 = Dec 2012 - Sep 2021 (pick here only), p2 = Oct 2021 - Jul 2024, p3 = Aug 2024 - 31 Dec 2025. Per-year table.
- Pick per idea: the version with the best robust p1 score (own real-cost daily Sharpe averaged with its +/-1 grid
  neighbours on every grid axis), among versions with >= 30 p1 trades. Report how many versions are positive.
- First screen: the pick's own p1 real-cost Sharpe < 0.3 -> dead, no rescue filters.
- Holds up only if: Sharpe >= 0.5 AND profitable in both p2 and p3 at real MNQ cost, profitable at 0.02% in p2 and
  p3, and the luck test (family-wise slot shuffle) p <= 0.05. S&P 500 result of the same version reported.
  Failing ONLY the luck test = "PASSED all but luck test" (kept, with a labelled script).

## Luck tests (CLAUDE.md item 7)
(a) t-test on R per trade, Bonferroni allowance = all rows of TRIALS.csv (incl. mine);
(b) trade-order reshuffle Monte Carlo, 10,000, worst drop in $;
(c) slot-shuffle market-structure null: the 5-minute base bars are slot-shuffled (lab_checks.slot_shuffle; slot =
    5-minute time of day in the session) over the whole span; daily values are rebuilt from the shuffled bars
    (VXN/VIX stay real); EVERY version of ALL SIX ideas is re-run; family-wise p = share of shuffles whose max
    p2+p3 real-cost Sharpe over all versions >= the pick's real one; also the re-pick null (p1 pick re-made in each
    shuffle). At least 100 shuffles (200 if time allows).
(d) deflated Sharpe (Bailey & Lopez de Prado) counting ALL rows of TRIALS.csv;
(e) the whole grid on a driftless random walk (lab_checks.random_walk_bars) must show no edge;
(f) for a long-only pick: a random-entry placebo (same number of entries per year at random bars of the same
    allowed hours, same exits; 1,000 draws) - the "is it just long in a bull market" check.
Every version run is logged once in results/research_bots/TRIALS.csv (bot R6-T3).

## Pine
candidate.pine for every idea whose pick passes the first screen, titled with its lab status, following the
round-6 BRIEF Pine rules (any MNQ/MES/NQ/ES/QQQ/SPY intraday chart, margin 0, Position size input, costs 0.003% +
1 tick default, daily values via request.security(..., "D", x[1], lookahead_on), sessions as inputs).
