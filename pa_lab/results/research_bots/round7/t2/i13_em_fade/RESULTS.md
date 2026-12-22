# Idea 13 - VXN/VIX implied expected-move band fade, resting limits (S-6) - RESULTS (R7-T2, 2026-12-22)
Data: Dukascopy minutes + Yahoo VXN/VIX prior closes, Dec 2012 - 31 Dec 2025. Declaration unchanged. Costs: MNQ.

## Verdict: DEAD (0 of 12 versions positive in p1, p2, p3 or over 2013-2025)
- Pick i13:0.75,pc,off: Sharpe -0.56 / -0.87 / -0.16, -$980 a year, avg -$7.13 a trade (touch-fill the same),
  worst drop -$14,793. Every k / target / gate combination lost (p1 -0.56 to -1.51); the gate made it worse.
- S&P 500 (VIX band): -1.30 / -0.12 / -0.58, -$740 a year.
- The mirror (follow the band break with a stop order, stop at the prior close) was positive: k 1.0: 0.32 / 0.48 / 0.37
  (report only, counted as trials; it is the noise-area idea in another coat).
- The claim checked against a random market: real Nasdaq reached 0.75 / 1.0 / 1.25 implied moves on 57% / 37% / 23% of
  days and closed inside 1 implied move on 78% of days; slot-shuffled markets (same minutes, random days, 50 runs)
  reached them on 77% / 58% / 42% and closed inside on 67%. So VXN does overstate the move (true, as the source said),
  but the days that DO reach the band keep going - the fade sells exactly the trend days.
- Luck: shuffle family-wise 1.0. No script (dead). Placement would have been easy (all limits known at the prior
  close, rest overnight; 15:55 flatten needs a timed order). Files: summary_i13.json, grid_*_i13.csv.
