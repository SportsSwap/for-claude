# Idea 15 - Threshold-rebalancing front-run (60/40 drift, any day of the month) - RESULTS (R7-T3, 2026-12-22)

**Fate: NEAR-MISS (weak) - passes the first screen on MES (p1 0.57) but loses in p3 on only 2 trades, and fails the
luck test badly (p 1.00).** The paper's underlying effect does show up in the lab window, but the trading rule picked
on p1 trades too rarely to use it.

Rules: DECLARATION.md and ../COMMON_DECLARATION.md. Tables: full.md. Gate: gate_all_versions.csv. All versions:
all_versions.csv. Trades: trades_pick_MES.csv / _MNQ.csv. Script: candidate.pine.

## The idea in plain words
Run four make-believe 60/40 funds (SPY stocks, IEF bonds) that rebalance when their stock share drifts 0.5 / 1 / 1.5 /
2% from 60%. When their average drift says "too few stocks" (bonds beat stocks lately), those funds must BUY stocks, so
buy at the close; when it says "too many", sell (or stay out, long-only version). Get out when the drift is mostly gone
or after N days.

## Steps
1. **Yahoo 1993-2012 gate: passed** - all 24 versions made money on SPY and on QQQ at 0.02% (main version SPY Sharpe
   0.41, QQQ 0.37).
2. **p1 screen (pick on MES, real cost):** pick = s 1%, N 3 days, long only: MES p1 0.57 (passes 0.3), but only 27 p1
   trades. Positive versions (24): MES 22 in p1, 24 in p2, 7 in p3, 5 in all three; MNQ 24 / 24 / 7 / 7.
   Note (from the definition, before data): the average drift can hardly pass about 1.25%, so the scout's 1.5% was
   replaced by s in {0.25, 0.5, 0.75, 1.0}%.

## Results of the pick (real cost)
| period | trades | Sharpe MES | Sharpe MNQ | $ MES | $ MNQ |
|---|---|---|---|---|---|
| p1 Dec 2012 - Sep 2021 | 27 | 0.57 | 0.84 | +3,585 | +6,068 |
| p2 Oct 2021 - Jul 2024 | 5 | 0.36 | 0.60 | +339 | +1,358 |
| p3 Aug 2024 - Dec 2025 | 2 | -1.01 | -1.15 | -2,098 | -3,451 |
- Costs do not matter (2x cost, bad fills, 0.02%, NNQ cost all within 0.02 Sharpe of the real-cost figures).
- Dollars on 1 contract: MES about $140 a year (34 trades, average $54, worst month -$1,556, worst drop -$2,122);
  MNQ about $304 a year (average $117, worst drop -$3,451). Without the best 1% of trades: MES $1,097, MNQ $2,870.
  Buys only. Hold 1-2 days (median MES 1 day, MNQ 2 days; max 6 days).
- 33 of the 34 trades came when VIX was above its 1-year median (big bond-vs-stock moves happen in stress).
- MNQ's own best p1 version (s 1%, N 3, both sides): 0.91 / 0.46 / -0.96 - same story.
- Other versions: s 0.5%, N 5, both sides was positive in all three periods on both markets (MES 0.17 / 0.59 / 0.68,
  MNQ 0.29 / 0.74 / 0.66) but below the 0.3 screen in p1 and not the pick; reported, not promoted.

## The paper's own claim (next-day return after a signal), as a check
Next-day S&P return signed the paper's way after |drift| >= 0.5%: +0.06% (p1, 822 days), +0.11% (p2), +0.12% (p3);
Nasdaq +0.07 / +0.20 / +0.16%. After |drift| >= 1%: +0.80% (p1, 87 days), +0.14% (p2, 19 days), -0.53% (p3, 9 days).
So the small-drift effect is visible in every period, the big-drift effect (the pick's trigger) faded.

## Luck tests
- Day-shift placebo (the signal moved 20-60 trading days, 1,000 draws, all 24 versions): the pick's p2+p3 Sharpe was
  negative (-0.42): **family-wise p 1.00**; whole-period p 0.79.
- t-test (68 trades both markets): Bonferroni over 48 versions p 0.19. Deflated Sharpe 0.18.
- Trade-order reshuffle: MES real worst drop $2,122, 95% range up to $2,522.
- Random walk: no edge (mean Sharpe +0.01 over 144 runs).
- Sign-flip: reversing the side turns every period's result negative (it is the same trades backwards; reported only
  because it was declared).

## Why it fails
p3 Sharpe -1.01 and only 2 trades (too few in p2 and p3 to judge), luck p 1.00, worse than holding the index.

## Can the user place it from Sydney?
Yes, at the US close (08:00 Sydney Nov-Mar by hand; 06:00 Apr-Sep needs automation), 2-3 times a year.
