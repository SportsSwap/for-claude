# Idea 5 - Two weak opening half-hours, buy the close (S-2, price-only version) - DECLARATION

Declared 2026-12-22 by R7-T1 before any data was read for it. Shared rules: ../COMMON_RULES.md.
Source: round7/scout_social.md card 2 (Quantpedia 2026, "weakening morning order flow"; its price-only benchmark
"two-day negative opening-30-minute return reversal").
Who pays: persistent selling pressure in the opening half hour (a flow proxy) that has not moved fair value;
the reversal is bought at the close. Version B (signed-volume OFI) is NOT run: Dukascopy has no real volume and
the lab has no QQQ/SPY minute volume (stated).

## Rules (long only, at the 16:00 close of session t)
M_s = (price at 10:00) / (09:30 open) - 1 for session s.
Trigger: M < 0 on each of the last n sessions (t included), n {1, 2, 3}.
Combination C: off / also IBS_t < 0.5.
Exit X: X1 next 08:25 price; X2 next 09:30 open; X3 next 16:00 close. No stop (card 1 default).
Grid: n 3 x C 2 x X 3 = 18. Ordered: n, C, X.
Main version: n 2, C off, X3.

## Gate
Not possible on daily data (needs 10:00 prices); Dukascopy p1 is the kill test (stated).
Hold: about 16-24 hours.
