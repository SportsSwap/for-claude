# Working notes for Claude (read every session)

The user trades MNQ/QQQ from Australia (GMT+11) and asks for strategies from videos, posts and papers to be
built, backtested honestly, and added to PA Lab (pa_lab/tradingview, page built by
pa_lab/scripts/make_scripts_page.py). Plain words in replies; they are not a programmer.

## Every new strategy gets ALL of these checks (the user asked for this as a standing rule, 2026-12-14)
1. **Declare first.** Write results/<name>/DECLARATION.md with the exact rules, the versions to try and the pass
   bar BEFORE looking at any data. Additions later are dated addenda, never silent edits.
2. **Real exits, honest fills.** Stops fill on a touch (or at the open if price gaps through); targets/limits only
   if price trades THROUGH the level, with a touch-only variant reported ("price stopped on the line"). Entries on
   a bar's close happen at that close, never earlier. No look-ahead (higher-timeframe values from completed bars).
   CHANGED (the user, 2026-12-23) for tests declared from now on: the MAIN result counts fills the way the script does
   on TradingView, and the stricter result above (trade-through targets, stop first) is always shown beside it.
   - Targets/limits fill on a touch, unless the script sets backtest_fill_limits_assumption = N (then N ticks past).
   - One bar hits both stop and target: TradingView's order. Open nearer the high: open-high-low-close; open nearer
     the low: open-low-high-close. (With bar magnifier on, use the smaller bars instead.)
   - Stops still fill on a touch, or at the open if price gaps through. "Close above/below" rules use the close only.
   - Say so plainly if a strategy passes only on the TradingView way and fails the stricter one.
   Older results were made the stricter way; do not mix the two in one ranking without saying so.
3. **Costs, and dollars.** 0.005% a round trip and a 0.02% stress test, AND real MNQ/MES costs (about $1.24
   commission + 1 tick slippage each side, ~1.12 Nasdaq points a round trip) with results in dollars per 1 contract:
   per year, worst month, worst drop, longest losing streak. Also: results without the best 1% of trades, and
   buys vs sells separately. (Added 2026-12-14: CE50 passed at 0.005% but was ~zero 2013-2022 at real MNQ costs.)
4. **Periods.** p1 = Dec 2012 - Sep 2021 (pick here only), p2 = Oct 2021 - Jul 2024, p3 = Aug 2024 - 6 Nov 2026.
   Days after 6 Nov 2026 are a fresh holdout, read only once at the very end. Also show per-year results.
   NEW (the user, 2026-12-16): for every NEW strategy the lab stops at 31 Dec 2025 (p3 = Aug 2024 - Dec 2025).
   All of 2026 stays unseen so the user can test it themselves on TradingView over fresh data. Even after a
   strategy passes the luck tests, the user may want to check it there before using it.
5. **Versions and neighbours.** Run every declared version; pick on p1 by the robust score (own Sharpe averaged
   with grid neighbours); report how many versions are positive, not just the best.
6. **Filters.** When a filter is used, also report the trades it removes (e.g. inside vs outside closes, touches
   vs clean breaks) so it is clear the filter removes losers and is not just luck.
7. **Luck tests.** (a) t-test on R per trade with a Bonferroni allowance for every filter/version tried;
   (b) trade-order reshuffle Monte Carlo (10,000) for the drawdown range; (c) the slot-shuffle market-structure
   null (round 7; family-wise max over all picks); (d) a random-walk run of the simulator must show no edge.
8. **Holds up** only if Sharpe >= 0.5 and positive in p2 and p3, positive at 0.02% cost, and shuffle p <= 0.05.
   (the user, 2026-12-16) Failing ONLY the luck test does not mean scrap it: a strategy that passes everything
   else is likely decent and the user still wants it fully backtested, with its script (labelled with the luck
   result) and dollar results. Use judgement; always report the luck result honestly.
9. **Pine script.** Untested scripts carry "UNTESTED - needs to be backtested" in the title. When tested, put the
   tested script on the page with the result and its settings and REMOVE the untested one (the user, 2026-12-14).
   NEVER overwrite or change existing PA Lab code or the scripts page without asking: show new Pine code to the
   user first (paste it in chat) and add it to PA Lab only after they say so (the user, 2026-12-14).
10. Use the useful skills (test-driven development, verification before completion, code review) on lab code.

Shared code for these checks: pa_lab/scripts/lab_checks.py.

## Lab facts
- Data: Dukascopy minute CFDs (scripts/fetch_dukascopy.py, cache vendor_cache/dukascopy, gitignored);
  ingest with `LAB_UNLOCK=ingest PYTHONPATH=$PWD python -m lab.ingest --src vendor_input/dukascopy`.
  Sealed window reads need `LAB_UNLOCK=final_test` (logged). Minutes: scripts/noise_band_qqq.py load_minutes().
- Pine v6: `x != na` is never true; use `na(x) or x != y`.
- Dukascopy minute data has a hole 22 Feb - 22 May 2013 (NQ and ES): simulators must close any position at the
  last close before a gap longer than 5 days (pa_lab/results/research_bots/DATA_HOLE_NOTE.md).
- Commits end with the session's Co-Authored-By / Claude-Session lines. No PRs unless asked.

## The project map is a guide, not a rulebook (the user, 2026-12-16)
- Map: https://claude.ai/artifact/413yTjqNoCfMuAwWj2Xt7W ; short index pa_lab/ontology/MEMORY.md (read it first;
  open MEMORY_DETAILS.md only when the index points to something relevant) (built by
  pa_lab/scripts/make_ontology.py from pa_lab/ontology/curated.yaml; steps in pa_lab/ontology/README.md).
- Use it like a connected "neural map" alongside your own judgement: what was tested, what failed and why, what
  the user likes and doesn't, and which parts of past strategies (filters, exits, timing, markets) could make a new
  idea better. Do NOT follow it to a T: every idea is different and gets its own fair test. It should help build
  more original, combined strategies that work, not generic ones.
- Never write off an idea for its bar size (e.g. 1-5 minute): judge each on its own test at real costs.
- After each new result, add it to curated.yaml, run the script, and republish map.html to the link above.

## Testing before PA Lab page (the user, 2026-12-16)
- https://claude.ai/artifact/EsUamHYoxRN6iwz9LWSYJB , built by pa_lab/scripts/make_testing_page.py into
  pa_lab/testing_lab/testing_page.html. New lab scripts (survivors, "passed all but the luck test", near-misses)
  go here first, ranked best to worst results, so the user can copy and test them on TradingView. They move to
  the PA Lab page only when the user says so. Republish to the same link after each change.
