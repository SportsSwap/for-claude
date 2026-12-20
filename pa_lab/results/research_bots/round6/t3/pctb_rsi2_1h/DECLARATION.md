# Idea 24 - 1h %b / RSI(2) pullback in a daily uptrend with a VXN gate (declared 2026-12-20, before any data;
shared rules in ../COMMON_DECLARATION.md)

Source: scout_papers.md P10 (Connors %b and RSI(2) taken down to 1h, kept inside the daily trend and fear
conditions that helped the lab's dip family). Long only.

## Rules (1-hour bars, indicators on all hours), signal bars ending 10:00-16:00 NY
- Daily filter (completed days): prior daily close > SMA200 AND > SMA50.
- Trigger: "pctb" = %b(20, 2) < 0 (close below the lower band; population stdev); "rsi2" = RSI(2) (Wilder) < 10;
  required on 1 bar, or on 2 bars in a row (streak).
- Gate: off, or VXN prior close > 1.05 x the 10-day average of VXN prior closes (VIX for the S&P).
- Enter at the trigger close. Exit at a 1h close: "mid" = %b > 0.5, or "phigh" = close > the prior 1h bar's high;
  time cap N 1h bars (exit at that close); emergency stop m x ATR14(1h) from entry; 10 sessions max.
## Grid (96): trigger {pctb, rsi2} x streak {1, 2} x gate {off, VXN} x exit {mid, phigh} x N {8, 16, 24} x m {3, 6}.
Hold: hours to ~3 days. Long-only -> random-entry placebo as well as the slot shuffle.
