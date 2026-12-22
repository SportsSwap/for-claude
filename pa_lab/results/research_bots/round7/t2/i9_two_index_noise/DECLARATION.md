# Idea 9 - Two-index agreement noise area (C-D4) - DECLARATION
Written 2026-12-22 BEFORE any data was read. Shared rules: ../COMMON_DECLARATION.md.

Reason: the noise-area edge is paid by index hedgers / short-gamma dealers chasing moves away from the open; those
flows are index-wide, so they move NQ AND ES. A Nasdaq-only break is more often a single-stock story that partly
reverses. Requiring the S&P to break its own band keeps the days where the payer is present (same-moment check,
not a day filter).

## Rules (NQ traded; ES used as the confirmer; only days in both grids)
- Bands (round-5 engine): upper = max(open 09:30, prior close) x (1 + VM x sigma_k), lower = min(...) x (1 - VM x
  sigma_k); sigma_k = mean over the previous 14 grid days of |close of bar k / that day's 09:30 open - 1|. Computed
  for NQ and for ES with their own prices.
- Checks at the closes of bars 29, 59, ..., 359 (10:00, 10:30 ... 15:30). Flat at the 16:00 close.
- Long when the NQ check close > NQ upper band AND agreement A; short mirrored.
  A0 none (control = round-5 noise area); A1 ES check close beyond ITS band the same way; A2 ES beyond HALF its band
  the same way (ES close > base_up x (1 + 0.5 x VM x sigma_ES), mirrored).
- Exit "r5" (round 5 unchanged): at each check close, exit if the close is back below max(upper band, VWAP) for a long
  (min(lower, VWAP) for a short); VWAP from tick-count volume (proxy). Exit "hold": exit at a check close beyond the
  OPPOSITE band; else 16:00.
- Entries "first": one trade a day (first signal). "all": after an exit a new entry may follow at a later check
  (and in "hold", a close beyond the opposite band exits and reverses there if agreement holds the other way).
- Grid (declared order): VM {1.0, 1.5} x A {A0, A1, A2} x exit {r5, hold} x entries {first, all} = 24.
- Also all 24 on ES with NQ as the confirmer (reported, counted).
- Report: the trades A1 removes (NQ broke, ES did not) per period, and their mirror (fading them) as a report line.

## Pick, screen, pass bar
Robust p1 score at MAIN cost over the 24 NQ versions. Screen/pass bar as COMMON. The joint slot shuffle (COMMON)
keeps the NQ-ES link (same permutation for both).
