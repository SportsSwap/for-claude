# Tester R3-D1, daily "buy the dip" family: rules shared by ideas 1-8

Declared 2026-12-15 by tester R3-D1, BEFORE any market data (Yahoo or Dukascopy) was read for these ideas.
Each idea's DECLARATION.md points here and adds its own entry rules, versions and main (source) version.
Applies on top of /home/user/for-claude/CLAUDE.md, ../../BRIEF.md and ../BRIEF.md (with its 2026-12-15 addendum).
Code: scripts/research_bots/round3/d1_dip/ ; tests: tests/test_r3_d1_*.py. Later changes only as dated addenda below.

## When orders happen (can the user place them?)
Every entry and every non-stop exit is at the New York daily close (16:00 NY = about 08:00 Sydney in the
southern summer, 06:00 in the southern winter). The user can place these as market-on-close / at-the-settlement
orders after waking, or set them the evening before with an alert; stops are resting orders. No 09:30 NY action.

## Data
- Gate (stage 1): Yahoo daily ^NDX (main) and ^GSPC, 1993-01-04 .. 2012-11-30, raw open/high/low/close. Fetched with
  scripts/paper_strategies/fetch_yahoo.py's get() and cut at 2026-11-06 BEFORE saving (nothing later is kept).
  If a ^ series cannot be fetched, or more than 5% of its days have high == low or a missing open, QQQ
  (1999-03-10..) / SPY (1993-01-29..) are used instead (declared fallback). Days with missing prices are dropped;
  high/low are widened to include open and close.
- Minute stage (stage 2, only for gate survivors): Dukascopy 1-minute USATECHIDXUSD (Nasdaq-100, MNQ) and
  USA500IDXUSD (S&P 500, MES), read inside `lab.guard.unlock("final_test")` (LAB_UNLOCK=final_test, logged), never a
  day after 2026-11-06, prices rounded to the 0.25 tick. Daily bars = regular hours 09:30-15:59 NY (open = 09:30
  bar open, close = 15:59 bar close, high/low over those bars); days with fewer than 300 regular-hours minutes are
  dropped. Indicator warm-up: Yahoo ^NDX / ^GSPC daily bars before the first Dukascopy day are put in front of the
  series (no trades on them) so the 200-day average exists from the first Dukascopy day.
- Volatility (idea 8 only): Yahoo ^VIX, ^VXN (and ^VIX3M if needed) daily closes, cut at 2026-11-06; only the
  PRIOR day's close is used at a close (VIX settles 16:15 NY, after our 16:00 entry). Nasdaq uses ^VXN where it
  exists and ^VIX before that; S&P uses ^VIX. If none can be fetched, idea 8 uses only its realised-vol filters.

## Indicators (all from bars up to and including the signal day's close; no later bar is ever used)
SMA(n) of closes; RSI(n) = Wilder's RSI (first value = simple averages of the first n changes, then Wilder
smoothing); ATR14 = simple mean of the last 14 true ranges up to the signal day; IBS = (C - L) / (H - L) (no signal
if H == L); RV20 = standard deviation of the last 20 daily log close-to-close returns.

## Trades
- Long only, except idea 1's declared short family. 1 contract (1 MNQ on Nasdaq, 1 MES on S&P) per unit; the
  scale-in rules of idea 4 add declared extra units. One position at a time per version and market.
- Entry at the close of the signal day. If a position is closed at a close (not by a stop), a new signal at that
  same close may open a new trade (two round trips, both costs paid).
- Exit kinds (checked at each later close; "day h" = the h-th close after the entry close):
  time = out at the close of day H; pdh = first close above the prior day's high; ma5 = first close above SMA(5);
  ibs = first close with IBS > 0.8; rsi = first close with RSI(2) > 70; src = the idea's own source exit when it is
  none of these. Strength exits also leave at the close of day H at the latest (H = the "cap").
  Shorts mirror: pdl (close below the prior low), ma5 (close below SMA5), ibs (IBS < 0.2), rsi (RSI(2) < 30).
- Stop (every version has one): S = first entry price - k x ATR14 of the entry day (mirrored for shorts).
  k = 6 is the "wide emergency stop only"; k = 3 and 2 are ATR stops.
- R-target versions: stop k x ATR14 with k in {1, 2}, target T = entry + R x k x ATR14 with R in {1, 1.5, 2, 3},
  out at the close of day 10 if neither is hit; no strength exit.
- Standard exit grid "E71" (71 versions per entry setting):
  time with H in {1, 2, 3, 5, 7}; pdh, ma5, ibs, rsi each with cap H in {3, 5, 7, 15}; all of those with
  k in {6, 3, 2} = (5 + 16) x 3 = 63; plus the 8 R-target versions. Ideas with a distinct src exit add src with
  cap H in {3, 5, 7, 15} x k in {6, 3, 2} = 12 more ("E83").
- Fills. Daily bars (gate and the shuffle null): from the day after entry, open at or beyond the stop = filled at
  the open; else a low touching the stop = filled at the stop. Target: open beyond the target = filled at the
  open; else a high strictly ABOVE the target = filled at the target (touch-only variant: high >= target,
  reported). Stop and target both reachable inside one day = stop first. Minute path (stage 2): the same rules on
  every 1-minute bar after the entry minute, day and night (the futures trade ~23 h); same minute = stop first.
  Close exits are at the 15:59 bar close.
- Costs: gate main = 0.02% of price a round trip (0.005% also shown). Stage 2 main = real costs: MNQ 1.12 index
  points a round trip at $2 a point; MES 0.75 points at $5 a point; plus 0.005% and the 0.02% stress cost. Each
  extra unit pays its own round trip.
- R for the t-test and the trade-order Monte Carlo = net points of the position / ATR14 at entry (one unit's ATR,
  the same yardstick for every version).
- Sharpe = daily pnl in % of the entry price, booked on the exit day, zero on other days, x sqrt(252).

## Stage 1: the gate (Yahoo daily 1993-2012), declared survival rule
An idea (or each declared sub-rule) SURVIVES only if its declared MAIN (source) version makes money at 0.02% a
round trip on ^NDX AND on ^GSPC 1993-2012, AND at least half of all its versions make money at 0.02% on ^NDX.
Otherwise it is dead. No filter is added to rescue anything.

## Stage 2: minute data (gate survivors only)
- Periods p1 Dec 2012 - Sep 2021, p2 Oct 2021 - Jul 2024, p3 Aug 2024 - 6 Nov 2026 (entries counted by entry day).
- Pick on p1 ONLY: robust score = own p1 Sharpe at real MNQ cost averaged with its +/-1-step neighbours on every
  ordered setting (thresholds, lookbacks, filter on/off, cap H, stop k, target R), never across exit kinds, sides,
  patterns or ladders (those are categorical). Versions with fewer than 30 p1 trades cannot be picked.
  Nasdaq is the main market: the pick is made on NQ (ideas 7 and 8: on the pooled NQ+ES equal-weight % pnl).
  The S&P runs the NQ pick unchanged (its own grid shown too).
- First screen: pick's p1 Sharpe at real cost < 0.3 = dead. Also reported: how many versions are positive in p1.
- Holds up (pass bar) only if ALL: Sharpe >= 0.5 and profitable in p2 and in p3 at real MNQ cost; >= 30 trades
  in each period; profitable at 0.02%; slot-shuffle family-wise p <= 0.05; Bonferroni t-test p <= 0.05; deflated
  Sharpe probability >= 0.95; profitable unchanged on 2 of 3 confirmation markets
  (results/confirmation_markets/DECLARATION.md); beats holding MNQ risk-adjusted (Sharpe over the same span).
- Reported for the pick (and the S&P run): p1/p2/p3 and per year; dollars per 1 contract per year, worst month,
  worst drop, longest losing streak, without the best 1% of trades, buys vs sells; per unit and per position for
  scaled rules; target touch-only variant for R versions; trades removed by any filter (CLAUDE.md item 6).

## Luck tests (only for a pick that passes the first screen)
(a) t-test on R per trade, Bonferroni x (all D1 versions + every row in ../../TRIALS.csv by other testers).
(b) trade-order reshuffle Monte Carlo, 10,000.
(c) slot-shuffle null for daily bars: from the first p2 day on, every day takes the moves (gap from the last close,
    high/low/close against its open) of a random p2+p3 day (lab_checks.slot_shuffle with one slot and one "day", so
    gaps are shuffled too); this keeps the drift and the size of daily moves but kills day-to-day dependence, which
    is exactly what a dip-buyer claims to use. 1,000 shuffles. Statistic: p2+p3 Sharpe at real cost on the daily-bar
    simulator (real value from the same simulator on the real daily bars). Family-wise p = max over ALL versions of
    ALL eight D1 ideas in each shuffle (also shown: single p, and family-wise over the picks only).
(d) random-walk runs of both simulators (daily and minute path) must show no edge (tests + synthetic report).
(e) deflated Sharpe (Bailey & Lopez de Prado) counting all D1 versions and all other TRIALS.csv rows.

## Logging
Every version run is appended to ../../TRIALS.csv (bot = R3-D1) in one write per run, with its data window.

## Addendum 2026-12-15 (written while coding the simulator, BEFORE any market data was read)
- Clarifications (no rule changed): after a stop or target exit (both happen during a day, not at the close) no new
  trade opens at that day's close; a signal on the last day of the data opens nothing (it could not be closed).
  F2's SMA(10) is the average of the 10 prior-day implied-vol closes ending with the one being compared.
  An implied-vol day missing on Yahoo takes the last known close (forward fill).
