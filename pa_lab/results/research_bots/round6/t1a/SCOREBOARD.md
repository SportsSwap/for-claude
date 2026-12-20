# R6-T1a scoreboard - daily dip family A (2026-12-20)

Five long-only daily ideas (SHORTLIST 1-5), decided at the 16:00 New York close (about 08:00 Sydney in summer), one
family of 774 versions counted together in every luck test (and every row of TRIALS.csv in the Bonferroni / deflated
Sharpe counts). Data: Yahoo 1993-2012 gate; Dukascopy minutes Dec 2012 - 31 Dec 2025 (2026 never read).
Costs: real MNQ 1.12 points / MES 0.75 points a round trip; dollars per 1 contract.

| rank | idea | status | real-cost Sharpe p1 / p2 / p3 | 1 MNQ $/yr | 1 MES $/yr | hold (avg / max days) | script |
|---|---|---|---|---|---|---|---|
| 1 | Fear-curve dip (VIX/VIX3M >= 0.90 + RSI(2) < 15) | PASSED all but luck test | 1.03 / 1.04 / 0.65 pooled | 1,550 | 953 | 3.0 / 10 | fear_curve/candidate.pine |
| 2 | VIX-stretch dip, deeper-limit test (pick = close entry, 8% stretch) | NEAR-MISS - too few trades (25 in p3) | 1.14 / 1.67 / 1.28 pooled | 1,813 | 854 | 2.8 / 7 | stretch_limit/candidate.pine |
| 3 | VIX reversal dip 2b (stretch + VIX opens lower) | NEAR-MISS - too few trades (12 in p3) | 1.06 / 1.21 / 0.62 pooled | 948 | 584 | 3.4 / 10 | vix_rsi/candidate.pine (default mode) |
| 4 | Larry Williams Smash Day | NEAR-MISS - too few trades (17 in p3) | 0.83 / 1.48 / 0.79 Nasdaq | 892 | 380 | 2.3 / 11 | smash_day/candidate.pine |
| 5 | Connors VIX RSI 2a | NEAR-MISS - lost in p2, too few trades | 0.85 / -0.02 / 0.85 pooled | 246 | 228 | 3.3 / 9 | vix_rsi/candidate.pine (mode 2a) |
| - | Dip reclaim buy-stop | DEAD at the 1993-2012 gate (inconclusive on daily bars, see RESULTS) | - | - | - | - | none |

Luck (all five picks fail it): day-shift placebo family-wise p 0.48 (stretch) to 1.00; Bonferroni t-test p 0.89-1.0;
deflated Sharpe 0.01-0.33. Best single p: stretch 0.011, fear curve 0.046. The random-walk run shows no edge (SYNTHETIC.md).

## What the user should know (plain words)
- Nothing here beats the user's own round-3 "Dip buy + VIX stretch" or plain IBS on the same days
  (round-3 VIX stretch pooled 1.24 / 1.57 / 1.56, about $1,718 a year on 1 MNQ; plain IBS 1.66 / 1.11 / 2.62, about $3,450).
  The new parts mostly re-sort the same dip trades; they make the trade list shorter, not better.
- Useful lessons for the favourite: (1) a deeper limit entry MISSES the best bounces - keep buying at the close;
  (2) adding a 2nd contract on a deeper flush adds dollars at the same quality (more risk); (3) the fear curve
  (VIX/VIX3M) and "VIX opens lower today" are real filters - the trades they remove are the weaker ones;
  (4) buy-stop confirmations (Smash Day, reclaim) cost money compared with buying the weak close.
- Holds are 2-4 days on average, at most 7-11 days: all inside the user's ~2-week limit.
- Survivors for the confirmation markets: none (nothing passed every non-luck check), so they were not run.

Files: per idea DECLARATION.md, GATE.md, STAGE2*.md, RESULTS.md, stage2_versions.csv, pick trades; family
DAYSHIFT_TEST.md, SYNTHETIC.md, stage2_screen.csv, gate_verdicts.csv, picks_summary.json.
Code: scripts/research_bots/round6/t1a/ (r6t1a_core, _ideas, _data, _gate, _stage2, _report, _luck, _synth, _pine).
Tests: tests/test_r6_t1a_core.py, tests/test_r6_t1a_ideas.py.
