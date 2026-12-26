# Intraday momentum threshold cross (1 / 5 / 15-minute version of #54) - RESULTS (2026-12-26)

Rules and grid exactly as in DECLARATION.md (committed before any 1/5-minute result) and its addendum of 2026-12-26
(how the wording is read in code, written before the grid was run). NQ/MNQ only. Data: Dukascopy Nasdaq-100 minutes,
3 Dec 2012 - 31 Dec 2025. 2026 was never read: it is your own TradingView test.

## In plain words
- You asked why the 4-hour momentum cross does not work on 1, 5 and 15-minute charts, and for a version that does.
  The lab ran 162 versions: 1m / 5m / 15m x 3 k x 3 z x "New York day only" (S1) or "whole futures day" (S2) x
  three kinds (no filter long-only, daily-trend filter long-only, daily-trend filter long-and-short).
- **1-minute does not work, because of costs.** Before costs most 1-minute versions make a little money (48 of 54
  positive in 2013-21). But a 1-minute trade makes only about 0.4-0.9 Nasdaq points on average, and one MNQ round
  trip costs 1.12 points. After costs only 2 of 54 are positive in 2013-21, and only 2 in all three periods.
- **5-minute half works.** Costs eat about a third of the gross profit over the whole span, and about 60% in 2013-21
  (when NQ was cheaper, so the fixed 1.12-point cost was a bigger share of each move).
  29 of 54 are positive in all three periods after costs.
- **15-minute works best.** 37 of 54 are positive in all three periods after costs, and costs take only ~10% of the
  profit on the whole-day versions.
- **The "New York day only, flat at 16:00" idea did not help** on 5m and 15m (worse than holding overnight in 18 of 27
  matched pairs each). It only "helps" on 1m because it cuts the number of trades (fewer costs), not because the
  day session is better. A large part of the profit is made overnight.
- **The daily-trend filter** (only buy if the daily close is above the close 20 days ago) is a coin flip across the
  whole grid (better in 19 of 54 long-only pairs; 1 of 18 on 1m). On the pick it does NOT remove losers: the trades
  it blocks still made money on average (+5.8 points), just less than the ones it lets through (+25.6 points).
- **Shorts still lose**, even when only taken in daily down-trends.
- **The pick** (chosen on 2013-Sep 2021 only): **15-minute candles, k = 50, z = 1.5, whole futures day, daily-trend
  filter on, long only.** Sharpe 0.95 (2013-21), 0.94 (Oct 2021-Jul 2024), 0.43 (Aug 2024-Dec 2025). **About $1,760 a
  year and $42 a trade on 1 MNQ.** Worst drop about $4,750. About 42 trades a year. **Held about 2 days (median 54
  hours)** - so this is a short swing trade on 15-minute candles, not a day trade.
- **Not better than simply holding MNQ** on risk-adjusted return (whole span 0.88 vs 0.90) and it earns about half as
  much ($1,760 vs $3,390 a year). Its plus: well under half the worst drop ($4,750 vs $11,770), and it made money in
  2022 (+$910) when holding lost $10,800 and #54 lost $4,100.
- **Compared with #54** (4h, the parent pick): similar Sharpe (0.88 vs 0.84 whole span), less money ($1,760 vs $2,410
  a year), smaller worst drop ($4,750 vs $5,950). The two are only partly alike (daily correlation 0.52): run together
  on 1 MNQ each, Sharpe 0.98, about $4,170 a year, worst drop $8,690.
- **Luck tests:** the pick fails. On shuffled markets (each year's 1-minute moves kept at the same time of
  day, but in random order) the same rule still gets a median Sharpe of 0.50 against the real 0.88: single p 0.06,
  family-wise p 0.35 (200 shuffles). Bonferroni and deflated Sharpe also fail. One thing is new compared with #54:
  the **New York-day versions beat their shuffled copies clearly** (shuffled Sharpe about 0, real 0.5-0.7 for the
  best; 45 of 81 S1 versions have single p <= 0.05). That hints at real short-term momentum inside New York hours. But
  no version passes the family-wise test, and those S1 versions are weak in 2013-21 (p1 robust scores 0.0-0.4).
- Verdict: **NEAR-MISS (p3 Sharpe 0.43, under the 0.5 bar)**. It also fails the luck tests and is not
  better than holding MNQ. It passes p1 Sharpe, positive in p2 and p3, the 0.02% cost and the random-walk check.
  The report-only entry cut-offs were not used to rescue it.
  Script: candidate_intraday.pine (labelled with this status).

## Pass bar (CLAUDE.md item 8)
| Check | Result | |
|---|---|---|
| First screen: p1 robust Sharpe >= 0.3 at real cost | 0.85 | PASS |
| Sharpe >= 0.5 (p1, real cost) | 0.95 | PASS |
| Sharpe >= 0.5 in p2 and in p3 (as judged in rounds 7 and 8) | p2 0.94, **p3 0.43** | **FAIL (near-miss)** |
| Positive in p2 and p3 | 0.94 and 0.43 | PASS |
| Positive at 0.02% cost | 0.95 / 0.89 / 0.35 | PASS |
| Slot-shuffle luck test p <= 0.05 (family-wise over all 162) | family-wise p 0.35; single p 0.06 (200 shuffles) | FAIL |
| Bonferroni t-test (162 versions) | points per trade t 2.67, p 0.008 -> 1.0 after x 162 (in %: t 3.06, p 0.0023 -> 0.38) | FAIL |
| Deflated Sharpe | ~0 counting all 288,668 lab trials; 6.6e-11 counting only these 162 | FAIL |
| Beats simply holding MNQ, risk-adjusted | 0.88 vs 0.90 (p1 0.95 vs 1.05; better in p2 0.94 vs 0.53; worse in p3 0.43 vs 0.94) | FAIL |
| Random-walk run shows no edge | yes (below) | PASS |

Fills: there are no limit or target orders (all orders are at a candle's close; the stop is report-only and fills
on a touch or at the open), so the TradingView way of counting fills and the strict lab way give the same result.

## All 162 versions (grid_162.csv)
- Positive at real MNQ cost: p1 84, p2 127, p3 125, **all three 68**, whole span 102. Before costs (gross): p1 156,
  p2 159, p3 139, all three 132, whole span 160. At the 0.02% stress cost: all three 47.
- First screen: the pick's robust score is 0.85 (>= 0.3), so it is not dead.

### By bar size (54 versions each): is it the costs?
| | 1m | 5m | 15m |
|---|---|---|---|
| Positive p1 / p2 / p3 after costs | 2 / 27 / 38 | 33 / 47 / 49 | 49 / 53 / 38 |
| Positive p1 / p2 / p3 before costs | 48 / 53 / 48 | 54 / 52 / 50 | 54 / 54 / 41 |
| Positive in all three: after / before costs | **2 / 43** | 29 / 48 | 37 / 41 |
| Average Sharpe p1 / p2 / p3 after costs | -1.64 / -0.10 / 0.26 | 0.11 / 0.57 / 0.58 | 0.36 / 0.73 / 0.21 |
| Average Sharpe p1 / p2 / p3 before costs | 0.39 / 0.60 / 0.82 | 0.65 / 0.75 / 0.73 | 0.61 / 0.80 / 0.27 |
| Median points per trade before costs, p1 / p2 / p3 (cost 1.12) | **0.39** / 1.13 / 1.90 | 1.77 / 4.74 / 5.69 | 3.40 / 12.9 / 6.36 |
| Median trades a year | ~890 | ~240 | ~94 |
| Versions with p1 Sharpe >= 0.5 and positive p2 and p3 | 0 | 9 | 19 |
| Best robust score (version) | 0.06 (1m k50 z2 S2 F0 L) | 0.66 (5m k50 z2 S2 F1 L) | 0.85 (the pick) |

So yes: **on 1 minute it is the costs.** The typical 1-minute trade earns less than one round trip costs. 1m looks
better in p3 (38 of 54 positive) only because NQ is now ~20,000 points, so the fixed 1.12-point cost is a smaller
share of each move; in 2013-21 (NQ 2,700-15,000) it lost almost everywhere. On 5 minutes costs take about a third of the gross points (about 60% in 2013-21); on
15 minutes they matter little (2x costs on the pick: Sharpe 0.95 -> 0.85 in p1).

### What S1 (New York day only) and F1 (daily trend) do across the grid (matched pairs, whole-span Sharpe, real cost)
| | 1m | 5m | 15m |
|---|---|---|---|
| S1 better than S2 (same k, z, filter, direction) | 24 of 27 (avg +0.66) | 9 of 27 (avg -0.11) | 9 of 27 (avg -0.17) |
| ... before costs | avg -0.16 | avg -0.04 | avg -0.07 |
| F1 better than F0 (long only, same k, z, session) | 1 of 18 (avg -0.27) | 9 of 18 (avg 0.00) | 9 of 18 (avg -0.01) |
S1 wins on 1m only because it trades less (fewer costs); before costs it is worse everywhere. F1 is neutral
across the grid; on the pick it raises the Sharpe by skipping weaker trades (below), which is partly why that version
came out on top.

By group (mean p1 / p2 / p3 Sharpe over all three bar sizes, real cost; versions positive in all three):
S1 no filter long -0.22 / 0.71 / 0.38 (14); S1 F1 long -0.43 / 0.67 / -0.06 (8); S1 F1 long+short -0.42 / 0.49 / 0.05 (6);
S2 no filter long -0.19 / 0.15 / 0.72 (16); S2 F1 long -0.27 / 0.41 / 0.75 (18); S2 F1 long+short -0.81 / -0.04 / 0.26 (6).

### Top robust scores (p1 only), Sharpe p1 / p2 / p3
1. 15m k50 z1.5 S2 F1 L 0.85: 0.95 / 0.94 / 0.43 (the pick)
2. 15m k20 z2 S2 F1 L 0.84: 0.69 / 0.98 / 0.57
3. 15m k50 z2 S2 F1 L 0.79: 0.87 / 1.10 / 0.22
4. 15m k50 z1 S2 F1 L 0.79: 0.69 / 1.13 / 0.57
5. 15m k10 z2 S2 F1 L 0.79: 0.99 / 0.28 / 0.71 (also the best raw p1 version)
The pick's 4 neighbours are all positive in every period: 5m k50 z1.5 0.87 / 0.61 / 1.31; 15m k20 z1.5 0.89 / 0.57 /
0.16; 15m k50 z1 0.69 / 1.13 / 0.57; 15m k50 z2 0.87 / 1.10 / 0.22. A broad plateau, not a lone spike.
The same settings without the filter (15m k50 z1.5 S2 F0 L, the #54 grid's 15m row) give 0.65 / 0.67 / 0.79.

## The pick in dollars (1 MNQ, real cost, Dec 2012 - Dec 2025)
- 549 trades (356 / 119 / 74 in p1 / p2 / p3), all buys. Win rate 43%. Total $23,068.
- **$1,764 a year, $42 a trade.** Worst month -$1,601. Worst drop -$4,750 (daily mark to market). Longest losing
  streak 8 trades.
- Without the best 1% of trades (6 trades): $12,535 (about $960 a year). Still positive, but the best few trades
  carry nearly half the profit.
- Hold time: median 54 hours (2.2 days); 10% under 12 hours, 25% under 22 hours, 75% under 5.2 days, 90% under 7.8
  days, longest 22.7 days. In a trade 42% of the time (on 55% of days).
- Buys vs sells: the pick has no sells. Its long-and-short twin (shorts only on daily down-trends, same settings):
  buys +$23,068, **254 sells -$9,313**, Sharpe 0.16 / 0.37 / 0.18.
- Exits: all 549 by the opposite signal. No position was held over the 2013 data hole.

| Cost | Sharpe p1 | p2 | p3 | whole | $ a year | $ a trade | worst drop |
|---|---|---|---|---|---|---|---|
| Before costs (gross) | 1.05 | 0.97 | 0.46 | 0.96 | 1,858 | 44 | - |
| Real MNQ (1.12 pts a round trip) | 0.95 | 0.94 | 0.43 | 0.88 | 1,764 | 42 | 4,750 |
| 2 x real (2.24 pts) | 0.85 | 0.91 | 0.41 | 0.81 | 1,670 | 40 | 4,787 |
| Bad fills (+2 ticks a side, 2.12 pts) | 0.86 | 0.91 | 0.41 | 0.82 | 1,680 | 40 | 4,783 |
| 0.005% a round trip | 1.02 | 0.95 | 0.43 | 0.93 | 1,812 | 43 | 4,737 |
| 0.02% a round trip (stress) | 0.95 | 0.89 | 0.35 | 0.86 | 1,676 | 40 | 4,810 |
| NNQ view (2.25 pts, $0.20/pt) | 0.85 | 0.91 | 0.41 | 0.81 | 167 | 4 | 479 |
| Report only: + 1.5 x ATR(14) stop | 0.81 | 1.21 | 0.43 | 0.86 | 1,345 | 18 | 2,603 |
| Report only: entries only 09:30-15:00 New York (overnight holds kept) | 0.86 | 1.49 | -0.43 | 0.87 | 1,366 | 49 | 3,896 |
| Report only: no new entries 15:00-17:00 New York | 0.97 | 0.99 | 0.51 | 0.92 | 1,831 | - | - |
| Buy and hold 1 MNQ (baseline) | 1.05 | 0.53 | 0.94 | 0.90 | 3,394 | - | 11,768 |
| #54 pick (4h k50 z0.5 long) | 0.86 | 0.74 | 1.00 | 0.84 | 2,409 | 233 | 5,948 |
| The same settings, New York day only, flat 16:00 (S1) | 0.23 | 1.37 | -0.71 | 0.46 | ~430 | 9 | - |

The 1.5 x ATR stop: 979 trades, 791 stopped, only 18% winners; it halves the worst drop but earns less. The two
"15:00" readings are report-only (the declaration's "15:00 cut-off" was written for S1; for this whole-day pick both
readings were run; they share one TRIALS.csv row). Neither changes the pick.

Per year ($ on 1 MNQ, mark to market; buy and hold here leaves out the 2013 data-hole move):

| Year | Pick Sharpe | Pick $ | Trades | Win | Buy and hold $ | #54 $ |
|---|---|---|---|---|---|---|
| 2013 | -0.16 | -10 | 39 | 28% | 1,321 | 645 |
| 2014 | -0.68 | -344 | 57 | 40% | 1,363 | 725 |
| 2015 | 0.50 | 292 | 27 | 37% | 721 | -599 |
| 2016 | -0.64 | -431 | 26 | 38% | 465 | -372 |
| 2017 | 2.90 | 2,194 | 30 | 50% | 3,063 | 684 |
| 2018 | 0.58 | 488 | 34 | 41% | -117 | -320 |
| 2019 | 0.78 | 1,027 | 55 | 44% | 4,812 | 3,220 |
| 2020 | 2.67 | 7,215 | 51 | 51% | 8,279 | 8,094 |
| 2021 | 0.68 | 1,525 | 49 | 41% | 6,918 | 4,560 |
| 2022 | 0.41 | 914 | 28 | 46% | -10,769 | -4,098 |
| 2023 | 1.54 | 4,513 | 48 | 50% | 11,730 | 9,235 |
| 2024 | 1.33 | 4,780 | 50 | 42% | 8,420 | 5,187 |
| 2025 | 0.29 | 905 | 55 | 45% | 8,432 | 4,542 |

## What the filters remove on the pick (CLAUDE.md item 6)
- **F1 (daily trend).** Split at entry time: the same settings without F1 make 764 trades. The **276 whose entry F1
  blocks averaged +5.8 points** (+$3,216 in total, 41% winners); the **488 it allows averaged +25.6 points**
  (+$24,994, 43% winners). So the filter does not remove losers; it removes weaker trades that still made a little.
  It lifts the whole-span Sharpe (0.67 -> 0.88) by skipping those weaker trades, but p3 drops
  (0.79 -> 0.43) and total dollars fall ($28,210 -> $23,070). Across the whole grid F1 is neutral (see above).
  (A first version of this report split the trades with hindsight and wrongly said the filter removed losers;
  corrected after the independent check.)
- **S1 (New York day only) vs S2 (whole day).** Split at entry time: of the pick's 549 trades, 220 started inside the
  New York entry window (09:30-15:55) and averaged +33 points (+$14,728); the 329 that S1 would never have opened
  started outside it and averaged +13 points (+$8,341). Both are positive, so S1 removes winning trades. Before
  costs the pick earned $10,210 on New York-session candles and $14,090 on all other candles: **more than half the
  profit is made outside New York hours.** The S1 version of the same settings (which also closes everything at
  16:00) makes 611 trades averaging only +4.6 points: Sharpe 0.23 / 1.37 / -0.71.

## Luck tests
- (a) Bonferroni t-test on net points per trade: t 2.67, p 0.008, x 162 = 1.0. (On % per trade: t 3.06, p 0.0023,
  x 162 = 0.38.) Fail.
- (b) 10,000 trade-order reshuffles (closed-trade $ drawdown): real $4,607; median $4,108; 5-95% $2,830-$6,501;
  worst $11,755. Plan for a drop of $6,500-$11,800 on 1 MNQ, not $4,750.
- (c) Slot-shuffle market null: 200 shuffles (cut from the declared 1,000, dated addendum, to free
  processor time; 84 from seeds 1-4 and 116 from seeds 5-7). Every 1-minute close-to-close move is swapped with a
  random move from the same calendar year and the same minute of the 18:00-17:00 day. The move across the 2013 data
  hole stays in place. 5m, 15m and daily closes are rebuilt from the shuffled minutes, and the daily-trend filter is
  recomputed from them. All 162 versions were re-run at real cost. Statistic: whole-span Sharpe. Pick: real 0.88;
  its own null median 0.50, 95% 0.90 -> **single p 0.06**. Best of 162 in each null: median 0.82, 95% 1.07 ->
  **family-wise p 0.35**. No version reaches family-wise p <= 0.05 (the best real version, 15m k10 z1.5 S2 F1 L at
  0.90, has 0.31). Keeping each year's moves keeps each year's drift, so this asks whether the TIMING adds anything
  beyond being long in rising years. Average shuffled Sharpe by bar size: 1m -1.04 (real -1.02), 5m -0.08 (real
  0.28), 15m 0.13 (real 0.44). By group: New York-day versions (S1) beat their nulls most: 5m S1 real 0.23 vs null
  -0.26 (20 of 27 at single p <= 0.05), 15m S1 0.35 vs -0.09 (18 of 27). Whole-day versions (S2) much less: 5m 0.34 vs
  0.10 (6 of 27), 15m 0.53 vs 0.35 (2 of 27). Examples: 15m k50 z2 S1 F0 L real 0.71 vs null about -0.05 (single p
  0.01; Sharpe 0.68 / 1.12 / 0.12); 5m k10 z2 S1 F0 L 0.63 vs -0.18 (p 0.005; 0.45 / 0.88 / 0.96, ~270 trades a year).
  Single p values are not corrected for the 162 tries; family-wise they all fail.
- (d) Deflated Sharpe: ~0 with all 288,668 trials in TRIALS.csv (needs 0.95); 6.6e-11 with only these 162. Fail.
- (e) Random walk (random_walk.json): the whole 162-version grid on 3 driftless 13-year random walks of 24-hour
  minutes AND their mirror images (6 paths; the mirror cancels each path's own drift), zero cost. Mean Sharpe -0.04
  (pairs: -0.19, +0.02, +0.06; standard error 0.08), long-only -0.03, long-and-short -0.05, 43% of versions positive,
  **no version reaches |t| > 3.5**, best 0.55. At real cost the mean is -2.7 (1m -5.5, 5m -1.7, 15m -0.8). So the
  simulator invents no edge. Tests: tests/test_momi_engine.py also runs a random-walk check (with mirrors).

## How you would place it from Sydney
- The pick trades on 15-minute closes at any hour of the futures day (18:00-17:00 New York). In the lab **47% of all
  orders fell between 00:00 and 07:00 Sydney and 62% between 22:00 and 09:00 Sydney.** Entries by New York hour are
  spread over the whole day (46% in 09:00-16:59 New York).
- New York 09:30-16:00 is 01:30-08:00 Sydney in the Sydney summer (Nov-early Mar; 00:30-07:00 in the few weeks in
  Mar/Apr and Oct/Nov when only one city is on daylight time) and 23:30-06:00 in the Sydney winter. So even the "New
  York day only" setting would trade while you sleep.
- To follow it you need a TradingView alert sent to a broker (automation). Placing orders by hand only while awake
  was not tested. With 2-day holds a few hours' delay might matter less than for a day trade, but this is unproven.
- About 42 entries a year (under one a week).

## Notes on the data and the build
- Bars: 3,880,098 one-minute, 783,305 five-minute and 262,272 fifteen-minute bars (the same 15-minute bars as #54:
  every 15m whole-day row without the filter matches the #54 grid exactly). Minutes in the 17:00 New York hour are
  dropped. 3,313 session days.
- The Dukascopy CFD has no overnight minutes (16:15-02:00 New York) for most of 2015, all of 2016-2017 and early 2018
  (momentum_cross/VERIFY.md). The whole-day pick (S2) is affected in those years (fewer candles a day, so k = 50 spans
  more hours). The New York-day versions (S1) are affected too: they only trade in New York hours, but M looks back k
  candles and the threshold 200 more, which reach into the missing nights (corrected 2026-12-26, see the declaration
  addendum; the first draft said S1 was not affected). Your TradingView run will differ most in 2015-2018.
- The threshold uses the population stdev (as Pine's ta.stdev) of M over the 200 bars ending at the previous bar; the
  daily trend uses the previous completed 18:00-17:00 day only. Signals and fills at the candle close. No look-ahead
  (tested: changing future prices does not change past positions; changing a day's prices does not change that day's
  filter).
- Code: scripts/research_bots/momentum_intraday/momi_data.py, momi_engine.py, momi_stats.py, momi_run.py (they import
  the parent's tested momx_* code, unchanged). Tests: tests/test_momi_engine.py, tests/test_momi_stats.py.
- Files: grid_162.csv, grid_summary.json, pick_report.json, pick_trades.csv, extras.json, slot_shuffle.json,
  random_walk.json, candidate_intraday.pine.
- TRIALS.csv: 164 rows appended in one write (162 versions + the ATR-stop and 15:00 cut-off reports).
