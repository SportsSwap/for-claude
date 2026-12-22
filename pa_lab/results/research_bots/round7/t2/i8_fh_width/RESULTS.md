# Idea 8 - First-hour width switch (C-D3) + narrow first-hour breakout (P-D7) - RESULTS (R7-T2, 2026-12-22)
Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only. Declaration unchanged. Costs: MNQ $0.62/side + 1 tick/side.

## Verdict: DEAD (first screen) - no version positive in p1 in either sub-grid
- Sub-grid A, width switch (16 versions): 0 of 16 positive in p1 (best -0.05); 11 of 16 positive over 2013-2025 only
  because of 2022-2025. Pick i8a:1.6,close,0.6,off (wide-day break only): Sharpe -0.05 / 0.83 / -0.50, $47 a year,
  avg $2.20 a trade (2x cost -$0.04, bad fills $0.20, NNQ $0.0), worst drop -$3,734, 282 trades, hold ~3.7 h.
- The narrow-day fade half hurt every time it was switched on (e.g. 1.3/close: p1 -0.15 off vs -0.21/-0.34 on).
- Control, the break on EVERY day: -0.12 / 1.22 / 0.51. The break on the medium/narrow days that the switch removes:
  -0.12 / 0.98 / 0.67 (avg $4.63): the width switch removed trades that did as well or better -> it adds nothing.
- Sub-grid B, narrow first hour (FH <= c x ATR14) breakout (8 versions): 0 of 8 positive in any form; pick
  i8b:0.25,opp,1FH -0.48 / -1.28 / -1.12, -$258 a year. The same break on wide-FH days: -0.34 / 1.20 / 0.34.
- S&P 500 (MES): pick -0.01 / 0.05 / -0.96, 6 of 16 positive overall (A), 0 of 8 (B).
- Luck: shuffle family-wise 0.70 (A), 1.0 (B). Buys +$751, sells -$130 (A pick).
Placement: the 10:30 bracket = 00:30 Sydney Apr-Oct (just before bed, stop rests; 16:00 exit needs a timed order); Nov-Mar
needs automation. No script (dead). Files: summary_i8a.json, summary_i8b.json, grid_*_i8a.csv, grid_*_i8b.csv.
