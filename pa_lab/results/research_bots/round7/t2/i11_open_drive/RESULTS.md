# Idea 11 - Opening drive after an unusually big first 5 minutes (P-D3) - RESULTS (R7-T2, 2026-12-22)
Data: Dukascopy Nasdaq-100 / S&P 500 minutes, Dec 2012 - 31 Dec 2025 only. Declaration: DECLARATION.md (unchanged).
Costs: MNQ $0.62/side + 1 tick/side (1.12 pts a round trip). Sharpe p1 (Dec 2012-Sep 2021, pick) / p2 / p3 (to Dec 2025).

## Verdict: PASSED the lab bar - but thin and FRAGILE (best idea of this group)
It meets CLAUDE.md item 8 (Sharpe >= 0.5 in p2 and p3, positive at 0.02% and at 2x cost, slot-shuffle family-wise p
<= 0.05) and confirms on 2 of 3 confirmation markets. It FAILS: the S&P 500 (MES loses), the t-test with a Bonferroni
allowance for all 245 R7-T2 versions (p 0.12; 0.006 for this idea's 12), the deflated Sharpe (0.28 counting the
~287,000 lab trials), and on its own it does not beat simply holding MNQ on Sharpe over 2013-2025 (0.85 vs 0.97 -
but it is uncorrelated with holding, corr 0.01, and holding + this = Sharpe 1.06). The independent re-run by the lab
assistant is still to do. Script: candidate.pine ("PASSED lab tests, fragile").

## The rule (pick, chosen on p1 only by the neighbour-averaged score)
m5 = price at 09:35 - the 09:30 open. If |m5| >= 1.5 x its average of the previous 20 days, at 09:35 buy (up) or sell
short (down). Stop 0.10 x ATR(14) of the 09:30-16:00 days from the entry, target 3x the stop distance (filled only if
traded through), else out 16:00. Pick: Z 1.5, stop "atr", target 3R.

## Versions (12 declared): 11 of 12 positive in p1, 8 of 12 with p1 >= 0.3, 12 of 12 positive over 2013-2025,
7 of 12 positive in all three periods. The ATR stop beat the range stop in every pairing.

## Results on 1 MNQ (pick)
| | p1 | p2 | p3 | all |
|---|---|---|---|---|
| Sharpe, real cost | 0.68 | 0.70 | 2.10 | 0.85 |
| Sharpe, 2x cost | 0.13 | 0.54 | 1.99 | 0.47 |
| Sharpe, bad fills (+2 ticks a side) | 0.27 | 0.57 | 2.02 | 0.56 |
| Sharpe, 0.02% cost | 0.68 | 0.44 | 1.78 | 0.75 |
| Sharpe, no cost | 1.21 | 0.86 | 2.21 | 1.23 |
| avg $ a trade | 3.57 | 8.49 | 38.08 | 8.59 |
- 753 trades (~58 a year), 34% winners (494 stopped, 256 at target, 3 at 16:00). Hold: 23 minutes on average, median 10.
- $495 a year on 1 MNQ (2013-2025). Per year: 2013 +57, 2014 +158, 2015 +117, 2016 -109, 2017 +24, 2018 +166,
  2019 +960, 2020 +249, 2021 +20, 2022 +882, 2023 +172, 2024 +2,595, 2025 +1,178.
- Worst month -$351, worst drop -$979 (reshuffled order: median $977, 95% $1,534), longest losing streak 11.
- Without the best 1% of trades: +$4,259 (of $6,469). Buys +$3,249 (394), sells +$3,220 (359) - both sides work.
- Average $ a trade: no cost $10.83, real $8.59, 2x cost $6.35, bad fills $6.93, NNQ (E-nano, 2.25 pts, $0.20/pt) $0.63
  (~$36 a year: the nano's bigger tick eats it).
- S&P 500 (1 MES, unchanged): Sharpe -0.49 / -0.49 / 1.53, about -$12 a year: does NOT work on MES.

## Luck tests
- t-test on R per trade: t 3.51; Bonferroni over this idea's 12 versions p 0.006; over all 245 R7-T2 versions p 0.12.
- Slot shuffle (330 shuffled markets, NQ-only shuffle part): p single 0.003; family-wise over this idea 0.003; over ALL
  245 R7-T2 versions 0.018 -> PASSES (<= 0.05).
- Trade-order Monte Carlo (10,000): worst drop range above. Deflated Sharpe 0.28 (fails; counts every lab trial).
- Random-walk run of the simulator: no edge (tests/test_r7_t2_sims.py).
- Confirmation markets (unchanged, 0.02% a round trip, to Dec 2025): DAX +2.2% (Sharpe 0.08, barely), Nikkei +10.5%
  (0.49), Russell -3.2% (-0.16) -> CONFIRMS 2 of 3. Before costs all three were positive (0.64 / 1.00 / 0.25).

## What the filter removes
The same rule on days whose first 5 minutes were NOT big (z < 1.5): Sharpe -0.41 / 0.19 / 0.63 (2,365 trades, avg $0.60):
the size filter removes losers in p1, but those days were mildly positive after 2021.

## Warnings (read before using)
1. One-minute timing: entering at 09:36 instead of 09:35 gave Sharpe -0.00 / 0.24 / 1.52 (~$216 a year). In p1, 1.67 of
   the 2.91 points gained per trade came from the very first minute after entry (09:35-09:36). That first-minute
   continuation may be real opening momentum or a quirk of the CFD price feed; only real futures data can tell, and
   the lab has none before 2026. Your TradingView test on MNQ1! 1-minute (2026) is the right check.
2. Small edge per trade in 2013-2021 ($3.57) - real slippage at 09:35 matters a lot (2x cost: p1 Sharpe 0.13).
3. Most dollars come from 2019, 2022, 2024, 2025 (bigger prices = bigger points).
4. Tight stop: 0.1 x ATR is ~10 points in p1, ~35 points in 2024-25.

## How the user places it from Sydney
Needs automation: the order goes in at 09:35:00 New York = 01:35 Sydney (Nov-Mar) / 23:35 Sydney (Apr-Oct). Even when
awake (Apr-Oct) a hand order is too slow (warning 1). Use a TradingView alert on the 1-minute bar close to a broker
bridge; the stop and target then rest as a bracket; the 16:00 exit needs a timed close (or the bridge's flatten).
Data hole (Feb-May 2013): flat every day, no trade spans it.
Files: summary_i11.json, grid_NQ_i11.csv, grid_ES_i11.csv, candidate.pine.
