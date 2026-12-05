# Round 6: a better shuffle for day trading (declared 2026-12-05, after round 5 stage (b), before running this)

Why: rounds 1-5 shuffled day-trading bars INSIDE each day. That keeps every day's net move and its set of bars,
which is exactly what an intraday trend-follower feeds on: in round 5 stage (b) the 15-minute picks scored nearly
as well on shuffled days as on real ones (e.g. Supertrend NQ 15m: 1.38 real, 1.28 shuffled mean), while on fully
random prices they scored about 0. So that shuffle cannot tell an edge from "trending days happen".

Test: the four round-5 day-trading candidates that held up and beat buy-and-hold (I2 Supertrend NQ 15m, I4 DMI
NQ 15m, I8 Ichimoku NQ 15m, I8 Ichimoku ES 15m), rules frozen as picked on period 1. Periods 2+3 only.
SLOT SHUFFLE: each day's bar at a given time of day (09:30, 09:45, ...) is replaced by the bar from the same time
of day on a randomly chosen day (with replacement) of periods 2+3; the first bar of each day keeps its own
overnight gap. This keeps the time-of-day volatility pattern and the bar size distribution but breaks the order
of moves inside a day (so it breaks trending days). 5,000 shuffles; p = share with a Sharpe >= the real one.
Survivor: p <= 0.05 / 4 = 0.0125.
Also reported, for scale: the same rule on the slot-shuffled period 1 (2013-05 .. 2021-09).
