# Momentum threshold cross (EA ForexLab reel) - RESULTS (2026-12-26)

Rules and grid exactly as in DECLARATION.md (written and committed before any data was read). NQ/MNQ only (the
user's choice, addendum 2026-12-26): the S&P 500 / MES, DAX, Nikkei, Russell, gold and ASX runs were **not run
(user's choice)**. Data: Dukascopy Nasdaq-100 minutes, 3 Dec 2012 - 31 Dec 2025. 2026 was never read.

## In plain words
- The reel's idea: measure momentum (today's price against the price k bars ago). Buy when it rises above a line.
  Sell when it falls below the line on the other side. The lab sets the line from each chart's own recent momentum
  swings (z x their spread over the last 200 bars), so the same rule fits any symbol and any bar size.
- 144 versions were run: 4 bar sizes x 3 k x 3 z x long-only or long-and-short x 2 exits.
  **Long-only versions mostly make money. Long-and-short versions mostly do not**, because the shorts lose.
  Nasdaq rose about 9-fold over these years.
- **The pick** (chosen on 2013-Sep 2021 only, by the version plus its neighbours): **4-hour bars, k = 50, z = 0.5,
  long only, sell on the opposite signal.** Real MNQ costs. Sharpe 0.86 (2013-21), 0.74 (Oct 2021-Jul 2024),
  1.00 (Aug 2024-Dec 2025). **About $2,400 a year and $233 a trade on 1 MNQ.** Worst drop about $5,900. About 10 trades
  a year. Held 17 days (median; some 2-11 weeks). In a trade about 63% of the time.
- Costs hardly matter (trades are big and rare): 2x cost, bad fills and 0.02% all give a Sharpe of about 0.83.
- **But it is not better than simply holding MNQ:** whole-span Sharpe 0.84 vs 0.90 for buy and hold.
  2013-21: 0.86 vs 1.05. It earns less ($2,400 vs $3,400 a year). Its big plus is about half the worst drop
  ($5,900 vs $11,800), because it steps aside in many falls (2022: -$4,100 vs -$10,800 for holding 1 MNQ). It also
  loses in some years when holding made money (2015 -$600 vs +$700, 2016 -$370 vs +$470).
- **Luck tests fail.** On shuffled markets (each year's own moves, in random order) the same rule usually does
  nearly as well (median Sharpe 0.68 vs the real 0.84). So most of its result is "being long Nasdaq in a rising
  market", not a timing edge. Family-wise p = 0.87. Bonferroni and deflated Sharpe also fail.
- Verdict: **"PASSED all but the luck test"** (CLAUDE.md item 8), and below buy and hold on risk-adjusted return.
  It is a trend-following way to hold the Nasdaq with smaller drops. It is not a proven edge.
  Script: candidate.pine (labelled with this status).

## Pass bar (CLAUDE.md item 8 + BRIEF)
| Check | Result | |
|---|---|---|
| First screen: p1 robust Sharpe >= 0.3 at real cost | 0.86 | PASS |
| Sharpe >= 0.5 (p1, real cost) | 0.86 | PASS |
| Positive in p2 and p3 | 0.74 and 1.00 | PASS |
| Positive at 0.02% cost | 0.86 / 0.73 / 0.99 | PASS |
| Slot-shuffle luck test p <= 0.05 (family-wise over all 144) | family-wise p 0.87; single p 0.19 | FAIL |
| Bonferroni t-test (144 versions) | points per trade t 2.65, p 0.009 -> 1.0 after x 144 (in %: 0.66) | FAIL |
| Deflated Sharpe | 0.0002 counting all 288,496 lab trials (0.23 counting only these 144) | FAIL |
| Beats simply holding MNQ, risk-adjusted (BRIEF) | 0.84 vs 0.90 (p1 0.86 vs 1.05; better in p2 0.74 vs 0.53, p3 1.00 vs 0.94) | FAIL |
| Works unchanged on S&P 500 / confirmation markets | not run (user's choice) | - |
| Random-walk run shows no edge | yes (below) | PASS |

Fills: there are no limit or target orders (all orders are at a bar's close; the stop is report-only), so the
TradingView way of counting fills and the strict lab way give the same result.

## All 144 versions (grid_144.csv)
- Positive at real MNQ cost: p1 99, p2 101, p3 102, **all three 68**, whole span 99 (95 at 0.02%).
- Long-only: 68 / 65 / 65 of 72 positive (57 in all three; 49 with p1 Sharpe >= 0.5). Long-and-short: 31 / 36 / 37
  of 72 (11 in all three; only 1 with p1 Sharpe >= 0.5).
- By bar size (average p1 Sharpe over its 36 versions): 15m -0.07, 1h 0.31, 4h 0.36, 1D 0.39. The 15-minute
  versions trade too often (median ~3,800 trades) for their small moves.
- The pick's 4 neighbours (long-only, opposite-signal exit), Sharpe p1 / p2 / p3: 1h k50 z0.5 1.03 / 0.27 / 1.12;
  4h k20 z0.5 0.67 / -0.11 / 1.37; 4h k50 z1 1.07 / 0.95 / 0.51; 1D k50 z0.5 0.67 / 0.20 / 0.80. So it sits on a
  broad plateau, not a lone spike. The best raw p1 version (1h k10 z1.5 long, 1.11) was not picked.
- Top robust scores: 4h k50 z0.5 L opp 0.86, 4h k50 z1 L opp 0.84, 4h k10 z1.5 L opp 0.82, 1h k50 z1 L opp 0.81.

## The pick in dollars (1 MNQ, real cost, Dec 2012 - Dec 2025)
- 135 trades (88 / 29 / 18 in p1 / p2 / p3), all buys (long only). Win rate 50%. Total $31,505.
- **$2,409 a year, $233 a trade.** Worst month -$1,893. Worst drop -$5,948 (daily mark to market). Longest losing
  streak 6 trades.
- Without the best 1% of trades (2 trades): $21,596 total (about $1,650 a year). Still positive.
- Hold time: median 17 days (10% under 2 days, 25% under 7.5 days, 75% under 30 days, longest 79 days). Mean 22 days.
  This is longer than the user's preferred "up to about 2 weeks".
- Buys vs sells: the pick has no sells. The reel's own long-and-short rule at the same settings: buys +$31,505,
  **sells -$13,066** (Sharpe 0.04 / 0.44 / 0.27).
- Exits: 134 by the opposite signal, 1 at the end of the data. No position was held over the 2013 data hole.

| Cost | Sharpe p1 | p2 | p3 | whole | $ a year | $ a trade | worst drop |
|---|---|---|---|---|---|---|---|
| Real MNQ (1.12 pts a round trip) | 0.86 | 0.74 | 1.00 | 0.84 | 2,409 | 233 | 5,948 |
| 2 x real (2.24 pts) | 0.84 | 0.74 | 1.00 | 0.83 | 2,386 | 231 | 5,977 |
| Bad fills (+2 ticks a side, 2.12 pts) | 0.85 | 0.74 | 1.00 | 0.83 | 2,388 | 231 | 5,974 |
| 0.005% a round trip | 0.87 | 0.75 | 1.00 | 0.85 | 2,421 | 235 | 5,937 |
| 0.02% a round trip (stress) | 0.86 | 0.73 | 0.99 | 0.84 | 2,389 | 231 | 5,989 |
| NNQ view (2.25 pts, $0.20/pt) | 0.84 | 0.74 | 1.00 | 0.83 | 239 | 23 | 598 |
| Real cost + 3 x ATR(14) stop (report only) | 0.90 | 0.73 | 0.97 | 0.86 | 2,287 | 192 | 6,484 |
| Buy and hold 1 MNQ (baseline) | 1.05 | 0.53 | 0.94 | 0.90 | 3,394 | - | 11,768 |
| theta = 0 (plain momentum sign, 4h k50 long) | 0.97 | 0.53 | 0.18 | 0.76 | 1,805 | 49 | 8,785 |
| The reel's long AND short rule, same settings | 0.04 | 0.44 | 0.27 | 0.17 | 1,410 | - | 8,196 |

Per year (Sharpe of daily mark-to-market P&L; $ = mark to market in that calendar year):

| Year | Sharpe | $ on 1 MNQ (mark to market) | Trades closed | Win rate |
|---|---|---|---|---|
| 2013 | 1.78 | 645 | 5 | 80% |
| 2014 | 1.10 | 725 | 11 | 55% |
| 2015 | -0.61 | -599 | 11 | 27% |
| 2016 | -0.36 | -372 | 10 | 30% |
| 2017 | 0.80 | 684 | 9 | 56% |
| 2018 | -0.11 | -320 | 13 | 31% |
| 2019 | 1.96 | 3,220 | 11 | 55% |
| 2020 | 1.96 | 8,094 | 9 | 78% |
| 2021 | 1.23 | 4,560 | 12 | 75% |
| 2022 | -0.80 | -4,098 | 10 | 20% |
| 2023 | 2.41 | 9,235 | 9 | 56% |
| 2024 | 1.12 | 5,187 | 11 | 82% |
| 2025 | 0.94 | 4,542 | 14 | 29% |

## Baselines and what the threshold removes (CLAUDE.md item 6)
- Buy and hold MNQ: Sharpe 1.05 / 0.53 / 0.94 (whole span 0.90). About $3,394 a year. Worst drop $11,768.
  Daily P&L correlation with the pick 0.63.
- Plain momentum sign (theta = 0, same 4h k50 long, opposite exit): 0.97 / 0.53 / 0.18. 480 trades, $49 a trade,
  worst drop $8,785. Across all 48 theta = 0 versions the average whole-span Sharpe is 0.01, against 0.24 for the
  144 thresholded versions. z = 0.5 beats theta = 0 in 29 of 48 matched pairs.
- **Trades the threshold removes:** of the 480 theta = 0 trades, the 151 the threshold skipped averaged -48 points
  (-$14,569 in total, 26% winners). The 329 it kept averaged +58 points (+$38,180, 41% winners). So the filter
  mainly removes losers: small crosses of zero that reverse.

## Luck tests
- (a) Bonferroni t-test on net points per trade: t 2.65, p 0.009, x 144 = 1.0. (On % per trade: t 2.89, p 0.0046,
  x 144 = 0.66.) Fail.
- (b) 10,000 trade-order reshuffles (closed-trade $ drawdown): real $4,877; median $4,240; 5-95% $2,864-$6,850;
  worst $11,535. Plan for a drop of $7,000-$11,500 on 1 MNQ, not $5,900.
- (c) Slot-shuffle market null, 2,000 shuffles. Every 15-minute close-to-close move is swapped with a random move
  from the same calendar year and the same 15-minute slot of the 18:00-17:00 day. The move across the 2013 data hole
  stays in place. 1h / 4h / daily closes are rebuilt from the shuffled 15-minute closes. Only closes matter to this
  rule. All 144 versions were re-run at real cost. Statistic: whole-span Sharpe. Pick: real 0.84; its own null
  median 0.68, 95% 0.97 -> **single p 0.19**. Best of 144 in each null: median 0.95, 95% 1.16 -> **family-wise
  p 0.87**. No version reaches family-wise p <= 0.05 (the best real version, 4h k50 z1 long, has 0.43). Keeping each
  year's moves keeps each year's drift, so this null asks whether the TIMING adds anything beyond being long in
  rising years. It mostly does not.
- (d) Deflated Sharpe: 0.0002 with all 288,496 trials in TRIALS.csv (needs 0.95). 0.23 with only these 144. Fail.
- (e) Random walk (random_walk.json): the whole grid on 10 driftless 13-year random walks (24-hour minutes,
  real-looking time-of-day volatility), zero cost. Mean Sharpe of long-only versions 0.00 +/- 0.10. Long-and-short
  -0.03 +/- 0.04. Pick 0.15 +/- 0.11. Only 0.2% of versions reach |t| > 3.5. At real cost the mean is -0.64. So the
  simulator invents no edge. On one random path, long-only versions follow that path's own drift (correlation with
  the path's buy and hold 0.96). This is the same effect that makes the real long-only results look good.
  Tests: tests/test_momx_engine.py also runs a random-walk check.

## Report-only: 3 x ATR(14) stop on the pick
Fixed at entry; fills on a touch, or at the open if price gaps through. Sharpe 0.90 / 0.73 / 0.97. 156 trades
(46 stopped). $2,287 a year, $192 a trade, worst drop $6,484. About the same as without the stop, so the stop is
not needed.

## Would k and theta need tuning per instrument? (the user's question)
Answered from the NQ results only (no other markets were run, the user's choice):
- **Theta does not need tuning per instrument by design.** The line is z x the spread of that chart's own momentum
  over its last 200 bars. On a quieter market or a smaller bar size the line moves closer by itself. A fixed
  "0.5%" line would need re-tuning; this one does not.
- **k and z matter little, as long as you stay long-only on 1h or bigger bars.** On NQ, for long-only with the
  opposite-signal exit, **all 9 k/z combinations are positive** (2013-21 and the whole span) on 15m, 1h, 4h AND
  daily bars. Long-only with the fade exit: 6-9 of 9.
- The single best k/z moves around from one bar size to the next. Best p1 (long, opposite exit): 15m k20 z1,
  1h k10 z1.5, 4h k50 z1, daily k20 z1.5. Best whole span: k50 z1 on 15m and 4h, k50 z0.5 on 1h, k50 z1.5 on daily.
  The differences between neighbours are small (Sharpe 0.5-1.1), which fits a broad plateau, not a fragile setting.
- What DOES matter: long-only vs long-and-short (the shorts lose on a rising index), and not using 15-minute bars
  (costs eat them).
- Caution: k counts BARS. k = 50 on 4h bars is about 9 trading days of momentum; k = 50 on daily bars is 10 weeks.
  On another market a different k could suit its trend length. That was not tested here, so treat other markets
  as your own first test.

## How the user would place it from Sydney
4-hour candles (anchored at 18:00 New York) close at about 14:00, 18:00, 22:00, 02:00, 06:00, 09:00 Sydney (Nov-Mar)
and 12:00, 16:00, 20:00, 00:00, 04:00, 07:00 (Apr-Sep). **53% of the lab's orders fell in 00:00-07:00 Sydney**, so it
needs a TradingView alert sent to a broker (automation), or a manual order at the next candle close while awake.
That second option was not tested; with holds of ~17 days, a few hours late should matter little, but this is
unproven. Only about 10 entries a year.

## Notes on the data and the build
- Bars: 262,272 15-minute, 67,827 1-hour, 17,941 4-hour and 3,313 daily bars. Minutes in the 17:00 New York hour are
  dropped (the futures do not trade then; only ~2% of CFD minutes fall there). The Dukascopy CFD has few minutes
  after 16:15 New York, so the lab's last 4h candle of the day usually closes about 16:15 instead of 17:00.
- The threshold uses the population stdev (as Pine's ta.stdev) of M over the 200 bars ending at the previous bar
  (tested against pandas). Signals and fills are at the bar close. No look-ahead (tested).
- Positions are closed at the last close before any data gap over 5 days. No pick trade crossed the 2013 hole.
- Code: scripts/research_bots/momentum_cross/momx_data.py, momx_engine.py, momx_stats.py, momx_run.py.
  Tests: tests/test_momx_engine.py, tests/test_momx_stats.py.
- Files: grid_144.csv, baseline_theta0_48.csv, grid_summary.json, pick_report.json, pick_trades.csv, extras.json,
  slot_shuffle.json, random_walk.json, candidate.pine.
- TRIALS.csv: 193 rows appended in one write (144 versions + 48 theta = 0 baselines + the ATR-stop report).
