# Idea 5 - ASX dip + super-inflow 2nd contract (SHORTLIST 5, scout_designs.md C-S3) - DECLARATION

Declared 2026-12-23 by R8-T1 before any market data was read for it. Shared rules: ../COMMON_RULES.md (family SWING).

## Who pays
The ASX port of the user's #1 IBS dip strategy, with an Australian flow calendar used as a SIZE: superannuation
guarantee contributions due the 28th after each quarter (28 Jan, 28 Apr, 28 Jul, 28 Oct) and monthly payroll
contributions are invested over the following days by price-insensitive funds.
## Rules (ASX SPI day; decision at 16:25 Sydney = close of the 16:24 bar)
- Decision bar = 09:50 .. 16:24 Sydney of the day (high/low over it, close = close of the 16:24 bar).
- Base: IBS < 0.2 -> buy SPI at that 16:25 price. Exit E: Epdh = first later 16:25 price above the prior day's
  decision-bar high; Esma = first later 16:25 price above the SMA5 of the 16:25 prices; capped at the 10th day.
- Stop S: S0 none; S1 resting 2.5 x ATR14 below entry.
- Inflow window W: W1 = the 10 ASX sessions starting on the quarterly SG due date (28 Jan/Apr/Jul/Oct, or the next
  session); W2 = the last 2 + first 3 sessions of every month; W3 = W1 or W2.
- Size Q: Q1 always 1 contract; Q2 = 2 contracts when the signal day is inside W, else 1.
## Grid
W {W1, W2, W3} x E {Epdh, Esma} x S {S0, S1} x Q {Q1, Q2} = 24 (the Q1 rows are the plain ASX IBS port and are the
same for every W: 4 distinct, 24 logged). Categorical: all; robust neighbours = the S flip and the Q flip.
Pick on p1 ASX real-cost Sharpe (AP, 2.24 pts) robust, >= 30 p1 trades. Main version: W3 | Epdh | S0 | Q2.
## Gate (Yahoo ^AXJO daily 1993-01 .. 2012-11)
All versions on daily bars (decision = the daily close, entries at the close, stops first).
## Report extra
Average a trade inside vs outside W, per period (does W still rank the dips after the pick?); June (tax-loss) and July
reported as a seasonal note, not traded; mini SPI (3.2 pts, A$5) dollars too; runs unchanged on NQ/ES/gold (report).
Hold: days. Sydney: fully by hand at 16:25 Sydney, exits checked at 16:25.
