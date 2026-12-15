# Idea 17 - TTM Squeeze swing (R3-S2, 2026-12-15) - FAILED (lost money after 2021)

Rules and grid: DECLARATION.md (written before any data). Shared rules: ../COMMON_RULES.md. Numbers: report.json,
grid_USATECHIDXUSD.parquet (every version), pick_trades.csv, shuffle/ (luck test).

## In plain words
The squeeze "fire" looked good in 2013-2021, but the same rule lost money from Oct 2021 to Nov 2026. It does not
beat simply holding the Nasdaq and fails every luck test. **Do not trade it.**

## What was run
27,648 versions on the Nasdaq (MNQ costs) and the same 27,648 on the S&P (MES costs): 30m/1h/2h/4h bars, squeeze
length 1/3/6 bars, "momentum rising" on/off, daily-momentum agreement on/off, and the exit grid you asked for
(targets 1/1.5/2/3/4R/none, stop at the squeeze range or 1/1.5/2 ATR, break-even on/off, trailing on/off,
time stop 5/15 bars/none, Carter's "2 fading bars" exit on/off).
Only 42% of versions made money in 2013-2021 at real MNQ cost (65% at the tiny 0.005% cost). 8.7% made money in all
three periods.

## The pick (best robust score on 2013-Sep 2021 only)
2-hour bars, squeeze on for at least 3 bars, momentum rising, daily momentum agrees; entry at the fire bar's close;
stop 1.5 ATR; target 3R; no break-even, no trailing, no time stop, no fade exit. About 22 trades a year.

| real MNQ cost | Sharpe | % sum | trades | win rate |
|---|---|---|---|---|
| p1 2013-Sep 2021 | 0.71 | +34.6% | 179 | 30% |
| p2 Oct 2021-Jul 2024 | **-0.19** | -3.7% | 69 | 26% |
| p3 Aug 2024-6 Nov 2026 | **-0.55** | -7.9% | 54 | 20% |
| p2+p3 | **-0.34** | -11.7% | 123 | 24% |
At 0.02% cost: p2+p3 Sharpe -0.39. Touch-fill targets: same numbers (targets were not on the edge).
Buy-and-hold Nasdaq in p2+p3: Sharpe 0.63 - holding beats it by a wide margin.

Dollars, 1 MNQ contract: total +$2,019 over 14 years, but p1 +$4,859, p2 +$669 (dollar gains on bigger later prices
hide a -3.7% loss), p3 **-$3,509**. Per year: 2013 -$121, 2014 -$180, 2015 +$192, 2016 +$520, 2017 +$461,
2018 +$945, 2019 -$492, 2020 +$4,542, 2021 -$1,582, 2022 -$896, 2023 -$2,546, 2024 +$2,842, 2025 -$488,
2026 -$1,178. Worst month -$1,280; worst drop -$5,737 (reshuffled trade order: typical -$5,424, 1-in-20 -$8,447);
longest losing streak 13 trades; **without the best 1% of trades: -$3,261** (it lives on 3 big trades, mostly 2020).
Buys +$608 (231 trades), sells +$1,411 (71).

Filters (rule 6): "momentum rising" removed 38 trades that were actually better (+$1,156, avg +0.21R) than the
kept ones; the daily-agreement filter removed 259 trades worth -$1,108 (kept +$977) - a small help, not luck-proof.

## Luck tests
t-test on R per trade: p = 0.58 before any allowance (Bonferroni over 83,328 versions: 1.0). Deflated Sharpe: 1% chance
the true Sharpe is above 0 (it would need about 1.4 to survive picking from 27,648 versions). Slot-shuffle
(family-wise over all 27,648 versions, 20 shuffles): p = 1.0 - the pick's out-of-sample Sharpe (-0.34) is below every shuffle's best (0.78-1.5).
S&P unchanged: p1 Sharpe -0.04, p2 -0.16, p3 +0.74 (no confirmation). No version is near the pass bar, so the
confirmation markets were not run.

## What the exit grid says (average 2013-2021 Sharpe over all versions)
Wider is better: target none/4R/3R (-0.06/-0.07/-0.07) beat 1R (-0.21); 2 ATR stop best (-0.05), 1 ATR worst (-0.16);
break-even makes no difference; trailing hurts (-0.14 vs -0.09); time stops hurt (5 bars -0.17); Carter's fade exit
makes no difference. 2h bars were the least bad (+0.11), 30m clearly worst (-0.47).

## Can you place it?
Entries are at a 2-hour bar close (round the clock), so it needs automation or alerts; the bracket (stop + target)
could be left overnight. Moot - it failed.
