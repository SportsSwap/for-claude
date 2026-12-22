# Idea 10 - Time-of-day expansion bar (C-D8) - RESULTS (R7-T2, 2026-12-22)
Data: Dukascopy minutes Dec 2012 - 31 Dec 2025 only. Declaration unchanged. Costs: MNQ $0.62/side + 1 tick/side.

## Verdict: DEAD (first screen: pick p1 Sharpe 0.16 < 0.3)
- 16 versions: 5 positive in p1, 0 with p1 >= 0.3, 10 positive over 2013-2025, 4 positive in all three periods.
- Pick i10:2.5,close,none,30 (30-minute bar >= 2.5 x its 40-day slot median, closes in its outer quarter, stop at the
  bar's far end, out 16:00): Sharpe 0.16 / 0.38 / 0.70 (2x 0.00 / 0.34 / 0.66; bad fills 0.02 / 0.34 / 0.66).
  548 trades (~42 a year), $504 a year, avg $12.03 a trade (p1 only $2.45; 2x $9.79, bad $10.03, NNQ $0.98),
  worst month -$1,236, worst drop -$3,438, streak 9. Without the best 1%: -$470 (a few big days make all of it).
  Buys +$431, sells +$6,160 (it is mostly a short-side, 2022 / 2025 effect). Hold ~3 hours.
- The SMA50 trend option hurt in every pairing (e.g. 2.0/close/30m: 0.05 -> -0.43). 2R targets did not help.
- Report line, opening bar included: -0.14 / 0.47 / 0.82 - the time-of-day normalising did matter (opening bar worse).
- S&P 500: -0.12 / 0.24 / 0.01, about $25 a year.
- Luck: shuffle single p 0.09, family-wise (idea) 0.37, all R7-T2 0.93. t-test p 0.33 before allowance.
Placement: needs automation (entries 10:30-14:30 NY). No script (dead). Files: summary_i10.json, grid_*_i10.csv.
