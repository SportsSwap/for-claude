# Idea 18 - 15-minute ORB + 5-minute close confirm + trend / day filters, and Crabel stretch (declared 2026-12-20,
before reading data)

Sources: TSB tests of Jdub / Bull Barbie / The Moving Average 15-min ORB; Crabel (1990), Oxfordstrat, Unger;
scout_social 5 and 6. Common rules: ../COMMON_DECLARATION.md.

## (a) ORB15 (144 versions)
- Range = 09:30-09:45 high/low. 5-minute bars aligned to 09:30. Entry at the CLOSE of the first 5-minute bar closing
  above the range high (buy) or below the range low (sell), with the bar's close time <= cutoff C.
- Stop = the other side of the range (resting, touch). Target T {1R, 1.5R, 2R, none} traded through (touch variant
  reported). Flat at 15:55.
- Re-arm RA {first: one trade a day; rearm: after an exit, a new entry needs a 5-minute close back inside the range
  and then a new close outside, max 3 trades a day}.
- Trend filter F {none; H1 = the last COMPLETED regular-hours 1-hour bar close vs EMA50 of 1-hour closes (bars
  09:30-10:30 ... 15:30-16:00), buys above / sells below; VW = session VWAP (tick proxy) now vs 15 minutes earlier,
  buys only if rising, sells only if falling}.
- Day filter DF {none; WR = prior day's true range >= 1.2 x ATR20; NR4 = prior day NR4}.
- Order: T {1, 1.5, 2, none} x C {11:30, 15:00} x RA {first, rearm} x F {none, H1, VW} x DF {none, WR, NR4}.

## (b) Crabel stretch (18 versions)
- Stretch = m x SMA10 of min(high - open, open - low) of the prior 10 sessions. Buy stop at the 09:30 open +
  stretch, sell stop at open - stretch, live 09:31-15:30. The first fill is the position; the other stop becomes its
  protective stop. If one minute touches both, it is treated as stopped (worst case).
- Exit X {16:00; next day's 09:30 open (the protective stop is live to 16:00; overnight gap -> at that open)}.
- Day filter DF {none; NR4 prior day; ID/NR4 = prior day inside the day before it AND NR4}.
- Order: m {1.0, 1.5, 2.0} x X x DF.

ORB and Crabel are picked separately. Placebo day filter on the picks' day filters. Hold: minutes to one night.
Needs automation.
