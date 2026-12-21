# Data note (2026-12-21): Dukascopy minute data has a hole, 22 Feb - 22 May 2013

Found by tester R6-T3. Both USATECHIDXUSD and USA500IDXUSD minute files have no data from about 22 Feb to
22 May 2013. A simulator that holds a position over the hole books one fake trade from the last price before
it to the first price after it (Nasdaq rose about 260-290 points in those 3 months).

Checked (pick trade lists):
- Round 3 S1 pullbacks (Hoffman IRB, Chew 50 EMA): no trade spans the hole - clean.
- Round 3 daily dips: IBS has one such trade (+258 pts = 2.0% of its p1 points), dip + VIX stretch one
  (+287 pts = 5.7% of p1 points); also dip ensemble, Double 7s, RSI-25 (round 3, not on the testing page).
- Round 6: stretch-limit (+287, 5.9% of p1 NQ points), noise-band washout (+258, 4.6%), three-index vote (+258,
  3.3%), volume dip on MES (32.6% of its small p1 total). Others clean.
Effect: small for IBS and the vote, moderate for dip + VIX, stretch-limit and noise-band washout (p1 slightly
flattered); none of the verdicts would turn from fail to pass because of it (all already fail only the luck test
or more). Round 6 T3's simulator now closes positions at the last close before any gap longer than 5 days.
Future simulators must do the same (CLAUDE.md lab facts).
