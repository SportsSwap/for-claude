# Idea 2 - Weak-close next-day limit, flat by the close (P-D2 + S-3) - DECLARATION

Declared 2026-12-22 by R7-T1 before any data was read for it. Shared rules: ../COMMON_RULES.md.
Sources: round7/scout_papers.md D2 (Connors & Alvarez limit entries; IBS), round7/scout_social.md card 3.
Who pays: a weak close is often followed by an overnight / early flush and then a day-session rebound; a resting
limit below the close buys only the flush and is out by the close (hold = hours).
New here: the lab's limit-entry dips held for days; this is a same-day trade.

## Long rules
Signal at the 16:00 close of session t: L1 IBS < 0.15; L2 IBS < 0.25; L3 RSI(2) < 10.
Gate G: G0 off; G1 stretch (COMMON_RULES).
Order for session t+1: buy LIMIT at C_t - k x ATR14, k in {0, 0.25, 0.5, 0.75}; window W1 = RTH only (09:30 to
15:55 of session t+1); W2 = Globex + RTH (18:00 the evening before session t+1 to 15:55). Unfilled = cancelled.
Exit: X1 market at the 16:00 close of the fill session; X2 resting target at C_t (the prior close) traded through,
else 16:00; X3 target fill + 0.5 x ATR14, else 16:00; X4 target fill + 1.0 x ATR14, else 16:00.
(A target not above the fill is raised to fill + 1 tick.)
Stop S: S0 none; S1 fill - 1.0 x ATR14; S2 fill - 1.5 x ATR14 (resting).
Long grid: 3 x 2 x 4 x 2 x 4 x 3 = 576. Ordered: k, W, X (X2 alone; X3 < X4; X1 alone), S, G; trigger categorical.
Main version (gate): L1, G0, k 0.25, W1, X1, S0.

## Short mirror (P-D2, reported and picked apart)
Signal: H1 IBS > 0.85 and C_t < SMA200; H2 IBS > 0.75 and C_t < SMA200. Sell LIMIT at C_t + k x ATR14,
k {0, 0.25, 0.5}, W1 only; exit {X1 16:00, X2 target at C_t}; stop {none, 1.0 x ATR14}. 2 x 3 x 2 x 2 = 24.
Total 600 versions.

## Gate (Yahoo 1993-2012)
W1 and W2 both map to the next daily bar (no overnight on Yahoo): fill if open < L (at the open) or low < L (at
L); then stop if the day's low reaches it (stop first, conservative), else target if the high is above it AND the
close is above it (conservative: a daily bar cannot show the order), else the close. All 600 versions (W1 = W2)
-> 300 distinct gate versions.

## Report extra
Filled vs unfilled signals (what the limit removes: the next-session return of the unfilled days); the day-1
share of the matching multi-day IBS trade's profit; buys vs sells; touch-fill variant.
Hold: hours (fill to 16:00).
