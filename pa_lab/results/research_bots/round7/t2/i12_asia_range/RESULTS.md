# Idea 12 - Asian 3-hour range breakout, resting OCO stops, flat at the NY close (S-4) - RESULTS (R7-T2, 2026-12-22)
Data: Dukascopy minutes, 18:00 New York the evening before to 16:00, Dec 2012 - 31 Dec 2025. Declaration unchanged.
Costs: MNQ $0.62/side + 1 tick/side. Note: Dukascopy's overnight quotes are patchy in some years - the Tokyo window has
>= 80% of its minutes on 72% of days, the whole-Asia window 72%, pre-London 96% (other days trade nothing; 2016-2017
have almost no usable Tokyo windows).

## Verdict: DEAD (first screen: pick p1 Sharpe 0.12 < 0.3)
- 108 versions: 5 positive in p1, 0 with p1 >= 0.3, 8 positive over 2013-2025, 3 positive in all periods. Average p1
  Sharpe by window: Tokyo -0.45, whole Asia -0.41, pre-London -0.97.
- Pick i12:tokyo,touch,a10,2R,16:00 (20:05-23:04 range, stop orders at its edges, stop 1 x ATR14, 2R target, out 16:00):
  Sharpe 0.12 / 0.22 / 0.73; 2x -0.10 / 0.12 / 0.64; bad fills -0.08 / 0.13 / 0.65. 2,535 trades, $531 a year but
  avg only $2.74 a trade (2x $0.50, bad $0.75, NNQ $0.05), worst month -$4,299, worst drop -$23,259 (!), without the
  best 1%: -$24,017. Buys +$14,191, sells -$7,241 (it mostly caught the long-term up drift). Hold ~13 hours.
- S&P 500: 0.11 / -0.33 / -0.56, -$578 a year; 0 of 108 positive overall on ES.
- Luck: shuffle family-wise (idea) 0.57, all 0.98.
- As the TSB gold test suggested might happen, it does not carry to the Nasdaq: the quiet Asian range is not a level the
  New York session respects.
Placement (if it had worked): the best-placed card - OCO set ~23:05 NY = 15:05 Sydney (summer), exit 16:00 NY = 08:00
Sydney. No script (dead). Files: summary_i12.json, grid_*_i12.csv.
