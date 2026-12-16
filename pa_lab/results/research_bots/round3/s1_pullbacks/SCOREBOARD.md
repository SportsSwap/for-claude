# R3-S1 trend pullbacks - scoreboard (2026-12-16)

Tester R3-S1. Ideas 12-16 of round3/SHORTLIST.md plus the CCI sister of idea 13. Rules were declared before any
data was read (COMMON_DECLARATION.md and each idea's DECLARATION.md). Each idea: 17,280 versions (6 bar sizes
15m-4h x 3 entry switches x 360 exit / risk-to-reward versions) = 103,680 versions, all logged in TRIALS.csv.
Market: Nasdaq-100 CFD (real MNQ cost 1.12 points a round trip), S&P 500 CFD as the second market (MES cost).
The pick for each idea was made on p1 (Dec 2012 - Sep 2021) only, by the neighbour-averaged ("robust") Sharpe.

## Result in one line: nothing holds up. Two ideas looked good on Nasdaq in all three periods, but a reshuffled
## (patternless) market produces results that good just as easily when this many versions are tried.

| Idea | p1 pick (chosen on 2013-2021 only) | Sharpe p1 / p2 / p3 (real MNQ cost) | $ a year, 1 MNQ | Buys / sells $ | S&P p2 / p3 Sharpe | Fate |
|---|---|---|---|---|---|---|
| 12 Holy Grail | 4h, 1R target, 2 ATR stop, break-even, EMA trail | 0.71 / 0.11 / 0.70 | $446 | $597 / $5,609 | -0.39 / -0.36 | FAILS: p2 Sharpe below 0.5 |
| 13 Trader DNA 10/30 EMA + Heikin-Ashi | 4h, all filters on, 1.5R, bar stop, break-even | 0.45 / -0.17 / -0.69 | $95 | $3,448 / -$2,127 | 0.72 / -1.22 | FAILS: loses in p2 and p3 |
| 13b DNA CCI sister | 4h, 1.5R, 1 ATR stop, break-even, ATR trail | 0.84 / -0.22 / 0.45 | $214 | $698 / $2,285 | 0.43 / 0.03 | FAILS: loses in p2 |
| 14 Chew 50 EMA two-touch + engulfing | 1h, two touches, cash hours, 2R, 2 ATR stop, BE, ATR trail, 20-bar time stop | 0.90 / 0.68 / 1.12 | $1,238 | $13,251 / $3,993 | 0.68 / -0.19 | FAILS luck test (re-pick p 0.16; family p 1.0); long-biased; S&P p3 loses |
| 15 Raschke Anti | 4h, all filters on, 1.5R, bar stop, ATR trail, 4-bar time stop | 0.94 / 0.95 / 0.02 | $320 | $2,884 / $1,570 | 0.20 / 0.09 | FAILS: p3 flat |
| 16 Hoffman IRB | 30m, steep EMA slope, 2h trend agrees, cash hours, 1R, 2 ATR stop, EMA trail | 0.90 / 0.72 / 1.42 | $923 | $6,320 / $6,537 | 0.62 / 0.06 | FAILS luck test (re-pick p 0.075; family p 1.0); S&P p3 flat. **Best near-miss** |

Every pick passed the p1 screen (Sharpe >= 0.3), so all six got the full luck tests. Holding the Nasdaq itself had
Sharpe 1.09 / 0.53 / 0.76 in p1 / p2 / p3.

## Luck tests (all six picks)
- Slot-shuffle null, 200 shuffles, all 103,680 versions re-run on every shuffle: the best version on a shuffled market
  reached a p2+p3 Sharpe of 1.06-2.06 (median 1.5). No real pick got above 1.02, so the declared family-wise p is
  1.00 for every idea. Information only: re-making the p1 pick inside each shuffle (max of the six ideas) gives
  p = 0.075 for the IRB and 0.16 for Chew - still above 0.05. Each idea on its own: IRB 0.025, Chew 0.02, which is
  not enough once six ideas are tried.
- Deflated Sharpe: with about 280,000 trials in TRIALS.csv (all testers), luck alone would produce a best p1 Sharpe
  near 2.7; the probability that any pick's true Sharpe is above 0 is ~0.
- t-test on R per trade in p2+p3: best t = 2.38 (IRB), 2.10 (Chew); Bonferroni-adjusted p = 1.0.
- Random-walk run of the whole grid (driftless synthetic minutes): medians clearly negative after costs, no pick
  holds up in p2/p3 - but the random-walk picks still reach p1 Sharpes of 0.36-0.90, showing how easy the p1 screen
  is to pass by luck with this many versions (random_walk_picks.csv).
- Confirmation markets: not run (only survivors go there; none survived). No line added to confirmation TRIALS.md.

## What the source scouts warned about, checked
- "Only worked in the 2023-26 Nasdaq boom": not quite - the Chew and IRB picks made money in p1 too, but so does a
  reshuffled market's best version. Year 1 (2013) lost for most picks.
- Buys vs sells: Chew is mostly buys (sells lost in p2); the IRB is balanced ($6.3k buys, $6.5k sells), which is
  why it is the near-miss of the group.
- Filters (item 6): in the IRB, the steep-slope rule and the cash-hours rule removed losing trades in BOTH p1 and
  p2+p3. In Chew, the cash-hours rule removed losers in p1 but winners in p2+p3 (it was p1 luck).
- Exits: across the picks the exits that kept recurring were a WIDE 2 ATR stop, a modest 1-2R target and a
  trailing stop; tight "setup bar" stops with 3-4R targets were rarely near the top.

## Data notes
- The Dukascopy CFDs have no 18:00-02:00 New York (Asia) data in 2015-2017, and 2013 has 195 sessions; bars are
  built from the minutes that exist. Bars anchored at 18:00 NY; fills resolved on 15-minute bars, stop first.

## Files
- COMMON_DECLARATION.md, <idea>/DECLARATION.md, <idea>/RESULTS.md, <idea>/summary.json, <idea>/trades_nasdaq_pick.csv
- picks_nasdaq.csv, best_per_bar_size_nasdaq.csv, version_counts_nasdaq.csv, picks_sp500_own_info_only.csv,
  random_walk_picks.csv, random_walk_counts.csv, scoreboard.csv
- hoffman_irb/candidate.pine - NEAR-MISS (failed luck test), UNTESTED in TradingView. Not for PA Lab without the user.
- Code: scripts/research_bots/round3/s1_pullbacks/ (s1_bars, s1_ind, s1_signals, s1_sim, s1_luck, run.py);
  tests: tests/test_r3_s1_*.py. Full grids and the 200 shuffle rows: /tmp/claude-0/s/721108676186/scratchpad/r3s1/.
