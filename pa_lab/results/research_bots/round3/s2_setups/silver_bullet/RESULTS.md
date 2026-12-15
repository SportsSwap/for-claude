# Idea 19 - ICT Silver Bullet, JadeCap version (R3-S2, 2026-12-15) - DEAD at the first screen

Rules and grid: DECLARATION.md. Shared rules: ../COMMON_RULES.md. Numbers: report.json, grid_*.parquet, pick_trades.csv.

## In plain words
After real MNQ costs the Silver Bullet does not make money. Of 28,800 versions only 2.7% made money in 2013-2021 and
0.2% in all three periods. The best robust version scored Sharpe 0.27 in 2013-2021, below the 0.3 screen, so the idea
is dead (no rescue filters). The "liquidity grab first" rule does help a little, as the 25,000-version study said, but
it turns a loss into a smaller loss, not into a profit. **Do not trade it.**

## What was run
28,800 versions on Nasdaq (MNQ costs) and S&P (MES costs): 1m/3m/5m bars; sweep needed: none / prior-day RTH
high-low / overnight high-low / London 02:00-05:00 high-low / any of Asia-London-prior day; minimum gap 0 or 0.02%;
limit at the gap's near edge or its middle; window 10:00-11:00 or 14:00-15:00 New York; targets 1/1.5/2/3/4R/none;
stop beyond candle 1, beyond the low/high since midnight (the sweep extreme), or 1/1.5/2 ATR; break-even; trailing;
time stop 60 min or none; flat by 16:00. Limit orders fill only if price trades through.

## With vs without the sweep (the key question)
Matched version by version (same everything else), requiring a sweep raised the 2013-2021 Sharpe in 66-80% of cases
(average +0.13 to +0.22), but out of sample (Oct 2021 - Nov 2026) the average was -0.26 to -0.48 with a sweep vs -0.33
without. So: a small, unstable help in 2013-2021, nothing reliable after. The 10:00 window beat 14:00 (-1.01 vs -1.58).

## The pick (best robust score, 2013-Sep 2021) - reported for completeness, it failed the screen
5m bars, overnight-range sweep, min gap 0.02%, limit at the middle of the gap, 10:00-11:00; stop 2 ATR; target 3R;
break-even and trailing on; out after 60 minutes. About 55 trades a year.
Real MNQ cost Sharpe: p1 0.27, p2 0.60, p3 -0.55, p2+p3 0.14 (0.02% cost: p2+p3 -0.13). Dollars on 1 MNQ:
total +$286 over 14 years (p1 +$692, p2 +$1,159, p3 -$1,565); 2025 -$393, 2026 -$1,037; worst month -$658; worst drop
-$1,906; longest losing streak 9; without the best 1% of trades -$2,592; buys -$799, sells +$1,085.
Only 15 of 755 trades reached the 3R target (482 stopped, 258 timed out). t-test p = 0.59. S&P unchanged: -$0 / Sharpe
-0.14 over the span.

## What the exit grid says (average 2013-2021 Sharpe)
Stop beyond the sweep extreme was by far the best stop (-0.70 vs -1.35 at candle 1, -1.87 at 1 ATR) - matching the
outside study; bigger targets / no target better; trailing hurts; break-even no effect; 5m bars much better than 1m
(-0.74 vs -1.97): small bars die on costs.

## Can you place it?
Needs action 10:00-11:00 New York = 01:00-03:00 Sydney (asleep): needs automation. Moot - it failed.
