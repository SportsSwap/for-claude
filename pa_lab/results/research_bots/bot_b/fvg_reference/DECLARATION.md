# Idea 6: the lab's Daily Fair Value Gap on 1993-2012 daily data (reference) - declared 2026-12-14

Not a new idea; one version, to learn whether the FVG's break-even 2013-21 or its good 2024-26 is the odd period.
Rule = tradingview/palab_daily_fvg_1h.pine on daily bars: bars a (3 days ago), c (yesterday): long if low_c > high_a,
gap >= 0.1 x ATR(14) as of 2 days ago, close_c > low_c -> buy-limit at low_c, stop high_a - 0.1 x ATR, target 3R;
short mirrored. The limit lives 4 days (the Pine's 96 hourly bars on a ~23-hour market); a filled trade is closed
at the close of the 4th day after placement if neither stop nor target is hit. The news-day filter is NOT applied
(no calendar before 2013). Shared daily fill rules (limit entries: target on the fill day only on a close through).
Versions: 1. Judged by the shared daily-screen rule (main = the only version). Minute stage not repeated (the lab
already did it: results/history_2013_2021 and the final test).
