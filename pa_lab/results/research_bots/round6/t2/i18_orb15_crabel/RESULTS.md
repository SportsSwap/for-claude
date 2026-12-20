# Idea 18 - 15-minute ORB with filters, and Crabel stretch (results 2026-12-20, data to 31 Dec 2025)

## (a) 15-minute opening range, 5-minute close confirm (144 versions)
47 positive in p1, 41 reach 0.3, 66 positive over 2013-2025, 30 positive in all three periods.
**Pick (only after NR4 days, 1-hour EMA50 trend filter, entries to 11:30, re-arm up to 3 trades, 2R target):**
Sharpe 0.68 / 0.95 / 0.19 at real MNQ cost; 0.55 at $1.50/side, 0.51 at 2x cost, 0.64 at the 0.02% stress.
**Dollars, 1 MNQ:** about $714 a year, positive every year from 2016 (2020 +$1,832, 2024 +$1,558, 2025 +$1,283);
2013 -$58, 2015 -$408. Worst month -$1,057, worst drop -$2,182, losing streak 8; without the best 1% still +$4,632.
Buys +$3,353, sells +$5,953. MES: -0.06 / 0.61 / 0.35, about $163 a year.
By period: p1 +$4,104, p2 +$4,515, p3 (Aug 2024-Dec 2025) only +$688 - the edge was thin in the last 17 months.
**Filters:** the NR4 filter beat 2,000 random day filters with the same hit rate (p 0.008; circular shift 0.008),
but the days it removed LOST in p1 (-0.79) and MADE money in p2 (0.64) and p3 (0.76) - so the filter mostly fixes
2013-2021 and is not clearly useful after (CLAUDE.md item 6: a warning). The 1-hour trend filter removed trades that
were flat in p1 and positive later (same warning).
**Luck:** slot shuffle single p 0.004, family-wise over its 144 versions 0.028 (passes at the idea level), but 0.37
over all 714 R6-T2 versions (the declared test - FAIL). t-test with allowance 1.0, deflated Sharpe 0.00.
**Fate:** NEAR-MISS - failed p3 Sharpe 0.5 and the declared luck test. Best intraday near-miss of the group.
Script: candidate_orb15.pine. Hold: about 3.75 hours, flat by 15:55. Needs automation.

## (b) Crabel stretch breakout (18 versions)
11 positive in p1, 8 reach 0.3, 16 positive over 2013-2025. **Pick (stretch x1.0, NR4 days, out at the next
09:30 open):** Sharpe 0.59 / 0.80 / -0.24. About $860 a year on 1 MNQ but worst month -$2,200, worst drop -$5,653,
2025 -$1,996. MES 0.19 / 0.68 / -0.65 ($267 a year). The NR4 filter did not beat random filters (p 0.18) and the
days it removed made money in every period. Slot shuffle: single 0.012, idea 0.11, all R6-T2 0.74.
**Fate:** NEAR-MISS (failed p3 and luck). Script candidate_crabel.pine. Hold: hours to one night (63% overnight).
