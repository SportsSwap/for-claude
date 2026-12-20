# Idea 17 - Momentum Pinball (Raschke & Connors 1995) (declared 2026-12-20, before reading data)

Sources: Street Smarts (1995); WH SelfInvest and MQL5 rule write-ups; scout_social 7, scout_papers P8.
Common rules: ../COMMON_DECLARATION.md.

## Rules
- Oscillator O (daily session closes): LBR1 = Wilder RSI(3) of (close - prior close); LBR2 = Wilder RSI(3) of
  (close - close 2 days ago) (i.e. RSI applied to that change series, as TradingView rsi(close - close[1], 3)).
- Setup day: O < low threshold -> buy day tomorrow; O > high threshold -> sell day tomorrow. Th {30/70, 20/80}.
- Trend filter F {none; SMA200: buy days only if the setup-day close > SMA200 of closes, sell days only below}.
- Trade day: range window RW {09:30-10:30, 09:30-10:00}; range = its high/low. Buy day: buy stop at range high +
  1 tick, live from the end of the window to 15:30; stop at the range low. Sell day mirrored. One trade a day, no
  re-entry. A held trade skips the next day's setup.
- ATR filter AF {off; skip the day if the range > 0.8 x ATR14}.
- Exit E: E1 16:00 same day; E2 losing at 16:00 -> out at 16:00, winning -> hold overnight, out at the next day's
  10:00 close (stop stays live; a gap through it fills at the 09:30 open); E3 as E2 but out at the next day's 16:00;
  E4 target 1 x range (traded through), else 16:00; E5 target 2 x range, else 16:00. Never a second night.
- If the entry minute also touches the stop, the trade is stopped in that minute (worst case).

## Grid (160 versions), order: O x Th x F x RW x AF x E (2 x 2 x 2 x 2 x 2 x 5).
Hold: hours to one night. Needs automation (first hour is 01:30-02:30 Sydney summer).
