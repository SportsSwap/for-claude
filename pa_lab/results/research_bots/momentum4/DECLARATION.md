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
