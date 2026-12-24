# R8-T4 scoreboard (round 8, events and calendar: US + gold + ASX) - 2026-12-24 - COMPLETE

Data to 31 Dec 2025 only. Real costs (MNQ 1.12 pts, MES 0.75, MGC 0.324, SPI AP 2.24 pts). Sharpe p1 / p2 / p3
(p3 = Aug 2024 - Dec 2025). No idea uses targets or limits, so the "TradingView-way" fills give the same numbers as
the strict lab fills. Nothing holds up; no idea passes everything except the luck test.

| # | idea | status | Sharpe p1/p2/p3 (real) | $ a year, 1 contract | avg a trade | hold | script |
|---|---|---|---|---|---|---|---|
| 18 | Quad-witching open fade (NQ/ES) | NEAR-MISS - failed declared luck test (p 0.40; 2013-2025 p 0.037), 4 trades a year | pooled 0.49 / 0.18 / 1.25 | MNQ $241 / MES $129 | MNQ $62 | ~6 h | i18_quad_witching/candidate.pine |
| 16 | Post-FOMC 2-year-yield drift | NEAR-MISS - failed p3 (2 trades) + luck (placebo dates p 0.82) | MES 0.67 / 0.91 / -0.03 | MNQ $1,285 / MES $732 | MNQ $343 | 15 days | i16_fomc_2y_drift/candidate.pine |
| 16 | (report only) same rule on gold / SPI | not picked on; gold weak, SPI fails p3 | MGC 0.25 / -0.19 / 0.15; SPI 0.66 / 0.54 / -0.62 | MGC $130; SPI A$3,578 | MGC $34; SPI A$1,056 | 15 days | (in idea 16 script) |
| 17 | Central-bank overshoot fade: book US + gold + RBA | NEAR-MISS - failed p3; new gold and RBA legs lose in p1; book luck p 0.027 (from the US leg) | book 0.38 / 1.14 / -0.36; gold -0.38 / 0.80 / -0.22; RBA -0.29 / -0.33 / 1.19 | MNQ $365, MES $246, MGC -$17, SPI -A$107 | MGC -$3, SPI -A$15 | 2-20 h | i17_cb_overshoot/candidate.pine |
| 20 | Gold settle momentum 13:00 -> 13:30 | NEAR-MISS (weak) - passed first screen, failed p2/p3 + luck (shuffle p 0.63) | MGC 0.41 / -0.79 / -0.01 | MGC $14 | $0.40 | 30 min | i20_gold_settle_momentum/candidate.pine |
| 19 | Gold calendar sweep (month-end, festivals, OG-expiry short) | DEAD - first screen (picks p1 -0.26 / 0.24 / -0.25) | month-end pick -0.26 / 1.38 / 1.35 | $529 / -$92 / -$163 | $44 / -$23 / -$14 | 2-5 days | - |
| 21 | Short gold before the London fixes | DEAD - first screen (0 of 6 positive in p1; pick -0.69) | PM+5 -0.69 / -1.09 / 1.51 | -$93 | -$0.40 | 35 min | - |

Versions run: idea 16 30 x MES/MNQ + 30 gate + 30 gold + 30 SPI; 17: US 1 + gold 8 + RBA 10 + book 1; 18: 16 x 2;
19: 12 + 12 gate; 20: 3; 21: 6. TRIALS.csv: 235 rows as bot R8-T4.
Random walks (random_walk_us.csv, random_walk_gold_asx.csv, random_walk_i20_extra_seeds.csv): no simulator shows an edge.
ASX data: RBA days skipped for thin data 13 of 137 (2015: 7); idea 16 SPI leg skipped 15 of 103 Fed days (2015: 5).
Notes: idea 19's month-end "last 2 + first day" made money only from 2020 (gold's bull run; random 3-day gold longs
did nearly as well). Idea 21's PM fix window is special (placebo p 0.007) but its drop (~1.4 bp) is below the cost.
