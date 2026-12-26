# M15 Close momentum, stress-gated (Gao et al. 2018; Baltussen et al. 2021) on MNQ - RESULTS (2026-12-26)

**Fate: FAILED - first screen (p1 robust Sharpe -0.33 < 0.3) and lost money over 2013-25** (label as in the
declaration's "Clarification: how the pass bar is read"). Beats holding MNQ: no. Rules: ../DECLARATION.md (M15 bullet and the "tester of M15" addendum,
written before any data was loaded). Data: Dukascopy Nasdaq-100 CFD minutes, 3 Dec 2012 - 31 Dec 2025 (2026 never
read), Yahoo ^NDX daily closes before Dec 2012 for the daily warm-up only. 1 MNQ, real costs, $2 a point.

## In plain words
- The idea: if the Nasdaq is up at 15:30 New York compared with yesterday's 16:00 close, buy at 15:30 and sell at
  16:00 (if it is down, sell short). The papers say the last half hour tends to follow the rest of the day, more so
  when markets are jumpy. The research thread added two switches: trade only when 20-day volatility is in the top
  two thirds of the last year (the "vol gate"), and only in the direction of its M04 trend rule.
- 8 versions were run (vol gate on/off x M04 filter on/off x both directions / long only).
  **None makes money over 2013-2025 at real MNQ costs. None is positive in Aug 2024 - Dec 2025.**
- **The pick** (chosen on Dec 2012 - Sep 2021 only): vol gate ON, M04 filter OFF, both directions.
  Sharpe 0.01 (2013-Sep 2021) / 0.33 (Oct 2021-Jul 2024) / **-1.93** (Aug 2024-Dec 2025) at real cost.
  **About -$200 a year and -$1.34 a trade on 1 MNQ**, ~150 trades a year, each held 30 minutes. Worst drop ~$7,600.
  Its p1 robust score (own Sharpe with its neighbours) is -0.33, far below the 0.3 needed to go on.
- Before costs it did make a little until mid-2024: about **$3 a trade in 2013-21 and $5 in 2021-24, against a cost
  of $2.24 a trade** - then it turned and lost $18 a trade before costs in 2024-25 (the last half hour has tended to
  REVERSE the day's move lately, as bot_a's late-day test found too).
- The research thread's full rule (vol gate on AND M04 filter on) is worse: -0.78 / 0.04 / -1.80, about -$436 a year.
  The M04 filter takes out the trades that went against the long-term trend, and those were the trades that made money
  (+$3.59 a trade removed vs -$5.37 a trade kept). The vol gate does what the paper says, but only a little: on calm
  days (lowest third) the plain rule lost $2.17 a trade, on jumpy days (top third) it made $2.79.
- **Luck tests:** the 15:30 pattern is probably real in 2013-21 (it beats shuffled markets: family-wise p 0.035 on
  p1), but it is too small to pay for MNQ costs: t-test on net points per trade t = -0.70 (no edge), deflated Sharpe
  about 0. Random-walk run: no edge (the code does not invent one).
- **Compared with simply holding 1 MNQ** (Sharpe 0.90, ~$3,400 a year) and with the #54 momentum cross (Sharpe 0.84,
  ~$2,400 a year): far worse. Compared with round 7's month-end last hour (i19, about $2-4 a trade before it was
  ruled out): the same story - a few dollars a trade before costs, about the size of the cost.
- The Pine script is written anyway (candidate.pine, labelled FAILED) so you can see it on TradingView, as you asked
  for all 15. Not recommended to trade.

## Pass bar (CLAUDE.md item 8, declaration)
| Check | Result | |
|---|---|---|
| First screen: p1 robust Sharpe >= 0.3 at real cost | -0.33 (own p1 Sharpe 0.01) | FAIL - dead |
| Sharpe >= 0.5 in BOTH p2 and p3 (real cost) | 0.33 and -1.93 | FAIL |
| Positive in p2 and p3 | 0.33 and -1.93 | FAIL |
| Whole span 2013-25 positive | Sharpe -0.11, -$2,589 | FAIL |
| Positive at 0.02% cost | 0.01 / -0.05 / -2.52 | FAIL |
| Slot shuffle p <= 0.05 (family-wise over the 8, whole span) | family-wise 0.12 (single 0.049); p1 only: family-wise 0.035 | FAIL (declared statistic); see below |
| Bonferroni t-test, net points per trade | t -0.70, p 0.49 (x 8 or x 186: 1.0) | FAIL |
| Deflated Sharpe | 0.0000 (all 288,504 lab trials); 0.002 (the 186 versions of the 15 rules) | FAIL |
| Beats holding MNQ | 2013-25 Sharpe -0.11 vs 0.90 | FAIL |
| Random-walk run shows no edge | mean Sharpe before costs -0.01 (se 0.10) over 12 paths x 8 versions | PASS |

Fills: only market orders at bar closes (15:30 in, 16:00 out), no limits or targets, so the TradingView way and the
strict lab way of counting fills give the same result.

## All 8 versions (versions.csv), real MNQ cost, 1 MNQ
| Version | Sharpe p1 | p2 | p3 | 2013-25 | $ a year | $ a trade | trades a year |
|---|---|---|---|---|---|---|---|
| gate on, M04 on, both (the full rule as sent) | -0.78 | 0.04 | -1.80 | -0.69 | -436 | -5.37 | 81 |
| gate on, M04 on, long | -0.74 | -0.01 | -1.71 | -0.71 | -418 | -5.53 | 76 |
| **gate on, M04 off, both (pick)** | **0.01** | **0.33** | **-1.93** | **-0.11** | **-198** | **-1.34** | **147** |
| gate on, M04 off, long | -0.23 | -0.17 | -1.34 | -0.33 | -294 | -3.53 | 83 |
| gate off, M04 on, both | -1.02 | 0.04 | -1.69 | -0.81 | -487 | -3.73 | 130 |
| gate off, M04 on, long | -0.99 | 0.01 | -1.60 | -0.81 | -465 | -3.77 | 123 |
| gate off, M04 off, both (the plain paper rule) | -0.32 | 0.22 | -1.77 | -0.34 | -390 | -1.65 | 236 |
| gate off, M04 off, long | -0.45 | 0.14 | -1.25 | -0.39 | -295 | -2.21 | 133 |

Positive at real cost: p1 1 of 8, p2 6 of 8, p3 0 of 8, all three 0 of 8, whole span 0 of 8.
At the cheap 0.005% cost the pick is 0.46 / 0.43 / -1.92: it is the MNQ cost (1.12 points, about 0.04% of the price in
2013 and still 0.005-0.01% now) that kills 2013-24, and the reversal that kills 2024-25.

## The pick in detail (gate on, M04 off, both directions; 1-contract base: half size rounds up to 1 MNQ)
- Costs (Sharpe p1 / p2 / p3; $ a year 2013-25): real 0.01 / 0.33 / -1.93 (-$198); 2x cost -0.60 / 0.08 / -2.14
  (-$563); bad fills +2 ticks a side -0.53 / 0.10 / -2.12 (-$525); 0.005% 0.46 / 0.43 / -1.92 (-$16); 0.02% 0.01 /
  -0.05 / -2.52 (-$486); before costs 0.62 / 0.58 / -1.71 (+$141). NNQ view (2.25 points a round trip, $0.20 a point):
  -$53 a year.
- Dollars on 1 MNQ: 1,927 trades, total -$2,589; -$1.34 a trade; win rate 47%; worst month -$1,532; 60% of months lose;
  worst drop $7,634 (trade-order reshuffles: median $5,195, 5-95% $3,667-$7,256, worst $10,559 - the real order was
  unlucky-ish, in the top 5%, because the losses bunched in 2024-25); longest losing streak 12 trades.
  Without the best 1% of trades (20): -$9,379. Buys: 1,088 trades -$3,844; sells: 839 trades +$1,255.
- Per year ($ on 1 MNQ / Sharpe): 2013 -60 / -0.86; 2014 -309 / -2.26; 2015 -511 / -1.39; 2016 -351 / -1.50;
  2017 -486 / -2.65; 2018 +749 / 1.04; 2019 -238 / -0.65; 2020 +2,034 / 1.08; 2021 +957 / 1.09; 2022 +2,146 / 1.06;
  2023 -276 / -0.72; 2024 -1,898 / -1.48; 2025 -4,407 / -2.38. (Dec 2012: +$61.)
  It made money only in the jumpy years (2018, 2020-22) and lost in every calm year and in 2024-25.
- Hold: 30 minutes, every trade. Trades a year: ~147 (about 3 in 5 trading days).
- Sizing variants (report only, same trades/gate):
  - 2-contract base (full 2 MNQ, half 1 MNQ): Sharpe 0.27 / 0.63 / -1.90, +$24 a year for the pair ($0.16 a trade),
    worst drop $12,343. Same Sharpe as exact paper weights (1 / 0.5).
  - 1 MNQ, skip half-size days (trade only when the vol rank is in the top third): 0.55 / 0.93 / -1.73, +$222 a year,
    $2.79 a trade, 1,043 trades, worst drop $5,069. The best-looking corner, but it was not declared as a version to
    pick from (it is a report-only sizing choice), it still loses badly in 2024-25 (-$1,800 a year), and picking it now
    would be choosing after seeing the results.

## Filters (CLAUDE.md item 6): what each switch removes
Split at the decision time only (no hindsight): each trade of the wider version is put in "kept" or "removed" by
what was known at 15:30 that day - the M04 direction and the vol rank of the previous completed daily bar, and the
sign of the 15:30 move. Nothing after 15:30 is used to sort them.
- M04 filter (on the full as-sent rule, gate on): kept 1,061 trades at -$5.37 a trade; REMOVED 866 trades at +$3.59
  a trade. The filter removes winners: going against the long-term trend in the last half hour (mostly selling on
  down days while the year is up) was the better half.
- Vol gate (pick, M04 off): kept 1,927 trades at -$1.34; removed 1,159 calm-day trades at -$2.17. It removes losers,
  but they are only a bit worse. By vol third on the plain rule: low -$2.17, middle -$6.22, high +$2.79 a trade.
- On days the #54 momentum cross is long at 15:30 the pick made -$3.69 a trade (1,073 trades), on days #54 is flat
  +$1.60 (854). So it does not add to #54 either.

## Benchmarks (same span, real cost)
| | Sharpe p1 | p2 | p3 | 2013-25 | $ a year (1 MNQ) | worst drop |
|---|---|---|---|---|---|---|
| M15 pick | 0.01 | 0.33 | -1.93 | -0.11 | -$198 | $7,634 |
| Buy and hold 1 MNQ | 1.05 | 0.53 | 0.94 | 0.90 | $3,394 | $11,768 |
| #54 momentum cross (4h, k 50, z 0.5, long) | 0.86 | 0.74 | 1.00 | 0.84 | $2,409 | $5,948 |

Round 7 month-end last hour (results/research_bots/round7/t3/i19_monthend_lasthour): its p1 pick made about $2-4 a
trade, about the size of the cost, and was ruled out at the first screen. M15 lands in the same place: about $3 a
trade before costs in 2013-21 against $2.24 of cost, so $0.83 a trade net in p1 - and it lost money after mid-2024.
Last-hour flow ideas on the Nasdaq have now failed three times in the lab (bot_a late-day momentum, round 7 month-end,
M15) for the same two reasons: the move is too small for MNQ costs, and since 2024 the last half hour reverses.

## Luck tests (details)
- (a) t-test on net points per trade at real cost: t -0.70, p 0.49; Bonferroni x 8 and x 186: p 1.0.
- (b) 10,000 trade-order reshuffles ($ per trade): drawdown median $5,195, 5-95% $3,667-$7,256, worst $10,559.
- (c) Slot shuffle (1,002 shuffles; 5-minute moves swapped within the same calendar year and 5-minute time slot,
  daily bars and the 15:30 / 16:00 prices rebuilt, all 8 versions re-run). The shuffled markets do even worse than the
  real one (null median Sharpe -0.58 for the pick at real cost), so the real pick's -0.11 is in the top 5% (single p
  0.049; family-wise over the 8: 0.12). On p1 alone: single p 0.026, family-wise 0.035. Read: there is some real
  "the last half hour follows the day" structure in 2013-21 (shuffling it away makes results worse), but after costs it
  is worth nothing, and it does not survive into 2024-25. Passing a luck test does not rescue a rule that loses money.
- Deflated Sharpe: 0.0000 counting all lab trials (288,504), 0.002 counting the 186 versions of the 15 rules.
- (d) Random walk (12 paths x 1,400 days, 24-hour minutes, lab_checks.random_walk_bars, same code): mean Sharpe before
  costs -0.01 (se 0.10) with no drift; +0.06 with a 15% a year drift (the long side catching the drift). No edge.

## How the user would place it from Sydney (if ever)
15:30 New York = 07:30 Sydney (Nov-Mar), 05:30 (Apr-Sep), 06:30 in the few weeks between (mid-March to early April,
October to early November). Out 30 minutes later (08:00 / 06:00 / 07:00). A TradingView alert to a broker would be
needed for the early mornings. Not recommended: it loses money.

## Settings and data notes
- Minutes are start-stamped (checked: the 09:30 cash-open jump sits on the minute stamped 09:30, mean range 9.7
  points vs 3.0 on 09:29; data_check.json). 15:30 price = close of the 15:25 5-minute bar; 16:00 = close of the 15:55 bar.
- 3,090 trading days used (weekdays with >= 370 of 390 regular-hours minutes and the 15:59 minute; early-close days
  drop out). The 22 Feb - 22 May 2013 data hole: no trade on the first day after it (prior close > 5 days back). Its
  one daily return across the hole stays in the 20-day vol for about 20 days in May-June 2013 (vol gate full on).
- Daily features (M04 direction, vol rank) from the last futures day (18:00-17:00 New York) that finished before the
  trade day; Yahoo ^NDX closes before Dec 2012 spliced by one constant. Vol rank = Pine ta.percentrank(rv, 252).
- Half size on 1 MNQ: main count rounds half up to 1 MNQ (declared before the run); 2-contract and skip-half shown above.

## Files
- Code: scripts/research_bots/momentum4/mom4c_core.py (rules), mom4c_data.py (data), mom4c_run.py (prep, grid,
  report, shuffle, luck, rw, log). Tests: tests/test_mom4c_core.py (timing: entry at the 15:25 bar close, exit at the
  15:55 bar close, prior 16:00 close; no look-ahead in the daily features; sizing; filter; shuffle; random walk) and
  tests/test_mom4c_data.py (the Yahoo reader never parses 2026).
- Results: versions.csv (8 versions, all costs), grid_summary.json, pick_report.json, pick_trades.csv,
  slot_shuffle.json, random_walk.json, data_check.json. TRIALS.csv: 8 rows, bot "mom4c" (one append).
- Script: candidate.pine - "FAILED - first screen, lost 2013-25 - PA Lab M15 Close momentum (MNQ 5m) - UNTESTED -
  needs to be backtested" (5-minute chart, orders at the 15:30 bar close, out at the 16:00 bar close, daily filter and
  vol rank from completed daily bars, margin 0, Auto = 1 contract; gold/ASX Market block).
