# Idea 22 - Weekly Flush (weekly IBS dip) - RESULTS (R7-T4, 2026-12-22)

**Status: NEAR-MISS - passed the first screen and every money test, failed the luck tests and missed the 30-trade
count in p3 by one (29 pooled).** Script: candidate.pine (titled with that status). Numbers: REPORT_DATA.md.

## The rule (as declared, the p1 pick)
At the 16:00 New York close of the last full session of the week (normally Friday): weekly IBS = where the week
closed inside its regular-hours high-low range. If it is below 0.25 (bottom quarter), buy 1 at that close. Sell at the
first later daily close above the 5-day average, or at the 10th close. No stop (the pick; the 3 x ATR stop versions
were worse). Pick theta 0.25 | z 0 | exit SMA5 | no stop | no target.

## Steps
- Gate, Yahoo 1993-2012: survives - all 32 versions positive at 0.02% on ^NDX and ^GSPC (main: Sharpe 0.17 / 0.37).
- Stage 2, Dukascopy Dec 2012 - Dec 2025, 32 versions, judged pooled NQ + ES: versions positive p1 32/32, p2 20/32,
  p3 32/32. The SMA5 exit beat the midpoint exit everywhere; no stop beat a 3 x ATR stop; a 2 x ATR target changed little.
- Pick (robust score 0.99): pooled real-cost Sharpe **1.07 / 0.81 / 1.82** (p1 / p2 / p3).
  Nasdaq 0.96 / 0.97 / 1.65; S&P 1.03 / 0.40 / 1.94 (the S&P was weak in 2021-24).

## Money (1 contract, real costs: MNQ 1.12 pts, MES 0.75 pts a round trip)
| | MNQ | MES |
|---|---|---|
| $ a year (13.1 years) | **$1,711** | **$1,035** |
| average $ per trade | $162 | $109 |
| trades (Dec 2012 - Dec 2025) | 138 (about 10 a year) | 124 |
| worst month / worst drop | -$1,995 / -$2,542 | -$1,164 / -$1,980 |
| longest losing streak | 4 | 4 |
| without the best 1% of trades | $17,572 of $22,379 | $10,844 of $13,538 |
| win rate | 71% | 81% |
| 2x cost / "bad fills" (+2 ticks a side) $ a year | $1,687 / $1,690 | $999 / $988 |
| NNQ view (2.24 pts a round trip, $0.20/pt) | $169 a year, $16 a trade | - |
| 0.005% / 0.02% cost, Sharpe all years | 1.07 / 1.05 | 1.05 / 1.02 |
| hold (sessions) mean / median / max | 3.2 / 3 / 9 | 3.0 / 2 / 10 |
All trades are buys (no sells). Losing year: 2018 (MNQ -$1,218, MES -$1,464); best 2025 (+$7,575 MNQ).
Per year MNQ: 2013 161, 2014 432, 2015 417, 2016 712, 2017 287, 2018 -1,218, 2019 213, 2020 4,329, 2021 3,426,
2022 1,761, 2023 1,830, 2024 2,200, 2025 7,575. Costs hardly matter (big average trade).

## Does it add anything to the user's daily IBS?
Yes, mostly new trades: only 27% (MNQ) / 24% (MES) of its entries are on days the daily IBS rule also enters; the
other 101 MNQ trades made $21,082 of its $22,379 (avg $209). Half of its signal days have a daily IBS below 0.2, but
the daily rule is often already in a trade then. Plain IBS on the same data is still the better rule on its own
(MNQ 1.82 / 1.03 / 1.92, $3,410 a year). Holding the Nasdaq: Sharpe 1.11 / 0.53 / 0.96 - the weekly flush beats it in
p2 and p3 while being in the market only ~25% of days.

## Luck tests
- t-test on R (262 trades, mean +0.39 R, t 5.05): p < 0.0001 alone, but Bonferroni x 285,375 trials = 0.24 - FAIL.
- Trade-order Monte Carlo (10,000): worst drop real order 10.0 R, typical 9.8 R, 95% range 7.8-15.3 R.
- Day-shift placebo (609 shifts): real 1.12 vs placebo median 0.70 (long-only drift), single p 0.12, family-wise
  over the idea 0.21, over all 136 t4 versions 0.41 - FAIL.
- Deflated Sharpe 0.002 (needs 0.95) - FAIL. Random-walk run: no edge (SYNTHETIC.md).
- Pass bar: Sharpe >= 0.5 and profit in p2 and p3 YES; 0.02% YES; >= 30 trades a period NO (p3 29 pooled; MNQ alone
  16); luck NO. Confirmation markets not run (not a full survivor).

## How the user places it from Sydney
One order at the Friday 16:00 New York close = Saturday about 08:00 Sydney (Nov-Mar, by hand) or 06:00 (Apr-Oct:
TradingView alert to the broker, or a broker market-on-close order placed Friday evening Sydney). The exit is also a
16:00 close order (07:00-08:00 Sydney in summer). No resting stop in the pick.
