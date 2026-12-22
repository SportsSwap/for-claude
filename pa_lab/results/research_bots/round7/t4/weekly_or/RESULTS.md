# Idea 24 - Weekly Opening Range, trend side - RESULTS (R7-T4, 2026-12-22)

**Status: DEAD at the first screen** (pick p1 Sharpe 0.05 < 0.3 on the Nasdaq). No script. Numbers: stage2_versions.csv,
GATE.md.

## Rule tested (16 declared versions; 8 trend-side candidates + 8 both-sides controls)
After Monday's close (first session of the week): if the 1/3/12-month trend score is up, a buy stop 0.1 x ATR above
Monday's high (down: a sell stop under Monday's low), resting Tuesday-Friday. Stop at Monday's midpoint (M1) or other
extreme (M2); target 1.0 / 1.5 / 2.0 x Monday's range or out at Friday's close.

## Steps
- Gate 1993-2012 (daily bars, 3-piece path): survived on the main version (^NDX +63% at 0.02%, Sharpe 0.26; ^GSPC 0.68),
  11/16 versions positive on ^NDX.
- Stage 2 on real minutes: trend-side versions positive p1 3/8, p2 3/8, p3 7/8 (Nasdaq). Pick M1 | 1.0 x range | TREND:
  Nasdaq 0.05 / -0.19 / 0.50; S&P -0.46 / -1.11 / -0.26. Dead.
- Money of the pick: MNQ 503 trades, +$3,697 in 13 years (about $283 a year, $7 a trade; bad fills $219 a year), hold
  0.7 sessions (most trades end the same or next day). MES -$473 a year. Longs made money on MNQ (+$6,075), shorts lost
  (-$2,378); on MES both lost.
- What the trend filter removes (counter-trend breaks in the both-sides control, M1 1.0 x range, 1 MNQ): p1 182 trades
  -$3,513 (avg -$19), p2+p3 109 trades -$2,507 (avg -$23) - the compass does remove losers, but what is left is still
  about zero after costs. Weekly levels behaved like the daily-level breakouts the lab already buried.
Luck (for the record): week-shift placebo of the direction: single p 0.13, family-wise 0.99.
