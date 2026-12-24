# Idea 6 - Gold night hold (S-2 + P-G2 baseline, C-D5 conditional) - DECLARATION
Written 2026-12-24 before any gold price data was read. Shared rules: ../COMMON_DECLARATION.md.
Sources: scout_social.md card 2 (S-2, Asia-hours long 18:00-03:00 Mon-Thu), scout_papers.md G2 (P-G2, settle/reopen
-> London open / AM auction / COMEX open), scout_designs.md D5 (C-D5, buy a weak COMEX session at the Asian reopen).
One idea: the baseline (every night) and the conditional (only after a hard COMEX sell-off) are run side by side.

## Family B - baseline night hold (S-2 and P-G2 merged; long only, every eligible night)
- Entry E (price taken at the close of that bar): E0 = 13:29 bar close (COMEX settle), E1 = 18:00 bar close (Globex
  reopen), E2 = 18:05 bar close (fill-safe). Ordered E0, E1, E2.
- Exit X (market, "price at"): 02:00, 03:00 (London open), 05:30 (LBMA AM auction 10:30 London on most days - kept
  as the fixed NY clock), 08:00, 08:20 (COMEX open). Ordered by time.
- Nights N: "Mon-Thu" = entries on Monday-Thursday (E1/E2: Monday-Thursday evenings; E0: Monday-Thursday settles),
  each held to the next morning. "all" = E1/E2 also enter on Sunday evenings (Sunday 18:00 reopen -> Monday
  morning); E0 also enters on the Friday settle and holds over the weekend to Monday morning (P-G2's "every night").
- Stop S: none, or a protective stop at entry - 1.5 x ATR14 (stop rules of the common declaration).
- Grid: E 3 x X 5 x N 2 x S 2 = 60 versions. Reported only (not picked): the pick with a 1.0 x ATR14 disaster stop
  (S-2's version), and the "day leg" mirror (long from the exit time to the next entry time, same days).

## Family C - conditional (C-D5 Asian relay; long only)
- Signal on COMEX day d (Monday-Friday): z = ((settle - O) / O) / sigma20, where O = 08:20 open, settle = 13:29 close,
  sigma20 = standard deviation of the same window return over the 20 previous COMEX days. Need z <= -Z.
  Optional IBS = (settle - session low) / (session high - session low) over 08:20-13:29 < 0.25.
- Entry: C1 = market at the 18:05 bar close that evening (Friday signals: the Sunday 18:05 bar close);
  C2 = buy LIMIT at settle - 0.25 x ATR14, live 18:00 - 02:55 (strict: filled only if traded one tick through).
- Exit: X1 = price at 03:00; X2 = price at 08:00; X3 = target at the COMEX session midpoint (high + low) / 2 of day d
  (strict: traded through), else price at 03:00. If the limit entry fills above the midpoint, X3 = X1.
- Stop: none, or entry - 1.0 x ATR14.
- Grid: Z {1.0, 1.5} x IBS {off, on} x entry {C1, C2} x exit {X1, X2, X3} x stop {none, 1 ATR} = 48.
- Mirror (short after a strong COMEX session z >= +1.0, IBS off; entry {C1, C2-mirror sell limit at settle + 0.25
  ATR} x exit {X1, X2, X3} x stop {none, 1 ATR}) = 12 rows: run, reported, counted, never picked.
- A night is skipped by the holiday / thin-data rule (no London session = the 02:00-08:20 window < 80% real).

## Pick and reports
- One idea, two families. Each family gets its own robust p1 pick (neighbours inside the family). The idea's pick is
  the family pick with the better robust p1 score. Both family picks are reported side by side, with:
  the plain 18:05 -> 03:00 drift on ALL nights vs on signal nights (C-D5's own requirement: the signal must beat the
  plain drift); buy-and-hold gold (Sharpe, $) per period; per year (is it a 2019+ regime?); Monday-Thursday by
  weekday; the day leg (exit -> next entry) as the mirror.
- First screen / pass bar / luck tests as in the common declaration. Luck null: Family B = placebo clock windows
  (25 shifts); Family C = day-shift placebo (1,000), each family-wise over its family. Bonferroni = 60 + 48 + 12 + 2.

## Placing it from Sydney
Entry at the 18:05 NY reopen = 10:05 Sydney (summer) / 08:05 (winter); London open exit = 19:00 / 17:00 Sydney:
fully by hand while awake. The 13:29 settle entry is 05:29 / 03:29 Sydney (asleep): a resting order is not possible
for a market-at-time entry, so E0 versions need automation.
