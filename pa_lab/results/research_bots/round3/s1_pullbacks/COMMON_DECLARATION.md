# R3-S1 trend pullbacks: shared declaration (written 2026-12-15, before any market data was read for these ideas)

Tester: R3-S1. Ideas 12-16 of round3/SHORTLIST.md (plus the CCI sister of idea 13). Each idea folder has its own
DECLARATION.md with the entry rule and the idea's "vague part"; everything below applies to all of them.
Code: scripts/research_bots/round3/s1_pullbacks/ ; tests: tests/test_r3_s1_*.py.

## Data, bars, sessions
- Markets: Nasdaq-100 CFD USATECHIDXUSD (the pick market, MNQ costs) and S&P 500 CFD USA500IDXUSD (second market,
  MES costs). Dukascopy 1-minute bid bars, 2 Dec 2012 - 6 Nov 2026 only (never later days), read inside the logged
  `lab.guard.unlock("final_test")`.
- Session = 18:00 New York to 17:00 New York next day (the CME Globex day); it is labelled by its end date. Minutes
  17:00-17:59 NY and Saturday/Sunday-labelled sessions are dropped.
- All bars are anchored at 18:00 NY: 15m, 30m, 45m, 1h, 2h, 4h bars start at 18:00 + k x size; the last bar of each
  session is cut at 17:00 (e.g. 4h: 18-22, 22-02, 02-06, 06-10, 10-14, 14-17). Bars are built from the minutes that
  exist; a bar's time is its nominal end. A "daily" bar = one session.
- Base bars for fills: every trade is walked forward on 15-minute base bars (all bar sizes), so stops and targets
  on 1h/4h trades are resolved inside the bar at 15-minute resolution. Within one 15-minute bar the stop is assumed
  to come before the target (pessimistic).
- Indicators run continuously over sessions and weekends (no reset); signals only after the first 300 bars.
  EMA standard (alpha 2/(n+1), started at the first close); ATR(14) and ADX(14) Wilder; tick = 0.25.
- Higher timeframe (HTF) for each bar size: 15m->1h, 30m->2h, 45m->4h, 1h->4h, 2h->session (daily), 4h->session.
  HTF values only from the last HTF bar that had fully COMPLETED by the signal bar's end time.

## Orders and fills (CLAUDE.md item 2)
- Signals are known at the close of the signal bar. "Close entries" fill at that close. "Stop entries" place a buy
  stop 1 tick above the setup bar's high (sell stop 1 tick below its low), live for the idea's declared number of
  bars; it fills on a touch, at the stop price or at the open if price gaps through. It is cancelled if price first
  trades 1 tick beyond the setup bar's other extreme, or when a newer setup (either side) appears.
  If the fill bar also reaches the protective stop, the trade is counted as stopped in that bar (pessimistic).
- One position at a time; signals while in a trade are ignored. Long and short both traded (reported separately).
- Protective stop (filled on touch, or at the open if gapped through), target (filled only if price trades at
  least 1 tick THROUGH it; a "touch" variant is reported for the picks), break-even, trailing and time exits as below.
- Maximum hold for every version: 10 sessions (exit at the close of the 10th session counting the entry session).
  These are swing trades: overnight and weekend holding allowed.

## The exit / risk-to-reward grid (the user's request; the same for every idea)
- Target: 1R, 1.5R, 2R, 3R, 4R, none (6). R = entry price - initial stop.
- Initial stop (5): "bar" = 1 tick beyond the setup bar's extreme; "swing" = 1 tick beyond the lowest low (highest
  high for shorts) of the 10 bars up to and including the setup bar; "1 ATR", "1.5 ATR", "2 ATR" = that many ATR(14)
  (setup bar value) from the fill price. Trades with R <= 0 are skipped.
- Break-even at 1R: off / on (once a 15m bar has traded 1R in favour, the stop moves to the entry price from the next
  15m bar).
- Trailing (3): off; "EMA" = after each completed bar the stop is raised to 1 tick below the 20 EMA (shorts: above)
  if that is tighter (never loosened); "ATR" = after each completed bar the stop is raised to the highest high since
  entry minus 2 x ATR(14) (chandelier), if tighter.
- Time stop: off / on (exit at the close of the Nth bar after the entry bar; N declared per idea).

## Vague parts of the sources (entry grid, the same three switches for every idea)
- A: the idea's own vague rule, off / on (defined in each idea's DECLARATION).
- HTF bias: off / on. On = longs only if the last completed HTF bar has EMA10 > EMA30, shorts only if EMA10 < EMA30.
- Session filter: off / on. On = the signal bar must end between 09:45 and 16:00 NY (inclusive) and stop entries
  may fill only on 15m bars inside 09:30-16:00 NY. Off = all ~23 hours.
- Bar size: 15m, 30m, 45m, 1h, 2h, 4h.
Versions per idea: 6 bar sizes x 2 x 2 x 2 x 6 targets x 5 stops x 2 x 3 x 2 = 17,280. Six rule sets (ideas 12, 13,
13-CCI, 14, 15, 16) = 103,680 versions per market, all logged in results/research_bots/TRIALS.csv.

## Costs and results
- Main: real MNQ cost 1.12 index points a round trip ($2/point); S&P: MES 0.75 points ($5/point). Also 0.005% and
  the 0.02% stress cost. Daily pnl in % of the entry price, marked to market at each session's last 15m close
  (costs charged on the exit day). Sharpe = mean/sd of daily pnl over all sessions with data, x sqrt(252).
- Periods: p1 Dec 2012 - Sep 2021, p2 Oct 2021 - Jul 2024, p3 Aug 2024 - 6 Nov 2026 (session end dates); per year too.
- Dollars per 1 contract: per year, worst month, worst drop, longest losing streak, without the best 1% of trades,
  buys vs sells.

## The pick (p1 only)
- Each idea's pick = the version with the best robust score: its p1 Sharpe (real MNQ cost) averaged with its +/-1
  neighbours on every grid dimension above (lab_checks.robust). Versions with fewer than 30 p1 trades cannot be the
  pick. The grid order for neighbours is as listed (bar size, A, HTF, session, target, stop, BE, trail, time).
- Reported for each idea: how many of the 17,280 versions are positive on p1, p2, p3 at real cost; the best robust
  version per bar size (information only).
- S&P: the Nasdaq pick is run unchanged on S&P (MES cost). S&P's own p1 pick is shown for information only.

## Screen and pass bar (unchanged from ../../BRIEF.md and CLAUDE.md)
- Dead at the screen if the pick's own p1 Sharpe at real MNQ cost < 0.3 or it has < 30 p1 trades. No rescue filters.
- Survivors: Sharpe >= 0.5 and profitable in p2 AND p3 at real MNQ cost; profitable at 0.02% in p2 and p3;
  Bonferroni t-test on R per trade (n tests = all versions of the idea x ideas); trade-order Monte Carlo (10,000);
  slot-shuffle null (15m base bars, same time-of-day slot, whole span re-shuffled, every version of all six rule sets
  recomputed, statistic = p2+p3 Sharpe at real cost, family-wise max over all versions) p <= 0.05 (also shown for
  information: in each shuffle the p1 robust pick is re-made per idea and the max of the six picks' p2+p3 Sharpe
  is used - the "re-pick" null; at least 200 shuffles); deflated Sharpe
  counting all versions (plus earlier TRIALS.csv rows); random-walk run shows no edge; then confirmation markets
  unchanged (2 of 3 profitable at 0.02%), beats holding NQ risk-adjusted. Buys and sells reported separately.
- If an idea passes everything: candidate.pine (UNTESTED in TradingView - lab candidate). Otherwise the best near-miss
  of the group gets a NEAR-MISS candidate.pine.
