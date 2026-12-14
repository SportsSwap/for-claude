# Idea 10: first-hour range ("initial balance") break or fade - declared 2026-12-14, before any data

FLAGS: NEEDS AUTOMATION (the orders exist only at 10:30 New York, 02:30/00:30 Sydney). RELATED TO PRIOR WORK: the
lab's round 1 F7 opening-range breakout (first R minutes incl. 60, entry on a 5-minute close beyond, stop at the
other side) was dead at p1 on Nasdaq; the "break" mode here differs (stop orders on the touch, targets) and the
"fade" mode is new. Both count as trials.
Reason. Market-profile traders (Steidlmayer, Dalton "Mind over Markets") treat the first hour's range as the day's
reference: range extension = trend day (stops beyond the range, Osler), failure = rotation back (fade).
Shared rules: ../COMMON_RULES.md (stage 2 + the minute-only addendum).

## Rule
IB of day D = bars 09:30-10:29 New York (at least 50), IBH / IBL, W = IBH - IBL. At 10:30, one-cancels-other orders,
live until 15:59, out at the 15:59 close:
- "break": buy-stop at IBH, sell-stop at IBL; protective stop s x W from the entry;
- "fade": sell-limit at IBH, buy-limit at IBL (1 tick through); protective stop s x W beyond.
Target "close" / "1R" / "2R".

## Versions (12): mode {break, fade} x s {0.5, 1.0} x target {close, 1R, 2R}. Neighbours within a mode.
