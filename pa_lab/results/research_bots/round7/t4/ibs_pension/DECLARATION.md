# Idea 25 - IBS dip only when pension flows are due to buy stocks (SHORTLIST 25, scout_papers.md P-S3) - DECLARATION

Declared 2026-12-22 by R7-T4 before any market data was read. Family rules: ../COMMON_RULES.md.

## Reason
The lab's IBS dip (the user's #1) plus the threshold-rebalancing signal of Harvey, Mazzoleni & Melone (NBER w33554,
2025). A weak close is more likely to be bought back when large rebalancers (~$20 trillion in 60/40-type rules) are
due to BUY stocks because bonds outperformed; when they are due to sell, the dip may keep going.

## Flow signal (known at the 16:00 close of day t)
- Stock leg SPY, bond leg IEF (Yahoo adjusted closes; the bond leg starts 2002-07-30). Daily returns R_S, R_B.
- Four copies of a 60/40 portfolio, threshold delta in {0.5, 1.0, 1.5, 2.0}%: w_t = w_{t-1}(1+R_S) /
  (w_{t-1}(1+R_S) + (1-w_{t-1})(1+R_B)), starting at 0.60 on the first day. dev_delta(t) = w_t - 0.60; after
  computing it, a copy with |dev_delta(t)| >= delta is reset to 0.60 for the next day (its rebalance trade).
- Signal(t) = mean over the four copies of dev_delta(t) (before resets). Signal <= -s means stocks are underweight:
  pensions are due to BUY stocks.

## Rules, long only
- The lab's IBS rule unchanged: buy the close when IBS < 0.2; out at the first later close above the SMA5, or at the
  15th close; protective stop k x ATR14 below entry.
- FILTER mode: take a signal only when Signal(t) <= -s, s in {0, 0.5, 1.0}% (s = 0: "pensions are not net sellers").
- SIZE2 mode: take every IBS signal; 2 contracts when Signal(t) <= 0, else 1 (reported apart; dollars per position).

## Grid (8 versions)
FILTER: s {0, 0.5, 1.0}% x k {3, 6} = 6; SIZE2: k {3, 6} = 2. Ordered: s, k. Categorical: mode.
Main version (gate rule): FILTER, s 0, k 6. Baseline (not a candidate, logged): plain IBS, k 6.
Judged on pooled NQ + ES (the filter roughly halves the IBS trades). The same flow signal is used for both markets
(pensions hold broad equity: expect the S&P to respond first).
Report the IBS trades the filter removes (flow-against days) in p1 AND in p2+p3 - the filter must remove losers after
the pick too. Gate window 2002-08-01 .. 2012-11-30 (IEF history).

## Expected
About half the IBS trades (10-20 a year a market); hold 1-5 days; manual OK at the close (IEF/SPY closes are known
at 16:00; the Pine script reads them as daily data).

## Pass bar
../COMMON_RULES.md "Holds up".
