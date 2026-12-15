# Idea 18 - Al Brooks High 2 / Low 2 (R3-S2, 2026-12-15) - FAILED (best near-miss of this group)

Rules and grid: DECLARATION.md. Shared rules: ../COMMON_RULES.md. Numbers: report.json, grid_*.parquet,
pick_trades.csv, shuffle/. Near-miss Pine script (for looking at only): candidate.pine.

## In plain words
Brooks' main claim holds up in one way: **second entries (H2/L2) were clearly better than first entries (H1/L1)** in
every period. But the best rule picked on 2013-2021 lost money in Oct 2021 - Jul 2024, made it back in 2024-2026,
and ends flat over the five out-of-sample years. It fails the S&P check and every luck test. **Do not trade it.**

## What was run
26,880 versions on Nasdaq (MNQ costs) and S&P (MES costs): 15m/30m/1h/2h bars, H1 vs H2, pullback must touch the 20 EMA
on/off, "close above EMA" on/off, strong signal bar on/off, targets 1/1.5/2/3/4R/none/prior swing high, stop at the
signal bar / second-leg low / 1, 1.5, 2 ATR, break-even, trailing, time stop 5/15 bars/none. A "leg" is counted
mechanically: a new 20-bar high starts the pullback; a bar that fails to exceed the prior bar's high is a down leg;
the next bar above the prior bar's high is High 1, the next after another down leg is High 2 (buy stop 1 tick above
the signal bar, next bar only).
Only 14% of versions made money in 2013-2021 at real MNQ cost (47% at the tiny 0.005% cost: the $2.24 round trip eats
most of the small 2013-2019 moves); 51% made money in p2 and 56% in p3; 4% in all three.
H1 vs H2 (average Sharpe over all versions): 2013-2021 -1.00 vs -0.35; Oct 2021-Nov 2026 -0.23 vs +0.25.

## The pick (best robust score on 2013-Sep 2021 only)
2-hour bars, H2/L2, pullback touched the 20 EMA, rising EMA, strong signal bar; stop beyond the second-leg low;
target 1R; break-even after 1R touched; no trailing, no time stop. About 24 trades a year, held ~2.5 hours (median).

| real MNQ cost | Sharpe | % sum | trades | win rate |
|---|---|---|---|---|
| p1 2013-Sep 2021 | 0.81 | +18.0% | 203 | 59% |
| p2 Oct 2021-Jul 2024 | **-0.70** | -6.9% | 68 | 47% |
| p3 Aug 2024-6 Nov 2026 | 1.04 | +6.7% | 71 | 61% |
| p2+p3 | **-0.01** | -0.2% | 139 | 54% |
At 0.02% cost: p2+p3 -0.13, whole span +15.8%. Touch-fill target variant: same. Buy-and-hold Nasdaq p2+p3: Sharpe 0.63.

Dollars, 1 MNQ contract: total +$4,745; p1 +$3,126, p2 **-$2,015**, p3 +$3,634. Per year: 2013 +$109, 2014 -$212,
2015 +$240, 2016 -$59, 2017 +$182, 2018 +$515, 2019 +$97, 2020 +$1,442, 2021 -$44, 2022 -$661, 2023 -$211,
2024 -$1,671, 2025 +$2,512, 2026 +$2,540. Worst month -$902; worst drop -$3,604 (reshuffled trade order: typical
-$1,831, 1-in-20 -$2,927, so the real drop was unusually bunched = a bad regime, 2022-2024); longest losing streak 5;
without the best 1% of trades +$2,276. Buys +$4,245 (215), sells +$500 (127) - mostly a long-side result.

Filters (rule 6): the EMA-touch filter removed 355 trades worth +$978 (avg -0.01R) and kept 341 worth +$4,848
(avg +0.09R); the strong-signal-bar filter removed 407 trades at avg -0.01R and kept avg +0.08R. Both filters do
remove the weaker trades (consistent with Brooks' teaching), but the edge left is too small to pass.

## Luck tests
t-test on R per trade: p = 0.13 before allowance (Bonferroni over 83,328 versions: 1.0); out-of-sample alone p = 0.49.
Deflated Sharpe ~0 (would need Sharpe ~3.5 to survive the search). Slot shuffle (family-wise over all 26,880 versions, 20 shuffles): p = 1.0
(out-of-sample Sharpe -0.01 vs shuffled best 0.89-1.8). S&P unchanged: p1 -0.27, p2 -0.02, p3 +0.47, whole span -$111 on 1 MES - no confirmation.
Confirmation markets not run (it failed before that step).

## Worth knowing (seen after the fact - NOT a pick, would need its own fresh test)
On 15m and 30m bars the best-robust versions had weak 2013-2021 results (Sharpe 0.38 / 0.36) but strong 2021-2026
results (1.31 / 0.84 in p2). That is the "cost no longer dominates once Nasdaq is at 20,000" effect the scout warned
about, and choosing it now would be picking on the test periods.

## What the exit grid says (average 2013-2021 Sharpe over all versions)
Bigger targets better (4R -0.47, none -0.44, 1R -0.83); the prior swing high as target worst (-1.24); 2 ATR stop best
(-0.54); break-even no effect; trailing hurts (-0.71 vs -0.65); no time stop best. Longer bars far better (2h -0.29,
15m -1.41). Note the pick itself uses a 1R target - its neighbours with bigger targets were weaker on 2h bars.

## Can you place it?
The order is a buy/sell stop placed at a 2-hour bar close and valid for the next 2 hours; signals come round the
clock, so it needs automation (or the TradingView alert + broker bracket). Moot - it failed.
