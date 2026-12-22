# Idea 4 - Last-hour fade into the next session (P-D4) - DECLARATION

Declared 2026-12-22 by R7-T1 before any data was read for it. Shared rules: ../COMMON_RULES.md.
Source: round7/scout_papers.md D4 (CXO last-hour vs next day; Baltussen, Da & Soebhag 2025 end-of-day reversal;
Bogousslavsky & Muravyev 2023).
Who pays: end-of-day flows (MOC orders, LETF rebalancing, index funds) push price in the last hour; the push is
not information, so it reverts once the flow stops.

## Rules (at the 16:00 close of session t)
LH = C_t / (price at 15:00) - 1; sigma_LH = st. dev. of LH over the 60 sessions BEFORE t.
If LH <= -k x sigma_LH buy at the 16:00 close; if LH >= +k x sigma_LH sell (sides: both / long only). k {1.5, 2.0}.
Exit X (next session): X1 10:00 price; X2 12:00 price; X3 16:00 close.
Disaster stop: resting, 1.0 x ATR14 from the entry (overnight included; the open on a gap).
Grid: k 2 x X 3 x sides 2 = 12. Ordered: k, X; sides categorical.
Main version: k 1.5, X3, both.

## Gate
Not possible on daily data (needs the 15:00 price); Dukascopy p1 is the kill test (stated).

## Report extra
Overlap with IBS < 0.2 days (longs) / IBS > 0.8 (shorts) and the result on the non-IBS days alone.
Hold: about 18-24 hours.
