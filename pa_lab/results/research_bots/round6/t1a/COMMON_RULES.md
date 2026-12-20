# Tester R6-T1a - daily dip family A: rules shared by ideas 1-5

Declared 2026-12-20 by tester R6-T1a BEFORE any market data (Yahoo, VIX or Dukascopy) was read for these ideas.
Each idea's DECLARATION.md adds its own rules, versions and main version. Applies on top of CLAUDE.md,
round6/BRIEF.md and round6/COMMON_RULES_TESTERS.md (incl. its ROUND 6 ADDITIONS). Later changes only as dated
addenda at the bottom. Code: scripts/research_bots/round6/t1a/ (modules r6t1a_*); tests: tests/test_r6_t1a_*.py.
The engine reuses the round-3 dip engine (round3/d1_dip: dipcore, d1lib, d1minute) by import; new entry types
(limit / buy-stop next day, resting exit limits) live in r6t1a_core.py.

## The five ideas form ONE family
fear_curve (1), vix_rsi (2), stretch_limit (3), reclaim_stop (4), smash_day (5). All long only, all decided at
the 16:00 New York close. Every version of all five counts together in the family-wise luck test and in the
Bonferroni / deflated-Sharpe trial counts (plus every other row of TRIALS.csv).

## Data (nothing after 31 Dec 2025 is read into any result; 2026 stays unseen for the user)
- Gate (stage 1): Yahoo daily ^NDX (main) and ^GSPC, 1993-01-04 .. 2012-11-30 (earlier days only warm up
  indicators). Ideas needing VIX3M are gated on the window where VIX3M exists (see idea 1).
- Stage 2: Dukascopy minutes USATECHIDXUSD (Nasdaq-100 -> MNQ) and USA500IDXUSD (S&P 500 -> MES), read inside
  lab.guard.unlock("final_test") (LAB_UNLOCK=final_test, logged), via the round-3 cached regular-hours bars + minute
  path (d1minute.daily_and_path, 0.25 tick), then CUT at 2025-12-31 (days and minutes after it dropped before any
  computation). Daily bar = 09:30-15:59 NY (close = 15:59 bar close). Yahoo warm-up days in front (no trades).
- Volatility indices: Yahoo ^VIX, ^VXN, ^VIX3M daily, cut at 2025-12-31. At the 16:00 decision of day i only
  (a) the PRIOR day's close/open/high/low and earlier, and (b) TODAY's opening print (09:30) may be used. Today's
  VIX close is never used (it settles 16:15). "Implied vol" for stretch rules = ^VXN for Nasdaq where it exists,
  ^VIX before, ^VIX for S&P (round-3 convention, so the round-3 pick is reproduced). Idea 2 uses ^VIX for both
  (Connors' rule is on VIX). Idea 1 uses ^VIX / ^VIX3M for both (there is no 3-month VXN).
- Daily data check (not a result): a VIX bar with open == high == low == close is "flat"; rules that need the VIX
  open skip any gate year where more than 5% of VIX bars are flat (reported).

## Indicators (bars up to and including the signal day; round-3 definitions)
SMA(n); Wilder RSI(n); ATR14 = simple mean of the last 14 true ranges; IBS = (C-L)/(H-L); prior high/low/close.

## Orders and fills (CLAUDE.md item 2)
- Close entry: at the 16:00 close of the signal day.
- Next-day LIMIT buy at price L (placed right after the signal close, valid until the NEXT 16:00 close, i.e. over
  the overnight and the next cash session): fills only if price trades THROUGH L (a bar low < L), at L, or at the
  bar open if a bar opens below L (better price). Touch variant (low <= L) reported for the pick.
- Next-day BUY STOP at price B (same validity): fills when a bar's high >= B, at B, or at the bar open if it opens
  at/above B (worse price, gap honesty).
- If the order is not filled by the next 16:00 close it is cancelled; if that close is itself a setup, a new
  order is placed from it (same rule).
- Protective stop (resting): fills on a touch (low <= S) at S, or at the open of a bar that opens below S.
  After a mid-session fill the stop is live from the fill bar on; if the fill bar's low also reaches the stop the
  trade is stopped in that bar (conservative: we cannot see the order inside a bar). This applies to 1-minute
  bars in stage 2 and is very pessimistic on daily bars in the gate (stated; the gate is only a kill test).
- Resting sell limits (targets, "prior-day-high" exit limits): fill only if a bar's high > level (traded
  through), at the level, or at the bar open if it opens above. Touch variant reported for the pick.
- Close exits at the 15:59 bar close. Same bar stop and target both reachable = stop first.
- Path: stage 2 walks every 1-minute bar between two 16:00 closes (day and night); the gate walks daily bars.

## Costs, dollars
Real MNQ 1.12 index points a round trip per contract ($2/point), MES 0.75 points ($5/point); also 0.005% and the
0.02% stress cost. Each unit pays its own round trip. Dollars per 1 contract: per year, worst month, worst drop,
longest losing streak, without the best 1% of trades; all trades are buys. Hold time (days) reported.
R per trade = net points / ATR14 at the signal day. Sharpe = daily % pnl (of the first entry price) booked on the
exit day, x sqrt(252).

## Periods, pick, screen
p1 Dec 2012 - Sep 2021 (pick only), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - Dec 2025 (entries by entry day).
Pick on p1 by the robust score (own p1 Sharpe at real cost averaged with +/-1-step neighbours on every ordered
setting, inside the same categorical group), >= 30 p1 trades needed. Ideas 1-3 (VIX-gated, few trades) are judged
on pooled NQ+ES (equal weight % pnl, round-3 ideas 7-8 convention; trades counted NQ+ES); ideas 4-5 on NQ. The S&P
runs the pick unchanged. First screen: pick p1 Sharpe < 0.3 at real cost = dead (no rescue). Versions positive per
period reported.

## Gate (stage 1, Yahoo daily) survival rule
An idea (or declared sub-rule) survives only if its declared MAIN version makes money at 0.02% a round trip on
^NDX AND ^GSPC in its gate window, and at least half of its versions make money at 0.02% on ^NDX.

## Comparisons (BRIEF: the new part must ADD something)
Every pick is compared on the same days (stage 2, to Dec 2025) with (a) the round-3 "Dip buy + VIX stretch" pick
(ensemble m>=1, VIX stretch F2, exit close > SMA5, cap 15, 6 ATR stop; pooled NQ+ES) and (b) plain IBS (IBS < 0.2,
close > SMA5 exit, cap 15, 6 ATR stop), and holding the index. Also the share of the pick's entry days that are
baseline entry days, and the pick's result on the days that are NOT baseline days.

## Luck tests (for anything that passes the first screen)
(a) t-test on R per trade, Bonferroni x (all TRIALS.csv rows incl. this family);
(b) trade-order Monte Carlo, 10,000 reshuffles, drawdown range in R;
(c) day-shift placebo (long-only null): every version's SETUP signal series is shifted by s trading days
    (circular inside the stage-2 window Dec 2012 - Dec 2025), orders/exits re-simulated on the daily bars at real
    cost; s from 63 to n-63 in steps of 5; statistic = whole-window Sharpe (pooled or NQ as judged); family-wise
    p = share of shifts whose MAX over ALL family versions >= the pick's real value;
(d) deflated Sharpe counting all TRIALS.csv rows; (e) a random-walk run of the simulator must show no edge
    (tests + synthetic run).

## Holds up (pass bar)
Sharpe >= 0.5 and profitable in p2 and p3 at real MNQ cost; >= 30 trades per period (pooled where judged pooled);
profitable at 0.02%; day-shift family-wise p <= 0.05; Bonferroni p <= 0.05; deflated Sharpe >= 0.95; then the
confirmation markets. Failing ONLY the luck tests = "PASSED all but luck test", kept with a labelled script.
Every idea passing the first screen gets a candidate.pine (BRIEF Pine rules).

## Addendum 2026-12-20 (still before any data was read): timing details
- "Fill day" = the day whose close ends the path segment containing the fill (a close entry's fill day is the
  signal day). Close exits are checked from the fill day's close on for intraday/overnight fills (a limit filled
  at 11:00 may exit at that day's 16:00 close), and from the next close for close entries. Time cap H counts
  closes after the fill day.
- In the fill bar only the protective stop is checked (no target/exit-limit in the fill bar - conservative).
- After an exit by stop or target in a session, that day's close cannot start a new setup (round-3 rule); after an
  exit at a close, a setup at that same close may place a new order.
- The day-shift placebo and its "real" value run on daily bars (path = the daily bar), like round 3's shuffle.
