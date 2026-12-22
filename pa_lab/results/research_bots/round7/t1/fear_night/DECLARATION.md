# Idea 7 - High-fear overnight window (P-D8) - DECLARATION

Declared 2026-12-22 by R7-T1 before any data was read for it. Shared rules: ../COMMON_RULES.md.
Source: round7/scout_papers.md D8 (Bondarenko & Muravyev, "Market Return Around the Clock", 2020: the 23:30-03:30
ET window earns most of the E-mini's return, more when volatility is high). The lab's Bot A EU-open drift (every
night) died at cost; the VIX condition is the new part.
Who pays: an uncertainty-resolution premium when Europe opens; larger per night when fear is high.

## Rules (long only)
Condition at session t: VIX close of day t (known before 23:30) >= the p-th percentile of the VIX closes of the
252 sessions up to and including t, p {70, 85}. Version D: also the session t was down (C_t < O_t).
Window W1: buy at the price at 23:30 ET on the evening before the next session (Sunday for Monday), sell at the
price at 03:30 ET of the next session date. W2: buy 02:00, sell 04:00 (next session date).
Disaster stop: resting, 1.5 x the mean absolute move (|exit price - entry price|) of the same window over the 20
nights before (all nights, signal or not).
Grid: p 2 x D 2 x W 2 = 8. Ordered: p, D; W categorical.
Main version: p 70, D off, W1.
Also reported: the same windows every night (no condition) and the 2x-cost run (Dukascopy overnight spreads).

## Gate
Not possible on daily data (needs overnight prices); Dukascopy p1 is the kill test (stated).
Hold: 2-4 hours (the user is awake: 23:30-03:30 ET = 15:30-19:30 Sydney in Nov-Mar).
