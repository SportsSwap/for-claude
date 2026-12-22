# Idea 25 - IBS dip only when pension flows are due to buy stocks - RESULTS (R7-T4, 2026-12-22)

**Status: PASSED all but the luck test** (failed the day-shift placebo, family-wise p 0.12, and the deflated Sharpe;
the Bonferroni t-test PASSED, p 0.002). **But it does not beat the user's plain IBS.** Script: candidate.pine.
Numbers: REPORT_DATA.md, vs_plain_ibs.csv.

## The rule (the p1 pick: mode SIZE2, k 6)
The lab's IBS rule unchanged (buy the 16:00 close when IBS < 0.2; out at the first close above the 5-day average or the
15th close; 6 x ATR emergency stop), but buy **2 contracts instead of 1** when the 60/40 rebalancing signal (four
threshold-rebalanced SPY/IEF portfolios, Harvey, Mazzoleni & Melone 2025) is at or below 0 = pension-type funds are
due to buy stocks. Robust-score tie: SIZE2 k=3 and k=6 scored the same (1.19); the declared tie-break addendum
(higher own p1 Sharpe, see ../COMMON_RULES.md) took k=6. The tied k=3 version: pooled 0.95 / 1.16 / 0.63.

## Steps
- Gate (Yahoo 2002-08 .. 2012-11, IEF history): survives - 8/8 versions positive on ^NDX and ^GSPC (main FILTER s 0:
  Sharpe 1.43 / 0.91 at 0.02%).
- Stage 2, 8 versions, pooled NQ + ES: positive p1 7/8, p2 8/8, p3 6/8.
- Pick: pooled real-cost Sharpe **1.42 / 1.18 / 1.98**; Nasdaq 1.69 / 1.11 / 1.26; S&P 0.41 / 1.13 / 2.27.

## Compared with plain IBS (same data, same code) - the key result
| version | MNQ Sharpe p1/p2/p3 | MNQ $/yr | $ per contract MNQ | MES Sharpe | MES $/yr | pooled Sharpe |
|---|---|---|---|---|---|---|
| plain IBS (user's rule) | 1.82 / 1.03 / 1.92 | 3,410 | 115 | 0.54 / 1.05 / 2.83 | 1,437 | **1.59 / 1.11 / 2.62** |
| FILTER (only flow days) | 1.58 / 1.10 / 0.81 | 2,167 | 183 | 0.44 / 0.84 / 1.65 | 785 | 1.32 / 1.03 / 1.33 |
| SIZE2 pick (2 on flow days) | 1.69 / 1.11 / 1.26 | 4,973 | 127 | 0.41 / 1.13 / 2.27 | 1,933 | 1.42 / 1.18 / 1.98 |
What the flow filter removes (IBS trades on "flow due to SELL" days, 1 MNQ each): p1 165 trades, avg $74; p2+p3 97
trades, avg $123 - versus the kept "flow due to BUY" days: p1 86 trades, avg $148; p2+p3 40, avg $193. So on the
Nasdaq the flow days ARE the better dips (about double per trade), before and after the pick period. On the S&P it is
mixed: p1 the flow days were worse (avg $9 vs $29), p2+p3 better ($155 vs $77). The removed trades are still
profitable, so dropping them (FILTER) loses money and Sharpe; doubling the flow days (SIZE2) adds dollars ($4,973 vs
$3,410 a year on MNQ) at a LOWER Sharpe than plain IBS in p1 and p3. Deeper cuts (signal <= -0.5% / -1%) pick even
bigger MNQ dips ($269 / $400 a trade in p1) but are rare (33 / 8 trades in 9 years) and lost on the S&P in p1.

## Money (pick, real costs, dollars per POSITION of 1 or 2 contracts)
| | MNQ | MES |
|---|---|---|
| $ a year | **$4,973** | **$1,933** |
| average $ per position / per contract | $168 / $127 | $69 / $53 |
| positions (contracts) | 388 (514) | 369 (474) |
| worst month / worst drop | -$5,470 / -$7,103 | -$2,545 / -$5,365 |
| longest losing streak | 5 | 3 |
| without the best 1% | $54,797 of $65,041 | $19,950 of $25,282 |
| 2x cost / bad fills, $ a year | $4,885 / $4,894 | $1,797 / $1,752 |
| NNQ view (2.24 pts, $0.20/pt) | $488 a year | - |
| 0.005% / 0.02%, Sharpe all | 1.50 / 1.47 | 0.76 / 0.72 |
| hold (sessions) mean / median / max | 2.6 / 2 / 11 | 2.6 / 2 / 12 |
All buys. 2020 alone made $21,922 of the MNQ total (COVID dips with 2 contracts). MES lost in 2018 (-$2,682).

## Luck tests
- t-test on R (757 positions NQ+ES, mean +0.39 R, t 5.89): Bonferroni x 285,375 = **0.002 - PASS** (this is mostly the
  IBS edge itself, which is strong per trade).
- Trade-order MC: worst drop real order 25.9 R, typical 22.8 R, 95% range 16.1-35.2 R.
- Day-shift placebo: real 1.37 vs placebo median 0.89; single p 0.052, family-wise over the idea 0.075, over all 136
  t4 versions 0.12 - FAIL. Deflated Sharpe 0.08 - FAIL. Random-walk run: no edge (SYNTHETIC.md, incl. 20 extra walks).
- Pass bar otherwise met: Sharpe >= 0.5 and profit in p2/p3, 0.02%, >= 30 trades a period (485 / 196 / 76 pooled).
  Confirmation markets not run (not a full survivor).

## Plain-words verdict
The pension-flow signal really does point at the better-paying Nasdaq dips, and it held after 2021. But the user's
plain IBS is already better on quality; this version is "plain IBS plus a second contract on flow days" - more money
and bigger drops, not a better rule. Use it only if the user wants to size IBS up on some days.

## How the user places it from Sydney
Same as IBS: one order at the 16:00 New York close (about 08:00 Sydney Nov-Mar by hand; 06:00 Apr-Oct needs an alert
or a broker close order). The flow signal needs SPY and IEF closes at 16:00 (the script reads them). Stop rests.
