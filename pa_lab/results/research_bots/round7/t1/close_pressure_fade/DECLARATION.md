# Idea 3 - Closing-pressure overnight fade (C-D2) - DECLARATION

Declared 2026-12-22 by R7-T1 before any data was read for it. Shared rules: ../COMMON_RULES.md.
Source: round7/scout_designs.md D2 (Cheng & Madhavan 2009 LETF rebalancing; Bogousslavsky & Muravyev 2023).
Who pays: leveraged / inverse ETFs and index funds trade the close in the direction and size of the day's move;
the close is pushed past fair value and gives back overnight. Both sides; always out before the 08:30 data
(X1) or soon after the open.

## Rules (at the 16:00 close of session t)
R = C_t / C_t-1 - 1; L30 = C_t / (price at 15:30) - 1.
Signal: |R| >= z x sigma20, z in {1.0, 1.5, 2.0}; filter F: off / on (L30 has the same sign as R).
Trade: fade at the 16:00 close (buy if R < 0, sell if R > 0). Sides: both / long only.
Exit X (next session date): X1 08:25 price; X2 09:30 open; X3 10:00 price.
Stop: resting, entry -/+ 1.5 x ATR14.
Grid: z 3 x F 2 x X 3 x sides 2 = 36. Ordered: z, F, X; sides categorical. Shorts reported alone too.
Main version (gate): z 1.5, F off, X1, both.

## Gate (Yahoo 1993-2012)
F off only (L30 needs 15:30 prices); X1-X3 map to the next 09:30 open; stop on the next daily bar up to the
open only (gap through the stop at the open). 3 x 2 = 6 gate versions.

## Report extra
Per-year table split before/after 2018; overlap with idea 1 (share of long signals that are IBS < 0.2 days).
Hold: about 16-18 hours.
