# Four slow momentum rules (research thread top 4: M04, M07, M02, M06) on MNQ - RESULTS (2026-12-26)

Rules, versions, costs and pass bar exactly as in DECLARATION.md (committed before any data was read), with its dated
addenda: no MACD benchmark (the user's choice), the 15-rule extension, the open details written before any run, and the
lab assistant's pass-bar labels. NQ/MNQ only. Data: Dukascopy Nasdaq-100 minutes, 3 Dec 2012 - 31 Dec 2025, as daily
18:00-17:00 New York bars; Yahoo ^NDX daily from Oct 1985 only to warm up the indicators. **2026 was never read.**
This file covers the declared main test of all four rules, and the extension grid of M04 and M07. The extension of
M02 and M06 is the mom4e tester's (M02/extension.csv, M06/extension.csv, their EXTENSION.md).

## In plain words
- All four rules are slow trend followers on DAILY candles. They hold 0, 1 or 2 MNQ, sized so that calm markets get
  more contracts and wild markets fewer. They decide after the daily close and trade at the next open. They change the
  number of contracts only 7 to 12 times a year, so costs hardly matter.
- **They all make money, in every period, at real MNQ costs: all 18 versions are positive in 2013-21, 2021-24 and
  2024-25.** They also made money on the old years 1993-2012, which the lab never mined.
- **But they are mostly "long the Nasdaq most of the time".** On shuffled markets (each year's own daily moves put in
  random order, so there is no real trend timing to find), the same rules usually score just as well. A random walk
  with the Nasdaq's drift gives them a Sharpe of about 0.73 too. So the luck tests fail for all four: this is not a
  proven timing edge.
- **M07 (AHL sigmoid, slower setting) is the best.** Sharpe 1.01 / 0.89 / 1.06 and about $3,750 a year on the main sizing.
  It beats simply holding 1 MNQ on risk (whole span 0.99 vs 0.90, and better in both later periods), with a smaller
  worst drop ($8,700 vs $11,800) and only 61% of days in the market. It also beats #54.
- **M06 (cubic, slower setting)** is close behind: 0.91 / 1.09 / 0.92, about $4,470 a year (the most dollars, because it
  often holds 2 MNQ). It beats holding on the whole span (0.95 vs 0.90) and in 2021-24, but is a hair below in 2024-25
  (0.92 vs 0.94).
- **M02 (breakout)** earns about $3,100 a year but is below holding (0.70 vs 0.90). **M04 (dynamic speed)** is the
  weakest: Sharpe under 0.5 in both later periods. It is a NEAR-MISS.

| | Sharpe 2013 - Sep 2021 (p1) | Oct 2021 - Jul 2024 (p2) | Aug 2024 - Dec 2025 (p3) | whole span | $ a year (1 MNQ, main sizing) | worst drop | beats holding MNQ? | lab label |
|---|---|---|---|---|---|---|---|---|
| M04 Dynamic speed (pick: slow 315, fast 21) | 0.87 | 0.34 | 0.43 | 0.72 | 2,488 | 11,240 | no | NEAR-MISS - failed p2/p3 Sharpe 0.5 (and luck) |
| M07 AHL sigmoid (pick: scale 2) | **1.01** | **0.89** | **1.06** | **0.99** | 3,749 | 8,658 | **yes** (all three) | PASSED all but luck test |
| M02 Breakout (pick: slow set 80/160/320) | 0.74 | 0.69 | 0.50 | 0.70 | 3,115 | 10,186 | no | PASSED all but luck test |
| M06 Cubic (pick: scale 2) | 0.91 | 1.09 | 0.92 | 0.95 | 4,467 | 8,661 | whole span and p2 yes, p3 no (0.92 vs 0.94) | PASSED all but luck test |
| Buy and hold 1 MNQ | 1.05 | 0.53 | 0.94 | 0.90 | 3,411 | 11,768 | - | benchmark |
| #54 momentum cross (4h, k 50, z 0.5, long) | 0.86 | 0.74 | 1.00 | 0.84 | 2,409 | 5,948 | no | benchmark (testing page) |

"Main sizing" = B = 1: round(exposure) MNQ, so 0, 1 or 2 contracts. Sharpe is from daily mark-to-market P&L (as % of one
contract's value) at real MNQ cost. "Beats holding" = whole-span Sharpe above holding AND not below it in p2 and p3
(both facts shown, addendum). Beating #54: M07 and M06 yes (0.99 and 0.95 vs 0.84); M04 and M02 no.

## Pass bar (CLAUDE.md item 8, read as in the declaration's clarification: Sharpe >= 0.5 in BOTH p2 and p3)
| Item | M04 | M07 | M02 | M06 |
|---|---|---|---|---|
| First screen: p1 robust score >= 0.3 at real cost | 0.88 pass | 0.89 pass | 0.68 pass | 0.85 pass |
| Old-years gate, 1993 - Nov 2012, as sent, 0.02% (holding: 0.49) | 0.59 alive | 0.55 alive | 0.54 alive | 0.44 alive |
| Sharpe >= 0.5 in p2 and p3 (real cost) | **0.34 / 0.43 FAIL** | 0.89 / 1.06 pass | 0.69 / 0.505 pass (just) | 1.09 / 0.92 pass |
| Positive in p2 and p3 | pass | pass | pass | pass |
| Positive at 0.02% cost (p1 / p2 / p3) | 0.88 / 0.33 / 0.43 pass | 1.01 / 0.89 / 1.05 pass | 0.74 / 0.68 / 0.50 pass | 0.91 / 1.08 / 0.92 pass |
| Slot shuffle, daily (702 draws), family-wise over 18 | p 1.00 FAIL | p 0.79 FAIL | p 1.00 FAIL | p 0.91 FAIL |
| Slot shuffle, 4h moves (202 draws), family-wise over 66 | p 1.00 FAIL | p 0.88 FAIL | p 1.00 FAIL | p 0.95 FAIL |
| Day-shift placebo (1,000 draws): single / family-wise over 18 | 0.68 / 0.90 FAIL | 0.04 / 0.19 FAIL | 0.63 / 0.94 FAIL | 0.05 / 0.29 FAIL |
| Bonferroni t-test on daily P&L (x 186 versions) | t 2.61, p 1.0 FAIL | t 3.58, p 0.065 FAIL (just) | t 2.55, p 1.0 FAIL | t 3.43, p 0.11 FAIL |
| Deflated Sharpe (all 288,554 lab trials; needs 0.95) | 0.83 FAIL | 0.97 pass | 0.81 FAIL | 0.96 pass |
| Random-walk run shows no edge | yes | yes | yes | yes |
| **Label** | **NEAR-MISS - failed p2/p3 Sharpe 0.5** | **PASSED all but luck test** | **PASSED all but luck test** | **PASSED all but luck test** |

Fills: there are no limit or target orders (every order is at the next open after a close), so the TradingView way of
counting fills and the strict lab way give the same result. There are no filters in these rules, so there is no
"what the filter removes" split (CLAUDE.md item 6).
M02 note: its p3 Sharpe is 0.505 at real cost (0.502 at 0.02%), right on the 0.5 line.

## All 18 declared versions (daily, long only, B = 1, real MNQ cost) - files <rule>/versions.csv
All 18 are positive in p1, p2, p3 and over the whole span (18 / 18 / 18 / 18). The four as-sent settings are all positive
too. Sharpe barely moves between real cost and 0.02%.

| Version | robust p1 | p1 | p2 | p3 | whole | 0.02% whole | $ a year | worst drop | changes p1 |
|---|---|---|---|---|---|---|---|---|---|
| M04_1D_slow189_fast21_L | 0.85 | 0.84 | 0.65 | 1.03 | 0.82 | 0.82 | 3,081 | 8,824 | 165 |
| M04_1D_slow189_fast42_L | 0.82 | 0.86 | 0.65 | 0.98 | 0.83 | 0.83 | 3,048 | 8,770 | 148 |
| M04_1D_slow189_fast63_L | 0.76 | 0.70 | 0.68 | 0.83 | 0.71 | 0.71 | 2,687 | 8,321 | 140 |
| M04_1D_slow252_fast21_L (as sent) | 0.86 | 0.86 | 0.61 | 0.43 | 0.76 | 0.76 | 2,687 | 11,240 | 152 |
| M04_1D_slow252_fast42_L | 0.84 | 0.88 | 0.53 | 0.40 | 0.75 | 0.75 | 2,569 | 11,277 | 134 |
| M04_1D_slow252_fast63_L | 0.76 | 0.72 | 0.56 | 0.25 | 0.64 | 0.64 | 2,214 | 11,240 | 125 |
| M04_1D_slow315_fast21_L **pick** | 0.88 | 0.87 | 0.34 | 0.43 | 0.72 | 0.72 | 2,488 | 11,240 | 131 |
| M04_1D_slow315_fast42_L | 0.85 | 0.89 | 0.26 | 0.40 | 0.72 | 0.72 | 2,366 | 11,277 | 114 |
| M04_1D_slow315_fast63_L | 0.78 | 0.74 | 0.29 | 0.25 | 0.60 | 0.60 | 2,006 | 11,240 | 105 |
| M07_1D_pairs4/12-8/24-16/48_L | 0.72 | 0.67 | 1.06 | 0.78 | 0.77 | 0.77 | 3,412 | 8,258 | 173 |
| M07_1D_pairs8/24-16/48-32/96_L (as sent) | 0.82 | 0.78 | 0.87 | 0.95 | 0.82 | 0.82 | 3,418 | 10,631 | 101 |
| M07_1D_pairs16/48-32/96-64/192_L **pick** | 0.89 | 1.01 | 0.89 | 1.06 | 0.99 | 0.99 | 3,749 | 8,658 | 81 |
| M02_1D_lb20-40-80_L | 0.60 | 0.58 | 1.06 | 0.49 | 0.67 | 0.67 | 2,907 | 8,492 | 189 |
| M02_1D_lb20-40-80-160-320_L (as sent) | 0.65 | 0.62 | 1.11 | 0.52 | 0.71 | 0.71 | 3,066 | 8,428 | 148 |
| M02_1D_lb80-160-320_L **pick** | 0.68 | 0.74 | 0.69 | 0.50 | 0.70 | 0.70 | 3,115 | 10,186 | 65 |
| M06_1D_h8-16-32-64-128_L | 0.79 | 0.77 | 1.17 | 0.54 | 0.82 | 0.82 | 3,636 | 8,326 | 175 |
| M06_1D_h16-32-64-128-256_L (as sent) | 0.83 | 0.80 | 1.09 | 0.63 | 0.83 | 0.83 | 4,007 | 8,471 | 108 |
| M06_1D_h32-64-128-256-512_L **pick** | 0.85 | 0.91 | 1.09 | 0.92 | 0.95 | 0.94 | 4,467 | 8,661 | 75 |

The M04 pick (slow 315) sits at the edge of its grid. Its p2/p3 are weak, while the slow-189 row is stronger later
(0.65 / 1.03), but picking is on p1 only. For M07 and M06 the slowest scale won (scale 2 is the grid edge too).

## The picks in dollars (1 MNQ, main sizing B = 1, real cost, Dec 2012 - Dec 2025)
| | M04 | M07 | M02 | M06 | Hold 1 MNQ |
|---|---|---|---|---|---|
| $ a year | 2,488 | 3,749 | 3,115 | 4,467 | 3,411 |
| worst month | -5,418 | -3,100 | -5,450 | -3,845 | -4,019 |
| worst drop (daily mark to market) | 11,240 | 8,658 | 10,186 | 8,661 | 11,768 |
| longest losing streak: positions / months | 6 / 4 | 3 / 3 | 2 / 4 | 3 / 3 | - |
| $ a year without the best 1% of days (34 days) | 3 | 394 | -555 | 722 | 491 |
| days in the market | 87% | 61% | 80% | 79% | 100% |
| contracts held on average (when in) | 1.11 (1.28) | 0.87 (1.43) | 1.33 (1.67) | 1.25 (1.59) | 1 |
| contract changes a year | 12.4 | 8.6 | 7.3 | 7.3 | - |
| positions (flat to flat) a year / median length | 1.8 / 18 days | 2.4 / 50 days | 1.0 / 203 days | 0.8 / 301 days | - |
| buys vs sells | long only (no sells) | long only | long only | long only | - |
| 2x cost / bad fills (+2 ticks a side) whole Sharpe | 0.71 / 0.72 | 0.98 / 0.98 | 0.70 / 0.70 | 0.94 / 0.94 | - |
| NNQ view (2.25 pts, $0.20/pt): $ a year | 247 | 374 | 311 | 446 | - |
| finer sizing B = 5 (per contract): Sharpe p1/p2/p3 (whole), $ a year | 0.92/0.75/0.68 (0.86), 2,842 | 1.01/1.04/0.98 (1.01), 3,793 | 0.78/0.91/0.55 (0.78), 3,559 | 0.95/1.09/1.00 (0.98), 4,547 | - |
| long AND short (report only): Sharpe whole; shorts $ total | 0.59; -1,725 | 0.82; -4,678 | 0.59; -3,963 | 0.89; -1,410 | - |
| as sent (thread's own setting): p1/p2/p3, $ a year | 0.86/0.61/0.43, 2,687 | 0.78/0.87/0.95, 3,418 | 0.62/1.11/0.52, 3,066 | 0.80/1.09/0.63, 4,007 | - |
| daily correlation with holding / with #54 | 0.77 / 0.55 | 0.59 / 0.45 | 0.69 / 0.52 | 0.67 / 0.51 | - |

- Without the best 1% of days almost nothing is left, and the same is true of holding ($491 a year). That is how
  long-only trend holdings work: a few big up days carry the result.
- Shorts lose for all four rules (Nasdaq rose about 9-fold), so long only is right as the main version.
- Trade-order reshuffles (10,000): on calendar months the worst drop range (5% - 95%) is M04 $5,950 - $14,000, M07 $3,440 -
  $8,200, M02 $7,480 - $17,700, M06 $4,960 - $12,000 (real drops 9,840 / 5,660 / 6,730 / 5,670 on closed months).
  Plan for drops up to about the 95% figure. On positions (only 11-31 per rule) the range is narrow and not useful.
- Warm-up check (report only): with only 600 Yahoo warm-up bars instead of all of 1985-2012, M04 and M07 are unchanged;
  M02 0.76 / 0.72 / 0.39 and M06 0.96 / 0.91 / 0.64 (their expanding forecast scale depends on how much history there is).
  So on TradingView, with less history, M02 and M06 can differ a little.

Per year ($ on 1 MNQ, mark to market; Sharpe in brackets):

| Year | M04 | M07 | M02 | M06 | Hold 1 MNQ | #54 |
|---|---|---|---|---|---|---|
| Dec 2012 | -23 | -23 | 0 | -23 | -22 | 0 |
| 2013 | 1,522 (1.69) | 1,031 (1.68) | 2,253 (2.32) | 2,563 (2.38) | 1,321 (2.28) | 645 |
| 2014 | 1,355 (0.95) | 1,920 (1.57) | 1,854 (0.98) | 1,263 (0.74) | 1,363 (1.29) | 725 |
| 2015 | -124 (0.01) | -147 (-0.03) | -703 (-0.22) | -1,321 (-0.55) | 721 (0.54) | -599 |
| 2016 | -1,458 (-0.89) | -523 (-0.30) | -978 (-0.55) | 106 (0.08) | 465 (0.38) | -372 |
| 2017 | 5,362 (2.59) | 3,471 (2.43) | 6,127 (2.69) | 5,135 (3.03) | 3,063 (2.69) | 684 |
| 2018 | -1,637 (-0.39) | 2,338 (1.09) | -683 (-0.08) | -717 (-0.22) | -117 (0.07) | -320 |
| 2019 | 4,343 (1.62) | 4,473 (1.17) | 3,287 (0.99) | 4,414 (1.29) | 4,812 (1.99) | 3,220 |
| 2020 | 8,504 (1.82) | 8,055 (2.42) | 6,661 (1.00) | 9,176 (1.54) | 8,279 (1.27) | 8,094 |
| 2021 | 6,958 (1.17) | 272 (0.13) | 7,943 (0.92) | 8,353 (1.05) | 6,918 (1.34) | 4,560 |
| 2022 | -7,710 (-1.59) | -1,264 (-1.41) | -5,450 (-1.93) | -3,845 (-2.01) | -10,769 (-1.11) | -4,098 |
| 2023 | 5,296 (1.45) | 10,276 (1.44) | 5,162 (0.89) | 8,811 (1.43) | 11,730 (2.53) | 9,235 |
| 2024 | 7,415 (1.10) | 7,808 (0.95) | 10,997 (1.03) | 16,073 (1.51) | 8,420 (1.31) | 5,187 |
| 2025 | 2,740 (0.18) | 11,346 (1.20) | 4,265 (0.39) | 8,439 (0.77) | 8,432 (0.89) | 4,542 |

## Old-years gate (Yahoo ^NDX, 4 Jan 1993 - 30 Nov 2012, as-sent settings, long only, 0.02% a round trip)
| | Sharpe | 1993-99 | 2000-02 | 2003-07 | 2008-12 | days in market | verdict |
|---|---|---|---|---|---|---|---|
| M04 | 0.59 | 1.11 | -0.77 | 0.47 | 0.21 | 71% | alive |
| M07 | 0.55 | 1.08 | -0.71 | 0.28 | 0.37 | 58% | alive |
| M02 | 0.54 | 0.95 | 0.02 | 0.32 | 0.29 | 55% | alive |
| M06 | 0.44 | 0.83 | -0.58 | 0.29 | 0.19 | 56% | alive |
| Hold | 0.49 | 1.45 | -0.59 | 0.89 | 0.32 | 100% | - |
All four make money there, and three of four beat holding on Sharpe. But they still lost in the 2000-02 crash: a slow
trend rule is late out of a crash that starts from a long boom. Yahoo's ^NDX opens before about 2000 equal the previous
close, so there the next-open fill is in effect a fill at the signal close (stated in the addendum).

## Extension grid (M04, M07): daily / 4h x lookback scale 0.5 / 1 / 2 x long only / long-short (report beside the main)
Files: M04/extension.csv, M07/extension.csv, extension_M04_M07.json. The 4h versions have no warm-up (Dukascopy starts
Dec 2012, and only 192 4h bars exist before the Feb-May 2013 hole while the 4h vol needs 210), so they start trading
on 28 May 2013 or later. Each is picked per rule on the p1 robust score (scale neighbours, same bar size and direction).

| M04 extension | robust p1 | p1 | p2 | p3 | whole | $ a year | worst drop | changes p1 |
|---|---|---|---|---|---|---|---|---|
| 1D x0.5 L | 0.87 | 0.88 | 0.97 | 0.66 | 0.87 | 3,018 | 7,507 | 162 |
| 1D x1 L (= as sent) | 0.91 | 0.86 | 0.61 | 0.43 | 0.76 | 2,687 | 11,240 | 152 |
| 1D x2 L **pick** | 0.93 | 0.99 | -0.44 | 0.40 | 0.66 | 1,773 | 16,466 | 99 |
| 1D x0.5 / x1 / x2 LS | 0.72 / 0.81 / 0.82 | 0.78 / 0.65 / 0.99 | 0.79 / 0.45 / -0.71 | 0.30 / -0.07 / 0.40 | 0.72 / 0.52 / 0.57 | | | |
| 4h x0.5 / x1 / x2 L | 0.53 / 0.61 / 0.62 | 0.58 / 0.48 / 0.76 | 0.74 / 0.70 / 0.73 | 0.69 / 0.52 / 0.16 | 0.63 / 0.53 / 0.68 | 1,997 / 1,769 / 2,072 | | |
| 4h x0.5 / x1 / x2 LS | 0.10 / 0.24 / 0.28 | 0.16 / 0.04 / 0.53 | 0.67 / 0.54 / 0.70 | 0.16 / 0.36 / -0.22 | 0.28 / 0.20 / 0.47 | | | |

M04 extension pick (daily, slow 504, fast 42, long) **fails**: Sharpe -0.44 in 2021-24 (it stayed long through 2022 too
long), worst drop $16,500. Its 1D x0.5 (slow 126, fast 11) neighbour is the steadiest M04 of all (0.88 / 0.97 / 0.66),
but it was not the pick.

| M07 extension | robust p1 | p1 | p2 | p3 | whole | $ a year | worst drop | changes p1 |
|---|---|---|---|---|---|---|---|---|
| 1D x0.5 / x1 / x2 L | 0.72 / 0.82 / 0.89 | 0.67 / 0.78 / 1.01 | 1.06 / 0.87 / 0.89 | 0.78 / 0.95 / 1.06 | 0.77 / 0.82 / 0.99 | 3,412 / 3,418 / 3,749 | | |
| 1D x0.5 / x1 / x2 LS | 0.53 / 0.67 / 0.81 | 0.39 / 0.67 / 0.96 | 0.76 / 0.54 / 0.42 | 0.64 / 0.68 / 1.06 | 0.51 / 0.63 / 0.82 | | | |
| 4h x0.5 L | 0.90 | 0.88 | 0.64 | 0.11 | 0.72 | 2,184 | 8,850 | 626 |
| 4h x1 L | 0.93 | 0.92 | 1.02 | 0.13 | 0.84 | 2,822 | 6,487 | 392 |
| 4h x2 L **pick** | 0.95 | 0.99 | 0.65 | 0.57 | 0.86 | 2,941 | 10,149 | 298 |
| 4h x0.5 / x1 / x2 LS | 0.27 / 0.39 / 0.48 | 0.20 / 0.34 / 0.63 | 0.07 / 0.33 / 0.26 | -0.33 / 0.32 / 0.45 | 0.11 / 0.33 / 0.51 | | | |

M07 extension pick (4h candles, scale 2, long): 0.99 / 0.65 / 0.57 (whole 0.86), about $2,940 a year, worst drop $10,100,
0.02% cost 0.99 / 0.63 / 0.55. It would pass the p2/p3 >= 0.5 bar, but it is weaker than the daily main pick in every later
period, trades 4 times as often, and its luck tests fail too (4h shuffle family-wise p 1.00; placebo family-wise
0.69). The daily main pick stays the result.
Long-and-short versions are weaker than long only in both grids (the shorts lose).

## Luck tests (details: luck.json, random_walk.json)
- Slot shuffle, daily (as declared): 702 shuffles. Each year's daily moves (the overnight gap and the open-to-close move,
  together) are put in random order within that calendar year. The move across the 2013 hole stays in place, and the
  1985-2012 warm-up stays real. All 18 versions re-run at real cost; statistic = whole-span Sharpe. Best of 18 in each
  null: median 1.06, 95% 1.28. The picks' own null medians are 0.88 (M04), 0.86 (M07), 0.75 (M02) and 1.02 (M06), against
  real 0.72 / 0.99 / 0.70 / 0.95. **No version reaches family-wise p <= 0.05** (best single p 0.18, M07 pick).
- Slot shuffle, 4h moves (addendum): 202 shuffles. 4h moves are swapped within year x time-of-day slot and daily bars
  are rebuilt from them; all 66 versions (18 main + 48 extension of all four rules) re-run. No version reaches family-wise
  p <= 0.05. (The other testers' rules run on their own nulls; a bigger family can only raise p.)
- Day-shift placebo: 1,000 draws. Each draw moves every version's contract series by the same random share of its
  length (5-95%), so the time in market and the sizes stay but the timing is lost. M07 single p 0.04 and M06 0.05: the
  real timing beats most shifted copies (shifted median 0.65 and 0.74 vs real 0.99 and 0.95). But family-wise over the
  18 versions that is p 0.19 / 0.29: fail.
- Bonferroni t-test on daily net P&L, x 186 (every declared version of all 15 rules): M07 t 3.58 (p 0.065), M06 t 3.43
  (p 0.11), M04 2.61, M02 2.55 (p 1.0). On positions (flat to flat) all p_bonf = 1.0. Fail.
- Deflated Sharpe (Bailey and Lopez de Prado), counting all 288,554 trials (TRIALS.csv when the report ran, plus these 50) (spread of Sharpe across these 18
  versions 0.10): M07 0.97 and M06 0.96 (pass 0.95); M04 0.83 and M02 0.81 (fail). With 186 trials: M07 0.99, M06 0.99, M04 0.95,
  M02 0.94. This test only asks if the Sharpe is above zero after the many trials. It does not take away the drift, so it
  is weaker evidence than the shuffles.
- Random walk (60 paths each, 13 years + warm-up, zero cost): no drift: mean Sharpe of the 18 daily versions -0.04
  (largest |mean| / SE 2.7 of 18 versions), 4h long only -0.06, 4h long-short -0.05: **no edge invented**. With the
  Nasdaq's own drift and vol: daily versions 0.73 (path buy and hold 0.91), 4h long 0.62, 4h long-short 0.26. So drift
  alone explains most of what these rules earn. Tests: tests/test_mom4_rw.py (24 paths each way, both directions).

## How the user would place it from Sydney (daily candle, MNQ)
The daily futures candle closes at 17:00 New York and the market reopens at 18:00 New York. In Sydney time: close 09:00 /
reopen 10:00 (early Nov - early Mar), 08:00 / 09:00 (mid Mar - early Apr and early Oct - early Nov), 07:00 / 08:00
(Apr - Sep). So the user reads the new target after breakfast and, if the number of contracts changed (7-12 times a
year), places a market order before the reopen. No automation needed, nothing to do while asleep. The lab filled at the
next daily open. Note: the lab's CFD data has its last minutes at about 16:15 New York, so its "close" was about 16:15.
For most of 2015 - early 2018 it has no overnight minutes, so its "next open" was about 02:00 New York in those years. A
TradingView run will differ most there.

## Notes on the data and the build
- Bars: 3,313 daily bars (18:00-17:00 New York, built by joining the 18:00-anchored 4h bars; identical to the
  momentum-cross study's daily bars) and 17,941 4h bars. Warm-up: 6,852 Yahoo ^NDX daily rows from Oct 1985, multiplied by
  one constant so they join the NQ level on 3 Dec 2012. Positions are closed at the last close before the Feb - May 2013
  hole (the rules' own values still see the 3-month jump as one daily move: a slightly higher vol for a few weeks).
- Contracts = round half up (as Pine). Each contract changed pays half a round trip (0.56 points real MNQ).
- The research thread's code is used unchanged (scripts/research_bots/momentum4/mom4_rules.py). Tests check it against
  hand cases and an independent loop version of each formula, and check that no value changes when later bars are
  removed (no look-ahead). The Pine scripts are copies of plain-loop replicas (mom4_four.pine_*), tested to match the
  pandas code.
- Code: scripts/research_bots/momentum4/mom4_core.py (shared helpers), mom4_four.py, mom4_rules.py, mom4_run.py.
  Tests: tests/test_mom4_core.py, tests/test_mom4_rules.py, tests/test_mom4_rw.py.
- Files: <rule>/versions.csv (main grid), M04 and M07 extension.csv and candidate.pine, grid_summary.json,
  pick_reports.json, benchmarks.json, gate_1993_2012.json, extension_M04_M07.json, luck.json, random_walk.json.
- TRIALS.csv: 50 rows in one append (bot mom4: 18 main + 24 extension + 4 gate + 4 pick reports).

## Scripts
- M04/candidate.pine: "NEAR-MISS - failed p2/p3 Sharpe 0.5 - PA Lab M04 Dynamic speed (MNQ daily, long) - UNTESTED - needs
  to be backtested". Lab pick slow 315 / fast 21, inputs for the scale (0.5 / 1 / 2), direction and 4h use.
- M07/candidate.pine: "PASSED all but luck test - PA Lab M07 AHL sigmoid (MNQ daily, long) - UNTESTED - needs to be
  backtested". Lab pick scale 2, inputs for scale, direction and 4h use.
- M02 and M06 scripts: by the mom4e tester (with their extension).
Both: Pine v6, daily chart, any stock or futures symbol, decided on completed bars at the close and filled at the next
open (process_orders_on_close = false), Position size Auto = round(exposure x B) contracts on futures / exposure x
equity on stocks, margin 0, History symbol Auto = NQ1! on MNQ / NNQ (MNQ1! history only starts in 2019), gold / ASX
header line. No compiler here: read back line by line.
