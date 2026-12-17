# Idea 6 - Turtle System 1 and System 2 on MNQ (declared 2026-12-16, before reading data)

Source: the original Turtle rules (Faith / Covel "The Original Turtle Trading Rules"). Run on the Nasdaq-100 only
(BTC/ETH belong to another tester). See ../COMMON_DECLARATION.md.

## Data
Yahoo ^NDX daily OHLC 1985 - 31 Dec 2025 (cash index as the MNQ proxy). Old-years gate 1986-2012; lab periods on the
same series.

## Rules (main versions)
- N = 20-day Wilder ATR: N_t = (19 N_{t-1} + TR_t) / 20 (seeded by a 20-day mean of TR). Orders for day t use
  N and channels from completed days only (up to t-1).
- System 1: buy stop at the highest high of the previous 20 days, sell stop at the lowest low of the previous 20.
  Exit: longs at the lowest low of the previous 10 days, shorts at the highest high of the previous 10 days.
  Skip rule: an S1 breakout is skipped if the previous S1 breakout signal (traded or not, tracked as a 1-unit
  hypothetical trade with the same stops) was a winner; when skipping, a 55-day breakout is still taken (failsafe).
- System 2: 55-day breakout entry, 20-day exit, no skip rule.
- Stop: 2N from the latest unit's entry, applied to all units.
- Pyramiding: add one unit at each +0.5N from the last entry price, up to 4 units.
- Fills: stop orders fill at the level, or at the open if the open gaps through it. If both breakout levels are
  inside one day's range, no entry that day (order unknown). Each day: if the position's stop (the tighter of the 2N
  stop and the channel exit) is touched, exit there and no adds that day; on the entry day itself, a touch of the stop
  after the entry counts as stopped out (worst case).
- Source sizing: 1 unit = 1% of equity per 1N move (reported as "sized", % of account).
  Fixed: 1 MNQ contract per unit ($ figures; pyramid versions up to 4 contracts).

## Grid (18 versions)
- System 1: stop in {1.5N, 2N (main), 3N} x pyramid {4 units (main), 1 unit} x skip rule {on (main), off} = 12
- System 2: stop in {1.5N, 2N (main), 3N} x pyramid {4 units (main), 1 unit} = 6
Pick on p1 robust score at main cost (daily mark-to-market % of price, fixed contracts), per system and overall.

## Luck test
Day-shift placebo on the daily position series (as idea 3), family-wise max over the 18 versions; t-test on net %
per trade (Bonferroni 18), trade-order MC, deflated Sharpe. Buys vs sells and buy-and-hold shown.

## Addendum 2026-12-16 (before any result was seen)
- Cost before Dec 2012 (old-years gate, no MNQ then): 0.074% of price a round trip (= 2.00 points at the Dec 2012
  Nasdaq-100 level). From Dec 2012: 2.00 points (main), 1.12 (lab), 4.00 (2x).
- Day-shift placebo statistic: whole-window Sharpe of exposure(t - s) x close-to-close return(t + 1) minus the
  shifted turnover cost; the real series is scored the same way (shift 0) so both are like for like.
- A breakout means price EXCEEDS the channel (strictly above the 20/55-day high); exits fill on a touch.
- Adds use the N at the first unit's entry. After the day's adds, if the day's low (high for sells) reaches the
  new 2N stop, the position is counted as stopped there that day (worst case). No new entry on a day with an exit.

## Addendum 2026-12-17 (simulator fix found by the random-walk test, before any real-data result was seen)
The "worst case" same-day rule above can count a day's low that came BEFORE the breakout as a stop after the
entry (a random-walk test first showed t = -10.8; most of that turned out to be a faulty synthetic generator in the
test, which was fixed too, but the bias is real). Replaced by the usual daily path: an up day (close >= open) is taken
as open -> low -> high -> close, a down day as open -> high -> low -> close. Entries, adds, stops and channel exits
are filled in that order at their levels (or at the open if it gaps through). Both breakout levels inside one day
still means no entry. The random-walk test must show no edge with this path.
