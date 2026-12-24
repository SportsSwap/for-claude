# Idea 8 (r8t2) - gold Asian-range -> London breakout - INDEPENDENT VERIFICATION (r8v2, 2026-12-24)

Verifier code (written from DECLARATION.md + COMMON_DECLARATION.md, not from the tester's engine):
`scripts/research_bots/round8/verify/r8v2_london_bo.py` (re-implementation), `r8v2_checks.py` (costs, robustness,
random walk), `r8v2_extra.py` (dollar risk, timing), `r8v2_spread.py` (real Dukascopy ask-bid spread sample).
Outputs: `verify_r8v2.json`, `verify_spread_sample.csv` (this folder). Data: `r8_markets.load_minutes("GOLD")`,
2 Dec 2012 - 31 Dec 2025 (asserted no 2026 rows). Nothing of the tester's was edited. Nothing committed.

**Verdict: KEEP as "holds up" - but a fragile one.** Every number reproduces exactly from my own code; no timing
or look-ahead fault. The pass bar (Sharpe >= 0.5 and positive in p2/p3, positive at 0.02%, luck p <= 0.05) is met,
with the luck p exactly on the line (0.050) and the edge thin against slippage (1 extra tick a side already takes p2
to 0.43). Treat it as the weakest kind of survivor: test it on TradingView with real MGC fills before any money.

## 1. Timing / look-ahead - OK
- Bars are START-stamped (checked): the daily break shows 3,051 bars at 16:59 NY and 3,303 at 18:00 NY but only 466 at
  17:00 - an end-stamped feed would show the reverse. So the bar labelled 04:04 closes at 04:05.
- Range = bars starting 01:05 .. 04:04 London (closed by 04:05); orders live from the 04:05 bar. Same in tester code
  (`L("01:05")` .. `L("04:05")-1`, orders from `a1+1`). London time is converted per minute with real DST rules; in the
  London-GMT / New-York-EDT weeks (252 trades) the range is still 01:05-04:04 London (e.g. 14 Mar 2013: 01:05-04:04 UTC =
  21:05-00:04 New York). 1% skip rule uses the close of the 04:04 bar (price at 04:05) - known by then.
- Stop entry: open beyond the level -> fill at the open (455 such fills, mostly second trades), else at the level on a
  touch. On the entry bar only the protective stop is checked, and filled at the stop if the bar reaches it: worst case,
  conservative. Later bars: open beyond stop -> open, touch -> stop.
- Both buy- and sell-stop touched in one 1-minute bar: declared "nearer the open first" - not provably conservative,
  but it happened ONCE in 13 years; the other order gives 1.21 / 0.68 / 0.91 (no change).
- Second trade: declared ("one buy and one sell a day at most, one position at a time; after the first trade ends the
  other side's order stays live") and coded that way: after a stop-out the other side can fill from the next bar (at its
  open, since price is already through the level). 411 second trades, +$1,391 ($3.38 a trade). One trade a day only:
  1.19 / 0.49 / 1.15 - the second trade is not what carries it.
- Exit: close of the last bar starting before 19:00 London (18:59 bar on 3,148 of 3,224 time exits; 42 holiday early
  closes exit at 17:59/18:00 London). Entries only on bars starting <= 18:58. Correct.

## 2. BID-only data and the spread - OK for MGC, with a caveat
- Measured (not guessed): 40 sample days 2013-2025 of Dukascopy XAUUSD ASK minutes (6 refused by the feed) vs the bid
  file. Median ask-bid spread 0.35 pts (0.24 in 2017-18, 0.44 in 2020, 0.60 in 2025 with gold at $3,000-4,000);
  Asian range window 0.37 vs London/NY trading window 0.35.
- Why the 0.324-pt MGC cost already covers it: the range, the entry levels and the exits are ALL on the bid, so the
  bid series is the mid shifted by half a spread; the only bias is the spread CHANGE from the Asian window to the
  trading window, ~0.01 pt - negligible. On MGC futures the book spread is 1 tick (0.10) and 0.324 already pays a tick
  of slippage on each side. No extra spread charge is needed for MGC. (On a CFD like OANDA:XAUUSD you pay the CFD
  spread instead, ~0.35-0.6 pts a round trip: about the +0.2 / +0.4 rows below.)
- Extra cost reruns (Sharpe p1 / p2 / p3, $ a year on 1 MGC):

| round-trip cost | p1 | p2 | p3 | $ a year |
|---|---|---|---|---|
| 0 (gross) | 1.77 | 1.10 | 1.13 | 3,147 |
| 0.324 real MGC | 1.20 | 0.68 | 0.91 | 2,239 |
| 0.524 (+0.2) | 0.85 | 0.43 | 0.77 | 1,678 |
| 0.648 (2x real) | 0.63 | 0.27 | 0.69 | 1,330 |
| 0.724 (+0.4 = tester's "+2 ticks a side") | 0.50 | 0.18 | 0.64 | 1,117 |
| 0.924 (+0.6) | 0.16 | -0.08 | 0.50 | 556 |

  Break-even cost: 1.12 pts a trade overall (p1 1.08, p2 0.94, p3 1.76). PROBLEM-lite: p2 falls under the 0.5 bar
  with only one extra tick a side. MGC breakout stops in London often slip a tick; this is the main real-world risk.

## 3. Reproduction - OK (exact)
Own code: Sharpe 1.20 / 0.68 / 0.91 (all 1.05), trades 2,458 / 819 / 391 (3,668), $18,603 / $5,074 / $5,595, $2,239 a
year, $7.98 a trade, worst drop $4,592, worst month -$1,272 (Jun 2025), longest losing streak 10, t 3.83 (Bonferroni x40
p 0.005), 0.005% cost 1.65 / 0.97 / 1.03, 0.02% cost 1.29 / 0.61 / 0.71. All identical to RESULTS.md. Gap: none.

## 4. Robustness - mixed (OK on neighbours, PROBLEM on concentration)
- Per year $ (1 MGC, real cost): 2012 -138, 2013 3,047, 2014 1,353, 2015 1,271, 2016 3,302, 2017 133, 2018 959,
  2019 -1,756, 2020 5,406, 2021 4,809, 2022 1,477, 2023 -398, 2024 5,531, 2025 4,276. With +0.4 pts cost: 5 losing years
  (2017, 2018, 2019, 2023 and the Dec 2012 stub).
- Total $29,272; without the best 1% (37 trades) $6,213; without the best 5% (183 trades) -$36,812. It is a classic
  trend-day catcher: a few big London/NY trend days pay for many small losers.
- Buys 1,861 trades +$17,152, Sharpe 0.54 / 0.81 / 1.94; sells 1,807 trades +$12,120, Sharpe 1.13 / 0.14 / -0.49.
  The sells LOSE in p3 and are near zero in p2 (gold's 2024-25 bull run); p3 is carried by buys. Both sides positive
  over the whole span.
- Neighbouring windows and exit times (NOT declared by the tester - verifier sensitivity only, not used to pick):
  ranges 00:05-03:05, 01:05-04:05, 02:05-05:05, 00:05-04:05, 01:05-05:05 x exits 16:55, 17:00, 18:00, 19:00, 20:00 =
  25 rows: ALL 25 positive in all three periods (min p1 0.70, p2 0.41, p3 0.14); 14 of 25 >= 0.5 in all three. The
  pick is the best of its neighbourhood (expected after a pick) but the plateau is real, not a spike. Weakest: ranges
  starting 00:05 in p3 (0.14-0.28 when ending 04:05).

## 5. Random walk - OK
Driftless random walk in log price on the real timestamps, each year's real minute volatility, highs/lows from the
exact Brownian-bridge max/min (20 seeds): gross 0.02 pts a trade (mean t 0.18), Sharpe after real cost -0.40 / -0.49 /
-0.26 (all -0.41). No edge. Note: my first walk built bars from 6 discrete sub-steps and showed +0.21 pts a trade
gross - that was the walk's own fault (a stop "filled at the level" after the path jumped over it inside a bar is a free
gift); the continuous bridge removes it. Real gold ticks are fine-grained, so this does not affect the real result,
and the 1-tick slippage in the cost covers ordinary overshoot. (Tester's random walk: mean 0.05 bp, max t 0.75 - agrees.)

## 6. candidate.pine - mostly OK, concrete bugs below
OK: Pine v6; no `x != na`; title 116 characters; margin 0/0; Position size Auto = 1 contract on futures; Market block
present (labels only, rule always on the London clock - stated); London clock via `hour(time, "Europe/London")` so DST
is handled on COMEX (New York) and OANDA charts; range 01:05-04:05 via `input.session` in London time; skip rule uses
the close at 04:05; orders placed at the 04:05 close; exit `close_all` at the bar closing 19:00 (process_orders_on_close).
Rules in the header match the lab.
Bugs:
1. Holiday early closes (the data shows 42 days whose last bar before 19:00 London is 17:59-18:00 London, about 13:00 New York) or a missing 18:59 bar: no bar
   closes at 19:00 London, so `exitNow` never fires. An open position is held through the halt and closed at the
   evening reopen (lab: last bar before 19:00); if flat, the pending stop entries are NEVER cancelled (cancel_all only
   runs with exitNow or a position) and can fill in the 23:00-01:05 London evening session -> spurious trades. Fix:
   `cancel_all()` whenever not inTrade and not endNow; treat the first bar with openMin >= exMin (or a new trading day) as
   the exit.
2. `endNow` needs a bar closing exactly at 04:05 London. The runtime check allows any chart <= 5 minutes, but on 2-, 3-
   or 4-minute charts (and on a 1-minute day with no 04:04 bar) the day never arms -> silently no trades. Fix: allow only
   1 or 5 minutes, or arm on the first bar after the range ends.
3. Both entry stops stay live inside the bar that fills one of them (cancel happens at that bar's close): a bar that
   fills the long and then trades down to the range low also fills "Short" and reverses. The lab allows one position at
   a time. Rare on 1-minute (1 case in 13 years), more likely on 5-minute.
4. The first protective stop is set from the planned level (rh x 0.99 / rl x 1.01), not the fill; on gap-open fills it is
   slightly off until the next bar resets it to position_avg_price x 0.99. Negligible.
5. Second-side re-entry after a stop-out fills at that bar's close (process_orders_on_close) instead of the next bar's
   open as in the lab. Negligible.
6. Default commission 0.003% a side is ~$0.6 at $2,000 gold but ~$1.2 at $4,000; header correctly says to set $0.62.

## Luck (not re-run here)
The slot-shuffle p (0.050 on p2+p3, family-wise over 40 versions) was not recomputed by this verifier; it sits exactly
on the 0.05 bar, so any small change (another seed batch, 200 -> 1,000 draws) could flip it either way. If it flips,
the label becomes "PASSED all but luck test" - the rest of the evidence above does not change.
