# Idea 2 (SHORTLIST 2): VIX-RSI dip (Connors) and VIX-reversal dip

Declared 2026-12-20 by R6-T1a BEFORE any data was read for it. Shared rules: ../COMMON_RULES.md.
Sources: scout_social S1 (Connors & Alvarez 2009 "VIX RSI"; TuringTrader), scout_papers P4 (CVR3, Concretum).
VIX = ^VIX for both markets. Honest timing: VIX values are PRIOR-day closes; today's VIX OPEN (09:30) is allowed.

## 2a "VIX RSI" (Connors, lagged one day for honesty)
At the 16:00 close of day i: RSI(2) of VIX closes up to day i-1 > v; today's VIX open > VIX close(i-1) (panic
still building this morning); index condition idx; optional trend filter (index close > SMA200). Buy at the close.
## 2b "VIX reversal" (fear stretched and starting to turn)
VIX close(i-1) >= (1 + s) x SMA10 of VIX closes up to i-1; index RSI(2) < 30; turn R (categorical):
R0 none (control = a stretch-only rule like round-3's F2); R1 VIX bar of day i-1 closed below its open;
R2 today's VIX open < VIX close(i-1); R3 index IBS > 0.5 today (bounce off the low). Buy at the close.
## Exits (both): rsi65 = first close with index RSI(2) > 65; ma5 = first close above SMA5; pdh = first close above
the prior day's high; time cap H; stop entry - k x ATR14.
## Versions (288)
2a: v {85, 90, 95} x idx {rsi30 = RSI(2) < 30, ibs20 = IBS < 0.2} x trend {0, 1} x exit {rsi65, ma5, pdh}
    x H {5, 10} x k {6, 3} = 144.
2b: s {0.10, 0.15, 0.20} x R {R0, R1, R2, R3} x exit x H x k = 144.
Ordered: v, s, trend, H, k. Categorical: sub (2a/2b), idx, R, exit. Judged pooled NQ+ES. 2a and 2b are separate
gate units and get one pick each.
## Main versions (gate): 2a v = 90, rsi30, trend 1, rsi65, H = 10, k = 6 (the book rule).
2b s = 0.10, R1, rsi30, ma5, H = 10, k = 6 (CVR3-like).
## Filter report: trades the turn (R1-R3) removes from R0 on the same days.
