# Idea 16: Rob Hoffman inventory retracement bar (IRB) (declared 2026-12-15, before any market data was read)

Source: scout_social.md section 5 (IRB = a bar whose open and close are both at least 45% below its high in an
uptrend; buy stop above it; a newer IRB replaces the order; trend shown with a 20 EMA "45 degree" slope - community
reading; stop and target not public). Shared rules: ../COMMON_DECLARATION.md (all apply).

Why it might work: an IRB is a bar where short-term inventory was sold into an uptrend (counter-trend algos taking
profits); once they are done the trend resumes and the stop entry catches the resumption.

## Rule (long; short mirror: open and close both at least 45% above the low, EMA falling)
- IRB long bar i: high[i] > low[i] and high[i] - max(open[i], close[i]) >= 0.45 x (high[i] - low[i]).
- Trend: A off = EMA20[i] > EMA20[i-1] (rising); A on = EMA20[i] - EMA20[i-5] >= 0.5 x ATR14[i] (a steep slope,
  the lab's stand-in for "45 degrees").
- Entry: buy stop 1 tick above high[i], live for the next 3 bars; a newer setup replaces it; cancelled if price trades
  below low[i] first.
- Time stop N = 10 bars. Community exit = bar stop + 1.5-2R (in the grid). Versions: 17,280.
