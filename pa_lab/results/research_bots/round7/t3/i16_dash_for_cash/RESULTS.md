# Idea 16 - Dash-for-cash turn of the month, moved with the settlement rule - RESULTS (R7-T3, 2026-12-22)

**Fate: NEAR-MISS - strong 2013-2024, but lost money in p3 (Aug 2024 - Dec 2025, only 11 trades) and fails the
declared luck test; not better than simply holding the index.** The "does it move with the settlement rule" check
did not come out clearly: in the newest era (T+1, from June 2024) both calendars lost.

Rules: DECLARATION.md (incl. the same-day addendum) and ../COMMON_DECLARATION.md. Tables: full.md. Gate:
gate_all_versions.csv. All versions: all_versions.csv. Trades: trades_pick_MES.csv / _MNQ.csv. Script: candidate.pine.

## The idea in plain words
Funds sell stocks to raise cash for the end of the month on the last day that still settles in time (3 trading days
before month-end until Sep 2017, 2 until May 2024, 1 since). If the market fell over the 5 days before that "dash day",
buy at the close the day before it, and sell at the close of the 3rd trading day of the new month.

## Steps
1. **Yahoo 1993-2012 gate: passed.** All 4 settlement-adjusted close-entry versions made money on SPY at 0.02% (main
   version Sharpe 0.77) and on QQQ (0.31).
2. **p1 screen** (pooled MES + MNQ, real cost): pick = falling window (theta 0), buy the close of D-1, sell at T+3,
   settlement-adjusted: pooled p1 Sharpe 0.78 (passes the 0.3 screen). Positive versions (16, incl. the 8 fixed-T-3
   placebo-calendar rows): 15 in p1, 16 in p2, 3 in p3, 3 in all three.
3. Note: a coding slip first skipped the first year for the theta-0 versions (they need no history); fixed and re-run
   (both runs are in TRIALS.csv); the pick did not change.

## Results of the pick (real cost)
| period | trades MES / MNQ | Sharpe MES | Sharpe MNQ | pooled | $ MES | $ MNQ |
|---|---|---|---|---|---|---|
| p1 Dec 2012 - Sep 2021 | 40 / 34 | 0.79 | 0.70 | 0.78 | +4,394 | +4,156 |
| p2 Oct 2021 - Jul 2024 | 16 / 16 | 1.60 | 1.35 | 1.50 | +5,366 | +6,929 |
| p3 Aug 2024 - Dec 2025 | 6 / 5 | -1.15 | -1.15 | -1.19 | -729 | -743 |
Holding the index (Sharpe p1/p2/p3): MES 0.85 / 0.59 / 0.96, MNQ 1.10 / 0.53 / 0.96; whole period MES 0.80, MNQ 0.94
vs this rule's 0.83 / 0.71.

- Costs barely matter (average trade ~1%): 2x cost pooled 0.76 / 1.49 / -1.19; bad fills 0.76 / 1.49 / -1.19;
  0.02% 0.79 / 1.49 / -1.19; NNQ/NES cost 0.76 / 1.49 / -1.20.
- Dollars, 1 contract, real cost: **MES about $690 a year** (62 trades, average **$146 a trade**, worst month -$1,061,
  worst drop -$2,554, longest losing streak 3, without the best 1% $7,855 of $9,031). **MNQ about $791 a year** (55
  trades, average **$188**, worst month -$2,235, worst drop -$4,362). 1 NNQ: about $78 a year. Buys only.
- Per year (MES $): 2013 +372, 2014 -290, 2015 +940, 2016 +645, 2017 +222, 2018 +604, 2019 +1,732, 2020 +478,
  2021 -309, 2022 +3,084, 2023 +2,645, **2024 -1,081, 2025 -11**.
- Hold time: median 8 calendar days (about 5-6 trading days), longest 12.

## Does it move with the settlement rule? (the paper's built-in test)
| era | adjusted calendar (pick), MES | fixed T-3 (placebo), MES | adjusted, MNQ | fixed T-3, MNQ |
|---|---|---|---|---|
| Dec 2012-Aug 2017 (T+3, identical) | 18 tr, +$1,561, +0.96%/tr | same | 15 tr, +$1,458 | same |
| Sep 2017-May 2024 (T+2) | 35 tr, **+$8,562, +1.42%/tr** | 39 tr, +$6,372, +1.08% | 33 tr, **+$11,005** | 38 tr, +$8,627 |
| Jun 2024-Dec 2025 (T+1) | 9 tr, -$1,092 | 7 tr, -$514 | 7 tr, -$2,121 | 9 tr, +$214 |
In the T+2 era the adjusted calendar did better than the fixed one (supports the reason); in the T+1 era both lost and
the fixed one lost less (does not support it, on only 7-9 trades).

## Filter check (CLAUDE.md item 6): the months it skips
The same entry/exit in months where the 5-day window ROSE (skipped by the rule): MES p1 55 trades -$1,261, 2021-2025
28 trades -$1,340; MNQ p1 -$343, 2021-2025 -$2,304. The kept months made +$4,069 / +$4,637 (MES). So the "window fell"
condition removed losing months both in the pick period and after it.

## Luck tests
- Day-shift placebo (the whole month calendar moved 20-60 trading days, 1,000 draws, max over the 8 candidate
  versions): p2+p3 single p 0.037, **family-wise p 0.17** (fails); whole period family-wise p 0.084.
- t-test on net % per trade (117 trades): p < 0.001, Bonferroni over this idea's 32 versions p 0.0007 - but this is a
  buy-only rule in a rising market, which is why the day-shift placebo (other times of the month, same rules) is the
  real test, and it is not passed. Deflated Sharpe 0.52 (needs 0.95).
- Trade-order reshuffle: MES real worst drop $2,554, 95% range up to $2,685; MNQ $4,362 / $5,200.
- Random walk: no edge (mean Sharpe -0.21, never above 0.24 over 96 runs).

## Why it fails
p3 Sharpe -1.19 and negative (only 11 trades: under 30 per period, "too few to judge"); day-shift placebo p 0.17;
about the same Sharpe as holding the index. Published 2020 (most of the lab window after the working paper of 2015).

## Can the user place it from Sydney?
Yes, by hand Oct-Mar: two orders a month at the US close (08:00 Sydney): buy on the close s+1 days before month-end
when the 5-day change is down, sell at the close of the 3rd trading day of the new month; the stop rests. Apr-Sep the
close is 06:00 Sydney: automation or a trade-at-settlement order. The 12:00 ET entry version (needs automation) was
weaker.
