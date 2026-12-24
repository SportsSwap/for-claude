# R8-T4 progress - COMPLETE (2026-12-24)

2026-12-23: partial run while gold / ASX data downloaded (US parts of ideas 16, 17, 18). 2026-12-24: gold and ASX
minutes complete (round8/DATA.md "Final coverage"); everything below is done.

## Done
- Declarations before any data (COMMON_DECLARATION.md + one per idea); 2026-12-24 dated addenda (implementation
  details for gold / ASX tables, written before those results were looked at).
- Code: scripts/research_bots/round8/t4/r8t4_cal.py, r8t4_core.py (hold_trades now takes an entry-day stop window),
  r8t4_rep.py, r8t4_run.py (US), r8t4_mk.py (gold / ASX day tables, any-zone clock lookups with DST, > 120 h holes),
  r8t4_gx.py (rules for ideas 17 legs, 19, 20, 21), r8t4_run2.py (gold / ASX steps). Tests tests/test_r8_t4_core.py
  (10) + tests/test_r8_t4_markets.py (11), incl. random-walk no-edge runs. Scratch cache:
  /tmp/claude-0/s/721108676186/scratchpad/r8t4 (min_*.pkl, lm_*.pkl, i*.pkl).
- Idea 16: US part (2026-12-23) + gold and SPI legs report-only (gold_spi_legs.md, all_versions_GOLD/ASX.csv).
- Idea 17: gold FOMC leg 8 + RBA leg 8 + 2 report-only, picks, book with the US leg, placebo dates per leg and for the
  book (1,000 draws, family-wise over 80 books), extras, candidate.pine.
- Idea 18 (2026-12-23). Idea 19: 12 versions, GLD 2004-2012 gate, placebo / random baseline. Idea 20: 3 versions,
  slot shuffle 200, extras, candidate.pine. Idea 21: 6 versions, pre/post 20 Mar 2015, 136 placebo clock windows.
- Random walks: random_walk_us.csv, random_walk_gold_asx.csv (+ random_walk_i20_extra_seeds.csv).
- RESULTS.md per idea, SCOREBOARD.md, TRIALS.csv (235 rows, bot R8-T4).

## Re-running
From pa_lab: `LAB_UNLOCK=final_test PYTHONPATH=$PWD .venv/bin/python -I scripts/research_bots/round8/t4/r8t4_run2.py
<step>` (steps in the file header). Set R8T4_NOLOG=1 when re-running a step that is already logged in TRIALS.csv.
