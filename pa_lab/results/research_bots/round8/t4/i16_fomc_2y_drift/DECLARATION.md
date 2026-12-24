# Idea 16 - Post-FOMC drift in the direction of the 2-year yield move (scout_papers H1) - DECLARATION

Declared 2026-12-23 by R8-T4 BEFORE any market price data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
Sources: Neuhierl & Weber "Monetary Momentum" (NBER WP 24748); Ma & Zhang "Post-FOMC Drift" (QJF 2023).
Who pays / why: investors update slowly to what a policy surprise means for rates and growth; the drift is signed by the
bond market's verdict on the day (2-year yield change), not the dead pre-FOMC drift or even-week cycle.

## Days and signal
- Scheduled FOMC statement days 2013-2025 (lab calendar); gate 1994-2012 (fomc_1994_2012.csv).
- s = DGS2(t) - DGS2(t-1) on FOMC day t (t-1 = previous day with a DGS2 value). z = s / sd(daily DGS2 changes over the
  250 prior days with values, excluding t). DGS2 is the ~15:30 ET market yield, observable live before the 16:00 close
  (TVC:US02Y on TradingView); a report-only row enters one day later to show it does not hinge on that timing.
- Days with no DGS2 value on t -> no trade.

## Family A (Neuhierl-Weber)
- z <= -T -> LONG; z >= +T -> SHORT if short side on, else flat. (z = 0 never trades.)
- Axes (ordered): T {0, 0.5} x H {5, 10, 15} x short {off, on} x stop {none, 3 x ATR14}  = 24 versions.
## Family B (Ma-Zhang "bad news")
- LONG if the ES move 13:55 -> 15:59 bar close on FOMC day < 0 AND s < 0; else flat (S&P minutes are the signal on
  every market). Axes: H {5, 10, 15} x stop {none, 3 x ATR14} = 6 versions.
Total 30 versions per market.

## Trades
- Entry at the FOMC day's 15:59 bar close (MES/MNQ). Exit at the 15:59 close of the H-th trading day after entry
  (US NYSE days). Stop (if on) = entry -/+ 3 x ATR14 (14-day ATR of RTH bars incl. the FOMC day), checked from the
  next bar on: gap through at the open -> open price; else touch. A new FOMC signal while in a trade is skipped (one
  position at a time; FOMC meetings are >= 5 weeks apart so H <= 15 never overlaps in practice).
- Gold (report only, unchanged): sign of the gold trade = sign of the equity trade (long gold when yields fell);
  entry at the 16:59 NY bar close of FOMC day, exit at the 16:59 close of the H-th gold day; ATR14 of gold 24h days.
- SPI (report only, unchanged): entry at the next ASX 10:10 price (close of the 10:09 bar) after the FOMC day, exit
  at the 16:29 close of the H-th ASX day counting the entry day as day 1; ATR14 of SPI day sessions.
## Pick and reports
- Pick on MES p1 (robust score, neighbours inside each family; >= 20 p1 trades). MNQ, gold, SPI unchanged with the
  MES pick. Report: per period counts, |z| quintiles, long vs short legs, drawdown inside the hold, all 30 versions.
- Old-years gate: family A versions on Yahoo ^GSPC daily 1994-2012 (close-to-close, stop on daily high/low with the
  open-gap rule), cost 0.75 index points; the p1 pick must not lose money there. Family B cannot run on daily data
  (needs 13:55); if B is picked, the gate uses its daily stand-in (s < 0 and ^GSPC close < open on FOMC day, labelled).
## Luck
- Placebo SIGNS: random +/-1 on each true date's direction (family A; family B: random subset of FOMC days of the
  same size), 1,000 draws, family-wise over 30. Placebo DATES: same rules on random non-FOMC, non-CPI/NFP days with
  the same number per year, 1,000 draws, family-wise. Bonferroni t-test; deflated Sharpe; trade-order MC; random walk.
## Hold, Sydney
5-15 US trading days (prefer 10). Signal and entry at the NY close = 07:00/08:00 Sydney, exit at another NY close:
fully by hand.

## Addendum 2026-12-24 (gold / SPI legs, before their data was read)
- SPI entry day = the first ASX day whose Sydney date is after the FOMC (New York) date. It must be a full session
  (>= 80%) with a bar within 10 minutes before 10:10; otherwise the event is skipped (counted and reported per year).
- Stops (the 3 x ATR rows): gold ATR14 of the 24 h days; SPI ATR14 of the day sessions; the SPI stop is also live on
  the entry day after 10:10 (high / low of the rest of that day).
- All 30 versions are run and logged on gold and SPI; only the unchanged MES pick is reported as "the" result.
