# Job 1: Supertrend Day Trade, UNCHANGED, on the confirmation markets (declared 2026-12-14, before reading any of their data)

Follows results/confirmation_markets/DECLARATION.md. Nothing is re-tuned; the settings are the round-5 pick made on
Nasdaq 2013-2021 only.

## Rule (exactly the lab's code: scripts/strategy_search/ind.py `sim` + run_r5.py I2_supertrend, engine.run)
- 15-minute bars of each market's own cash session only (night bars dropped), bars aligned to the session open.
  Supertrend(ATR 10 by RMA, x3), EMA 200 of closes and ATR(14) are computed on these session bars, continuing
  across days. No signals in the first 200 bars of the data.
- Buy at a 15-minute close when the Supertrend flips up and the close is above the EMA 200; sell short when it flips
  down and the close is below the EMA 200. One position at a time.
- Stop 1 x ATR(14) from the entry; a stop fills on a touch, or at the bar's open if price gaps through it.
- The opposite signal closes the trade (and opens the other way if allowed). Out at the session's last close.
- New trades only on bars starting in the first 4h15m of the session (bar start < 270 minutes after the open, as on
  Nasdaq: 09:30-13:45), never on the day's last bar.

## Sessions (local exchange time, DST handled by the time zone)
- DAX (DEUIDXEUR): Europe/Berlin 09:00-17:30 (510 minutes).
- Nikkei 225 (JPNIDXJPY): Asia/Tokyo 09:00-15:00 (360 minutes; the CFD trades through the 11:30-12:30 cash lunch
  break and those minutes are kept as they come; 15:00 is used for the whole span even though the TSE moved its
  close to 15:30 in Nov 2024).
- Russell 2000 (USSC2000IDXUSD): America/New_York 09:30-16:00 (390 minutes).
- A day is used if it has at least 77% of its session minutes (300/390 as on Nasdaq) and its first minute is within
  5 minutes of the open (as on Nasdaq). Data: Dukascopy 1-minute bid CFD, Dec 2012 - 6 Nov 2026 (nothing later).

## Costs and judging
- 0.02% a round trip (the confirmation stand-in) - this is the judged number; 0.005% also shown.
- Confirms (per results/confirmation_markets/DECLARATION.md): profitable after 0.02% over the whole 2013-2026 span
  on at least 2 of the 3 markets. Also reported: Sharpe, sum %, worst drop, trades, per period p1/p2/p3, per year,
  buys vs sells.
- Check of the plumbing first: the same code on the Nasdaq cache (USATECHIDXUSD) should roughly reproduce the lab's
  Sharpe 1.12 / 1.49 / 1.24 (small differences: cache vs lab minute files, tick rounding, the 2013 data hole).
- One run per market. Counted in results/confirmation_markets/TRIALS.md.
