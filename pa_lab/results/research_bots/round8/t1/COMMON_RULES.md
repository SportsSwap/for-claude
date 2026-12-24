# Tester R8-T1 - the dip edge, made more frequent (NQ, ES, gold, ASX): rules shared by SHORTLIST ideas 1-5

Declared 2026-12-23 by tester R8-T1 BEFORE any market data (Dukascopy, Yahoo, VIX/VXN/GVZ/XVI) was read for these
ideas. Applies on top of /home/user/for-claude/CLAUDE.md, round8/BRIEF.md, round7/BRIEF.md, round6/BRIEF.md,
MARKETS_GOLD_ASX.md and round8/COMMON_RULES_TESTERS.md (incl. the ROUND 6/7/8 ADDITIONS). Each idea's DECLARATION.md
adds its own rules, versions and main version. Later changes only as dated addenda at the bottom.
Code: scripts/research_bots/round8/t1/ (modules r8t1_*); tests: tests/test_r8_t1_*.py. Bot name in TRIALS.csv: R8-T1.
Engines reused: round-7 R7-T1 minute order engine (r7t1_engine) and its NQ/ES market cache; new code adds an OCO
entry engine, gold and ASX sessions and a daily-close swing exit builder.

## Ideas and luck families
- Family DAY (flat by the session close): 1 dip_book (C-D1), 2 dip_oco (C-D2).
- Family SWING (hold <= 10 closes): 3 weekly_flush4 (C-S2), 4 gold_dip (C-S1 + P-H2), 5 asx_super (C-S3).
Every version of a family counts together in its family-wise day-shift test; every TRIALS.csv row counts in the
Bonferroni and deflated-Sharpe counts.

## Data (nothing after 31 Dec 2025 enters any result; 2026 stays unseen for the user)
- NQ / ES: Dukascopy USATECHIDXUSD / USA500IDXUSD minutes via the round-7 R7-T1 cache (r7t1_data.market: NYSE
  sessions 09:30-16:00 NY, half-days, holiday sessions dropped, cut at 2025-12-31), read inside
  lab.guard.unlock("final_test") with LAB_UNLOCK=final_test (logged).
- Gold: Dukascopy XAUUSD minutes, ASX: Dukascopy AUSIDXAUD minutes, both via scripts/research_bots/round8/r8_markets.py
  (local dates in 2026 dropped there), read inside unlock("final_test") as well.
- Gold sessions: "COMEX day" = 08:20-13:30 New York (close = close of the 13:29 bar; NYSE holiday dates dropped);
  "gold 24h day" = 18:00 the evening before .. 17:00 New York (close = close of the 16:59 bar), dated by the New York
  date it ends on, Monday-Friday. ASX: "SPI day" = 09:50-16:30 Sydney (close = close of the 16:29 bar). A session needs
  >= 70% of its full minute count (half-days and data holes otherwise dropped; counts reported).
- Old-years gate (stage 1, Yahoo daily): ^NDX, ^GSPC 1993-01-04 .. 2012-11-30; gold GC=F 2000-08-30 .. 2012-11-30
  (the longest free daily gold series with high/low; LBMA/FRED fix prices have no high/low, so no IBS: not used);
  ASX ^AXJO 1993-01-04 .. 2012-11-30. Yahoo rows after 2025-12-31 are never read.
- Volatility indices (Yahoo daily, PRIOR session's close only): NQ ^VXN (^VIX before it exists), ES ^VIX, gold ^GVZ
  (from 2008; earlier days: stretch unknown = off), ASX ^AXVI if it has a close for >= 90% of the lab's ASX sessions
  (checked mechanically, reported), otherwise the prior US ^VIX close (known before the ASX day session).
  "Stretch" = prior close >= 1.05 x SMA10 of its prior closes (the lab's round-3 F2).
- Data hole rule (DATA_HOLE_NOTE.md): any position or resting order is closed / cancelled at the last close before a
  gap between minute bars longer than 5 days (applies to every market; gold / ASX holes listed in round8/DATA.md).

## Indicators (completed session bars only)
IBS = (C - L) / (H - L) (0.5 if H = L); ATR14 = simple mean of 14 session true ranges; sigma20 = st. dev. of the 20
close-to-close returns BEFORE the signal day; SMA(n); Wilder RSI(2); weekly bar = first session open .. last session
close of the calendar week.

## Orders and fills (CLAUDE.md item 2)
As the round-7 R7-T1 engine: market entries/exits at a bar's close happen at that close; resting buy limits fill only
when traded THROUGH (or at a better open), touch variant reported; buy STOP entries fill on a touch at the stop or at
the open of a bar that opens above it (gap-through, honest); protective stops on a touch or a gap-through open;
targets only when traded through (touch variant reported); stop before target in the same bar; ticks MNQ/MES 0.25,
gold 0.10, ASX 1 point. OCO bar where BOTH entry legs could fill and the open is between them = the order is unknown:
the stop leg is assumed (the dearer fill) and its protective stop is checked in that same bar (conservative).

## Costs and dollars (main = real futures cost)
| market | contract | $/point | round trip (points) | tick | bad fills extra |
|---|---|---|---|---|---|
| Nasdaq | MNQ | $2 | 1.12 | 0.25 | +2 ticks on each market/stop side |
| S&P 500 | MES | $5 | 0.75 | 0.25 | same |
| Gold | MGC | $10 | 0.324 ($0.62/side + 0.10/side) | 0.10 | same |
| ASX 200 | SPI AP (A$25) / mini AM (A$5) | A$25 / A$5 | 2.24 AP / 3.2 mini | 1 | same |
Also 2x cost, 0.005% and 0.02% of price a round trip, NNQ view (2.25 Nasdaq points, $0.20/pt). ASX dollars in A$.
Books that add markets in dollars convert A$ at a fixed 0.70 US$ (stated; no daily FX).
Dollars per 1 contract: per year, average a trade, worst month, worst drop, longest losing streak, without the best
1%, buys vs sells, hold hours/days. R per trade = net points / ATR14 of the signal day (or the stop distance).
Sharpe = daily % pnl (of the entry price, times contracts) booked on the exit session, all sessions of the period,
x sqrt(252). Multi-market books: equal-weight mean of the legs' daily % on the union of dates (round-7 "pooled").

## Periods, pick, screen
p1 Dec 2012 - Sep 2021 (pick only), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - Dec 2025 (trades by entry session).
Robust score = own p1 real-cost Sharpe averaged with its +/-1-step neighbours on each ORDERED setting (categorical
settings have no neighbours); >= 30 p1 trades needed to be picked. First screen: pick's p1 Sharpe < 0.3 = dead (no
rescue filters). Versions positive per period are reported.

## Gate survival (stage 1)
An idea survives the gate if its declared MAIN version makes money at 0.02% a round trip in the gate years on each
gateable market of the idea, and at least half of its gateable versions make money at 0.02% on the idea's main
market. Daily-bar fills conservative (stop first whenever a day's range reaches it; targets only if the high AND the
close are above them). Versions needing intraday prices are stated as not gateable.

## Luck tests (anything passing the first screen)
(a) t-test on R per trade, Bonferroni x (all TRIALS.csv rows) and x (family versions); (b) trade-order Monte Carlo,
10,000 reshuffles, drawdown range in R; (c) day-shift placebo: every family version's signal series shifted by s
sessions (circular, lab sessions only; s = 63, 68, ...), each day's own order prices kept, re-simulated on minutes at
real cost; family-wise p = share of shifts whose MAX over all family versions >= the pick's real value; (d) deflated
Sharpe counting all TRIALS.csv rows; (e) random walk: the engines and every idea run on synthetic driftless minutes
must show no edge (tests + SYNTHETIC.md).

## Holds up (pass bar)
Real-cost Sharpe >= 0.5 in p1, p2, p3 and profitable in p2 and p3; >= 30 trades per period (book / pooled where the
idea is judged pooled); profitable at 0.02%; day-shift family-wise p <= 0.05, Bonferroni p <= 0.05, deflated Sharpe
>= 0.95; US ideas: works on the S&P (MES unchanged positive p1-p3) and survivors run unchanged on gold and the ASX
(report only); gold / ASX ideas: run unchanged on the other markets (report only). Failing ONLY the luck tests =
"PASSED all but luck test", kept with a labelled script. Every idea passing the first screen gets a candidate.pine
(round-6/7/8 Pine rules + MARKETS_GOLD_ASX.md).

## Sydney placing
Each RESULTS.md says how the user places it from Sydney (by hand Oct-Mar / Apr-Sep, resting orders, or automation).

## Addendum 2026-12-23 (after the FIRST gate run, data quality only; both runs reported)
The first gate run showed Yahoo bars with high == low (no intraday range, IBS undefined) on many days: ^AXJO 100% of
days 1992-1999 and 25% in 2000; GC=F 52% (2000) .. 26% (2007), 3% (2008), 14% (2010), ~0% later. Rule (same spirit
as round 7's stale-open rule): for each Yahoo market, calendar years in which more than 20% of bars have high == low
are left out of that market's gate (their days give no entries; indicators still warm up on them). Result: ^AXJO gate
years 2001-2012, GC=F 2008-2012 (2010 kept at 14%). The first run (all years) stays in gate_run1/ for the record.

## Addendum 2026-12-24 (before any gold / ASX minute result was computed; data-handling and reporting only)
Written after reading round8/DATA.md "Final coverage (2026-12-24)" and the round-8 tester note, before running any
idea on the gold / ASX minutes.
- ASX data quality (DATA.md): an ASX SPI day counts as a session only if its window holds >= 80% of the full minute
  count (09:50-16:30: 320 of 400; the idea-5 decision window 09:50-16:25: 316 of 395) AND its last bar is within 5
  minutes of the window end (so the "16:29" or "16:24" price exists; early closes 14:29 drop out). Thinner days are
  skipped (no signal, no exit there; a position simply exits at the next kept session's close; resting stops still
  act on every minute). Skipped days are reported per year. Gold keeps the declared 70% rule (gold is clean).
- ASX gaps > 120 h are holes (the engine's > 5-day rule: positions close at the last close before them).
- Idea 5 inflow windows W are counted on every ASX weekday that has any day-session minutes (so a thin day still
  counts as a session of the window), then looked up for the kept signal days.
- Idea 4 H1 exit: the close of the 02:59 New York bar on the morning of the NEXT gold day (a Friday entry exits on
  Monday 02:59, the next gold day's morning).
- Idea 3 relay entry: the close of the 10:09 Sydney bar (the last bar starting before 10:10) of the first kept ASX
  session dated after the US flush Friday; skipped if that bar is missing.
- Fills, TradingView way (round-8 tester note): ideas 3-5 use only market orders at closes and (optionally) resting
  protective stops, which fill the same way in the lab's strict rule and the TradingView way (touch / gap open). Both
  are still run and reported side by side; they can only differ if a rule had a limit or target (none here).
- ASX volatility index: the ^AXVI coverage check (>= 90% of the lab's ASX sessions) is run mechanically and reported;
  no idea 3-5 version uses a volatility index for ASX, so it only matters for the report rows.
