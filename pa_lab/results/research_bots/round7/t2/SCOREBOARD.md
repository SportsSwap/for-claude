# R7-T2 scoreboard - intraday session engine, flat by 16:00 New York (round 7, 2026-12-22; data Dec 2012 - 31 Dec 2025)

Real MNQ cost = $0.62/side + 1 tick/side (1.12 pts a round trip). Sharpe p1 (Dec 2012-Sep 2021, pick only) / p2
(Oct 2021-Jul 2024) / p3 (Aug 2024-Dec 2025). Luck = slot shuffle, 330 shuffled markets, family-wise over ALL 245 R7-T2
versions (NQ-only shuffle for 8, 10-13; joint NQ+ES shuffle, same minutes for both, for 9 and 14). 247 rows logged to
TRIALS.csv. All seven trade in the New York session: they need automation (TradingView alert to a broker bridge).

Ranked best to worst:

| # | Idea | Pick | Sharpe p1/p2/p3 | $/yr 1 MNQ | $/yr 1 MES | avg $/trade MNQ (2x / bad / NNQ) | Luck all (own) | Hold | Fate | Script |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 11 Opening drive after a big first 5 min | Z 1.5, stop 0.1 ATR, 3R | 0.68 / 0.70 / 2.10 | 495 | -12 | 8.59 (6.35 / 6.93 / 0.63) | 0.018 (0.003) | ~23 min | PASSED lab bar, FRAGILE (fails MES, all-version t-test 0.12, deflated Sharpe; 1-min-later entry kills p1) | i11_open_drive/candidate.pine |
| 2 | 9 Two-index agreement noise area | A0 = no agreement (plain noise area 1.5 / 14 d) | 0.50 / 1.19 / 0.66 | 1,018 | 177 (ES traded) | 7.89 (5.65 / 5.89 / 0.56) | 0.079 (0.006) | ~1.7 h | PASSED all but luck test - but only as the existing noise area; the agreement filter itself FAILED | i9_two_index_noise/candidate.pine |
| 3 | 10 Time-of-day expansion bar | 2.5 x, 30m, out 16:00 | 0.16 / 0.38 / 0.70 | 504 | 25 | 12.03 (9.79 / 10.03 / 0.98) | 0.93 (0.37) | ~3 h | DEAD (first screen) | none |
| 4 | 12 Asian range breakout | Tokyo, touch, 1 ATR stop, 2R | 0.12 / 0.22 / 0.73 | 531 | -578 | 2.74 (0.50 / 0.75 / 0.05) | 0.98 (0.57) | ~13 h | DEAD (first screen; worst drop $23k) | none |
| 5 | 8 First-hour width switch (+ narrow-FH break) | wide-day break only | -0.05 / 0.83 / -0.50 | 47 | -65 | 2.20 (-0.04 / 0.20 / 0.0) | 1.0 (0.70) | ~3.7 h | DEAD (0 of 24 positive in p1) | none |
| 6 | 13 Implied-move band fade | k 0.75, target prior close | -0.56 / -0.87 / -0.16 | -980 | -740 | -7.13 | 1.0 | ~3 h | DEAD (0 of 12 positive anywhere) | none |
| 7 | 14 NQ-vs-ES gap reversal pair | NQ leg, 1.5 std | -0.11 / -0.74 / -1.11 | -1,010 | n/a | -39.94 | 1.0 | 6.5 h | DEAD (0 of 12 positive) | none |

Plain-words findings
- One real-looking survivor: after an unusually big first 5 minutes, the Nasdaq keeps going - with a very tight stop
  (0.1 x daily ATR) and a 3x target. It passed the shuffled-market test (family-wise 0.018), was positive in every
  period at 2x costs and confirmed on Nikkei and (barely) DAX. But the edge per trade is small ($3.57 in 2013-2021),
  it fails on the S&P 500, and in 2013-2021 more than half of it came from the single minute after entry: an order
  even one minute late loses it. Treat it as a paper-trade candidate to check on real MNQ 1-minute data in TradingView.
- The S&P agreement filter (idea 9) removed winning trades; the plain noise area stays the better rule.
- Fading moves - the first-hour edges (8, narrow half), the implied-move band (13), the relative gap (14) - lost again.
  The implied-move claim itself is true (price stays inside the VXN band more often than a random market), but the days
  that break it trend.
- The Asian-range break (12) and the expansion bar (10) mostly caught the post-2021 up-trend and big-price years.
- Nothing carried to the S&P 500 except a weak noise area.
Files: */DECLARATION.md, */RESULTS.md, */summary_*.json, */grid_*.csv, slot_shuffle.json, COMMON_DECLARATION.md,
PROGRESS.md. Code: scripts/research_bots/round7/t2/ (r7t2_core.py, r7t2_sims.py, r7t2_run.py, r7t2_extra.py);
tests tests/test_r7_t2_core.py, tests/test_r7_t2_sims.py.
