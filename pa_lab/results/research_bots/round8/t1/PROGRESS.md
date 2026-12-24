# R8-T1 progress (2026-12-24) - COMPLETE

## Done
- 2026-12-23: declarations (COMMON_RULES.md + <idea>/DECLARATION.md, before any data); code r8t1_core / grids / gate /
  oco / oco_report / swing; Yahoo gate (GATE.md: idea 1 dead, 3-5 survive); idea 2 dip_oco full (NEAR-MISS).
- 2026-12-24 (gold + ASX minutes complete, round8/DATA.md "Final coverage"):
  - COMMON_RULES addendum 2026-12-24 (before any gold/ASX result): ASX day counts only if >= 80% full and its last bar
    is within 5 minutes of the window end; H1 / relay bar definitions; TradingView-way reporting; ^AXVI check.
  - Markets built (r8t1_stage2.py markets -> markets_info.json): gold 24h day 3,374 sessions (2 dropped); ASX SPI day
    2,802 kept / 452 skipped (2015: 103 kept, 124 skipped); ASX 16:25 window 2,803; ^AXVI covers 99.96%.
  - Stage 2 (r8t1_stage2.py grid -> <idea>/stage2_versions.csv, stage2_screen.json):
    idea 4 gold_dip 72 + 12 C2 report rows -> pick S1|T1|D1|X2|S1|Q2 (robust 0.48) passes the screen;
    idea 5 asx_super 24 rows -> robust best 0.29: DEAD at the first screen;
    idea 3 weekly_flush4 12 rows -> pick Z2|gold out|relay on (robust 1.15).
  - Idea 3 look-ahead found after the first run (breadth used week closes after the leg's entry): DECLARATION
    addendum, fixed (breadth_at_entry), re-run; first run kept as stage2_versions_LOOKAHEAD_not_used.csv.
  - Luck (r8t1_stage2.py luck): day-shift over all 120 SWING versions, 536 shifts (scratch swing_dayshift.npy; the
    unshifted row equals every grid Sharpe exactly).
  - Reports (r8t1_stage2_report.py): RESULTS.md + pick_summary.json + pick_trades.csv for ideas 3, 4, 5.
    Idea 3: PASSED all but luck test. Idea 4: NEAR-MISS (failed p3 + luck). Idea 5: dead.
  - candidate.pine: weekly_flush4/ (PASSED all but luck test) and gold_dip/ (NEAR-MISS). Read back by hand (no
    Pine compiler here); titles <= 120 characters; no `!= na`.
  - Optional item 6: idea 2's pick unchanged on COMEX gold and the ASX (report only): both lose (dip_oco/RESULTS.md
    addendum, unchanged_gold_asx.json).
  - TRIALS.csv: one append of 147 rows (R8-T1, 2026-12-24).
  - Tests: tests/test_r8_t1_stage2.py (sessions 80% rule, 16:25 window, exit index, H1 bar, relay bar, pooling,
    breadth timing, UTC close times, random walk). SYNTHETIC.md updated. Whole tests/ folder in one process: 813 passed, 1 skipped (2026-12-24).

## Not done / notes for the lab assistant
- The Pine scripts are untested on TradingView (no compiler here). weekly_flush4 uses index daily bars (NDX, SPX,
  XJO, GC1!) for the other markets' weeks, only once those days have closed; a rare holiday week can differ.
- Nothing was written to pa_lab/tradingview/, the scripts/testing pages or the ontology.
