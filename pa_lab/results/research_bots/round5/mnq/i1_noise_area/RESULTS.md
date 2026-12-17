# Idea 1 - Noise-area intraday momentum on MNQ (results 2026-12-17)

**What it is:** each day, bands around the open set by how far price usually wanders from the open by that time of
day (last 14-20 days). At :00 and :30 only: above the top band buy, below the bottom band sell; exit when price
falls back through the band or VWAP; flat at 16:00.

**Versions:** 18. None positive in p1 at real MNQ cost; 11 of 18 positive over 2013-2025. Before costs every
version earned Sharpe 0.9-1.5 - the direction call is real.

**Pick (band 1.5x, 20 days, stop judged at the checks), real MNQ cost:** Sharpe -0.07 (p1) / 1.31 (p2) / 1.13 (p3).
At the lab's 1.12-pt cost 0.70 overall; at the 0.02% stress 0.62. Source sizing (min(4x, 2%/vol)) 0.37 overall.

**Dollars, 1 MNQ:** about $1,070 a year, but almost all in 2018, 2021, 2022, 2024, 2025 (2025: +$4,428);
2013-2020 lost a little each year. Worst month -$1,233; worst drop -$2,285; longest losing streak 14; without the
best 1% of trades -$812 (fragile). Buys $6,550 / sells $7,218 (balanced). S&P 500 (MES): about $0 a year, no
version positive over 2013-2025.

**Luck tests:** slot-shuffle (1,000 shuffled markets, family-wise over 18 versions): p 0.001 at real cost and 0.004
before costs - PASS, the pattern is real. t-test p 0.14 (Bonferroni 1.0); deflated Sharpe 0.0003 - FAIL.

**Fate:** DEAD at the declared first screen (p1 Sharpe < 0.3 at real cost) and fails on the S&P. Why: a $4 round
trip was 0.07-0.15% of the index in 2013-2020 but only ~0.01-0.02% at today's prices, so the same edge now clears
costs. Best near-miss of the group; NEAR-MISS candidate.pine written. Note it trades during the New York session
(the user is asleep then) - it would need automation.
