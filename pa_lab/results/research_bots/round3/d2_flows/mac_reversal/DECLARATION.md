# Idea 11: index short-term reversal, weighted 4-day contrarian MAC(5) - DECLARATION

Declared 2026-12-15 by R3-D2 BEFORE any market data for this idea was read. Shared rules: ../COMMON_RULES.md.
Source: Baltussen, van Bekkum & Da (2019) "Indexing and stock market serial dependence around the world", JFE 132(1)
(trade against MAC(5): Sharpe 0.67 on the S&P 500 after 1999, before costs); volatility conditioning: LeBaron (1992),
Nagel (2012); regime switch: scout A8. Details: ../../scout_papers.md A3, A6, A8.

**Who pays us:** index-product flows (ETF creations/redemptions, futures arbitrage, leveraged-ETF and vol-target
rebalancing) push the whole index; the push is temporary and whoever supplies liquidity earns the bounce. More so when
volatility is high (liquidity is scarce).

## Signal (close of day t, daily 16:00 closes)
- r = close-to-close returns. S(t) = -(4 r(t) + 3 r(t-1) + 2 r(t-2) + 1 r(t-3)) (the paper's MAC(5) position, sign
  flipped to trade against it).
- sigma20(t) = standard deviation of the last 20 daily returns (to t). z(t) = S(t) / (sigma20(t) x sqrt(30)) (so z is
  about standard normal when returns are independent; sqrt(30) = the length of the weight vector 4,3,2,1). This scaling
  replaces the scout's S/sigma20 (whose k = 0.5-1.5 would be ~0.1-0.3 sd, i.e. nearly always in the market).
- Position: LONG if z > k, SHORT if z < -k, else flat.

## Versions (ordered as listed)
- k in {0, 0.5, 1.0} (k = 0: always in the market, the closest one-contract copy of the paper's proportional position).
- dir in {both, long}: long = long signals only (the index drifts up).
- regime in {none, rv_high, vix_high, mac_neg}:
  rv_high = trade only when sigma20(t) > its median over the previous 252 days;
  vix_high = only when the VIX close (Yahoo ^VIX, 16:15 close, known at 16:15 - declared as a small timing shortcut)
  > its median over the previous 252 days;
  mac_neg = only when the trailing-252-day MAC(5) of the index is negative: MAC = sum over j = 1..4 of (5-j)/5 x the
  lag-j autocorrelation of daily returns over the last 252 days (scout A8, used as a version of this idea).
  Trades the regime filters remove are reported (CLAUDE.md item 6).
- hold H in {1, 3}: H = 1: the position is re-decided every close (same-side days merge into one trade);
  H = 3: a signal opens a trade held 3 closes, no new signal during it, then re-decided.
- exit in {none, 3 x ATR stop, 2 x ATR stop} (no targets: one- to three-day holds; declared).
= 3 x 2 x 4 x 2 x 3 = 144 versions per market. **MAIN version:** k = 0, dir = both, regime = none, H = 1, no stop
(the paper's rule as close as one contract allows). The "high-volatility-only" version asked for is regime = rv_high
(and vix_high).

## Trades a year, pass bar
k = 0 flips often (an estimated 60-120 trades a year); k = 1 trades less. Pass bar unchanged (COMMON_RULES). Cost is the
known risk here (the paper is gross of costs): cost as a share of the average gross trade is reported per period.

## Placing it from Sydney
Decided at the 16:00 NY close from that close (can be computed at 15:55 NY with ~final prices); needs an action at the
close nearly every day for k = 0, so in practice an automated or alarm-driven routine; the 1-hour-late check applies.
