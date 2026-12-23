COMMON RULES FOR ALL ROUND-7 TESTERS (read fully before starting)
Read first: /home/user/for-claude/CLAUDE.md (standing 10-point checklist - all of it applies), 
/home/user/for-claude/pa_lab/results/research_bots/BRIEF.md (rules, data, costs, pass bar),
/home/user/for-claude/pa_lab/results/research_bots/round3/BRIEF.md (incl. the 2026-12-15 addendum: many ideas, exit/risk-to-reward grids),
round3/SHORTLIST.md, and the scout file sections for your ideas (round3/scout_papers.md, scout_social.md, scout_sites.md).
Good code examples: pa_lab/scripts/research_bots/bot_a/ (supertrend_any.py, common.py), bot_b/ (screen_daily.py uses Yahoo 1993-2012),
pa_lab/scripts/lab_checks.py (shared checks), pa_lab/scripts/two_breaks/round2/cache_loader.py (minute data).

Workflow per idea:
1. BEFORE reading any market data for it, write results/research_bots/round3/<your folder>/<idea>/DECLARATION.md: exact rules, every version
   in the grid (with the exit / risk-to-reward grid), how the pick is made (p1 only, robust neighbour-averaged score), pass bar. Later
   changes only as dated addenda. Write code test-first (superpowers:test-driven-development skill) with pytest tests in pa_lab/tests/test_r3_*.py,
   including a random-walk run that must show no edge.
2. Honest fills (CLAUDE.md item 2): stops fill on touch or at the open if gapped; targets only if traded THROUGH (plus a touch-fill variant);
   entries at a bar's close happen at that close; higher-timeframe values only from completed bars. No look-ahead.
3. Costs: report at REAL MNQ cost (1.12 index points a round trip, $2/point) as the main number, MES (0.75 pts, $5/pt) for S&P, plus 0.005%
   and the 0.02% stress cost. Dollars per 1 contract: per year, worst month, worst drop, longest losing streak, without best 1% of trades,
   buys vs sells.
4. Periods: p1 Dec 2012-Sep 2021 (pick only here), p2 Oct 2021-Jul 2024, p3 Aug 2024-6 Nov 2026. NEVER read days after 2026-11-06.
   Lab-window minute data must be read inside `with lab.guard.unlock("final_test"):` with env LAB_UNLOCK=final_test (logged).
   Daily ideas: first gate on Yahoo daily 1993-2012 data (as bot_b did) - if the declared rule loses money there at realistic cost, it dies.
5. First screen: p1 robust pick Sharpe < 0.3 at real cost -> dead, no rescue filters. Report how many versions are positive, not just the best.
6. Luck tests for anything that passes the screen: Bonferroni t-test, trade-order Monte Carlo (10,000), slot-shuffle / appropriate
   market-structure null with family-wise max over ALL versions you tried, deflated Sharpe counting all versions. Pass bar from BRIEF.md.
   Survivors also go unchanged on the confirmation markets (results/confirmation_markets/DECLARATION.md; data now fully downloaded:
   DEUIDXEUR from 2013-09, JPNIDXJPY, USSC2000IDXUSD from 2019-03) - add a line to results/confirmation_markets/TRIALS.md.
7. Log EVERY version you run as rows appended to results/research_bots/TRIALS.csv (columns bot,idea,version,data_window,date; bot = your
   tester name). Append in a single write (other testers append too); never rewrite the file.
8. Write results/research_bots/round3/<your folder>/SCOREBOARD.md and a RESULTS.md per idea, in plain words for a non-programmer.
9. DO NOT write or change anything in pa_lab/tradingview/ or scripts/make_scripts_page.py. If an idea passes everything, write its Pine v6
   script to results/research_bots/round3/<your folder>/<idea>/candidate.pine (title must say "UNTESTED in TradingView - lab candidate"),
   remembering `x != na` is never true in Pine v6 (use na(x) or x != y). The lab assistant shows it to the user first.
   Also write candidate.pine for the single best near-miss of your group, clearly titled "NEAR-MISS - failed <which test>".
10. Long jobs: Bash run_in_background with timeout 7200000 (2h cap); split big grids into chunks that each finish well under 2h and save
   partial results to disk. Use numba/numpy; no heavy installs. Python: pa_lab/.venv/bin/python, run from pa_lab, with -I for scripts.
11. Do not commit or push (the lab assistant does). Do not touch other testers' folders. Never read the user's .env or secrets.
12. Final reply (under 60 lines, plain words): each idea, versions run, p1 pick, real-cost Sharpe p1/p2/p3, $ per year on 1 contract,
   fate and why; survivors; best near-miss; files made.

ROUND 6 ADDITIONS (override anything above): read round6/BRIEF.md (all of it). ALL data stops at 31 Dec 2025
(p3 = Aug 2024 - Dec 2025); log 2026 nowhere. Write candidate.pine for EVERY idea that passes the first screen (not
only survivors), titled with its lab status ("PASSED all but luck test", "NEAR-MISS - failed <test>"), following the
BRIEF's Pine rules (any MNQ/MES/QQQ/SPY chart, margin 0, Position size input, UTC dates on daily charts, scaled
thresholds, daily-data warm-up). Templates: round3/d1_dip/ibs/candidate.pine, round5/mnq/i3_multi_trend/candidate.pine,
round3/d2_flows/pension_rebalance/candidate.pine. Report hold time per idea (the user wants intraday to ~2 weeks).
Results folder: results/research_bots/round6/<tester>/; code scripts/research_bots/round6/<tester>/ with unique module
names (r6<tester>_*); tests tests/test_r6_<tester>_*.py; the whole tests/ folder must run in one pytest process.
Final reply also lists, best to worst, each idea's candidate.pine path, status, $ a year on 1 MNQ (and MES), hold time.

ROUND 7 ADDITIONS (override anything above): read round7/BRIEF.md and round6/BRIEF.md (all of both). ALL data stops
at 31 Dec 2025 (p3 = Aug 2024 - Dec 2025); log 2026 nowhere. Results: results/research_bots/round7/<tester>/;
code scripts/research_bots/round7/<tester>/ with unique module names (r7<tester>_*); tests tests/test_r7_<tester>_*.py;
the whole tests/ folder must still run in one pytest process. Also report, per idea: average $ per trade on 1 MNQ,
2x-cost and "bad fills" (+2 ticks a side on every stop/market order) results, the NNQ view (0.5-pt tick: slippage
in points doubles), and how the user in Sydney places it (by hand Oct-Mar / Apr-Sep, resting orders, or automation).
Handle the 2013 data hole (DATA_HOLE_NOTE.md). Dukascopy has no real volume. Krueger's warning: a backtest engine
once showed +0.51R on a random market - the random-walk run is mandatory, and "price reaches X% of the time" claims
need a random-walk baseline. Write candidate.pine for EVERY idea that passes the first screen, titled with its lab
status, under 120 characters, working on MNQ/MES/NNQ/NES/QQQ/SPY (History symbol input as in
round3/d1_dip/ibs/candidate.pine for lookbacks over a few weeks). Merged cards: test each listed variant as a declared
version of ONE idea (count all of them for the luck test).

ROUND 8 ADDITIONS (override anything above): read round8/BRIEF.md, round8/DATA.md, MARKETS_GOLD_ASX.md, and
round7/BRIEF.md + round6/BRIEF.md. Results results/research_bots/round8/<tester>/; code
scripts/research_bots/round8/<tester>/ with module names r8<tester>_*; tests tests/test_r8_<tester>_*.py. Load gold and
ASX minutes with scripts/research_bots/round8/r8_markets.py. Data only to 31 Dec 2025. Costs: MNQ 1.12 pts, MES 0.75
pts, gold MGC per round8/DATA.md or $0.62/side + 1 tick (0.10) a side, ASX SPI 1 point/side + A$3/side (AP $25/pt;
mini $5/pt; report A$). Gold before the 1993-2012 gate: use any long free daily gold history you can find (e.g.
Yahoo GC=F from 2000, LBMA/FRED fix prices) or state that the gate was skipped and why; ASX: Yahoo ^AXJO daily from
1992. Merged cards: each listed source is a declared version of ONE idea; report the baseline (unconditional) rows
side by side with the conditional ones. "Calendar sweep" cards: run cheaply, report, expect few trades. Survivors on
US markets are also run unchanged on gold and the ASX 200 (report only). candidate.pine for every idea passing the
first screen must follow MARKETS_GOLD_ASX.md (Market hours, Volatility index Auto) as well as the NNQ rules.
