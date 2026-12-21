# R6-T3 scoreboard - pullbacks in trend on 5m-1h (round 6, ideas 20-25), 2026-12-21

Data: Nasdaq-100 CFD (MNQ) and S&P 500 CFD (MES), Dec 2012 - 31 Dec 2025 only (2026 left for the user's
TradingView test). 384 versions in all (+2 extra bar sizes reported only), every one logged in TRIALS.csv (bot R6-T3).
Picks made on p1 (Dec 2012 - Sep 2021) only. Real costs: MNQ $2.24 a round trip, MES 0.75 points.
Rules: COMMON_DECLARATION.md and each idea's DECLARATION.md. Details: each idea's RESULTS.md.

| rank | idea | bars | p1 / p2 / p3 Sharpe (MNQ) | $ a year 1 MNQ | $ a year 1 MES | hold | verdict |
|---|---|---|---|---|---|---|---|
| 1 | 20 Compass IRB (long only) | 30m | 1.17 / 1.20 / 0.37 | ~$640 | ~$50 | median 16 h, max ~5 days | NEAR-MISS: p3 Sharpe 0.37 < 0.5; fails family-wise shuffle (p 0.86); re-pick p 0.034; beats random long entries (p 0.001) |
| 2 | 22 EMA 34/55/200 ribbon pullback (long only) | 1h | 0.36 / 0.40 / 0.30 | ~$450 | -$100 | median 21 h, max ~4 days | NEAR-MISS: p2 and p3 Sharpe < 0.5; luck p 1.00; no better than random long entries (p 0.35) |
| 3 | 21 Trend-day pullback (IRB, noise-band day) | 15m | 0.15 / 1.19 / 0.84 | ~$640 | ~$240 | intraday, median 2.4 h | DEAD at the first screen (p1 < 0.3) |
| 4 | 24 1h %b / RSI(2) pullback + VXN gate | 1h | 0.27 / 1.09 / 0.07 | ~$240 | ~$200 | median 18 h | DEAD at the first screen (p1 < 0.3; only 86 trades) |
| 5 | 25 Chew 50 EMA 5-15m + day-type | 15m | 0.21 / 0.36 / 0.46 | ~$240 | -$140 | intraday, median 1.2 h | DEAD at the first screen |
| 6 | 23 Value-zone MACD turn (Dukascopy volume proxy) | 1h | 0.14 / -0.04 / 0.61 | ~$60 | -$100 | median 10 h | DEAD at the first screen |

Versions positive (p1 / p2 / p3 / all three), out of each grid:
- Compass IRB 72 / 72 / 72 / 72 of 72. The compass makes every IRB version profitable in every period, but the
  filter-split shows the trades it REMOVES were not losers after 2021 (p2+p3 removed avg +0.36 R vs kept +0.28 R),
  so the gain is mostly from sitting out down-trends (2022: only 4 trades). The 15m (p3 1.13) and 1h (p3 1.26)
  versions of the same rules held up better in p3 but were not the pick.
- Ribbon 16 / 46 / 14 / 2 of 64; trend-day 9 / 33 / 14 / 1 of 48; vzone 6 / 3 / 32 / 0 of 32;
  %b/RSI(2) 28 / 92 / 70 / 20 of 96; Chew day-type 6 / 12 / 17 / 5 of 72.
- Random walk: no idea shows an edge (random_walk_counts.csv).
- Pattern: several ideas (trend-day, %b/RSI(2)) were strong in 2021-2025 but lost or did nothing in 2013-2021 -
  the "older years are the real test" pattern again.

Luck tests (1,000 slot shuffles of the 5-minute bars, all 384 versions re-run each time; shuffle max median 1.15):
no pick passes the family-wise test. Deflated Sharpe ~0 for all (284k trials in TRIALS.csv).

Data fix found during the run: the Dukascopy Nasdaq and S&P minutes have a hole from 22 Feb to 22 May 2013. The
walker now closes any open trade at the last close before a hole > 5 days (test added). Before the fix the vzone
pick looked like it passed the screen (p1 0.35) only because one trade "earned" 323 points across the hole.
The round-3 S1 engine (IRB/Chew near-misses) has no such guard - worth a check.

Candidate scripts (titled with status): compass_irb/candidate.pine, ribbon_3455/candidate.pine.
