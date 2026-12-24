# Round 8 - tester r8t2 - "gold sessions" (SHORTLIST items 6-11) - SCOREBOARD (2026-12-24)

All on gold: Dukascopy XAUUSD spot-gold minutes, Dec 2012 - 31 Dec 2025 (2026 never read). Main cost = MGC real cost
0.324 points a round trip ($3.24; $10 a point). Sharpe = daily over all gold days. p1 Dec 2012-Sep 2021 (the only
period used to pick), p2 Oct 2021-Jul 2024, p3 Aug 2024-Dec 2025. "Strict" fills = the lab rule (targets / limits
must trade one tick through; stop first inside a bar); "TV way" = touch fills and TradingView's O-H-L-C bar path.
Declarations were written before any gold data was read (COMMON_DECLARATION.md + one per idea; one dated addendum,
also before data: no 0.10 price rounding, because the random-walk test showed it made fake stop touches).
Daily GC=F gate: skipped for all six (each rule needs clock times inside the gold day that daily bars do not have).

| # | Idea | Versions | p1 pick | Robust p1 | Sharpe p1/p2/p3 strict | TV way | $ a year / $ a trade (1 MGC) | Hold | Fate |
|---|---|---|---|---|---|---|---|---|---|
| 8 | Asian-range -> London breakout (S-1) + London 30-min breakout (S-5) | 40 | S-1 range A 01:05-04:05 London, stop orders, 1% stop, out 19:00 London | 0.79 | 1.20 / 0.68 / 0.91 | 1.21 / 0.68 / 0.91 | $2,239 / $7.98 (GC $25,000 a yr) | ~13 h | **HOLDS UP** (all lab tests except deflated Sharpe) - thin vs bad fills |
| 6 | Night hold: baseline S-2/P-G2 + conditional C-D5 | 150 (108 pickable) | C-D5: weak COMEX day -> buy limit settle - 0.25 ATR, target COMEX mid, else 03:00 NY | 0.49 | 0.64 / 0.48 / 1.66 | 0.68 / 0.48 / 1.66 | $284 / $29.21 | ~6.5 h | **NEAR-MISS**: p2 Sharpe 0.48, 28/12 trades in p2/p3, luck p 0.15 |
| 6b | (baseline family pick) | - | buy 18:00 NY, sell 02:00 NY, every night | 0.30 | 0.35 / 0.21 / 2.14 | same | $880 / $3.44 | 8 h | fails p2, 2x cost, bad fills, luck (p 0.69): a 2024-25 regime |
| 11 | NFP / CPI reaction, follow to the settle (P-G4) | 24 | big 5-min reaction only, stop at the 08:29 price, out 11:30 | 0.24 | 0.42 / 0.47 / 0.07 | same | $113 / $16.05 | ~3 h | DEAD (first screen); placebo family p 0.58 = random days |
| 7 | Short the Western session after an Asian run-up (P-G1) | 42 | run-up >= 0.5 ATR, short 03:00 NY, out 16:59, 1 ATR stop | 0.20 | 0.14 / -0.50 / -1.40 | same | -$274 / -$13.03 | ~14 h | DEAD (first screen); 0 of 36 positive in all periods |
| 9 | London-morning drive, noise area (C-D6) | 32 | m 1.0, N 14, hold, both sides, out 11:00 NY | -0.02 | 0.43 / -0.62 / -0.01 | same | $204 / $0.89 | ~7 h | DEAD (first screen); 4 of 32 positive in p1 |
| 10 | Krueger late-London 15-min candle (S-6) | 9 | 06:30 NY candle, out 16:00 NY | -1.81 | -1.00 / -1.76 / -0.80 | same | -$1,059 / -$4.21 | ~1 h | DEAD; ~0 R before costs, same as the random walk |

Versions positive at real cost in all three periods: idea 8 22 of 40; idea 6 40 of 108; idea 11 2 of 16; ideas 7, 9,
10 none. 297 versions logged to TRIALS.csv (bot r8t2). Strict and TradingView-way results agree for every pick
(differences <= 0.04 Sharpe); only limit/target picks (idea 6) differ at all.

## The survivor: idea 8, gold Asian-range breakout (i08_london_breakout/)
- Real MGC cost Sharpe 1.20 / 0.68 / 0.91; at 0.02% 1.29 / 0.61 / 0.71; 2x cost 0.63 / 0.27 / 0.69; bad fills (+2 ticks
  a side on every stop/market fill) 0.50 / 0.18 / 0.64. ~280 trades a year (2,458 / 819 / 391), 50% winners, worst
  month -$1,272, worst drop -$4,592, longest losing run 10 (1 MGC). Buys +$17,152, sells +$12,120. Losing years 2019,
  2023. Without the best 1% of trades: +$6,213 in 13 years (big trend days carry it).
- Luck: t 3.83, Bonferroni p 0.005 (40 versions), 0.038 (all 297 r8t2 versions); slot-shuffle null (200 draws, year by
  year, family-wise over all 40) p 0.050 on p2+p3 and 0.005 on all years; trade-order reshuffle worst drop 5-95%
  $2,767-$5,990; deflated Sharpe fails (as for every lab strategy). Random-side control (same fills, random direction)
  loses ~$4 a trade. Independent re-coding from raw minutes matched the engine exactly (828 trades, 2015-2017).
- The 1% range-size skip is not what makes it (the 117 skipped days: Sharpe 0.41 / -0.25 / 0.47).
- From Sydney: set the two stop orders + 1% stops by hand at 15:05 Sydney (summer) / 13:05 (winter); the 19:00 London
  exit (06:00 / 04:00 Sydney) needs a broker time exit or alert.

## Random-walk checks
- pytest (tests/test_r8_t2_ideas.py) runs every simulator of all six ideas on driftless random walks; no edge.
- Reported run (random_walk_summary.csv, 20 seeds x 260 days, every version): mean gross per trade idea 6 +0.6 bp,
  7 -2.7 bp, 8 +0.05 bp, 9 +0.14 bp, 10 +0.04 bp, 11 +0.24 bp. Ideas 6 and 7 are plain clock-to-clock trades sharing
  the same random paths (their versions move together); 60 fresh paths gave single-version t 1.8 and -1.5: chance, not
  an engine bias. Idea 10's own table (40 seeds): ~0 R; strict target fills cost a little (conservative).
- Found and fixed by the random walk before any gold data was read: rounding prices to 0.10 gave tight-stop breakouts a
  fake -0.6 bp a trade (fake stop touches) - removed (dated addendum).

## Scripts (best to worst)
1. i08_london_breakout/candidate.pine - "LAB SURVIVOR (not deflated-Sharpe) - Gold Asian-range London breakout, out
   19:00 London - PA Lab R8 - UNTESTED in TV".
2. i06_night_hold/candidate.pine - "NEAR-MISS p2 Sharpe/too few trades - Gold Asian relay: buy limit after a weak COMEX
   day - PA Lab R8 - UNTESTED in TV".
No scripts for ideas 7, 9, 10, 11 (dead at the first screen). Nothing was written to pa_lab/tradingview, the scripts
page, the testing page or the ontology.

## Files
Declarations, RESULTS.md (plain words at the top), all_versions.csv, pick_*.json per idea folder; luck.json + _slot_partial_i08_london_breakout.npz (idea 8 null draws;
the idea 6 and 11 luck numbers are in their RESULTS.md); filter_removed.csv (ideas 6, 8); random_walk.csv (idea 10); random_walk_summary.csv / _all_versions.csv here.
Code: scripts/research_bots/round8/t2/r8t2_{data,engine,ideas,stats,report,run,checks}.py.
Tests: tests/test_r8_t2_{engine,data,ideas}.py.
