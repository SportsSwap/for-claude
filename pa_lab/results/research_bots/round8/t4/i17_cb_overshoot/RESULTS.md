# Idea 17 - Central-bank overshoot fade (FOMC US leg fixed + gold FOMC leg + RBA leg) - RESULTS (R8-T4, 2026-12-24)

**Fate: NEAR-MISS - the 4-leg book passes the first screen only because of the old US leg (book p1 0.38) and fails
p3 (-0.36). Both NEW legs lost money in p1 (gold -0.38, RBA -0.29; 0 of 8 and 0 of 8 versions positive in p1), so
adding them made the round-7 FOMC rule worse, not better.** Script: candidate.pine (labelled NEAR-MISS).

Rules: DECLARATION.md (+ 2026-12-24 addendum written before the gold/ASX data was read). Tables: full.md, us_leg.md;
all versions: all_versions_gold.csv, all_versions_rba.csv; trades: trades_pick_gold.csv, trades_pick_rba.csv.
TradingView-way fills: no targets or limits (only a stop), so the TradingView-way numbers are the same.

## The idea in plain words
Right after a central-bank statement the first move overshoots and then comes back. Round 7 found this on MNQ/MES after
Fed press conferences. Here two new legs were added: gold on the same Fed days (fade the 14:10 -> 14:30/15:00 New York
move) and the SPI (ASX 200) on RBA decision days (fade the 14:30 -> 14:45/15:00 Sydney move).

## ASX afternoon data check (done first, as asked)
137 RBA decision days 2013-2025: 7 have no usable ASX day session in the data (5 in thin 2015) and 6 more have fewer
than 80% of the minutes in 14:30-16:25; skipped per year 2013: 2, 2014: 1, 2015: 7, 2017: 2, 2018: 1. 124 days traded.
Gold: all 79 press-conference Fed days complete.

## Versions run (18 new: gold 8, RBA 8 + 2 report-only press-conference rows; US leg fixed)
| leg | versions positive p1 / p2 / p3 | p1 pick (robust) | Sharpe p1 / p2 / p3 (real) | trades p1/p2/p3 |
|---|---|---|---|---|
| Gold FOMC | 0 / 4 / 2 of 8 | 14:10->14:30 move >= 0.5 sd, out 03:00 NY next day | -0.38 / 0.80 / -0.22 | 41 / 20 / 10 |
| RBA (SPI) | 0 / 0 / 6 of 10 | 14:30->14:45 move >= 0.5 sd, out 16:25 | -0.29 / -0.33 / 1.19 | 55 / 29 / 10 |
| US leg (round 7) | - | fade 14:10->14:30, out 10:00 next day | MES 0.80 / 0.95 / -0.47, MNQ 0.57 / 1.19 / -0.51 | 58 / 33 / 9 |
| **Book (4 legs)** | - | - | **0.38 / 1.14 / -0.36** (all 0.55) | 154 / 82 / 29 |

The longer gold window (to 15:00) was worse in every period. The RBA press-conference rows (from Feb 2024, 16 days)
lost money.

## Dollars per 1 contract (real cost, Dec 2012 - Dec 2025)
- MNQ about $365 a year (avg $88 a trade), MES about $246 a year (unchanged round-7 numbers).
- Gold MGC about **-$17 a year** (71 trades, avg -$3.20, 34% winners, worst drop $997, longest losing streak 7; buys
  +$291, sells -$519). GC view -$123 a year. Hold about 12 hours.
- SPI AP about **-A$107 a year** (94 trades, avg -A$14.80, worst drop A$4,835, losing streak 11; 2x cost -A$512 a year,
  bad fills -A$831 a year). Hold about 1.7 hours (14:45 -> 16:25 Sydney).
- Book per year (Sharpe): 2013 0.77, 2014 -0.61, 2015 0.19, 2016 0.16, 2017 -0.71, 2018 0.79, 2019 0.67, 2020 1.67,
  2021 -0.53, 2022 0.83, 2023 2.21, 2024 -0.41, 2025 -0.37. Book at 0.02%: 0.42 / 1.14 / -0.37; bad fills 0.19 / 1.05 / -0.45.
- Holding the markets (Sharpe p1/p2/p3): MES 0.85/0.59/0.96, MNQ 1.10/0.53/0.96, gold 0.09/0.89/2.26, ASX 0.41/0.33/0.46.

## Luck tests (luck_summary.json, luck_extras.json)
- Placebo dates (1,000 draws; random non-event days, same count a year; declared statistic = 2021-2025 Sharpe):
  gold leg family-wise p 0.35 (single 0.15); RBA leg 0.61 (single 0.21); **whole book family-wise p 0.027** over all
  80 gold x RBA combinations (2013-2025: p 0.003). The book's luck pass comes from the US leg (fading a >= 0.10% move
  is rare on ordinary days), not from the new legs.
- t-test on net % per trade (265 trades, all legs): t 2.49, p 0.013; Bonferroni over 19 versions p 0.25 (fails).
- Deflated Sharpe 0.0002 (287,629 trials in TRIALS.csv). Trade-order reshuffles: worst drop real vs typical (95%)
  MNQ $1,429 vs $1,280 ($2,093); MGC $997 vs $1,314 ($1,943); SPI A$4,835 vs A$4,436 (A$6,554).
- Random walk: the gold and RBA fade code shows no edge on random prices (random_walk_gold_asx.csv).

## Why it fails
p3 Sharpe -0.36 (needs >= 0.5 and positive); the new legs lose in p1 and are not better than holding gold or the ASX;
Bonferroni t fails. The RBA move is small next to SPI costs (A$56 a round trip).

## Can the user place it from Sydney?
US and gold legs enter at 14:30 New York = 06:30 Sydney (Nov-Mar) / 04:30 (Apr-Oct): an alarm or automation; gold exit
03:00 NY = 19:00 / 17:00 Sydney by hand. RBA leg fully by hand, 14:45 -> 16:25 Sydney, 8 days a year.
