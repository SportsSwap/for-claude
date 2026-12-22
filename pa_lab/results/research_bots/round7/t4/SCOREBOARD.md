# R7-T4 scoreboard - swings held 10 days or less, MNQ + MES (SHORTLIST 21-25), 2026-12-22

One family of 136 versions (48 + 32 + 32 + 16 + 8), all declared before data (COMMON_RULES.md + each DECLARATION.md),
all logged in TRIALS.csv (224 rows: gate + stage 2). Data: Yahoo 1993-2012 gate; Dukascopy minutes Dec 2012 -
31 Dec 2025 (2026 never read). Costs: MNQ 1.12 pts / MES 0.75 pts a round trip; dollars per 1 contract.

| rank | idea | status | real-cost Sharpe p1 / p2 / p3 | 1 MNQ $/yr | 1 MES $/yr | avg $/trade MNQ | hold (mean / max sessions) | script |
|---|---|---|---|---|---|---|---|---|
| 1 | 25 IBS dip + pension-flow 2nd contract (SIZE2, k 6) | PASSED all but luck test - but does NOT beat plain IBS | 1.42 / 1.18 / 1.98 pooled (MNQ 1.69 / 1.11 / 1.26) | 4,973 (1-2 contracts) | 1,933 | 168 a position, 127 a contract | 2.6 / 12 | ibs_pension/candidate.pine |
| 2 | 22 Weekly Flush (weekly IBS < 0.25) | NEAR-MISS - failed luck tests + 29 trades in p3 (30 needed) | 1.07 / 0.81 / 1.82 pooled (MNQ 0.96 / 0.97 / 1.65) | 1,711 | 1,035 | 162 | 3.2 / 10 | weekly_flush/candidate.pine |
| - | 23 Bear-Rally Fade (short hedge) | DEAD at first screen (p1 0.15) | 0.15 / 0.31 / 0.85 pooled | 397 | 206 | 140 | 3.5 / 5 | none |
| - | 24 Weekly Opening Range, trend side | DEAD at first screen (p1 0.05) | 0.05 / -0.19 / 0.50 NQ | 283 | -473 | 7 | 0.7 / 4 | none |
| - | 21 Washout Thrust | DEAD at the 1993-2012 gate | - | - | - | - | - | none |

Luck: day-shift placebo family-wise over all 136 versions p 0.12 (IBS + flow) and 0.41 (weekly flush); deflated Sharpe
0.08 / 0.002; Bonferroni t-test p 0.002 (IBS + flow, PASS - it is the IBS edge) / 0.24. Random-walk run: no edge
(SYNTHETIC.md). Confirmation markets: not run (no full survivor).

## What the user should know (plain words)
- Nothing here is better than the user's plain IBS dip (pooled 1.59 / 1.11 / 2.62, $3,410 a year on 1 MNQ).
- IBS + pension flow: the flow signal really does mark the better Nasdaq dips (about double the $ per trade, also after
  2021), but the other IBS dips still make money, so the best use is "a 2nd contract on flow days" - more dollars
  ($4,973 vs $3,410 a year on MNQ) with bigger drops ($7,103), not a better rule.
- Weekly Flush is the most NEW thing: 73-76% of its trades are on days the daily IBS does not enter, about $1,700 a year
  on 1 MNQ and $1,035 on 1 MES, $162 a trade (costs hardly matter; NNQ fine too). It lost only in 2018. It fails the
  luck test and is one trade short of the 30-trade count in the last period.
- The short "bear-rally fade" did earn in 2022 (+$3,019 on 1 MNQ) and does not move with IBS, but over 13 years it lowers
  the combined Sharpe and deepens the Nasdaq worst drop - not a good standing hedge.
- Weekly opening-range breaks and buying "thrust" days after a low did not work (same lesson as earlier breakout and
  strength-entry tests: buying the weak close works, buying strength does not).
- Placing from Sydney: both scripts act only at the 16:00 New York close (about 08:00 Sydney Nov-Mar by hand; 06:00
  Apr-Oct needs a TradingView alert or a broker close order). Weekly Flush trades only at Friday's close (Saturday
  morning Sydney). No day-trade ideas in this group (all are swings of 1-10 sessions).

Files: per idea DECLARATION.md, GATE.md, gate.csv, RESULTS.md, stage2_versions.csv; the two screen passers also
REPORT_DATA.md, report.json, pick_trades_NQ/ES.csv, candidate.pine (ibs_pension also vs_plain_ibs.csv; bear_rally_fade
REPORT_DATA.md with the hedge table). Family: COMMON_RULES.md (tie-break addendum), gate_verdicts.csv,
stage2_screen.csv, DAYSHIFT_TEST.md, dayshift_test.csv, SYNTHETIC.md.
Code: scripts/research_bots/round7/t4/ (r7t4_sim, r7t4_ideas, r7t4_data, r7t4_run, r7t4_report, r7t4_luck).
Tests: tests/test_r7_t4_sim.py, tests/test_r7_t4_ideas.py (whole tests/ folder: 693 passed, 1 skipped, one process).
