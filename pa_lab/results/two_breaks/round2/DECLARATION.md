# 2 Breaks 1 Tap, round 2: the things the video left out (declared 2026-12-14, before running; local only, not pushed)

The user asked for thousands more versions of what the video does not say exactly. The first run's results (picks,
version counts) have been seen, so this is a second search; it is judged with a stricter bar (below).

Varied (all combinations):
- swing size N: 2, 3, 5 bars each side
- the zone ("area that caused the break"): last opposite candle, full range | that candle's body only | the bottom
  half of the leg that broke the high
- what counts as the tap: price touches the zone's top edge | price reaches the zone's middle
- what cancels the setup: a CLOSE beyond the zone | any WICK beyond the zone
- stop: under the zone (or tap) | under the tap only; buffer 0, 0.1 or 0.3 x ATR(14)
- target: 1, 1.5, 2, 3, 4 x the risk
- drop a setup after 50 | 200 bars
- direction: none | 4h fair value gap | 4h close vs 50 EMA
- hours: all | 03:00-12:00 New York
- break-even at +1R: off | on
= 3x3x2x2x2x3x5x2x3x2x2 = 25,920 versions per chart.
Charts: 5m, 15m, 30m, 1h; markets NQ (MNQ) and ES (MES): 8 charts, 207,360 runs.

Costs = REAL micro-futures costs per round trip: MNQ 1.12 index points ($1.24 commission + 1 tick slippage each
side), MES 0.75 points. Results in R and in dollars for 1 contract (MNQ $2/point, MES $5/point). Out at 16:55 NY.

Picking: best robust score (own p1 dollar-Sharpe averaged with its grid neighbours) on p1 = 2013 - Sep 2021 only, per
chart, with at least 100 trades in p1. Judged on p2 (Oct 2021 - Jul 2024) and p3 (Aug 2024 - 6 Nov 2026).
Holds up: Sharpe >= 0.5 and positive in p2 and p3, at least 60 trades in p2+p3, AND the deflated Sharpe ratio
(Bailey & Lopez de Prado), allowing for all 207,360 + 6,912 (round 1) versions tried, >= 0.95 on p2+p3.
Also reported: share of versions positive in p2 and p3 per chart; results without the best 1% of trades; buys vs sells.
Data: the days downloaded so far (~94% Nasdaq, ~80% S&P); preliminary.
