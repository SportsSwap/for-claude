# Idea 17 - FOMC afternoon (press-conference reversal held one night + afternoon follow) - RESULTS (R7-T3, 2026-12-22)

**Fate: NEAR-MISS - fails p3 (lost money Aug 2024 - Dec 2025) and the declared luck test.** It is the most interesting
result in this group: over all 13 years the real FOMC days beat the best of all 28 versions run on random days
(p 0.015), but the declared test uses only 2021-2025 (p 0.32), and the last 17 months lost on very few trades.

Rules: DECLARATION.md (written before any data was read) and ../COMMON_DECLARATION.md. Tables: full.md. All versions:
all_versions.csv. Trades of the pick: trades_pick_MES.csv / trades_pick_MNQ.csv. Script: candidate.pine.

## The idea in plain words
On Fed days with a press conference, look at how far the market moved between 14:10 and 14:30 New York (just after
the 14:00 statement, as the press conference starts). If it moved at least 0.10%, bet AGAINST that move at 14:30, with
a stop beyond the 14:00-14:30 extreme plus half that range, and get out at 10:00 the next morning. The paper's reason:
the first rush of orders after the statement overshoots and comes back once that flow is done.

## Versions run (28 per market, MES and MNQ, pooled for the pick)
- Reversal family (18): measure to 14:30 / 14:50 / 15:00; out 16:00 / next 10:00 / next 16:00; no target or a full
  retrace target. Continuation family (2), afternoon-follow family (4), its mirror (4, report only).
- Positive real-cost Sharpe (pooled): 13 of 28 in p1, 11 in p2, 10 in p3, only 1 in all three periods.
- The reversal works only when measured to 14:30 (30 minutes). Measured to 14:50 or 15:00 it does not; the afternoon
  follow (scout design D6) lost in p1 in every version; its mirror lost in p2.

## p1 pick: reversal, measured 14:10 -> 14:30, out next day 10:00, no target
| period | trades MES / MNQ | Sharpe MES | Sharpe MNQ | pooled | $ MES | $ MNQ |
|---|---|---|---|---|---|---|
| p1 Dec 2012 - Sep 2021 | 26 / 32 | 0.80 | 0.57 | 0.70 | +1,405 | +1,400 |
| p2 Oct 2021 - Jul 2024 | 16 / 17 | 0.95 | 1.19 | 1.12 | +2,084 | +4,152 |
| p3 Aug 2024 - Dec 2025 | 4 / 5 | -0.47 | -0.51 | -0.55 | -268 | -779 |
Holding the index for comparison (Sharpe p1/p2/p3): MES 0.85 / 0.59 / 0.96, MNQ 1.10 / 0.53 / 0.96.

- Costs hardly matter (the average trade is large): 2x cost pooled 0.66 / 1.10 / -0.56; bad fills (+2 ticks a side)
  0.65 / 1.10 / -0.57; +4 ticks 0.59 / 1.08 / -0.58; 0.02% 0.71 / 1.11 / -0.57; NNQ cost (MNQ) 0.53 / 1.18 / -0.52.
- Dollars on 1 contract, real cost, Dec 2012 - Dec 2025: **MNQ about $365 a year** (54 trades, average **$88 a trade**,
  44% winners, worst month -$478, worst drop -$1,429, longest losing streak 7, without the best 1% of trades $3,357
  of $4,773). **MES about $246 a year** (46 trades, average $70, worst drop -$753, streak 5). 1 NNQ: about $36 a year.
- Buys vs sells: MNQ buys +$3,030 (22) / sells +$1,742 (32); MES buys +$875 / sells +$2,347. Both sides made money.
- Per year (MNQ $): 2013 +74, 2014 -106, 2015 +68, 2016 +144, 2017 -49, 2018 +296, 2019 +252, 2020 +949, 2021 +284,
  2022 +1,427, 2023 +2,742, **2024 -1,208, 2025 -100**. Most of the money came from 2020-2023.
- Hold time: about 19.5 hours (14:30 to 10:00 next day), one night. 4-8 trades a year.

## Luck tests
- Placebo dates (the same rules at the same clock times on 1,000 sets of random non-event days, same count per year,
  all 28 versions each time): declared statistic (p2+p3 Sharpe) single p 0.014, **family-wise p 0.32** (fails; needs
  0.05). Whole 2013-2025: **family-wise p 0.015** (the real days beat the best placebo version 98.5% of the time).
- Natural placebo (the paper's own): the same rule on the 2013-2018 meetings WITHOUT a press conference: pooled Sharpe
  0.24, average +0.08% a trade (vs +0.44% on press-conference days) - weaker, as the paper predicts.
- t-test on net % per trade (100 trades, both markets): t 3.03, p 0.003; Bonferroni over this idea's 56 versions
  p 0.17; over all 304 R7-T3 rows p 0.94. Deflated Sharpe ~0 (286,807 trials in TRIALS.csv).
- Trade-order reshuffle (10,000): MNQ real worst drop $1,429, typical $1,281, 95% range up to $2,102.
- Random walk: the same code on random minutes shows no edge (random_walk_summary.csv: mean Sharpe -0.03).
- Touch-only target variant (for the retrace-target twin): identical to traded-through.

## Why it fails
p3 Sharpe -0.55 (< 0.5) and negative; only 9 trades in p3 (< 30 even pooled); family-wise placebo p 0.32 (> 0.05).
It is not better than holding the index risk-adjusted. Published 2019 (data partly after publication).

## Can the user place it from Sydney?
Entry at 14:30 New York = 06:30 Sydney (Nov-Mar) or 04:30 (Apr-Oct), 8 nights a year: set an alarm or automate it
(TradingView alert to the broker). The stop is a resting order. The 10:00 NY exit (02:00 / 00:00 Sydney) needs a timed
close or alert; the "next day 16:00" exit (07:00-08:00 Sydney, by hand in summer) was a bit weaker (0.61 / 1.07 / -0.61).
