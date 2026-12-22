# R7-T1 progress notes (for resuming after a usage limit)
- 2026-12-22: COMMON_RULES.md + 7 DECLARATION.md written before any data read.
- Next: engine scripts/research_bots/round7/t1/r7t1_engine.py + tests tests/test_r7_t1_engine.py (TDD), then data
  module (sessions from the r6t1a prep cache), ideas module (grids), runner, gate, luck, report, pine.
- Engine + data + ideas modules and tests done (tests/test_r7_t1_{engine,data,ideas}.py pass).
- Gate run (r7t1_gate.py -> GATE.md, gate.csv): weak_close_night DIES (main version lost on ^GSPC 2007-2011,
  the only years with real S&P opens; NQ 203/224 positive). dip_limit_day, close_pressure_fade, pre_holiday SURVIVE.
  (Idea 2 gateable = 288 long W1 + 24 short = 312, declaration said 300 by mistake.)
- Next: r7t1_run.py (stage-2 grid for ideas 2-7 on NQ + ES), pick/screen, then r7t1_luck.py, r7t1_synth.py, pine.
- DONE 2026-12-22: stage-2 grid (680 versions NQ+ES), screen (all 7 units pass p1 >= 0.3), day-shift placebo (614
  shifts x 680 versions), reports (RESULTS*.md), SYNTHETIC.md, 6 candidate.pine, SCOREBOARD.md, TRIALS.csv (+1,128
  rows). Whole tests/ folder: 697 passed, 1 skipped in one pytest process. Nothing committed.
