# Bot A idea 1: late-day momentum (declared 2026-12-14, before any data for it was read)

Source: Baltussen, Da, Lammers & Martens (JFE 2021): the return from the previous close to 30 minutes before the
close (r_ROD) predicts the last half hour; strongest for equity index futures; linked to short-gamma and leveraged-ETF
hedging, which must trade in the direction of the day's move near the close. Expect about 1/3 less after publication.
Note: the lab's round 1 found the FIRST-half-hour version (Gao et al. 2018) dead on Nasdaq; this is the paper's
rest-of-day signal, declared on its own, not a rescue of that rule.

## Rule (Nasdaq-100 CFD minutes, USATECHIDXUSD, New York time)
- Day used: regular session 09:30-16:00 has >= 370 of its 390 minutes, first minute within 5 minutes of 09:30, and
  the 15:59 bar exists (early-close days drop out). Prior close = close of the previous used day's 15:59 bar.
- At time T (close of the minute bar starting at T - 1 minute): r = price(T) / prior close - 1.
- sigma = standard deviation of the previous 20 used days' close-to-close returns (known before the day).
- If |r| >= g x sigma: buy at price(T) if r > 0, sell short if r < 0. Exit at the 16:00 price (close of the 15:59 bar).
  No stop, no target (so no touch/through fill question arises). One trade a day at most.

## Versions (6): T in {15:30 (paper), 15:00 (LETF hedging said to start in the last hour)} x g in {0 (paper), 0.5, 1.0}
Neighbours for the robust score: along g, and across T at the same g.

## Costs, periods, judging (CLAUDE.md + BRIEF.md)
- Real MNQ: 1.12 index points a round trip, $2 a point (1 contract). Also 0.005% and 0.02% of price.
- Pick on p1 (Dec 2012 - Sep 2021) only, by the robust score of the daily Sharpe at REAL MNQ cost.
  First screen: the pick's p1 Sharpe < 0.3 at real MNQ cost = dead (logged, no rescue filters).
- Survivor: full checklist (p2/p3, 0.02%, dollars per year/month, worst month, worst drop, losing streak, without
  the best 1% of trades, buys vs sells, t-test with Bonferroni over all trials, trade-order Monte Carlo, slot-shuffle
  family-wise, random-walk check, confirmation markets unchanged, vs holding MNQ).
- Pass bar: Sharpe >= 0.5 and profitable in p2 and p3 at real MNQ cost; profitable at 0.02%; slot-shuffle p <= 0.05
  counting all trials; profitable on >= 2 of 3 confirmation markets; beats holding MNQ risk-adjusted.
- Placeable: acts at 15:00/15:30 NY = 07:00/07:30 Sydney Nov-Mar, 05:00/05:30 Sydney Apr-Oct: needs automation for
  most of the year.
