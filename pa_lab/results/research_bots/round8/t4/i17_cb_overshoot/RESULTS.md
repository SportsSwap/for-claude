# Idea 17 - Central-bank overshoot fade (FOMC US leg fixed + gold FOMC leg + RBA leg) - RESULTS (R8-T4) - PARTIAL

**Status: PARTIAL.** Only the fixed US leg has been run; the two new legs (gold FOMC, 8 versions; RBA on the ASX,
8 + 2 report-only versions) wait for the gold and ASX minute data (../PROGRESS.md). No pick and no fate yet.

## US leg (round-7 pick, unchanged; re-run with the round-7 code, one logged row): us_leg.md
Press-conference Fed days; if the 14:10 -> 14:30 move is at least 0.10%, go against it at 14:30, stop beyond the
14:00-14:30 extreme + half its range, out at 10:00 the next day. Reproduces round 7 exactly:
pooled MES + MNQ Sharpe p1 0.70 / p2 1.12 / p3 -0.55 (MES 0.80 / 0.95 / -0.47, MNQ 0.57 / 1.19 / -0.51);
MNQ about $365 a year (avg $88 a trade), MES about $246 a year. Round-7 luck: placebo p 0.32 (2021-2025),
0.015 (2013-2025).

## Still to do
Gold FOMC leg (XAUUSD minutes) and RBA leg (AUSIDXAUD minutes, RBA days in data/news/rba_decisions.csv), pick
each on p1, pooled book, placebo dates per leg and for the book, Bonferroni, deflated Sharpe, MC, random walk, Pine.
