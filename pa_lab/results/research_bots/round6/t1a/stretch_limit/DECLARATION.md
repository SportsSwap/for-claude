# Idea 3 (SHORTLIST 3): VIX-stretch dip with a deeper limit entry

Declared 2026-12-20 by R6-T1a BEFORE any data was read for it. Shared rules: ../COMMON_RULES.md.
Sources: scout_combos C1, scout_social S4 (Alvarez 2021 limit entries).

Question: does waiting for a deeper flush on the user's favourite signal (round-3 "Dip buy + VIX stretch") buy
cheaper from the last forced sellers, or does it just miss the V-shaped bounces?

## Setup (16:00 close of day i) = the round-3 favourite signal with stretch s
Ensemble m >= 1 (IBS < 0.2, or lowest close of 7 days, or 3-day lower highs+lows / 4 of 5 down closes below SMA5,
or RSI(4) < 25; round-3 d1ideas.ensemble_count) AND implied vol close(i-1) >= (1 + s) x SMA10 of its closes to i-1.
## Entry E
E0 (control) buy 1 at the close; E1 no close buy, a buy limit at close - f x ATR14 valid to the next 16:00 close
(re-placed from a new setup close); E2 buy 1 at the close AND a second buy limit at close - f x ATR14 (max 2 units;
the limit is valid one session only).
## Exit (all units together)
ma5 = first close above SMA5; pdh = first close above the prior day's high; pdhL = pdh plus a resting sell limit at
the prior day's high from the session after entry (fills only if traded through; placeable before bed).
Time cap 7 closes after the first entry/fill. Stop: first entry price - k x ATR14 (resting).
## Versions (126)
E {1, 2} x s {0.03, 0.05, 0.08} x f {0.25, 0.5, 0.75} x exit {ma5, pdh, pdhL} x k {6, 3} = 108;
controls E0 x s x exit x k = 18. Ordered: s, f, k. Categorical: E, exit. Judged pooled NQ+ES.
## Main version (gate): E1, s = 0.05, f = 0.5, ma5, k = 6.
## Extra reports: limit fill rate; filled vs unfilled setups (what the unfilled ones earned bought at the close);
what E2's second unit adds alone; the E0 control at the same settings.
