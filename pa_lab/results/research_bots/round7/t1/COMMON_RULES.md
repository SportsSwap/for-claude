# Tester R7-T1 - close-to-next-day engine: rules shared by ideas 1-7

Declared 2026-12-22 by tester R7-T1 BEFORE any market data (Yahoo, VIX or Dukascopy) was read for these ideas.
Each idea's DECLARATION.md adds its own rules, grid and main version. Applies on top of CLAUDE.md, research_bots
BRIEF.md, round6/BRIEF.md, round7/BRIEF.md and round7/COMMON_RULES_TESTERS.md (incl. the ROUND 6 and ROUND 7
ADDITIONS). Later changes only as dated addenda at the bottom.
Code: scripts/research_bots/round7/t1/ (modules r7t1_*); tests: tests/test_r7_t1_*.py.

## The seven ideas form ONE family
weak_close_night (1), dip_limit_day (2), close_pressure_fade (3), last_hour_fade (4), weak_mornings (5),
pre_holiday (6), fear_night (7) - about 1,128 versions. All are decided at or near the 16:00 New York close and
are out by the next session's close at the latest (idea 6: two closes). Every version of all seven counts together
in the family-wise luck test, and every row of TRIALS.csv counts in the Bonferroni / deflated-Sharpe counts.

## Data (nothing after 31 Dec 2025 is read into any result; 2026 stays unseen for the user)
- Gate (stage 1): Yahoo daily ^NDX and ^GSPC 1993-01-04 .. 2012-11-30 for every version a daily bar can show
  (each idea says which). Years where more than 20% of a Yahoo index's opens equal the prior close (stale opens)
  are left out of open-based gate versions (reported).
- Stage 2: Dukascopy 1-minute USATECHIDXUSD (Nasdaq-100 -> MNQ) and USA500IDXUSD (S&P 500 -> MES), read inside
  lab.guard.unlock("final_test") (LAB_UNLOCK=final_test, logged), from the round-6 T1a cache (round-3 minute path on
  the 0.25 tick, already CUT at 2025-12-31). All minutes, day and night (the Globex-style CFD hours).
- Sessions: a session = a New York weekday with regular-hours minutes 09:30-15:59 (>= 150 minutes, first minute by
  09:35); half-days (close 13:00) are sessions. Session bar: open = 09:30 bar open, high/low over the session,
  close = the last regular-hours bar's close (15:59 bar = "16:00 close"; 12:59 bar on half-days).
  Yahoo daily bars are spliced in front only to warm up indicators (no trades before Dec 2012).
- "Price at T" = the close of the last minute bar that starts before T (so "16:00" = close of the 15:59 bar,
  "08:25" = close of the 08:24 bar). "Open at 09:30" = the open of the 09:30 bar. Overnight times belong to the
  NEXT session date D': morning times (03:00, 08:25, 09:30, 10:30, ...) are on D'; evening times (18:00, 23:30)
  are on the calendar day before D' (Sunday evening for a Monday session). A needed price whose bar is more than
  15 minutes away from T (missing data) = no trade that day (entries) or the last available close (exits).
- Volatility indices: Yahoo ^VIX, ^VXN daily, cut at 2025-12-31. At a 16:00 decision only the PRIOR day's VIX/VXN
  close is used (VIX settles 16:15). Idea 7 enters at 23:30 and may use the same day's VIX close.
- Data hole (DATA_HOLE_NOTE.md): any position (or resting entry order) is closed / cancelled at the last close
  before a gap between minute bars longer than 5 days.

## Indicators (session bars up to and including the signal day unless said otherwise)
IBS = (C - L)/(H - L) (0.5 if H = L); ATR14 / ATR10 = simple mean of the last 14 / 10 true ranges; sigma20 = st.
dev. of the 20 close-to-close returns BEFORE the signal day; SMA(n) of closes; Wilder RSI(2); r = C/C_prev - 1.
"Stretch" gate = the lab's round-3 F2: implied vol (VXN for Nasdaq where it exists, VIX before; VIX for S&P) prior
close >= 1.05 x SMA10 of its prior closes.

## Orders and fills (CLAUDE.md item 2; one engine for all ideas, r7t1_engine.py)
- Market entries / exits at a time T happen at "price at T" (entries at a bar close happen at that close).
- Resting LIMIT entry at L, valid from T_a to T_b: fills only if price trades THROUGH (a bar low < L for a buy), at
  L, or at the bar open if a bar opens beyond L (better price). Touch-fill variant (low <= L) reported for picks.
- Resting protective stop: fills on a touch at the stop, or at the open of a bar that opens through it.
- Resting exit limits / targets: fill only if traded through (high > level for a long), at the level, or at the
  open if a bar opens beyond it. Touch variant ("price stopped on the line") reported for picks.
- Same bar reaches stop and target = stop first. In a limit-entry fill bar only the stop is checked.
- Prices on the 0.25 tick: buy limits and long stops round down, sell limits / targets for longs round up (mirror
  for shorts). One position at a time per version; a signal while in a trade is skipped; a trade that exits at a
  close lets a signal at that same close enter.

## Costs, dollars
Main: real MNQ 1.12 points a round trip ($0.62/side + 1 tick/side; $2/point), MES 0.75 points ($5/point).
Also: 2x cost; "bad fills" = real cost + 2 ticks (0.5 point) on every market or stop order side (entries at a
close/time, time exits, stops; resting limits and targets get no extra); 0.005% and 0.02% of price a round trip;
NNQ view = 2.25 Nasdaq points a round trip (0.5-point tick: 1 point of slippage, plus an assumed ~1.25 points of
nano commission and fees) at $0.20/point. Dollars per 1 contract: per year, worst month, worst drop, longest losing
streak, without the best 1% of trades, average $ per trade, buys vs sells, hold hours.
R per trade = net points / risk, risk = the stop distance where a stop exists, else ATR14 of the signal day.
Sharpe = daily % pnl (of the entry price) booked on the exit session, all sessions of the period, x sqrt(252).

## Periods, pick, screen
p1 Dec 2012 - Sep 2021 (pick only), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - Dec 2025 (trades by entry session).
Pick on p1 by the robust score: own p1 Sharpe at real cost averaged with the +/-1-step neighbours on every ORDERED
setting (categorical settings such as the trigger type have no neighbours), >= 30 p1 trades needed. Judged on the
Nasdaq (MNQ) unless the idea says pooled; the S&P (MES) runs the pick unchanged ("works on the S&P too").
First screen: pick p1 Sharpe < 0.3 at real MNQ cost = dead (no rescue filters). Versions positive per period
reported.

## Gate survival rule (stage 1)
An idea survives the gate only if its declared MAIN version makes money at 0.02% a round trip on ^NDX AND ^GSPC,
and at least half of its gateable versions make money at 0.02% on ^NDX. Daily-bar fills are conservative (stop
first whenever the day's range reaches it). Ideas that need intraday prices (4, 5, 7) cannot be gated on daily
data: stated, and Dukascopy p1 is their kill test.

## Luck tests (for anything that passes the first screen)
(a) t-test on R per trade, Bonferroni x (all TRIALS.csv rows incl. this family) and x (this family's versions);
(b) trade-order Monte Carlo, 10,000 reshuffles, drawdown range in R;
(c) day-shift placebo (the matched null for overnight trades): every version's signal series (with its side) is
    shifted by s sessions (circular inside Dec 2012 - Dec 2025); each day's own order prices, stops and exit times
    are kept, the minute engine re-simulates at real cost; s = 63, 68, ..., n - 63; statistic = whole-window NQ
    Sharpe (pooled where judged pooled); family-wise p = share of shifts whose MAX over ALL family versions >= the
    pick's real value; single-version p also reported;
(d) deflated Sharpe counting all TRIALS.csv rows; (e) random-walk run: every version on synthetic driftless
    24-hour minute data must show no edge (tests + a synthetic report).

## Holds up (pass bar)
Real-cost Sharpe >= 0.5 in p1, p2 and p3 and profitable in p2 and p3; >= 30 trades per period; profitable at
0.02%; day-shift family-wise p <= 0.05, Bonferroni p <= 0.05, deflated Sharpe >= 0.95; works on the S&P (MES
positive in p1-p3 unchanged); beats holding the index (whole-window Sharpe); then the confirmation markets.
Failing ONLY the luck tests = "PASSED all but luck test", kept with a labelled script. Every idea passing the first
screen gets a candidate.pine (round-6/7 Pine rules).

## Sydney placing
Each RESULTS.md says how the user places it: by hand Oct-Mar (16:00 NY = 08:00 Sydney) / Apr-Sep (16:00 NY = 06:00
Sydney, asleep: needs Trade-at-Settlement, a broker timed order or a TradingView alert to a broker bridge), which
parts are resting orders, and which need automation.

## Addendum 2026-12-22 (data engineering, before any stage-2 result was computed)
The CFD minutes trade a short session (to ~13:00) on NYSE holidays and run to 13:15 on half-days, so the
minute-based half-day detection would have mistaken holidays for half-days. Sessions are therefore: weekdays with
regular-hours data that are NOT NYSE holidays (the rule list in r7t1_ideas.nyse_holidays + the unplanned closures
listed in pre_holiday/DECLARATION.md); half-days = the NYSE rule list (day after Thanksgiving, 24 Dec / 3 Jul on
Mon-Thu), with the close = price at 13:00 and high/low over 09:30-12:59; other sessions whose regular-hours data
ends before 15:50 are data gaps and are dropped (NQ 8, ES 9). Counts: NQ 72 / ES 59 holiday sessions dropped,
29 / 28 half-days. The S&P minute data starts 23 May 2013 (after the data hole).
The gate for idea 2 has 288 long (W1) + 24 short = 312 versions (the declaration said 300 by mistake).
