# R6-T2 scoreboard - intraday momentum family (round 6, 2026-12-20; data Dec 2012 - 31 Dec 2025 only)

Real MNQ cost = $0.62/side + 1 tick/side (1.12 pts a round trip). Sharpe p1 (Dec 2012-Sep 2021, pick) / p2 (Oct
2021-Jul 2024) / p3 (Aug 2024-Dec 2025). Luck = slot shuffle (500 shuffled markets; family-wise over ALL 714 R6-T2
versions, as declared), plus a placebo day filter where a pick uses one. 714 versions logged to TRIALS.csv.
None of the seven HOLDS UP (Sharpe >= 0.5 in p2 and p3 + luck). All trade during the New York session (01:30-08:00
Sydney summer) - they need automation (TradingView alerts to a broker bridge) or paper testing only.

Ranked best to worst:

| # | Idea | Pick | Sharpe p1/p2/p3 | $/yr 1 MNQ | $/yr 1 MES | Luck (all / own family) | Hold | Fate | Script |
|---|------|------|-----------------|-----------|-----------|--------------------------|------|------|--------|
| 1 | 18a 15m ORB + 5m close + 1h EMA50 + NR4 day | 2R, to 11:30, re-arm | 0.68 / 0.95 / 0.19 | 714 | 163 | 0.37 / 0.028; NR4 placebo 0.008 | ~3.75 h | NEAR-MISS (p3, luck) | i18_orb15_crabel/candidate_orb15.pine |
| 2 | 19 IBS dip + 15m engulfing add-on | first 2 sessions, rides with leg 1 | 0.79 / 0.47 / 0.40 (add-on alone) | 358 (+ leg 1 ~3,500) | 4 | 0.35 / 0.064; dip context 0.002 | add-on hours (16%: days) | NEAR-MISS (p2/p3 just under 0.5, luck) | i19_dip_addon/candidate.pine |
| 3 | 18b Crabel stretch after NR4 | x1.0, out next 09:30 | 0.59 / 0.80 / -0.24 | 860 | 267 | 0.74 / 0.11; NR4 placebo 0.18 | hours to 1 night | NEAR-MISS (p3, luck) | i18_orb15_crabel/candidate_crabel.pine |
| 4 | 13 Noise area on NR4/triangle + RSI(5)<50 days | band 1.0, 14 d, first entry | 0.45 / 0.88 / 0.19 | 255 | 135 | 0.78 / 0.15; placebo 0.78 | ~2.3 h | NEAR-MISS (p3, placebo, luck) | i13_stretched_noise/candidate.pine |
| 5 | 17 Momentum Pinball | LBR2 30/70, SMA200, 1st hour, hold winners 1 night | 0.81 / 0.10 / -0.91 | 321 | -72 | 0.85 / 0.45 | same day / 1 night | NEAR-MISS (p2, p3, luck) | i17_pinball/candidate.pine |
| 6 | 16 go: gap-and-go on calm trend days | gap >= 0.25 ATR, 3R | 0.42 / 1.10 / -0.78 | 206 | -158 | 0.84 / 0.17; placebo 0.33 | ~2.7 h | NEAR-MISS (p3, S&P, luck) | i16_gap_vxn/candidate_go.pine |
| 7 | 14 Noise area + pullback entry | 1 red 5m candle, else market at 30 min | 0.28 / 1.23 / 0.98 | 1,039 | 35 | 0.59 / 0.004 | ~1.5 h | DEAD (first screen) | none |
| 8 | 16 fade: gap fade on stress days | gap >= 0.75 ATR, half-gap target | 0.24 / -0.22 / 1.08 | 112 | 143 | 1.0 / 0.82 | ~1.8 h | DEAD (first screen) | none |
| 9 | 15 Noise fade on calm high-RSI days | - | -0.85 / -0.28 / -0.46 | -174 | -82 | 1.0 | ~2 h | DEAD (no version positive) | none |

Plain-words findings
- The noise-area direction call is real again (idea 14 family-wise 0.004; its mirror, idea 15, loses everywhere),
  and at the lab's 1.12-pt cost the plain immediate-entry noise area reaches p1 0.31 / 1.44 / 1.19. The day filters
  (idea 13) and pullback entries (idea 14) did NOT improve on it.
- Day filters known before the open: NR4 really changed the 15-minute ORB (placebo p 0.008), but the days it
  removed made money after 2021, so treat it as possibly fitted to 2013-2021.
- The dip context makes the add-on work (random non-dip days lose), but adding to the dip buy raises dollars, not
  Sharpe. The user's existing IBS dip buy alone is still better risk-adjusted.
- Nothing carried well to the S&P 500 (as with every Nasdaq intraday idea so far).
- No survivors, so nothing went to the confirmation markets.
Files: */DECLARATION.md, */RESULTS.md, */summary_*.json, */grid_NQ_*.csv, */grid_ES_*.csv, slot_shuffle.json.
Code: scripts/research_bots/round6/t2/ (r6t2_core.py, r6t2_sims.py, r6t2_run.py); tests tests/test_r6_t2_sims.py.
