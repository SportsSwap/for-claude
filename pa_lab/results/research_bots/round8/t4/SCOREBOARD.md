# R8-T4 scoreboard (round 8, events and calendar: US + gold + ASX) - 2026-12-23 - PARTIAL

Data to 31 Dec 2025 only. Real costs (MNQ 1.12 pts, MES 0.75 pts). Sharpe p1 / p2 / p3 (p3 = Aug 2024 - Dec 2025).
Gold / ASX parts wait for the minute data (PROGRESS.md).

| # | idea | status | Sharpe p1/p2/p3 | $ a year 1 MNQ / 1 MES | avg $ a trade MNQ | hold | script |
|---|---|---|---|---|---|---|---|
| 18 | Quad-witching open fade (NQ/ES) | NEAR-MISS - failed declared luck test (p 0.40; 2013-2025 p 0.037), 4 trades a year | pooled 0.49 / 0.18 / 1.25 | $241 / $129 | $62 | ~6 h (day trade) | i18_quad_witching/candidate.pine |
| 16 | Post-FOMC 2-year-yield drift (US part) | NEAR-MISS - failed p3 (2 trades) + luck (placebo dates p 0.82) | MES 0.67 / 0.91 / -0.03 | $1,285 / $732 | $343 | 15 days | i16_fomc_2y_drift/candidate.pine |
| 17 | Central-bank overshoot fade | PARTIAL - US leg (fixed round-7 rule) re-run only | pooled 0.70 / 1.12 / -0.55 | $365 / $246 (US leg) | $88 | 1 night | - (round-7 script) |
| 19 | Gold calendar sweep | NOT RUN - waiting for gold data | | | | 2-5 days | |
| 20 | Gold settle momentum | NOT RUN - waiting for gold data | | | | 30 min | |
| 21 | Gold London-fix short | NOT RUN - waiting for gold data | | | | 30 min | |

Random-walk check (random_walk_us.csv): ideas 16 and 18 simulators show no edge on random prices.
Trials logged in results/research_bots/TRIALS.csv as bot R8-T4 (idea 16: 60 + 30 gate rows; idea 18: 32; idea 17 US: 1).
