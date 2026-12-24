# R8-T3 common declaration (written 2026-12-24, BEFORE any ASX or US minute data was read for these ideas)

Tester R8-T3 ("t3", TRIALS.csv name `r8t3`), round 8, SHORTLIST items 12-15: the ASX 200 in the user's own Sydney day.
Each idea folder has its own DECLARATION.md with the exact rules and grid; this file holds what they share. Later
changes only as dated addenda. Rulebook: CLAUDE.md, round8/COMMON_RULES_TESTERS.md (round 6/7/8 additions),
round6/7/8 BRIEF.md, round8/DATA.md + DATA_COVERAGE.md, MARKETS_GOLD_ASX.md.

## Data (everything cut at 31 Dec 2025; nothing from 2026 is read or logged)
- ASX: Dukascopy AUSIDXAUD 1-minute bid bars (ASX 200 CFD, follows the SPI futures hours) from
  vendor_input/dukascopy_r8/ASX_1m_backadjusted.parquet via scripts/research_bots/round8/r8_markets.py, Sydney time
  (DST handled by the tz conversion). Starts 7 Jan 2013 (Dukascopy has nothing earlier), so ASX p1 = Jan 2013 - Sep 2021.
- US: Dukascopy USA500IDXUSD (ES) and USATECHIDXUSD (NQ) minutes via round-5 r5m_data.load_minutes inside the logged
  unlock (LAB_UNLOCK=final_test + lab.guard.unlock("final_test")), cut at 1 Jan 2026 00:00 New York.
- Yahoo daily (cut 31 Dec 2025): ^AXJO (ASX 200 cash index, from 1992; old-years gate for the daily calendar rule),
  ^AXVI (ASX volatility index XVI, from 2008; stretch gate), ^VIX (fallback when ^AXVI is missing).
- Holes: a gap in the ASX minutes longer than 120 h (5 days) is a hole: any position is closed at the last close
  before it and no signal uses a "previous day" across it. NQ/ES: the 22 Feb - 22 May 2013 hole -> no US-conditioned
  signal can use a US day inside it.

## ASX clock and day table
- A bar labelled hh:mm covers hh:mm:00-:59 Sydney. "The price at hh:mm" P(hh:mm) = close of the last bar that starts
  before hh:mm on that Sydney date's day session (09:50-16:30), missing minutes forward-filled inside the session
  (flat at the last close). The day's close C(d) = P(16:30) (the 16:29 bar's close; 14:29 on early-close days).
  A clock price before the session's first bar does not exist -> the day is skipped by any rule that needs it.
- ASX day = a Sydney date whose day session has >= 200 bars (r8_markets.day_sessions default). Previous ASX day d-1 =
  the ASX day before it, only if no hole (> 120 h) lies between them.
- Thin data rule (round 8 common prompt): a signal day is SKIPPED if the window the rule needs has bars in fewer than
  80% of its minutes (each idea names its window). Skipped days are counted and reported per year; every result is
  also shown per year so a thin year (2015 especially) cannot carry or sink it.
- ATR14 (ATR20 where an idea says so) = simple mean of the last 14 (20) completed day-session true ranges,
  TR = max(H, C(d-1)) - min(L, C(d-1)), known before day d opens.
- Some sessions start at 10:00 / 10:05 / 12:00: a rule uses the price at its own clock time if the session has
  started by then (forward-fill), otherwise the day is skipped.
- 2025: the ASX moved from the staggered alphabetical open (10:00-~10:09) to one simultaneous open on 23 Jun 2025.
  Rules anchored at 10:10 are reported for 2025 H1 (to 20 Jun) and H2 (from 23 Jun) separately.

## US clock
- NY RTH day = 09:30-16:00 New York (close = the 15:59 bar close), H/L over the RTH bars. IBS = (C - L) / (H - L).
  "Down day" = RTH close below the previous RTH close.
- The US day "before" ASX day d = the RTH session of the New York date one calendar day before d (Tue-Fri ASX days)
  or the Friday before (Monday ASX days); its 16:00 NY close is 06:00-08:00 Sydney on d. If that US session does not
  exist (US holiday, data hole), rules that need the US condition take no trade that day (and the US-free versions of
  the same family skip it too where the idea says so).
- US prices at a Sydney clock time = close of the last ES/NQ minute before that UTC instant (forward-filled, at most
  6 hours stale, else missing).

## Fills (CLAUDE.md item 2) - the strict lab way is used to PICK
- Entries at a clock time fill at P(time) (a market order at that bar close). Protective stops fill on a touch at the
  stop, or at the bar's open if it opens beyond the stop. Limits and targets fill only if a bar trades one tick
  (1 SPI point) THROUGH the level (a "touch" variant is reported). Inside one bar a stop is hit before a target. If a
  limit-entry bar also reaches the stop, the trade is stopped in that bar.
- "TradingView way" (CLAUDE.md 2026-12-23 note, not yet confirmed by the user, reported beside every pick, never
  used to pick): limits/targets fill on a touch; when one bar reaches both stop and target, the bar is walked
  O-H-L-C if its open is nearer its high, else O-L-H-C. Where the two disagree it is said plainly.
- One position at a time per version. Every trade is flat by the rule's exit time (or at the next ASX day for the
  one-night idea 13 and the two-week idea 15).

## Costs and dollars (state the contract on every number)
- MAIN (used to pick): SPI 200 AP, A$25 a point, 1 point slippage + A$3 commission a side = 2.24 points a round trip.
- Mini SPI AM, A$5 a point, same rule = 3.2 points a round trip (reported beside AP).
- Also: 0.005% and 0.02% a round trip (as % of price), 2x AP cost (4.48 pts), "bad fills" = AP cost + 2 points
  (2 ticks) on every stop and market / at-a-clock-time fill (limit/target fills unchanged).
- MES hedge leg (idea 13): 0.75 S&P points a round trip per MES ($5/pt), bad fills +0.5 pt a side.
- A$ dollars per 1 contract: per year, worst month, worst drop, longest losing streak, without the best 1% of trades,
  buys vs sells, average A$ a trade, hold time, per-year table. No currency conversion (A$ for SPI, US$ for MES).
- NNQ/NES views do not apply to these ASX-only rules (the mini SPI is the small-contract view).

## Periods, Sharpe, pick, screen, pass bar
- p1 = 7 Jan 2013 - Sep 2021 (pick here only), p2 = Oct 2021 - Jul 2024, p3 = Aug 2024 - 31 Dec 2025.
- Daily Sharpe = mean / sd of the daily % pnl on every ASX day of the period (zeros included) x sqrt(252). A trade's
  whole result is booked on its exit day.
- Pick: the version with the best robust p1 score (own AP real-cost Sharpe averaged with its +/-1 neighbours on every
  grid axis, neighbours only inside the same family), among versions with >= 20 p1 trades (calendar idea: >= 5,
  stated). Mirrors / report-only rows are counted but never picked. Report how many versions are positive in each
  period and in all three.
- First screen: the pick's own p1 AP real-cost Sharpe < 0.3 -> dead, no rescue filters.
- Holds up only if: Sharpe >= 0.5 AND profitable in p2 and p3 at real AP cost, profitable at 0.02% in p2 and p3,
  luck p <= 0.05 family-wise, >= 30 trades per period ("too few to judge" otherwise), better risk-adjusted than holding
  the ASX (reported). Failing ONLY the luck test = "PASSED all but luck test" (kept, labelled script).

## Luck tests (for any pick that passes the first screen; random walk for every simulator)
(a) t-test on net % per trade; Bonferroni n = versions of the idea, and a second figure over all 230 t3 versions (175 + 27 + 22 + 6);
    deflated Sharpe counting all rows of results/research_bots/TRIALS.csv.
(b) 10,000 trade-order reshuffles (worst drop, A$ on AP).
(c) Market-structure null, family-wise (max over ALL versions of the idea in each draw, mirrors included):
    signal ideas 12, 13, 15 -> random-day placebo: every real signal keeps its own parameters (side, gap size in ATR,
    target/stop distances in ATR) but is moved to a random eligible ASX day of the same calendar year, 1,000 draws;
    intraday follower idea 14 -> the round-7 slot shuffle (lab_checks.slot_shuffle) on the forward-filled 09:50-16:29
    day-session grid, 200 draws. Statistic: the all-period AP real-cost Sharpe (p2+p3 figure also shown).
(d) Random-walk runs of every simulator (lab_checks.random_walk_bars, 24h driftless, used as both the ASX and the ES
    minutes) must show no edge.
Every version is logged in results/research_bots/TRIALS.csv (bot r8t3) in ONE append.

## How the user places these from Sydney
All four ideas run inside the ASX day session (09:50-16:30 Sydney) or at its close, so they can be placed BY HAND
while the user is awake: check the US close at breakfast (06:00-08:00 Sydney), orders at 10:10 / the afternoon,
resting stop/limit/target orders where a rule has them. Each RESULTS.md says exactly how.

## Pine
candidate.pine for every idea whose pick passes the first screen: Pine v6, title <= 120 characters with the lab
status, MARKETS_GOLD_ASX.md Market block (Auto -> ASX SPI 09:50-16:30 Sydney) + "Volatility index" Auto (ASX:XVI),
US reference symbol input (default CME_MINI:ES1!), margin 0, Position size Auto = 1 contract, History symbol rule,
`x != na` never used. Nothing goes into pa_lab/tradingview/.
