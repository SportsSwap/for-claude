# Round 7: family-wise test over ALL round-5 day-trading picks (declared 2026-12-05, after round 6, before running)

Why: round 6's four candidates were chosen because they held up in periods 2-3, out of 48 day-trading picks
(12 indicators x 5m/15m x NQ/ES), and then tested on the same periods. A Bonferroni over 4 does not pay for that.

Test: all 48 round-5 day-trading picks, each frozen as picked on period 1. For each of 1,000 slot shuffles of
periods 2+3 (as round 6, each chart shuffled with its own bars, same random day draws for NQ and ES where the
calendars match is NOT required), compute every pick's Sharpe and keep the MAXIMUM over the 48.
A pick's family-wise p = share of shuffles whose maximum is >= that pick's real Sharpe.
Survivor: family-wise p <= 0.05. This pays for choosing the best-looking pick among all 48.
Also reported at 0.02% costs (4x) and per trade.
