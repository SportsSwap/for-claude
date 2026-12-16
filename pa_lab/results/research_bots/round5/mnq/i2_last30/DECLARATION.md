# Idea 2 - Last-30-minute momentum on MNQ (declared 2026-12-16, before reading data)

Source: Baltussen, Da, Lammers & Martens (2021, JFE) "Hedging demand and market intraday momentum".
Earlier lab test: Bot A late-day momentum (dead at first screen, p1 Sharpe 0.11 at 1.12 pts). This re-run adds
the round-5 MNQ $ costs, stops and threshold grid and the S&P; it is NOT expected to differ much.
See ../COMMON_DECLARATION.md.

## Rules (main version)
- r = price at 15:30 (close of the 15:29 minute) / previous day's 16:00 close - 1.
- r > 0 -> buy at that 15:30 price; r < 0 -> sell; r = 0 -> no trade. Exit at 16:00 (close of the 15:59 minute).
- Fixed 1 MNQ contract (the source has no sizing rule).

## Grid (12 versions)
- g (minimum |r| in units of sigma20, the std of the last 20 close-to-close returns) in {0 (main), 0.25, 0.5, 1.0}
- stop in {none (main), 0.15%, 0.30% of the entry price} - a resting stop from entry, fills on a touch or at the
  open if gapped.
Pick on p1 robust score at main cost. Also run on the S&P 500.

## Filter report
Trades removed by the pick's g (|r| below the threshold) are reported by period.

## t-test unit
Net % return per trade.
