# Tester R7-T4 - swing family (held 10 days or less), MNQ + MES: rules shared by SHORTLIST ideas 21-25

Declared 2026-12-22 by tester R7-T4 BEFORE any market data (Yahoo, VIX/VXN, IEF/SPY or Dukascopy) was read for these
ideas. Applies on top of /home/user/for-claude/CLAUDE.md, round7/BRIEF.md, round6/BRIEF.md and
round7/COMMON_RULES_TESTERS.md (incl. the ROUND 6 and ROUND 7 ADDITIONS). Each idea's DECLARATION.md adds its own
rules, versions and main version. Later changes only as dated addenda at the bottom.
Code: scripts/research_bots/round7/t4/ (modules r7t4_*); tests: tests/test_r7_t4_*.py. Bot name in TRIALS.csv: R7-T4.

## The five ideas form ONE family
washout_thrust (21), weekly_flush (22), bear_rally_fade (23, short), weekly_or (24), ibs_pension (25). All decided at
the 16:00 New York close (idea 24: orders placed after Monday's close, resting Tue-Fri). Every version of all five
counts together in the family-wise luck test, and every row of TRIALS.csv counts in the Bonferroni / deflated Sharpe.

## Data (nothing after 31 Dec 2025 is read into any result; 2026 stays unseen for the user)
- Gate (stage 1): Yahoo daily ^NDX (main) and ^GSPC, entries 1993-01-04 .. 2012-11-30 (earlier days only warm up).
  Idea 25 needs the IEF bond ETF, which starts 2002-07-30: its gate window is 2002-08-01 .. 2012-11-30.
- Stage 2: Dukascopy minutes USATECHIDXUSD (Nasdaq-100 -> MNQ) and USA500IDXUSD (S&P 500 -> MES), read inside
  lab.guard.unlock("final_test") (LAB_UNLOCK=final_test, logged), via the round-3 cached regular-hours bars + minute
  path (0.25 tick, Yahoo warm-up days spliced in front, no trades on them), then CUT at 2025-12-31 (days and minutes
  after it dropped before any computation). Daily bar = 09:30-15:59 NY; close = 15:59 bar close.
- VIX / VXN (idea 23 only): Yahoo daily closes, PRIOR day's close only (VIX settles after 16:00). Nasdaq uses ^VXN
  where it exists, ^VIX before (round-3 convention); S&P uses ^VIX.
- IEF and SPY (idea 25 only): Yahoo adjusted closes (dividends in), same-day 16:00 closes, cut at 2025-12-31.
- Data hole (DATA_HOLE_NOTE.md): a position is closed at the close of any day whose NEXT day in the series is more
  than 5 calendar days later, and no new trade starts at such a close. Applies to every data set.

## Indicators (bars up to and including the signal day unless stated)
SMA(n) of closes; ATR14 = simple mean of the last 14 true ranges (round-3 definition); IBS = (C-L)/(H-L);
sigma20 = st. dev. of the 20 daily close-to-close % returns BEFORE today (today excluded, so a big day does not
widen its own yardstick); ret = today's close / yesterday's close - 1.

## Orders and fills (CLAUDE.md item 2)
- Close entry: at the 16:00 (15:59 bar) close of the signal day ("market on close").
- Stop entry (idea 24): buy stop at B fills when a bar's high >= B, at B, or at the bar's open if it opens at/above
  B (worse price); sell stop mirrored. Valid for the stated sessions (day and night minutes in between).
- Protective stop (resting): fills on a touch at the stop, or at the open of a bar that opens through it.
  In the bar that fills an intraday entry only the stop is checked; if that bar also reaches the stop the trade is
  stopped there (conservative, minute data).
- Resting targets (sell limits for longs, buy limits for shorts): fill only if price trades THROUGH the level (high >
  level for a sell limit), at the level, or at the open if a bar opens beyond it. Touch variant reported for the pick.
  Same bar reaches stop and target = stop first.
- Close exits at the 15:59 bar close, checked from the NEXT close for close entries and from the fill day's own
  close for intraday fills. Time cap H = the H-th close after the fill day.
- After an exit by stop or target inside a session, that day's close cannot start a new trade; after an exit at a
  close, a setup at that same close may start a new one. One position at a time per market.
- Gate (Yahoo daily) path: each day is walked as open -> the extreme nearer the open -> the other extreme -> close
  (3 straight pieces; a stop-entry fill is followed only by the rest of its piece, so no false same-bar stop). The
  gate is only a kill test. The day-shift placebo uses the same 3-piece path on Dukascopy daily bars.

## Costs, dollars (all required by round 7)
- Main: real MNQ 1.12 index points a round trip ($0.62/side + 1 tick/side, $2/point); MES 0.75 points ($5/point).
- 2x cost (2.24 / 1.50 points); "bad fills" = main cost + 2 more ticks (0.5 point) on every side that is a market or
  stop order (close entries/exits, stop entries, protective stops; NOT on resting targets).
- NNQ view: 2.24 points a round trip (the 0.5-point tick doubles slippage; commission share is larger; the scout's
  estimate is 2-2.5 points), $0.20/point - i.e. one tenth of MNQ dollars at about twice MNQ cost in points.
- 0.005% and 0.02% of price a round trip (stress).
- Dollars per 1 contract: per year, worst month, worst drop, longest losing streak, without the best 1% of trades,
  average $ per trade, buys vs sells, hold time (sessions, mean / median / max).
- R per trade = net points / ATR14 of the signal day. Sharpe = daily % pnl (of the entry price) booked on the exit
  day, over all days of the window, x sqrt(252).

## Periods, pick, screen
p1 Dec 2012 - Sep 2021 (pick only), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - Dec 2025 (trades by entry day).
Pick on p1 by the robust score (own p1 Sharpe at real cost averaged with the +/-1-step neighbours on every ordered
setting, inside the same categorical group); >= 30 p1 trades needed (counted as judged). Ideas with few trades are
judged on POOLED NQ + ES (equal-weight average of the two daily % pnl series; trades counted NQ+ES): ideas 21, 22, 23
and 25. Idea 24 (30-40 trades a year) is judged on NQ; ES runs the pick unchanged. First screen: pick p1 Sharpe < 0.3
at real cost = dead, no rescue. Versions positive per period reported.

## Gate survival rule (stage 1)
An idea survives only if its declared MAIN version makes money at 0.02% a round trip on ^NDX AND ^GSPC in its gate
window, and at least half of its versions make money at 0.02% on ^NDX.

## Comparisons
Long ideas: plain IBS (IBS < 0.2, exit first close > SMA5, cap 15, 6 ATR stop) on the same days - share of the
pick's entries that are also IBS entries (same day) and the pick's result on non-IBS days; holding the index
(Sharpe). Idea 23 (short hedge): correlation of its daily pnl with plain IBS and with holding the index, its 2018,
2020 and 2022 results, and an IBS + hedge combination (1 MNQ each) vs IBS alone (Sharpe, worst drop, 2022 $).

## Luck tests (anything that passes the first screen)
(a) t-test on R per trade, Bonferroni x (all TRIALS.csv rows incl. this family);
(b) trade-order Monte Carlo, 10,000 reshuffles, drawdown range in R;
(c) day-shift placebo: each version's SETUP day series is shifted by s lab days (circular inside the stage-2 window
    Dec 2012 - Dec 2025, NQ and ES by the same s; the levels used by the orders are those of the day the setup lands
    on), re-simulated on the Dukascopy daily bars at real cost; s = 63, 68, ... ; idea 24 instead shifts its weekly
    trade DIRECTION by k = 13, 14, ... weeks (its orders stay on Mondays). Draw j pairs day shift 63 + 5j with week
    shift 13 + j. Statistic: whole-window Sharpe (pooled or NQ as judged). Family-wise p = share of draws whose MAX
    over ALL family versions >= the pick's real value (real value on the same daily-bar simulator); single p too;
(d) deflated Sharpe counting all TRIALS.csv rows; (e) a random-walk run of the simulator must show no edge
    (pytest tests + a synthetic run reported in SYNTHETIC.md).

## Holds up (pass bar)
Sharpe >= 0.5 and profitable in p2 and p3 at real cost (as judged); >= 30 trades in each period (as judged);
profitable at 0.02%; family-wise day-shift p <= 0.05; Bonferroni p <= 0.05; deflated Sharpe >= 0.95; then the
confirmation markets (DAX, Nikkei, Russell). Failing ONLY the luck tests = "PASSED all but luck test", kept with a
labelled script. Every idea passing the first screen gets a candidate.pine (round-6/7 Pine rules).

## Addendum 2026-12-22 (after the stage-2 screen printed its table): tie-break
The robust score can tie exactly when two versions are each other's only neighbour (it happened for ibs_pension:
SIZE2 k=3 and k=6 both score 1.19 = the mean of their p1 Sharpes 0.95 and 1.42). The code's default took the first
row (k=3). Tie-break rule added: an exact tie goes to the higher OWN p1 Sharpe (p1 information only). This was added
after p2/p3 numbers were on screen, so it is disclosed here and the tied runner-up (k=3) is reported next to the pick
in ibs_pension/RESULTS.md. No other idea had a tie.
