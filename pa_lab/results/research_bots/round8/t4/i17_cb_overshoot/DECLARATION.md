# Idea 17 - Central-bank overshoot fade: round-7 FOMC rule (fixed) + gold FOMC leg + RBA leg (scout_designs D8) - DECLARATION

Declared 2026-12-23 by R8-T4 BEFORE any market price data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
Why: first-reaction order imbalance after a policy statement overshoots while liquidity providers step back, then
comes back (Boguth-Gregoire-Martineau). Pooling markets/events is the only way to get enough trades.

## US leg (NOT re-picked): round-7 R7-T3 idea-17 pick, unchanged
Press-conference FOMC days; m = price(14:30)/price(14:10) - 1; if |m| >= 0.10% enter AGAINST m at price(14:30);
disaster stop = the 14:00-14:30 extreme on the move's side +/- 0.5 x that range; exit next trading day price(10:00);
no target. MES + MNQ, 1 contract each. Re-run with the round-7 code (one logged row, not a new choice).

## Gold FOMC leg (new, 8 versions): press-conference FOMC days, XAUUSD minutes, New York time
- m = price(14:00+E) / price(14:10) - 1, E {30, 60} minutes.
- Threshold: |m| >= c x sigma20, sigma20 = sd of the same clock window (14:10 -> 14:00+E) return over the 20 prior
  gold days that are not FOMC/CPI/NFP days; c {0, 0.5} (c = 0: any non-zero move).
- Enter AGAINST m at price(14:00+E). Exit {17:00 NY (16:59 bar close), next day 03:00 NY (close of the 02:59 bar)}.
- Disaster stop: the 14:00..(14:00+E) extreme on the move's side +/- 0.5 x the 14:00..(14:00+E) range.
- Axes (ordered): E (2) x c (2) x exit (2) = 8.
## RBA leg (new, 8 versions + 2 report-only): scheduled RBA decision days, AUSIDXAUD minutes, Sydney time
- pre = close of the 14:29 bar (last price before the 14:30 decision). m = price(14:30+E) / pre - 1, E {15, 30}.
- c {0, 0.5} x sigma20 (same window, 20 prior non-RBA ASX days). Enter AGAINST m at price(14:30+E).
- Exit {16:25 same day (close of the 16:24 bar), next ASX day 10:15 (close of the 10:14 bar)}. Disaster stop as above
  on the 14:30..(14:30+E) window. Axes E (2) x c (2) x exit (2) = 8.
- Report only (from Feb 2024, 8 meetings a year): measure 15:30 -> 16:00 (press conference), enter against at 16:00,
  exit {16:25, next 10:15}, c = 0. 2 rows, counted in trials and the family-wise test.
## Pick and book
Gold leg and RBA leg each picked on their own p1 (robust; >= 10 p1 trades since events are rare; stated).
Book = US leg (MES+MNQ) + gold pick + RBA pick, 1 contract each, judged as the pooled book (average daily % of legs)
and in dollars (USD legs; RBA in A$, reported apart and not converted).
## Luck
Placebo dates per leg (same clock rules on random non-event days, same count per year), 1,000 draws, family-wise
over that leg's versions; book placebo = all legs re-drawn together. Bonferroni t-test; deflated Sharpe; MC; random walk.
## Hold, Sydney
Gold: 14:30-15:00 NY entry = 06:30-07:00 Sydney (summer) / 04:30-05:00 (winter); exit 17:00 NY = 09:00/07:00 Sydney or
next 03:00 NY = 19:00/17:00 Sydney. RBA: fully by hand 14:45-16:25 Sydney. US leg as round 7.
