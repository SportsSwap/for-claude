# Idea 9: overnight (Globex) range break or fade, orders placed at 08:00 New York - declared 2026-12-14, before data

Reason. Break: stop-loss orders rest just beyond the overnight high/low (the most watched intraday levels) and their
execution pushes price on (Osler 2003/2005); short-gamma dealers hedge in the direction of the move (Baltussen et al.
2021). Fade: the overnight extremes are set in thin trading and the New York open tends to reverse overnight moves
(Boyarchenko, Larsen & Whelan 2023 "opening reversal"; Polk et al. 2026 intraday mean reversion to overnight returns).
Shared rules: ../COMMON_RULES.md (stage 2 + the minute-only addendum).

## Rule
Overnight range of trading day D = all 1-minute bars from 18:00 New York on the evening before D (Sunday 18:00 for a
Monday) to 07:59 on D; at least 300 bars, else no trade. ONH / ONL = its high / low, W = ONH - ONL (> 0).
At 08:00 on D (before bed in Sydney), one-cancels-other orders, live until 15:59, out at the 15:59 close:
- mode "break": buy-stop at ONH, sell-stop at ONL; protective stop s x W from the entry;
- mode "fade": sell-limit at ONH, buy-limit at ONL (fill only 1 tick through); protective stop s x W beyond the entry.
Target: "close" (none), "1R", "2R" (risk = s x W). Exit at 16:00 needs a timed flatten.

## Versions (12): mode {break, fade} x s {0.5, 1.0} x target {close, 1R, 2R}. Neighbours within a mode.
Judged by the minute-only first screen, then (survivors) the full pass bar. Buys and sells reported.
