# Four slow momentum rules on MNQ (from the momentum research thread) - DECLARATION

Written 2026-12-26, BEFORE any market data was loaded for these rules. Later changes only as dated addenda below.
Source: the user's research thread (another chat) found 15 momentum strategies and quick-tested them on the Nasdaq
Composite cash index 2001-2018 with 1 point a side cost; its Pine was never compiled. Its numbers are treated as
unverified. The user asked this lab to run the top 4 through the full lab tests on MNQ only and write the code.

## The four rules (exact formulas as given by the research thread; daily bars, lookbacks in bars)
- M04 Dynamic speed (Goulding, Harvey & Mazzoleni 2023): S = sign(close / close[slow] - 1), F = sign(close /
  close[fast] - 1). Weight: S when S = F; 0.8 when S > 0 and F < 0 (correction); 0.2 when S < 0 and F > 0 (rebound).
- M07 AHL sigmoid: for EMA pairs (8,24), (16,48), (32,96) with alpha = 1/n: x = EMA_fast - EMA_slow; y = x / 63-bar
  stdev of close; z = y / 252-bar stdev of y (min 126); u = z exp(-z^2/4) / 0.89; forecast = 20 x mean(u), clip +-20.
- M02 Breakout (Carver): for n in (20, 40, 80, 160, 320): raw = 40 (close - mid) / (hi - lo) on the n-bar close
  channel, EWM span n/4, scaled to mean |forecast| 10 (expanding, fallback 0.82 for the first 252 bars); average x
  1.19, clip +-20.
- M06 Cubic (Schmidhuber 2021): log returns / 252-bar stdev (min 60), clip +-6, through the double-EMA filter at
  horizons (16, 32, 64, 128, 256); phi clipped +-2.5; f = phi - phi^3 / 1.78^2, 0 when |phi| > 1.78; average,
  scaled to mean |forecast| 10.
- Exposure: M04 = weight x 0.20 / vol; M07, M02, M06 = (forecast / 10) x 0.20 / vol; vol = EW stdev of daily returns
  (span 35) x sqrt(252), floored at its 2-year 5% quantile; cap +-2. LONG ONLY (main): exposure clipped at 0.
  Long-and-short is report only.
- The research thread's code is used as given (copied into the lab's code with a test that it matches the formulas).

## Bars, fills, sizing (MNQ)
- Daily bars = the 18:00-17:00 New York futures day built from Dukascopy NQ minutes (USATECHIDXUSD), Dec 2012 -
  31 Dec 2025. Warm-up before Dec 2012 (needed: up to 320 + 252 bars) from Yahoo ^NDX daily closes, used only to
  fill the indicator history, never traded or scored. Every value from completed bars only.
- Decide at the daily close, fill at the NEXT day's open (as the research thread did).
- Contracts: MNQ held = round(exposure x B), with B = 1 (main: 0, 1 or 2 contracts, as the user trades 1 MNQ) and
  B = 5 report only (finer sizing: 0-10 MNQ, results divided by 5 to compare per contract). A trade happens only
  when the rounded number changes. No stop, no target (none in the rules).
- Close any position before a data gap over 5 days (DATA_HOLE_NOTE.md, Feb-May 2013).
- No limits or targets, so the TradingView-way fill count and the strict lab count are the same (said in results).

## Versions (18) and pick (each rule picked on its own, p1 only, by the robust neighbour score)
- M04: slow {189, 252, 315} x fast {21, 42, 63} = 9 (neighbours: one step in slow or fast).
- M07: all EMA pair lengths x {0.5, 1, 2} = 3 (neighbours: adjacent scale).
- M02: lookback sets {all five (20..320), slow (80, 160, 320), fast (20, 40, 80)} = 3 (neighbours: all/slow and
  all/fast).
- M06: horizons x {0.5, 1, 2} = 3.
- The research thread's own settings (M04 252/21, M07 x1, M02 all five, M06 x1) are also reported as "as sent".
- Report how many versions are positive in p1, p2, p3 and all three.

## Benchmarks, same data and costs
Buy-and-hold 1 MNQ; MACD(12,144,9) daily long when MACD > signal (the user's benchmark, round 4 rule); the
momentum-cross pick (testing page #54: 4h, k 50, z 0.5, long only) re-run over the same days.
"Beats holding" = higher Sharpe over the whole span AND not worse in both p2 and p3.

## Costs
Real MNQ 1.12 points per round trip per contract ($0.62 a side + 1 tick); each change of contracts pays half a round
trip per contract changed. Also 0.005%, 0.02%, 2x cost, bad fills (+2 ticks a side), NNQ view.

## Periods, gate
p1 Dec 2012 - Sep 2021 (pick here only), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - 31 Dec 2025. 2026 never read.
Old-years gate (lab rule for daily ideas): each rule's as-sent version on Yahoo ^NDX daily 1993-2012 at 0.02% a round
trip, long only - if it loses money there, it is dead (report, do not tune).

## Reports
Per rule: real-cost Sharpe p1/p2/p3 (daily P&L), $ per year / worst month / worst drop / longest losing streak on the
main sizing, time in market and average contracts held, without the best 1% of days, per-year table, hold times,
trades a year, how the user places it from Sydney (daily decision after the 17:00 NY close = 08:00/09:00 Sydney,
fill at the 18:00 NY open = 10:00/09:00 Sydney... stated exactly in results).

## Luck tests
Bonferroni t-test (18 versions + the 4 as-sent), day-shift placebo of the exposure series (family-wise over all 18),
slot-shuffle market null (daily returns shuffled within calendar years, family-wise), 10,000 trade-order reshuffles,
deflated Sharpe over all lab trials, random-walk run (no drift and with drift) of the simulator.

## Pass bar (CLAUDE.md item 8)
First screen: p1 robust Sharpe < 0.3 at real cost = dead. Holds up: Sharpe >= 0.5 and positive in p2 and p3, positive
at 0.02% cost, shuffle p <= 0.05. Failing only the luck test = "passed all but the luck test", full write-up and
script. Also stated plainly: does it beat holding MNQ, and does it beat MACD(12,144,9) and the #54 pick.

## Scripts
Pine v6 (the lab standard; all lab scripts are v6) candidate.pine for each rule passing the first screen: daily
chart, any stock or futures symbol, exposure from the formulas above, Position size: Auto = round(exposure) contracts
on futures (0-2) / exposure x equity on stocks; title with lab status and "UNTESTED - needs to be backtested",
<= 120 characters; NNQ History symbol and MARKETS_GOLD_ASX.md header rules; margin 0.

## Addendum 2026-12-26 (before results): no MACD benchmark
The user asked to drop the MACD(12,144,9) comparison completely ("forget about the macd one now"). The benchmarks are
buy-and-hold MNQ and the momentum-cross pick (#54) only. Nothing else changes.

## Addendum 2026-12-26 (before any data for these): all 15 rules, best settings, every one on the testing page
The user: "Test all 15" ... "just make the code and find the best stuff for it ... I just want to be able to still
test it all". So the other 11 rules from the research thread are added, each gets a small declared settings grid
(bar size, lookback scale, long only vs long/short), each is picked on p1 by the robust neighbour score, and EVERY one
of the 15 gets a Pine script on the testing page labelled with its lab result (pass / passed all but luck /
near-miss / failed). Benchmarks: buy-and-hold MNQ and #54 only. Same costs, periods, luck tests and pass bar as above.
Bonferroni and the family-wise tests count every version of every rule.

### The 11 added rules (as sent by the research thread; sizing as above: exposure = weight x 0.20 / vol, or
### (forecast/10) x 0.20 / vol, vol = EW stdev span 35, cap +-2; decided at the close, filled at the next open)
- M01 EWMAC (Carver): speeds 8, 16, 32, 64; raw = (EMA(f) - EMA(4f)) / (close x vol / sqrt(bars per year)); each
  scaled to mean |forecast| 10; average x 1.13; clip +-20.
- M03 t-stat trend (Baltas & Kosowski): Newey-West t-stat of the slope of log price on time over 126 and 252 bars
  (lag = floor(4 (n/100)^(2/9))); +1 if t > 2, -1 if t < -2, else 0; average the two; sized with Yang-Zhang vol (63).
- M05 Straddle score (Benhamou et al. 2025): for n, a = ln(C / lowest close n) / (sd x sqrt n), b = ln(highest
  close n / C) / (sd x sqrt n) (sd = stdev of daily log returns over n), score_n = Phi(a) - Phi(b); short set
  (10, 20, 40, 60) and long set (250, 500) averaged within each set, weighted 0.25 / 0.75; forecast = 20 x score.
- M08 New high + wide trail (Wilcox & Crittenden): buy when the close is the 252-bar highest close; exit when the
  close falls more than 10 x ATR(10) below the highest close since entry. Long only; exposure = 0.20 / vol.
- M09 Clenow: 90-bar regression of log close on time; score = (exp(slope x bars per year) - 1) x R^2; long when
  score > 0 and close > SMA100 and no daily move over 4 sigma (90-bar stdev) in the last 90 bars; exit when close <
  SMA100 or score < 0; exposure x clip(R^2 / 0.5, 0.25, 1).
- M10 Trend Intensity (Pee 2002): dev = close - SMA60; TII = 100 x sum of positive dev / sum of |dev| over 30 bars;
  long above 80, short below 20, exit at 50.
- M11 KAMA system: KAMA(10, 2, 30); filter = 0.5 x 20-bar stdev of KAMA changes; long when KAMA rises more than the
  filter above its lowest value since the last signal, short when it falls more than the filter below its highest;
  6 x ATR(20) stop on the close.
- M12 52-week-high anchor: weight = 0.5 sign(252-bar return) + 0.5 sign(close - SMA200); long weights x (0.5 + 0.5
  clip((close / 252-bar highest close - 0.80) / 0.15, 0, 1)). Long only.
- M13 Quality momentum: base = mean(sign(63-bar return), sign(252-bar return)); x clip(1 - 3 ID, 0.5, 1.5) with ID =
  sign(252-bar return) x (share of down days - share of up days) over 252 bars; x clip(1 + 0.25 z, 0.5, 1.5) where z =
  the 756-bar z-score of the quadratic coefficient of a 252-bar fit of log price; halve when the 21-bar convexity
  (same quadratic fit over 21 bars) is in its top 20% (longs) / bottom 20% (shorts) of the last 252 bars.
- M14 Trend Core (merge): fast = mean(EWMAC 8, 16; breakout 20, 40; straddle short set); slow = mean(EWMAC 32, 64;
  breakout 80, 160, 320; straddle long set); weight on fast 0.5, but 0.1 in a correction (252-bar up, 21-bar down)
  and 0.6 in a rebound (252-bar down, 21-bar up); x 1.15; soft cap 10 z exp(-(z/2.5)^2 / 2) with z = forecast / 10;
  halve shorts after a 2-year (504-bar) loss when vol is in its top third (252 bars); scale by 20% / own 126-bar
  realised vol, clip 0.5-1.5.
- M15 Close momentum, stress-gated (Gao et al.; Baltussen et al.): 5-minute bars, New York time. Signal = close at
  15:30 / prior day's 16:00 close - 1; at 15:30 trade in its direction, out at the 16:00 close; full size if the
  20-day realised-vol rank over 252 days > 2/3, half if > 1/3, else no trade; only trade in M04's direction
  (as-sent M04 on daily bars, previous completed day). A real day trade (30 minutes).
Where the research thread's text leaves a detail open, the tester writes the choice here as a dated addendum
BEFORE running that rule, picking the plainest reading.

### Settings grid for the 11 added rules (and an extension for the first 4)
- M01, M03, M05, M09, M10, M11, M13, M14: bar size {daily, 4-hour (18:00 NY anchor)} x lookback scale {0.5, 1, 2}
  (all lookbacks/speeds/horizons multiplied; the vol estimator keeps its span in DAYS, i.e. x6 on 4h) x direction
  {long only, long/short} = 12 versions each.
- M08, M12 (long only by design): bar size {daily, 4h} x scale {0.5, 1, 2} = 6 each.
- M15: vol gate {as sent, off} x M04 direction filter {as sent, off} x direction {both, long only} = 8.
- Extension for M04, M07, M02, M06 (report next to their declared daily long-only grid above): bar size {daily, 4h}
  x scale {0.5, 1, 2} x direction {long only, long/short} = 12 each; their declared daily long-only pick stays the
  main result.
- Neighbours: scale one step; same bar size and direction. Pick per rule on p1 robust score; >= 30 p1 trades (or
  rebalances) where possible, else stated.
- 4h bars: decide at a 4h close, fill at the next 4h open. On the 4h versions the Pine script uses the chart's bars.

## Addendum 2026-12-26 (tester of M04 / M07 / M02 / M06, before any data was loaded for them): open details
Plainest readings, written down before running (no result seen):
- Warm-up (daily): all Yahoo ^NDX daily closes before the first NQ day (from Oct 1985), multiplied by one constant so
  the last Yahoo close before the splice equals the NQ level on the splice day (all four rules are scale-free). The
  expanding-mean scale of M02/M06 therefore starts in 1985. Report only: the same with only 600 warm-up bars.
  Yahoo is read line by line and stops at the first 2026 line (2026 never parsed).
- 4h versions: Dukascopy has no 4h history before Dec 2012, so they have NO warm-up; they hold 0 until their values
  exist (this costs the long-lookback 4h versions part of p1, stated per version). Every day counts in the Sharpe.
- Lookback scale multiplies only the lookbacks the thread's functions take as parameters (M04 slow/fast, M07 EMA
  pairs, M02 channel lookbacks, M06 horizons), rounded half up to whole bars (21 x 0.5 = 11). The fixed windows inside
  the thread's code (AHL 63 / 252 / 126, cubic 252 / 60, scale_forecast 20 / 252) stay as written (in bars).
  Vol on 4h: span 35 x 6 = 210 bars, bars per year 252 x 6 = 1,512 (floor window 2 x 1,512 bars).
- Contracts = floor(|exposure x B| + 0.5) with the sign of the exposure (round half up, as Pine's math.round).
- "Trades" for the >= 30 rule = contract changes (rebalances). Episodes = flat -> held -> flat; episodes are used for
  the losing streak, hold times and the trade-order reshuffle (also run on calendar months).
- Gate: Yahoo ^NDX 1 Jan 1993 - 30 Nov 2012, 1 unit of the index per contract, 0.02% a round trip per unit changed.
  Yahoo's ^NDX opens before about 2000 equal the previous close, so there the next-open fill is in effect a fill at
  the signal close (stated in results).
- Luck tests: t-test on daily net P&L (and on episodes), Bonferroni n = 186 (all declared versions of all 15 rules:
  18 + 4 as-sent + 48 extension + 96 + 12 + 8). Slot shuffle as declared for the 18 daily versions (daily open-gap and
  open-to-close moves swapped within calendar years, the move across the 2013 hole kept in place, warm-up years kept
  real). For the extension: 4h moves swapped within calendar year and time-of-day slot, daily bars rebuilt from the
  shuffled 4h bars, family-wise over all 66 versions of these four rules (the other testers' versions run on their own
  nulls; a family max over more versions can only raise p). Day-shift placebo: one random circular shift per draw
  (same fraction of the series for every version), family-wise over the 18 (and over the 66).
- "Beats holding": both facts reported - whole-span Sharpe above buy-and-hold, and Sharpe not below it in p2 and p3.

## Addendum 2026-12-26 (tester of M15, before any data was loaded for M15): open details
Plainest readings, written down before running (no M15 result seen). Already known before this test: bot_a's
late-day momentum (results/research_bots/bot_a/late_day_momentum, 2026-12-14) ran the plain 15:30 rule (all days, no
gate, no filter) on the same CFD to Nov 2026 and found it dead (p1 Sharpe -0.56 at real cost). That is the "gate off,
filter off, both directions" corner of this grid; it is re-run here on the M15 rules and days, not dropped.
- Times: NQ minutes are start-stamped (checked on the data before the run: the jump in activity at the cash open
  must sit on the minute stamped 09:30). 5-minute bars aligned to the clock in New York time. "15:30 close" = close of
  the 15:25 bar (last minute present in 15:25-15:29); "16:00 close" = close of the 15:55 bar (minute 15:59).
- Used days: New York weekdays with at least 370 of the 390 regular-hours minutes and the 15:59 minute present (the
  bot_a rule; NYSE 13:00 early-close days drop out, as MNQ has no 15:30 bar then). Prior day's 16:00 close = the
  previous used day's; if that day is more than 5 calendar days earlier (the 2013 data hole), no trade.
- Signal r = P(15:30) / prior P(16:00) - 1; r = 0 -> no trade. Entry at the 15:30 price, exit at the 16:00 price,
  one trade a day at most, no stop, no target (market orders at bar closes only: the TradingView way of counting
  fills and the strict lab way are the same).
- Daily bars (for M04 and the vol rank): the 18:00-17:00 New York futures day from the minutes (close = its last
  minute), with the Yahoo ^NDX warm-up spliced by one constant as in the M04 tester's addendum above (Yahoo read line
  by line, stops at the first 2026 line). Day i's trade uses the daily bar that ended at 17:00 on the previous used
  day (completed before 15:30 on day i).
- M04 as sent: the thread's dynamic_speed_weight(slow 252, fast 21) (weight 1/-1 when S = F, 0.8 correction, 0.2
  rebound, 0 when S or F is 0) -> direction = sign(weight). So longs are allowed unless both returns are down.
- Vol rank: rv = stdev of the last 20 daily close-to-close returns; rank = share of the previous 252 rv values that
  are <= today's rv (Pine's ta.percentrank(rv, 252) / 100). Full if rank > 2/3, half if rank > 1/3, else no trade.
- Half size on 1 MNQ. MAIN (what the user trades): 1-contract base, half rounds up to 1 MNQ (round half up, as
  Pine's math.round) - so with the gate on, the rule trades 1 MNQ when rank > 1/3 and nothing otherwise. Report only:
  (i) 2-contract base (full 2 MNQ, half 1 MNQ), shown in $ for 2 contracts and per contract; (ii) 1-contract
  "skip half" (trade only when rank > 2/3). Gate off = always full size. The pick is made on MAIN.
- Grid: gate {as sent, off} x M04 filter {as sent, off} x direction {both, long only} = 8. Neighbours = one switch
  flipped (lab_checks.robust on the 2x2x2 cube). Pick on p1 robust Sharpe at real MNQ cost, >= 30 p1 trades.
- Sharpe: daily % P&L (contracts x % move, minus cost) on every used day, zeros on days without a trade; periods end
  31 Dec 2025. Costs per contract per round trip: real 1.12 pts; 2x 2.24; bad fills 2.12 (+2 ticks a side);
  0.005% and 0.02% of the entry price; NNQ view 2.25 pts at $0.20 a point.
- Luck: t-test on net points per trade (real cost), Bonferroni n = 8 (M15) and n = 186 (all 15 rules); 10,000
  trade-order reshuffles of $ per trade; slot shuffle: 5-minute log returns of the futures-day bars swapped within the
  same calendar year and 5-minute time-of-day slot (the move across the 2013 hole kept in place), daily bars and the
  15:30 / 16:00 prices rebuilt from the shuffled bars, Yahoo warm-up kept real, all 8 versions re-run, statistic =
  whole-span real-cost Sharpe, 1,000 shuffles, single p for the pick and family-wise (max over the 8); deflated Sharpe
  with n = all TRIALS.csv rows + 8 and with n = 186; random walk (lab_checks.random_walk_bars, 24h, no drift and with
  drift) through the same code: mean Sharpe over paths must be about 0 (with drift: about the drift's 30-minute share).
- Filter check (CLAUDE.md item 6): trades the M04 filter removes and trades the vol gate removes, reported.
- Benchmarks: buy-and-hold 1 MNQ on the futures-day closes (flat over the 2013 hole) and #54 (momentum_cross pick, its
  own report over Dec 2012 - Dec 2025; plus M15's results on days #54 is long vs flat). Round 7 month-end last hour
  ($2-4 a trade) compared by $ per trade.

## Addendum 2026-12-26 (tester of M08 / M09 / M10, bot "mom4b", before any data was loaded for them)
Plainest readings, written down before running (no result seen). Shared choices are taken from the M04 tester's
addendum above: Yahoo warm-up splice by one constant (daily only; Yahoo read line by line, stops at the first 2026
line), 4h versions have no warm-up and hold 0 until their values exist, contracts = round half up of exposure x B,
"trades" for the >= 30 rule = contract changes, episodes (flat -> held -> flat) for streaks / hold times / trade-order
reshuffle, the gate on Yahoo ^NDX 1993 - Nov 2012 (1 unit per contract, 0.02% a round trip), Bonferroni n = 186,
Sharpe on daily % P&L (contracts x % move minus cost; every day counts).
- Vol and sizing: the thread's own ewvol (span 35, bars per year 252; 4h: span 210, 1,512) and
  direction_to_exposure (weight x 0.20 / vol, clip +-2) from scripts/research_bots/momentum4/mom4_rules.py, used
  read-only. Exposure is recomputed every bar, so the contracts held can change inside a trade when round(exposure)
  changes. These rules have no thread code, so the formulas are coded from the text above (scripts mom4b_*.py).
- Lookback scale multiplies every window length in a rule's text (highest-close window, SMAs, ATR and stdev
  windows, regression window, TII sum window), rounded half up. Not scaled: the vol span (days), multiples and
  thresholds (10 x ATR, 4 sigma, 80/20/50, 0.5, 0.25), bars per year (M09 score).
- M08 trail stop "on the close": a close below the level -> out at the next bar's open (not an intrabar stop).
- M08: entry when today's close >= the highest of the last 252 closes (today included, = Pine ta.highest). Highest
  close since entry counts from the signal bar. Exit when close < that highest - 10 x ATR(10) (Wilder ATR = Pine
  ta.atr, at today's bar). Weight 1 while in. Long only; re-entry on any later 252-bar-high close.
- M09: OLS of ln(close) on bar number over the last 90 bars (today included); R^2 = squared correlation; score =
  (exp(slope x bars per year) - 1) x R^2. "Move over 4 sigma": any of the last 90 close-to-close log returns with
  |r| > 4 x the population stdev of those same 90 returns (the return across the 2013 data hole is left out: it is
  three months, not one bar). Flat -> long when score > 0, close > SMA100 and no such move; long -> flat when close <
  SMA100 or score < 0. Long/short = the mirror (short when score < 0, close < SMA100, no big move; cover when close >
  SMA100 or score > 0). Weight +-clip(R^2 / 0.5, 0.25, 1), recomputed every bar.
- M10: dev = close - SMA60; TII = 100 x sum of positive dev / sum of |dev| over the last 30 bars (50 if the sum is 0).
  Flat -> long when TII > 80; long exits when TII < 50; long/short: short when TII < 20 (from long it flips directly),
  short exits when TII > 50. Weight +-1.
- Pick: robust p1 score = own p1 Sharpe averaged with its scale neighbours (same bar size and direction); best robust
  over the rule's 12 (M08: 6) versions, >= 30 p1 contract changes where possible.
- Luck for these three: slot shuffle = 4h bar moves (gap from the last close, high / low / close against the open)
  swapped within calendar year and time-of-day slot (move across the 2013 hole kept in place), daily bars rebuilt
  from the shuffled 4h bars, Yahoo warm-up kept real; all 30 versions re-run; statistic = whole-span real-cost Sharpe;
  single p for each pick and family-wise (max over the 30; a max over all 186 can only raise p). Day-shift placebo:
  one random circular shift of every version's contract series per draw (same fraction of the series), 1,000 draws,
  family-wise over the 30. Random walk: the real 4h bar clock with normal moves of the same size, no drift and with
  Nasdaq's drift, 200 paths, all 30 versions. Deflated Sharpe with n = all TRIALS.csv rows + 30 and with n = 186.
  Benchmarks: buy-and-hold 1 MNQ (flat over the 2013 hole) and #54 re-run with the momentum_cross code (read-only).

## Addendum 2026-12-26 (tester "mom4a" of M01 / M05 / M14, before any data was loaded for them): open details
Plainest readings, written down before running (no result seen). M03 moved to tester mom4e (coordinator, 2026-12-26).
- Shared choices taken over from the M04 tester's addendum above: Yahoo ^NDX warm-up for daily bars from Oct 1985
  times one constant (= open of the first NQ daily bar / last Yahoo close before that day), Yahoo read line by line
  and stopping at the first 2026 line; 4h versions have NO warm-up and hold 0 until every value exists (every day
  still counts in the Sharpe); lookbacks x scale rounded half up; vol = the thread's ewvol (mom4_rules.ewvol, used
  read-only): span 35 / bars a year 252 on daily, span 210 / 1,512 on 4h; contracts = floor(|exposure x B| + 0.5) with
  the exposure's sign; trades = contract changes (rebalances), episodes = flat -> held -> flat (a sign flip starts a
  new episode); the gate (Yahoo 1993 - Nov 2012, 1 index unit a contract, 0.02% a round trip per unit changed, next
  open fill; opens before ~2000 equal the previous close); Bonferroni n = 186. Long only = exposure clipped at 0.
- M01 EWMAC: EMA = ewm(span = f, adjust = False) (the thread's own EMA style), slow EMA span 4f. "vol" in the
  denominator is the same ewvol series used for sizing (floored). raw_f = (EMA f - EMA 4f) / (close x vol /
  sqrt(bars a year)); each raw_f through the thread's scale_forecast (expanding mean |raw| from 20 bars, no fallback,
  clip +-20); forecast = mean of the four x 1.13, clip +-20; exposure = the thread's forecast_to_exposure (cap +-2).
  Speeds x scale: 0.5 -> 4, 8, 16, 32; 2 -> 16, 32, 64, 128.
- M05 Straddle: lowest / highest close over the last n closes INCLUDING today; sd = sample stdev (ddof 1) of the last
  n one-bar log returns (bars of the chart, so 4h returns on 4h); sd = 0 or missing -> not ready. Phi = exact normal
  CDF in the lab (Pine: erf approximation, error < 1.5e-7). score = 0.25 x mean(short set) + 0.75 x mean(long set);
  forecast = 20 x score (no further scaling; it stays within +-10); exposure = forecast_to_exposure with ewvol.
- M14 Trend Core: components = M01's scaled EWMAC_f (each clipped +-20 by scale_forecast), the thread's breakout
  inner loop for ONE n (scale_forecast(EWM span n//4 of the raw channel position, fallback 0.82), WITHOUT the 1.19),
  straddle short = 20 x short-set score, straddle long = 20 x long-set score. fast = plain mean of the 5 listed items
  (E8, E16, B20, B40, S_short); slow = plain mean of the 6 (E32, E64, B80, B160, B320, S_long). Weight on fast 0.1 when
  close/close[252] > 1 and close/close[21] < 1, 0.6 when close/close[252] < 1 and close/close[21] > 1, else 0.5.
  F = 1.15 (w fast + (1 - w) slow); soft cap F = 10 z exp(-(z / 2.5)^2 / 2), z = F / 10. Halve: if F < 0 and
  close/close[504] < 1 and the percent rank of ewvol over the previous 252 bars (share of those 252 values <= today's,
  Pine ta.percentrank) > 2/3, F x 0.5. Then F x clip(0.20 / rv, 0.5, 1.5) with rv = sample stdev of the last 126
  one-bar log returns x sqrt(bars a year) (a vol estimator: 126 days = 756 bars on 4h); exposure =
  forecast_to_exposure(F, ewvol) (cap +-2), i.e. the 126-bar multiplier is ON TOP of the standard vol sizing (like
  M09's R^2 multiplier). Scaled by the lookback scale: EWMAC speeds, breakout n, straddle n, the 252/21 regime returns
  and the 504-bar loss. Not scaled: the 252-bar vol-rank window (fixed window, in bars), rv126 and ewvol (vol
  estimators, in days). Exposure 0 until every component exists.
- Pick per rule on p1 robust score (own p1 Sharpe averaged with its scale neighbours, same bar size and direction),
  >= 30 p1 rebalances. Holds up: p1 Sharpe >= 0.5 at real cost, p2 and p3 > 0, positive at 0.02% in p1, p2, p3,
  slot-shuffle family-wise p <= 0.05.
- Luck: t-test on daily net % P&L and on episode $ (Bonferroni 186); slot shuffle (1,000 each): null A = daily bars'
  moves (open gap, high, low, close against the open) swapped within calendar years, 2013-hole move kept, warm-up
  real, for the 18 daily versions (declared form); null B = 4h bar moves swapped within calendar year and 4h slot,
  daily bars rebuilt from them, all 36 versions; statistic whole-span real-cost Sharpe; single p and family-wise p
  over the rule's 12 and over all 36. Day-shift placebo: 1,000 draws, one circular shift per draw of every version's
  held-contracts series by the same fraction (uniform 0.1-0.9) of its length. Trade-order reshuffle 10,000 on
  episode $ and on calendar months. Deflated Sharpe with n = TRIALS.csv rows + these and with n = 186. Random walk:
  10 driftless and 10 drifting (+16% a year log drift) 24h minute walks of 3,400 weekdays through the same code.

## Addendum 2026-12-26 (tester "mom4e": M03 in full, extension grids of M02 / M06; before any run of these): open details
Plainest readings, written down before running (no M03 / M02 / M06 result seen by this tester):
- M03 t-stat: least-squares line of ln(close) on 0..n-1 over the last n closes, n = 126 x scale and 252 x scale BARS
  (63/126, 126/252, 252/504); Newey-West variance of the slope with Bartlett weights 1 - l/(L+1), L = floor(4
  (n/100)^(2/9)) from the scaled n, no small-sample correction; t = slope / its standard error. +1 / 0 / -1 per window
  at +-2, average of the two (so the weight is -1, -0.5, 0, 0.5 or 1; 0 until BOTH windows are full).
- M03 vol: Yang-Zhang over 63 days (63 bars daily, 63 x 6 = 378 bars on 4h, not scaled by the lookback scale):
  var = var(ln open/prev close) + k var(ln close/open) + (1 - k) mean(Rogers-Satchell), sample variances, k = 0.34 /
  (1.34 + (n+1)/(n-1)); x sqrt(252) daily, x sqrt(1512) on 4h. It REPLACES the EW stdev; the rest of the sizing is
  kept ("sizing as above"): floor at its own 2-year 5% quantile (504 / 3024 bars, min 126 / 756), exposure = weight x
  0.20 / vol, cap +-2, contracts = floor(|exposure| + 0.5) with its sign; long only = clipped at 0.
- As sent (M03) = daily, scale 1, long and short; the old-years gate runs its long-only form (as declared).
- Daily warm-up: Yahoo ^NDX daily bars (open/high/low/close) before the first NQ day x one constant (first NQ open /
  last Yahoo close before it); read line by line, stops at the first 2026 line. 4h: no warm-up (0 until values exist).
- Extension of M02 / M06: mom4_rules.breakout_forecast / cubic_forecast with lookbacks / horizons x scale, ewvol with
  span 35 (daily) or 210 (4h), bars per year 252 or 1512; the fixed windows in the thread's code stay in bars.
- Orders: decided at a bar's close, filled at the next bar's open, from the first NQ bar's close on. Bar before a hole
  over 5 days: position closed at that close, nothing carried over; first new decision at the first close after it.
  Open position at the end is closed at the last 2025 close. Costs per contract per order side = half a round trip.
- Sharpe: daily % P&L (contracts x points / previous bar's close, less cost), every futures day counted.
- Pick inside each 12-version grid: p1 Sharpe at real cost averaged with the one-step scale neighbours (same bar size
  and direction), >= 30 p1 contract changes where possible, else stated. For M02 / M06 the declared daily long-only
  pick stays the main result; the extension pick is reported next to it.
- Luck: slot shuffle = whole 4h bars (gap, high, low, close moves together) swapped within calendar year and slot, the
  bar after the 2013 hole kept in place, daily bars rebuilt from them, Yahoo warm-up kept real, 1,000 draws,
  statistic = whole-span real-cost Sharpe, single p and family-wise over the rule's own 12 and over this tester's 36.
  Day-shift placebo 2,000 draws, same families. t-tests x 186 (all rules) with x 12 shown. Deflated Sharpe with all
  TRIALS.csv rows and with 186. Random walks on the real 4h clock, with and without drift, random warm-up too.
- Report only (M03 pick): no |t| > 2 threshold (sign of the slope), to show what the threshold removes; 5 x sizing.
- Data: the 2026-free copy of the NQ minutes used by momentum_cross (momx_data.load_nq, cut before it was written,
  read inside the logged unlock), so no 2026 row is even loaded.

## Addendum 2026-12-26 (tester "mom4d" of M11 / M12 / M13, before any data was loaded for them): open details
Plainest readings, written down before running (no M11-M13 result seen). Same bars, Yahoo splice, vol helper (ewvol, x6
span on 4h, 1,512 bars a year), contract rounding (floor(|exposure| + 0.5) with its sign) and half-up rounding of scaled
lookbacks as in the M04 / M07 / M02 / M06 tester's addendum. All lookbacks are in BARS of the chosen bar size; the scale
multiplies every one of them (including the ATR length and KAMA's 2 and 30). 4h has no warm-up before Dec 2012: it
holds 0 until all its values exist. Standard deviations in the rules are population ones (Pine's ta.stdev).
- M11: KAMA starts at the close of the first bar with 10 earlier bars. f = 0.5 x stdev of the last 20 KAMA changes.
  After a long signal the rule tracks the highest KAMA since that signal (this bar included) and signals short when
  KAMA < highest - f; after a short signal it tracks the lowest and signals long when KAMA > lowest + f. At the very
  start, and after a stop, both extremes restart at that bar's KAMA and either signal may come next (if both are true,
  long). Long only: a short signal means flat (the signal state still turns, with no stop on the short side).
  Stop: FIXED at the signal bar's close - 6 x ATR(20) of the signal bar (mirror for shorts; ATR = Wilder, Pine's
  ta.atr); the rule text says "stop", not "trail" (M08's text says trail). It is checked on completed closes only: when
  a close is beyond it the position is closed at the NEXT open. An opposite signal on the same bar wins over the stop.
  Exposure = +1 / -1 / 0 x 0.20 / vol, so the contract number can change while a trade is on.
- M12: sign(0) = 0. SMA200 and the 252-bar highest close include the current bar. The 0.80 and 0.15 are never scaled.
  Negative weights are clipped to 0 (long only).
- M13: up / down share = share of the last 252 close-to-close moves above / below 0 (zero moves count in neither).
  Quadratic coefficient = least-squares fit of log close on 1, t, t^2 over the window. z = (now - mean) / stdev of the
  last 756 values (current included). The multiplier clip(1 + 0.25 z, 0.5, 1.5) is applied AS WRITTEN to longs and
  shorts alike (no sign flip for shorts). Convexity rank = share of the PREVIOUS 252 values that are <= today's
  (Pine's ta.percentrank); long halved when >= 0.80, short halved when <= 0.20.
- Data hole Feb-May 2013: position closed at the last close before it; the first decision after it is at the first
  completed bar's close. The price move over the hole stays in the indicators as one bar's move (all versions alike).
- Sharpe: daily net P&L of the contracts held in % of the previous bar's close (as for #54), every day counted.
- Pick: robust score = own p1 Sharpe averaged with the one-step scale neighbours, same bar size and direction.
- Luck: Bonferroni n = 186 (all 15 rules) and n = 30 (these three); slot shuffle: each bar's gap / high / low / close
  moves kept together and permuted within calendar year (daily) or calendar year x time-of-day slot (4h), hole move
  fixed, 2,000 shuffles, statistic = whole-span real-cost Sharpe, single p, family-wise over the rule's own versions
  and over all 30; the pass bar uses the family-wise p over the rule's own versions AND shows the single p. Day-shift
  placebo 2,000 draws (single and family-wise). 10,000 order reshuffles of episode P&L and of monthly P&L. Deflated
  Sharpe on all TRIALS.csv rows and on n = 186. Random walks: no drift, and with the Nasdaq's drift.
- Report-only parts check (item 6): M11 without its stop and with f = 0; M12 without the 52-week-high multiplier; M13
  base only, and without each of its three multipliers, at the picked settings.
- Labels: "FAILED" = fails the first screen (p1 robust < 0.3) or the old-years gate, or two or more non-luck checks;
  "NEAR-MISS" = passes screen and gate but fails exactly one non-luck check (p1 Sharpe >= 0.5, p2 > 0, p3 > 0,
  positive at 0.02% in every period); "PASSED all but luck test" = fails only the shuffle.

## Addendum 2026-12-26 (tester "mom4e", still before any run): shared helpers used
The shared mom4_core.py now exists and is used read-only for bars, warm-up, fills, costs and luck tests. Two small
changes to this tester's list above so all testers' numbers line up: the warm-up constant is mom4_core's (Yahoo's
close on the first NQ day set equal to NQ's close that day), and the bars come from mom4_core.load_bars (minutes via
load_minutes in the logged unlock, cut before 1 Jan 2026). The 2026-free copy is used only to check those bars.

## Addendum 2026-12-26 (mom4b, AFTER the grid was seen): exact tie in the M08 pick
M08's three daily versions (scale 0.5 / 1 / 2) hold exactly the same contracts in p1 (the 10 x ATR trail never
fires differently there), so their p1 Sharpe and robust scores are identical (0.9015). The declaration had no
tie-break. Rule used: on an exact tie the as-sent setting (scale 1) is the pick, then daily before 4h. This was
written after the grid was seen; scale 1 is the weaker of the tied three in p2 (0.25 vs 0.40 for scale 0.5), so the
choice does not flatter the result. Scale 0.5 and 2 are shown beside it in the results.

## Clarification 2026-12-26 (lab assistant): how the pass bar is read, the same for all 15 rules
CLAUDE.md item 8 is read as in rounds 7 and 8: Sharpe >= 0.5 in BOTH p2 and p3 at real cost, positive in both, positive
at 0.02% cost, and shuffle p <= 0.05. This was written after the first grid results existed; it states the lab's usual
reading and does not change any rule, grid or pick. Labels:
- "pass": every item.
- "PASSED all but luck test": every item except the luck tests.
- "NEAR-MISS - failed X": passed the first screen (p1 robust >= 0.3) but p2 or p3 is under 0.5, or another item failed.
- "FAILED - X": failed the first screen or the old-years gate, or lost money over the whole span.
"Beats holding MNQ" is reported beside the label, not inside it.

## Addendum 2026-12-26 (mom4d, AFTER the M11-M13 grids were seen, BEFORE any luck p-value was looked at)
- Labels: the "Clarification" just above replaces the label list in the mom4d addendum (Sharpe >= 0.5 in both p2 and p3).
- Slot shuffle stopped early to free the shared machine: the number of draws done is stated in the results (at least
  1,400 instead of 2,000). Random walks: 100 paths per case.
- Filter split at entry time (no hindsight), report only: M11 = the trades of the same rule with f = 0, "kept" if the
  pick was already long at that signal bar's close, else "skipped" (even if the pick joined later). M12 = trades by
  whether the 52-week-high multiplier was under 1 at the entry signal. M13 = the trades of the base votes alone, by
  whether the product of the three multipliers at the entry signal was above or below 1.

## Addendum 2026-12-26 (mom4a, AFTER the M01 / M05 / M14 grids and luck runs): labels and draws
- Labels follow the "Clarification" above (Sharpe >= 0.5 in both p2 and p3); written after the results, changes no pick.
- Draws actually done: slot shuffle A 1,000; slot shuffle B 501 (stopped early to free the shared machine, as asked);
  day-shift placebo 1,000; trade-order reshuffles 10,000. The pass-bar p is the family-wise p over the rule's own
  versions (A: its 6 daily versions; B: its 12), shown with the single p.
- Filter split (item 6): not applicable to the three picks - all are long only, and M14's only filter (halving shorts)
  never acts in a long-only version. Nothing to split.
