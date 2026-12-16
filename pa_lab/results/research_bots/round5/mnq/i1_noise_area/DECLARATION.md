# Idea 1 - Noise-area intraday momentum on MNQ (declared 2026-12-16, before reading data)

Source: Zarattini, Aziz & Barbon (2024) "Beat the Market: An Effective Intraday Momentum Strategy for SPY".
See ../COMMON_DECLARATION.md for data, periods, costs, fills, pick, pass bar and luck tests.

## Rules (main version = the source's)
- Regular hours, 1-minute bars. Day open O = open of the 09:30 minute; prior close C1 = previous day's 16:00 close.
- Noise sigma(k) for check time k = mean over the previous L=14 days of |close at time k / that day's open - 1|.
- Upper band = max(O, C1) x (1 + VM x sigma(k)); lower band = min(O, C1) x (1 - VM x sigma(k)); VM = 1.
- Checks at the closes of 10:00, 10:30, ..., 15:30 only (12 a day). Price = that minute's close; fills at that close.
- Flat: price > upper -> buy; price < lower -> sell.
- Long: trailing stop = max(upper, VWAP); at a check, price < stop -> exit; then price < lower -> go short (flip).
  Short: stop = min(lower, VWAP); price > stop -> exit; price > upper -> go long.
- Flat at 16:00 (close of the 15:59 minute). VWAP from 09:30 with Dukascopy tick counts as volume.
- Source sizing: exposure = min(4, 2% / daily vol), daily vol = std of the last 14 close-to-close returns; reported as
  "sized" (% of account). Fixed version = 1 MNQ contract per trade (the $ figures).
- A trade = one entry to its exit (a flip is an exit plus a new trade, each paying a round-trip cost).

## Grid (18 versions; robust neighbours along VM and L, exit treated as an ordered list)
- VM (band width) in {1.0 (main), 1.25, 1.5}
- L (days for sigma) in {14 (main), 20}
- exit in {check (main: stop judged at :00/:30 closes, filled there), resting (the stop level from the last check
  rests as a stop order between checks, fills on a touch or at the open if gapped), check+2R target (initial risk =
  distance from entry to the stop level at entry; target fills only if traded THROUGH; touch-fill variant reported)}.
Pick on p1 at main cost using the FIXED-size daily % pnl (sizing smooths, it does not create an edge). Sized results
are reported for every version. Every version also run unchanged on the S&P 500 (USA500IDXUSD, MES costs).

## Filter report
No filters; the VM grid is reported as the "removed trades" analogue (trades taken at VM 1.0 but not at the pick's VM).

## t-test unit
Net % return per trade (no fixed R for the main exit).

## Addendum 2026-12-16 (implementation detail, written before any result was seen)
- A new entry is not judged against its own stop at the entry check; the stop is first judged at the next check.
- "resting"/"check+2R": the stop level placed at entry is max(upper, VWAP) for a buy only if that is below the
  entry price, else the upper band (mirror for sells); at each later check the level is updated, and if the check's
  close is already beyond the new level the trade exits at that close.
