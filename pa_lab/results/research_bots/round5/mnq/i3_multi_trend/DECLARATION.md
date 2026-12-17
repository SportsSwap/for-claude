# Idea 3 - Multi-horizon trend on Nasdaq-100 daily, vol-targeted (declared 2026-12-16, before reading data)

Source (as sent): S = mean(sign of 1, 3, 12-month returns), vol target 10-15%.
See ../COMMON_DECLARATION.md.

## Data
Yahoo ^NDX daily closes 1985 - 31 Dec 2025 (main). Old-years gate = 1986-2012 on the same series. Lab periods
p1/p2/p3 measured on the same series. Cross-check of 2013-2025 on Dukascopy regular-hours daily closes.
Not modelled: futures carry (a futures holder earns the index price move minus cash rate plus dividends); noted.

## Rules (main version)
- At each rebalance day's close t: S = mean(sign(C_t/C_{t-21}-1), sign(C_t/C_{t-63}-1), sign(C_t/C_{t-252}-1)),
  so S is one of -1, -1/3, +1/3, +1.
- Weight w = S x min(2, target / vol), vol = std of the last N daily returns x sqrt(252), target = 15% (10% also
  reported; it only scales results unless the 2x cap binds).
- Trade at that close; hold to the next rebalance. Daily return = w x next-day return - cost x |change in w|
  (cost = 2.00 pts / price per unit of notional per round trip, i.e. half of it per side traded).
- Fixed 1-contract version: 1 MNQ in the direction of S (long-only versions: 1 MNQ when S > 0, else flat),
  changing only on rebalance days; $1.50 + 1 tick per contract per side.

## Grid (12 versions)
- rebalance in {monthly (main: last trading day of the month), weekly (last trading day of the week), daily}
- N (vol window) in {20, 60 (main)}
- direction in {long-short (main, as the source), long-only (S clipped at 0)}
Pick on p1 robust score at main cost (vol-targeted daily %). Compared with buy-and-hold ^NDX (1 contract and
vol-targeted at the same target).

## Luck test
Day-shift placebo: the whole-window (Dec 2012-Dec 2025) weight series is shifted circularly by every offset from 63 to
n-63 days against the real returns; p = share of shifts with Sharpe >= real, family-wise max over all 12 versions.
Plus t-test (on daily returns while in a position), trade-order MC on the 1-contract trades, deflated Sharpe.

## Addendum 2026-12-16 (before any result was seen)
- Cost before Dec 2012 (old-years gate, no MNQ then): 0.074% of price a round trip (= 2.00 points at the Dec 2012
  Nasdaq-100 level). From Dec 2012: 2.00 points (main), 1.12 (lab), 4.00 (2x).
- Day-shift placebo statistic: whole-window Sharpe of exposure(t - s) x close-to-close return(t + 1) minus the
  shifted turnover cost; the real series is scored the same way (shift 0) so both are like for like.
