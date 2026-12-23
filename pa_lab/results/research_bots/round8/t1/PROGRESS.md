# R8-T1 progress (2026-12-23) - PARTIAL: waiting for gold (XAUUSD) and ASX (AUSIDXAUD) Dukascopy minutes

## Done
- Declarations for all 5 ideas (COMMON_RULES.md + <idea>/DECLARATION.md, written before any data; addenda dated).
- Code (scripts/research_bots/round8/t1/): r8t1_core (OCO engine, swing helpers, picks, TRIALS), r8t1_grids (all
  declared grids, neighbours, MAIN versions), r8t1_gate (Yahoo gates), r8t1_oco + r8t1_oco_report (idea 2 full),
  r8t1_swing (gold COMEX / gold 24h / ASX SPI session builders with Yahoo warm-up, swing requests for the R7-T1
  engine, weekly flush). Tests: tests/test_r8_t1_engine.py, test_r8_t1_ideas.py (random walk), test_r8_t1_swing.py.
- Yahoo data fetched into data/yahoo: GC=F (2000-), ^AXJO (1992-), ^GVZ (2008-), ^AXVI (2008-).
- Gate (GATE.md): idea 1 dip_book DEAD; ideas 3, 4 (both sources), 5 survive; idea 2 not gateable.
- Idea 2 dip_oco: stage 2, pick, luck tests, report, candidate.pine (NEAR-MISS - not better than holding + luck).
- Idea 3: NQ/ES per-market weekly flush re-run with this code (matches round 7: weekly_flush4/us_legs_check.json).

## Left to do when round8/DATA.md exists and gold + ASX minutes cover Dec 2012 - Dec 2025
Check first: round8/DATA.md (hours, holes > 5 days, any CFD quirks); `ls vendor_input/dukascopy_r8` has
GOLD_1m_backadjusted.parquet and ASX_1m_backadjusted.parquet (or the cache is complete). At 2026-12-23 the cache had
XAUUSD to 2023-07 with holes (982 day files) and AUSIDXAUD only to 2013-01; the fetch was being rate-limited.
1. Build markets (under LAB_UNLOCK=final_test, unlock("final_test")): m = r8_markets.load_minutes("GOLD"/"ASX");
   r8t1_swing.local_market("gold24", m) for ideas 3-4, local_market("comex", m) not needed (idea 1 dead);
   local_market("asx", m) for ideas 3 and 5. Costs: co.COST["GOLD"], ["ASX"], ["ASXmini"]; ticks 0.10 / 1.
   Vol index for ASX: check ^AXVI coverage >= 90% of lab ASX sessions (COMMON_RULES), else prior ^VIX.
   ES RTH return for idea 4 (H2 shock, Q2 margin-call day): rd.market("ES") sessions, aligned by New York date to
   the gold 24h day (ES 16:00 close is before the 16:59 gold close).
2. Idea 4 gold_dip: 48 S1 + 36 H2 rows (gr.gold_dip_versions(); C2 rows report-only) on the gold 24h day.
   S1: sig = trend & dip; ok = X1 c > pdh / X2 c > sma5; cap 10; stop 2.5 x ATR14 (sd); size Q2 on margin-call days.
   H2 H5/H10: ok all False, cap H; H1: exit at the close of the 02:59 NY bar next morning (custom x bar).
   Pick: p1 robust over the 72 (S1 neighbours = S and Q flips; H2 neighbours k, H ordered + S flip; >= 30 p1
   trades). Report baselines (buy-hold gold, plain IBS T0|D1|X1|S0|Q1, H2 unconditional same-hold entries).
3. Idea 5 asx_super: decision at "price at 16:25 Sydney" (close of the 16:24 bar; high/low 09:50-16:24) - needs a
   session variant ending 16:25 (sessions_local with end 985) - 24 rows; inside vs outside W per period; mini SPI $.
4. Idea 3 weekly_flush4: per-market legs on gold24 and ASX; breadth B per calendar week from all four markets;
   12 book versions (gr.weekly_flush4_versions()); relay = buy SPI at the close of the 10:09 Sydney bar of the first
   ASX session after a US (ES) flush week, same exit rule; book Sharpe = equal-weight mean of traded markets' daily %.
5. For each idea passing the first screen: luck tests (day-shift family-wise over the SWING family's stage-2
   versions, Bonferroni, MC, deflated Sharpe), dollars (A$ for ASX), Sydney placing, candidate.pine (MARKETS_GOLD_ASX
   Market block; gold 24h day = 18:00-17:00 NY day; ASX SPI 09:50-16:30), SCOREBOARD update, TRIALS rows.
6. Optional (brief: "survivors on US markets run unchanged on gold/ASX"): idea 2 is a near-miss, not a survivor, so
   this is report-only if time allows (comex session, tick 0.10; ASX session, tick 1).
