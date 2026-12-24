# r8t2 progress (resume from here)

- 2026-12-24 06:20 UTC: COMMON_DECLARATION.md + 6 idea DECLARATION.md written before any gold data was read.
- 07:05: addendum (no 0.10 rounding: fake stop touches on the random walk). Engine/data/ideas tests pass.
- 07:30: all six grids run (python -I scripts/research_bots/round8/t2/r8t2_run.py <6..11> [--luck]); TRIALS logged once
  each (flag files i*/trials_logged.txt - do NOT delete them or rows get logged twice; 297 rows, bot r8t2).
- 08:00: luck runs done (8: slot shuffle 200; 6: clock placebo + day-shift; 11: 1,000 placebo date sets).
  r8t2_checks.py: filter-removed tables (6, 8) and the random-walk summary. Independent re-coding of the idea 8 pick
  from raw minutes matched exactly (scratch verify8.py).
- 08:30: plain-words summaries inserted at the top of each RESULTS.md BY HAND (a rerun of r8t2_run.py overwrites
  RESULTS.md and drops them - re-insert if rerun). candidate.pine for ideas 8 (LAB SURVIVOR) and 6 (NEAR-MISS).
  SCOREBOARD.md written. Whole tests/ folder: 814 passed, 1 skipped (one pytest process).
- DONE 2026-12-24 ~08:45 UTC: final report handed back.
