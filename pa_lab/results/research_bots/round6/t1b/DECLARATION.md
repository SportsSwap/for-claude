# Round 6 tester R6-T1b - daily dip family B (SHORTLIST ideas 6-12): declaration

Declared 2026-12-20 by R6-T1b, BEFORE any market data (Yahoo or Dukascopy) was read for these ideas. Prior lab
results (round 3 D1 dip family, round 4 MFI) are known from the lab notes only. Later changes are dated addenda at
the end; nothing above them is edited. Code: scripts/research_bots/round6/t1b/ (modules r6t1b_*); tests:
tests/test_r6_t1b_*.py. Everything in /home/user/for-claude/CLAUDE.md, round6/BRIEF.md and
round6/COMMON_RULES_TESTERS.md (incl. the round-6 additions) applies.

All seven ideas are ONE long-only daily family on one shared engine (the round-3 D1 simulator extended):
the family-wise luck tests count every version of every idea together (624 versions, listed below).

## Common rules (all ideas)

### When orders happen
Every entry and every non-stop exit is at the 16:00 New York close (about 08:00 Sydney Nov-Mar, 06:00 Apr-Oct);
stops are resting orders. The one exception is idea 11's "noise exit" versions (an intraday check, needs alerts or
automation) - said plainly in the results.

### Data
- Lab window: Dukascopy 1-minute USATECHIDXUSD (Nasdaq-100 = MNQ, main) and USA500IDXUSD (S&P 500 = MES), read
  only inside `lab.guard.unlock("final_test")` (LAB_UNLOCK=final_test, logged), built into 09:30-15:59 NY daily bars
  exactly as round 3 D1 (open = 09:30 bar open, close = 15:59 bar close, days with < 300 regular-hours minutes
  dropped, 0.25 tick) with the minute path between consecutive closes for stops. LAST DAY USED = 31 Dec 2025: every
  day after that is cut away on load, before any calculation (2026 is the user's fresh TradingView test).
  Yahoo ^NDX / ^GSPC bars before the first Dukascopy day are put in front as indicator warm-up only (no trades).
- Side data from Yahoo daily (data/yahoo, cut at 31 Dec 2025 on load), matched by calendar date:
  QQQ (for Nasdaq) and SPY (for S&P) open/high/low/close/volume (prices total-return adjusted for MFI, as round 4);
  IWM open/high/low/close (Russell 2000; see idea 10); ^VIX, ^VXN, ^VIX3M closes. Implied vol is used only as the
  PRIOR day's close (VIX settles 16:15 NY, after our 16:00 decision). Nasdaq uses ^VXN where it exists, ^VIX
  before; S&P uses ^VIX. ETF volume of the signal day is used at the 16:00 decision (it is nearly complete by
  15:59; on TradingView the chart's own CME volume plays this part). A side series missing on a day = that day's
  condition is false (no trade), never filled from a later day.
- Trading calendar for "trading day of the month" (idea 12): the SPY Yahoo dates (complete NYSE calendar; the
  calendar is known in advance, so this is not look-ahead).

### Indicators (bars up to and including the signal day; nothing later)
As round 3 D1 (dipcore.py): SMA, Wilder RSI, ATR14 = simple mean of the last 14 true ranges, IBS = (C-L)/(H-L)
(no signal if H == L), RV20 = st. dev. of the last 20 daily log returns. MFI(n) = money flow index on typical price
x volume (round 4's r4e_core.mfi). F2 "VIX stretch" (round 3) = prior-day implied vol > 1.05 x the 10-day mean of
prior-day implied vol.

### Trades and fills
- Long only. 1 contract (1 MNQ on Nasdaq at $2/point, 1 MES on S&P at $5/point) per unit; idea 10's sizing versions
  use 2 units on strong votes. One position at a time per version and market; a close exit and a new signal on the
  same close = two round trips, both paid.
- Entry at the signal day's close (15:59 bar close). Exits checked at each later close: pdh = close above the
  prior day's high; ma5 = close above SMA5; ibs = IBS > 0.8; plus the idea's own exits below; always out at the
  close of day H at the latest ("cap", H counted in closes after the entry close). All caps here are 3-10 closes
  (the user's "nothing much over ~2 weeks").
- Stop S = entry - k x ATR14(entry day), resting, on the 1-minute path after the entry minute (day and night):
  a minute opening at/below S fills at that open, else a low touching S fills at S. k = 6 is the wide emergency
  stop (lab lesson: no tight stops on mean reversion). There are no profit-target limit orders in this family, so
  the "touch-only target" variant does not apply (said in each result).
- Costs: main = real: MNQ 1.12 index points a round trip; MES 0.75 points. Also 0.005% and the 0.02% stress cost
  (of price, a round trip). Each unit pays its own round trip.

### Periods, pick and screens
- p1 = 1 Dec 2012 - 30 Sep 2021 (pick only here), p2 = 1 Oct 2021 - 31 Jul 2024, p3 = 1 Aug 2024 - 31 Dec 2025.
- Score of a version = Sharpe of its daily % pnl (each trade booked on its exit day, every lab day counted,
  x sqrt(252)) on Nasdaq (MNQ) in p1 at real cost; versions with < 30 p1 trades score nothing. Robust score = own
  score averaged with its +/-1-step neighbours on each ordered setting inside the same categorical group
  (dipcore.robust_score). The pick = best robust score. Control versions (marked "control") can never be picked.
- Gate first (stage 1): Yahoo daily ^NDX and ^GSPC 1993-01-04 .. 2012-11-30 (start later where side data starts:
  QQQ volume 1999-03-10, IWM 2000-05-26; VXN falls back to VIX; VIX3M from 2006-07-17, before that idea 8's R1 acts
  like R0), daily-bar fills, 0.02% a round trip. An idea DIES if its declared MAIN version loses money on ^NDX or
  on ^GSPC, or fewer than half of its versions are positive on ^NDX. Noise-exit versions (idea 11) need minutes: at
  the gate they are not run and not counted.
- First screen: the pick's Nasdaq p1 real-cost Sharpe < 0.3 -> dead, no rescue filters.
- Holds up (CLAUDE.md item 8): Nasdaq real-cost Sharpe >= 0.5 in p2 and in p3, profitable in p2 and p3, profitable
  over the whole span at the 0.02% stress cost, and the family-wise day-shuffle luck test p <= 0.05.
  "PASSED all but luck test" = everything except the luck test. Also reported for every pick (not part of the
  bar, but stated plainly): >= 30 trades in each period; Bonferroni t-test; deflated Sharpe; day-shift placebo;
  beats holding the Nasdaq (whole-span Sharpe); MES p2 and p3 positive ("works on the S&P 500 too"); and the two
  baselines below.
- Baselines every pick is compared with on the SAME data and costs: (B1) the round-3 "Dip buy + VIX stretch" pick
  (vol_filter F2, m=1, no trend filter, exit ma5, cap 15, k 6) and (B2) plain IBS < 0.2 (exit ma5, cap 15, k 6, the
  round-3 IBS pick). Shown: Sharpe per period, $ a year, worst month / drop, and the trades the new rule shares
  with B2 vs the trades only the new rule takes (does the new part ADD anything?).

### Luck tests (all versions of all seven ideas count)
(a) t-test on R per trade (net points at real cost / ATR14 at entry), Bonferroni x (all rows of TRIALS.csv after
my rows are logged), and also x 624 (this family only).
(b) Trade-order reshuffle Monte Carlo, 10,000 runs, drawdown range in R (lab_checks.trade_order_mc).
(c) Day-shuffle market-structure null (round 3 D1's null for daily bars): from 1 Oct 2021 on, every day takes the
moves (gap from the last close, high/low/close against its open) of a random p2+p3 day; Nasdaq, S&P, QQQ, SPY and
IWM all take the SAME source date (prices and volume move together), implied vol stays on its real date.
Statistic: Nasdaq p2+p3 Sharpe at real cost on the daily-bar simulator. Family-wise p = share of 1,000 shuffles
whose maximum over ALL 624 versions reaches the pick's real value. (Noise-exit versions run as their ma5 twins in
this null, since it has no minutes.)
(d) Day-shift placebo: each version's entry signals shifted by s trading days (circular inside the lab window,
s = 21, 26, 31, ... up to n-21), same exits, real prices; statistic Nasdaq p2+p3 Sharpe at real cost on daily
bars; family-wise over all 624 versions. Tests "does the timing of the dip matter, or is it just being long".
(e) Deflated Sharpe (Bailey & Lopez de Prado) with N = all TRIALS.csv rows.
(f) Random walk: the whole family run on driftless random-walk daily bars (random volume and implied vol) must
show no edge (tests assert it; the result is reported).

### Reports
Per idea: GATE, all versions (csv), pick, per-period and per-year tables, dollars per 1 MNQ and 1 MES (per year,
worst month, worst drop, longest losing streak, without the best 1% of trades, buys only - there are no sells),
hold time (mean / median / longest, in trading days), trades removed by each filter, baselines, luck tests, verdict.
Every version run is logged in results/research_bots/TRIALS.csv (bot = R6-T1b), one append per run.
candidate.pine for every idea that passes the first screen, titled with its lab status, following the round-6
BRIEF's Pine rules.

## Idea 6 - Volume-confirmed dip (P6)
Relative volume RV = signal-day ETF volume / mean of the PRIOR 20 days' volume (QQQ for Nasdaq, SPY for S&P).
- Entry types: "ibs0.2" / "ibs0.3": down day (close < prior close) AND IBS < theta AND RV >= r;
  "mfi": MFI(2) of the ETF < 10 AND RV >= r.
- r in {1.2, 1.5, 2.0}; gate in {off, F2 VIX stretch}; exit in {pdh, ibs, ma5}; cap H in {3, 5, 10}; k = 6.
- 3 x 3 x 2 x 3 x 3 = 162 versions, plus 54 CONTROL versions "quiet dips": the same entry types with RV < 0.8
  (instead of RV >= r), gate x exit x cap (3 x 2 x 3 x 3). Total 216. The volume story is supported only if the
  quiet-dip controls do worse than the loud ones.
- Reported add-on for the pick only (not a selection setting): volatility-scaled size (units = median ATR of the
  prior year / today's ATR, capped 0.5-2), to show what it does to the worst losses.
- MAIN: ibs0.3, r 1.5, gate off, exit pdh, cap 5, k 6.

## Idea 7 - Lower band + IBS (P5, Quantitativo)
Lower band = highest high of the last n_h days - m x mean(high - low) of the last n_r days.
- Entry: close < lower band AND IBS < theta; optional gate F2 (VIX stretch).
- n_h {5, 10} x n_r {20, 25} x m {2.0, 2.5, 3.0} x theta {0.25, 0.30} x gate {off, F2} x exit {pdh, ibs} x
  cap {5, 10}; k = 6. 192 versions.
- Reported: the band-only twin of the pick (theta = 1, i.e. no IBS condition; logged as 1 extra control trial) and
  the trades the IBS condition removes.
- MAIN (source): n_h 10, n_r 25, m 2.5, theta 0.30, gate off, exit pdh, cap 10.

## Idea 8 - MFI-2 guarded (C4)
- Entry: MFI(2) of the ETF (QQQ for Nasdaq, SPY for S&P) < x at the close. x {5, 10, 15}.
- Regime filter R: R0 none; R1 skip if close < SMA200 AND prior-day VIX / VIX3M >= 1.0; R2 skip if close < SMA200
  AND RV20 > the 80th percentile of RV20 over the PRIOR 252 days.
- Exit: close above the prior day's high; cap H {5, 10}.
- Failed-bounce stop F: F0 none (k = 1000, never hit); F1 at the 2nd close after entry, if close < entry price AND
  close < the entry day's low, sell at that close (no ATR stop); F2 resting stop entry - k x ATR14, k {2.5, 4}.
- 3 x 3 x 2 x 4 = 72 versions. R0+F0 with x 10, cap 10 = the round-4 rule (the user's MFI): the comparison point.
- EXTRA pass bar (the user: "loses a lot when it loses"): vs the round-4 rule on the same data (Nasdaq, whole span,
  1 MNQ, real cost) the pick must cut the worst trade, the worst month AND the worst drop by at least 30% each,
  with the average trade no more than 20% lower. Reported: what R and F remove in p2+p3 (losers or winners?).
- MAIN: x 10, R1, cap 5, F1.

## Idea 9 - Williams VIX Fix dip (S9)
WVF = (highest close of 22 days - today's low) / highest close of 22 days x 100. Spike = WVF >= upper Bollinger
band of WVF (20 days, 2.0 population st. dev.) OR WVF >= 0.85 x highest WVF of the last 50 days (ChrisMoody
defaults only; no tuning of 22/20/2/50/0.85).
- Entry: "signal" = buy at the close of a spike day; "fade" = buy at the close of the first day that is not a spike
  after one or more spike days. IBS filter {off, IBS < 0.3}. Exit {ma5, pdh, ibs}; cap {5, 10}; k {6, 3}.
- 2 x 2 x 3 x 2 x 2 = 48 versions. Head-to-head with the real VIX: compared with baseline B1 (VIX stretch).
- The 1-hour version suggested by the scout is NOT part of this daily family (not run here).
- MAIN: signal, IBS off, ma5, cap 5, k 6.

## Idea 10 - Three-index washout vote (C11)
Votes (each 0/1) at the 16:00 close, for the traded ("home") market and the other two indices:
v1 home IBS < 0.25; v2 other index IBS < 0.25 (S&P for Nasdaq, Nasdaq for S&P); v3 Russell 2000 IBS < 0.25;
v4 home ETF MFI(2) < 20; v5 home RSI(3) < 20; v6 home implied vol stretch (prior day >= 1.05 x 10-day mean).
Russell: the Dukascopy Russell minutes (USSC2000IDXUSD) only start in 2019, so the vote uses IWM's Yahoo daily bar
(09:30-16:00 regular session, same calendar date) for the whole span; IWM starts 26 May 2000 (the gate starts then).
- Enter when votes >= V, V {3, 4, 5}; sizing {flat 1 unit, by votes: 2 units when votes >= V + 2}; exit {ma5, pdh};
  cap 7; k {6, 3}. 3 x 2 x 2 x 2 = 24 versions.
- Reported: dips where all three indices voted (v1, v2, v3 all 1) vs Nasdaq-only dips; v6 on vs off.
- MAIN: V 4, flat, ma5, k 6.

## Idea 11 - Noise-band washout (C3)
m = close / 09:30 open - 1 (the cash-session move); band = mean |m| over the previous N sessions (today excluded).
- Entry: m <= -z x band AND IBS < 0.35; VIX filter {off, F2}.
- Exit "ma5" (close above SMA5) or "noise": on each later day, the first :00 / :30 check from 10:00 to 15:30 NY at
  which the minute close is above the prior day's close AND above the session's running average price (mean of
  the minute closes since 09:30 - a TWAP, because the CFD minutes have no real volume) -> out at that minute's
  close; otherwise the day's close counts as usual (cap). Cap 5; k {6, 3}.
- N {14, 20} x z {1.0, 1.5, 2.0} x VIX {off, F2} x exit {ma5, noise} x k {6, 3} = 48 versions.
- Gate: noise versions cannot run on daily data (not run, not counted there). On the gate's Yahoo data the 09:30
  open is Yahoo's daily open.
- Reported: trades shared with plain IBS < 0.2 vs trades only this rule takes.
- MAIN: N 20, z 1.5, VIX off, ma5, k 6.

## Idea 12 - Month-end flow dip (C12)
Window W = the last w1 and the first w2 trading days of each month (SPY calendar).
- Entry: inside W: IBS < a_in; outside W: IBS < 0.2 AND F2 VIX stretch.
- (w1, w2) {(4, 3), (3, 2)} x a_in {0.3, 0.4, 0.5} x exit {ma5, pdh} x k {6, 3}; cap 5. 24 versions.
- Reported: in-window vs out-of-window trades.
- MAIN: (4, 3), a_in 0.4, ma5, k 6.

## Version count
216 + 192 + 72 + 48 + 24 + 48 + 24 = 624 (+1 band-only control for idea 7's report).

## Addenda
(none yet)

### Addendum 2026-12-20 (after the first gate run, before any lab-window data)
1. Code fix, no rule change: the first gate run let idea 10 (vote) trade from 1993, against the declaration (its
   gate starts 26 May 2000, when IWM exists). Re-run with the declared start; the first run is replaced (its rows
   stay logged in TRIALS.csv).
2. Data note: Yahoo ^NDX opens equal the prior close on about 90% of days in 1993-97 and 32% in 1998-2002 (^GSPC
   73-98% before 2008), so idea 11's "cash-session move" (close / open - 1) is mostly close-to-close at the gate.
   The gate verdict stays on the declared index data; as INFORMATION only, idea 11's 24 daily versions are also
   run on QQQ (1999-03 on) and SPY (1993-01 on) Yahoo bars, which have real opens.
