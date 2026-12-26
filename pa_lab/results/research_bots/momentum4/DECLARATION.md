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
