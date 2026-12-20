# Idea 16 - Opening gap: fade under overnight stress, go in calm (declared 2026-12-20, before reading data)

Sources: Iwanaga & Sakemoto (2025) intraday reversal; Grant, Wolf & Yu (2005); against: Plastun et al. (2020);
scout_papers P7. Common rules: ../COMMON_DECLARATION.md.

## Gap and state
- Gap = 09:30 open - prior 16:00 close; G = gap / ATR14 (daily, completed days). Trade only if |G| >= g.
- Stress definition X: X1 = VXN opening print (Yahoo daily open of that day) / prior VXN close - 1 >= +5%.
  Stale-open rule (declared before looking): if the VXN open equals the prior VXN close exactly, the VIX open vs
  prior VIX close is used instead; if that is stale too the day counts as calm. The share of stale opens per year is
  reported. X2 = prior VXN close > the 80th percentile of its last 20 closes. (VIX for the S&P.)
- Stress day -> FADE side only; calm day -> GO side only.

## FADE (stress days): at the entry time E close, if the gap is not yet more than half filled (gap up: price > prior
close + 0.5 x gap), enter AGAINST the gap. Target T {full = prior close, half = the midpoint between the 09:30 open
and the prior close}, traded through (touch variant reported). Stop S {OR = the 09:30-to-entry extreme beyond the gap
(the high for a gap-up fade) + 0.1 x ATR14; GAP = 1 x |gap| beyond the entry}. Time exit X {10:30, 12:00, 16:00}.
Fade grid order: g {0.25, 0.5, 0.75} x X {X1, X2} x E {09:35, 10:00} x T {full, half} x S {OR, GAP} x time
{10:30, 12:00, 16:00} = 144.

## GO (calm days): only if the gap is in the trend's direction (gap up and prior close > SMA50 of closes; gap down and
below). At the 09:45 close, if it is beyond the 09:30 open in the gap's direction, enter with the gap; stop = the
09:30-09:45 opposite extreme; target R {1.5, 2, 3} x risk (traded through); time exit {12:00, 16:00}.
Go grid order: g x X x R x time = 3 x 2 x 3 x 2 = 36.

Total 180 versions. Fade and go are picked separately on p1 (robust score in their own grids); the combined
strategy (fade pick on stress days + go pick on calm days) is also reported. Hold: 15 minutes to the close.
Needs automation (09:30 NY = 01:30 Sydney summer).
