# Does low gamma make three trend rules better? (rules C, D, E) - NO. No script was written.
(tester gvB, 2 Jan 2027; rules in ../DECLARATION.md; nothing from 2026 read; not run on TradingView)

**Plain answer.** Trading the lab's two trend scripts (#7 noise area and #71 early trend) only on "gas pedal" days made them worse. Both earned less money, and the
worst drop got bigger, not smaller. The last-half-hour trade did get better after days when gamma closed below zero, in the direction the research paper
says, but only to about $142 a year on 1 MNQ, and that could be luck. The stand-in a TradingView script would use gave $13 a year. Keep #7 and #71 as they are.

| 1 MNQ, real costs, Dec 2012 - Dec 2025 | Every day | Only gas days (the pick) | Only gas days, stand-in |
|---|---|---|---|
| **C** Last half hour | -$526 a year | $142 (after gamma below 0) | $13 |
| **D** #7 noise area | $1,291 a year, worst drop $2,028 | $365, worst drop $3,960 (lowest quarter) | $598, $2,885 |
| **E** #71 early trend | $1,098 a year, worst drop $1,153 | $353, worst drop $1,575 (lowest quarter) | $281, $1,367 |

None of these rules has a price target, so the strict count and the TradingView way are the same trades. Every Sharpe below is both.

## The picks (picked on Dec 2012 - Sep 2021 only)

| | C: after gamma below zero | D: #7, lowest quarter | E: #71, lowest quarter |
|---|---|---|---|
| p1 robust score (0.3 needed) | -0.01 | 0.32 | 0.62 |
| Sharpe p1 / p2 / p3 | 0.13 / 0.43 / 0.55 | 0.22 / -0.10 / 0.89 | 0.44 / 0.62 / 0.63 |
| the same rule every day | -0.58 / 0.22 / -1.81 | 0.30 / 1.44 / 1.19 | 0.84 / 1.49 / 1.02 |
| Whole span: pick / every day | 0.22 / -0.51 | 0.27 / 0.70 | 0.50 / 1.02 |
| Stand-in, p1 / p2 / p3 / whole | 0.17 / 0.27 / -0.77 / 0.11 | 0.05 / 0.52 / 1.21 / 0.35 | 0.06 / 0.93 / 0.50 / 0.33 |
| $ a year p1 / p2 / p3 | $33 / $398 / $303 | $148 / -$48 / $2,548 | $223 / $580 / $716 |
| Trades p1 / p2 / p3, a year | 147 / 133 / 9, 22 | 370 / 136 / 51, 43 | 108 / 47 / 17, 13 |
| $ a trade, win rate | $6.41, 53% | $8.58, 41% | $26.88, 45% |
| Held (median) | 30 minutes | 61 minutes | 199 minutes |
| Worst drop, worst month, losing streak | $1,692, -$544, 8 | $3,960, -$1,196, 10 | $1,575, -$328, 10 |
| Total, without the best 1% of trades | $1,852, $302 | $4,779, -$1,789 | $4,623, $3,280 |
| Buys / sells | $1,762 / $89 | $3,383 / $1,396 | $1,758 / $2,865 |
| Sharpe at 2x cost / bad fills / 0.005% / 0.02% | 0.12 / 0.13 / 0.28 / 0.18 | 0.13 / 0.14 / 0.36 / 0.23 | 0.43 / 0.44 / 0.55 / 0.48 |
| 1 NNQ, $ a year | $9 | $27 | $32 |
| **Label** | **FAILED - first screen** | **NEAR-MISS - failed Oct 2021-Jul 2024 and luck; the filter makes #7 worse** | **NEAR-MISS - too few trades and luck; the filter makes #71 worse** |

Holding 1 MNQ the whole time: $3,382 a year, Sharpe 0.91, worst drop $11,785.

## Does gamma help? The four controls
"Beats" = a higher whole-span Sharpe AND more dollars a trade (for control 1 also more dollars a year per dollar of worst drop). All four are needed.

| Sharpe, $ a trade | C | D | E |
|---|---|---|---|
| The pick | 0.22, $6 | 0.27, $9 | 0.50, $27 |
| (1) every day | -0.51, -$2: beaten | 0.70, $10: NOT beaten | 1.02, $22: NOT beaten |
| (2) the opposite days | -0.88, -$3: beaten | 0.11, $4: beaten | 0.16, $7: beaten |
| (3) the same split by VIX | 0.09, -$1: beaten | 0.25, $11: NOT beaten | 0.35, $23: beaten |
| (4) gamma labels shuffled in 20-day blocks | p 0.080: NOT beaten | p 0.60: NOT beaten | p 0.47: NOT beaten |
| Random days, same number each year | p 0.31 | p 0.80 | p 0.67 |
| **Does gamma help?** | **No** (close, but too small and maybe luck) | **No** | **No** |
| Stand-in: (1) (2) (3) (4) | yes yes yes no (p 0.14) | no yes yes no (p 0.49) | no yes no no (p 0.79) |
| **Does the stand-in help?** | **No** | **No** | **No** |

- A random pick of the same number of days did better than the gas days in about 8 of 10 tries for #7, and 2 of 3 for #71.
- None of the other versions passes either (table below). The best-looking, #71 with the stand-in's gas half, has Sharpe 0.97 against 1.02 for every day, and earns
  $828 a year against $1,098. It trades better days on average ($31 a trade against $22) but gives up more money than it saves in drop ($1,140 against $1,153).
- On the years not used to pick (Oct 2021 on): C 0.43 against -0.39 every day; D 0.35 against 1.32; E 0.62 against 1.35.

## What the filter removes (known before the open, so nothing is hindsight)

| | Trades kept | made | Trades removed | made |
|---|---|---|---|---|
| C | 289 | $1,852 ($6 each) | 2,816 | -$8,737 (-$3 each) |
| D | 557 | $4,779 ($9 each) | 1,216 | $12,109 ($10 each) |
| E | 172 | $4,623 ($27 each) | 488 | $9,734 ($20 each) |

For #7 and #71 the filter throws away winning trades. For C it throws away losing ones, but any rule that skips most days of a losing trade would do that.

## All versions, 1 MNQ

| | p1 | p2 | p3 | whole | trades | $ a year | worst drop |
|---|---|---|---|---|---|---|---|
| **C** every day | -0.58 | 0.22 | -1.81 | -0.51 | 3105 | -$526 | $8,347 |
| gamma below 0 (PICK) | 0.13 | 0.43 | 0.55 | 0.22 | 289 | $142 | $1,692 |
| lower half (closest to the source) | -0.16 | 0.23 | -1.25 | -0.18 | 1384 | -$260 | $4,954 |
| lowest quarter | -0.02 | -0.04 | -0.53 | -0.07 | 702 | -$178 | $4,462 |
| **D** #7 every day | 0.30 | 1.44 | 1.19 | 0.70 | 1773 | $1,291 | $2,028 |
| gamma below 0 | -0.66 | -0.34 | 0.88 | -0.26 | 236 | -$38 | $4,310 |
| lower half (closest to the source) | 0.42 | 0.72 | 1.27 | 0.62 | 950 | $882 | $2,340 |
| lowest quarter (PICK) | 0.22 | -0.10 | 0.89 | 0.27 | 557 | $365 | $3,960 |
| **E** #71 every day | 0.84 | 1.49 | 1.02 | 1.02 | 660 | $1,098 | $1,153 |
| gamma below 0 | -0.72 | 0.50 | -1.09 | -0.32 | 73 | -$88 | $1,864 |
| lower half (closest to the source) | 0.81 | 1.08 | 0.61 | 0.85 | 329 | $670 | $1,140 |
| lowest quarter (PICK) | 0.44 | 0.62 | 0.63 | 0.50 | 172 | $353 | $1,575 |

Made money over the whole span: C 1 of 3, D 2 of 3, E 2 of 3. The neighbour score depends on the order the regimes are written in (below zero, half, quarter);
ordered by size instead (half, quarter, below zero), D and E would pick the half. That fails the same controls.

## Dollars per year (kept / removed by the filter)

| | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C kept | 19 | -14 | 45 | -4 | -26 | 239 | 172 | 432 | -922 | 1,412 | 73 | -5 | 430 |
| C removed | -303 | -383 | -426 | -506 | -686 | 97 | -765 | -87 | 1,179 | 918 | -806 | -2,655 | -4,392 |
| D kept | -80 | -293 | 416 | 186 | 22 | 1,535 | 392 | -1,113 | 825 | 697 | -1,195 | -975 | 4,362 |
| D removed | -126 | 277 | -176 | -131 | 167 | 513 | -332 | 839 | 673 | 3,835 | 1,380 | 4,908 | 284 |
| E kept | -16 | -183 | 604 | 203 | 26 | 419 | -72 | -217 | 2,260 | 1,099 | -220 | -123 | 845 |
| E removed | -17 | 224 | 65 | -17 | 175 | 151 | 565 | 1,224 | 1,057 | 3,279 | 374 | 2,955 | -302 |

## S&P 500 (1 MES, same picks unchanged)

| | Sharpe p1 / p2 / p3 | whole: pick / every day | $ a year | $ a trade | worst drop | Does gamma help? |
|---|---|---|---|---|---|---|
| C | 0.18 / 0.13 / 0.85 | 0.20 / -0.79 | $105 | $4.59 | $936 | passes the four controls (p 0.035); the stand-in does not (p 0.059) |
| D | -0.27 / 0.37 / 0.74 | -0.01 / 0.18 | $68 | $1.51 | $2,888 | No |
| E | -0.18 / -0.08 / 1.16 | -0.01 / -0.19 | $29 | $2.26 | $2,102 | No |

C on the S&P is the one place where real gamma passes all four controls, and it is exactly the market, time and direction of the paper (Baltussen et al.). It is worth
knowing, but it is not a strategy: $105 a year, Sharpe 0.20, and it cannot be built on TradingView because the stand-in loses it. On NQ + ES together
there were 12 such verdicts on the picks, so one pass at p 0.035 is not surprising.

## How big is the gamma effect, and could the test have seen it?
Result per trade on gas days minus opposite days, in hundredths of a percent (1 = 2.5 points at Nasdaq 25,000), with the 95% range:

| | Nasdaq | S&P |
|---|---|---|
| C, below zero against above | +4.7 (-3.3 to +12.9) | +4.5 (-2.8 to +12.0) |
| D, lowest against highest quarter | +2.4 (-4.9 to +10.1) | +0.8 (-5.4 to +6.9) |
| E, lowest against highest quarter | +9.6 (-4.2 to +23.5) | +5.3 (-6.6 to +17.6) |

The ranges are wide. A small real effect of a few hundredths cannot be ruled out; what can be said is that filtering on it does not make these rules better. The paper's
own effect is of the same small size.

**Seen along the way, not a result.** On the days after gamma closed BELOW ZERO, the early trend rule lost: -$16 a trade over 73 trades on MNQ and -$34 over 70 on MES, and
#7 lost a little too. That is the opposite of "below it, moves run". Nobody asked this question before looking, it was the worst of several groups, and the trades are few, so it
must not be used as a filter without a fresh test.

## Luck tests (the picks)

| | C | D | E |
|---|---|---|---|
| Shuffled market, 500 draws: alone / 3 versions of the rule / my 9 versions | 0.076 / 0.084 / 0.40 | 0.040 / 0.11 / 0.32 | 0.008 / 0.030 / 0.064 |
| The same, stand-in: alone / 9 versions | 0.18 / 0.67 | 0.020 / 0.18 | 0.038 / 0.22 |
| t-test on % with the allowance for 81 versions | 1.0 (0.44 before) | 1.0 (0.37) | 1.0 (0.077); on R 1.0 (0.016) |
| Best of 3 versions against shuffled gamma labels | 0.10 | 0.28 | 0.17 |
| Trade order reshuffled 10,000 times: worst drop median, 95% | $1,717, $2,728 | $2,826, $4,434 | $1,236, $1,988 |
| Deflated Sharpe over 81 versions (0.95 needed) | 0.31 | 0.00 | 0.00 |

The shuffled-market test asks whether the trend rule is real, not whether gamma helps: #7 and #71 on every day both score p 0.002 there (alone).
Over all 81 versions, with tester gvA's 500 draws of A and B (made on a different minute grid, so joined draw by draw as if separate): C 0.84, D 0.77, E 0.23. Fails.
The deflated Sharpe is harsh here, because the three versions of a rule differ a lot from each other.
Random walk (4 made-up 10-year markets): Sharpe before costs C -0.11, D 0.04, E -0.12; after costs -0.65, -0.21, -0.23. No edge, as it should be.

## Checks
- **#7 and #71 reproduce.** #7: 1,773 trades, Sharpe 0.30 / 1.44 / 1.19, whole 0.70, $1,291 a year, worst drop $2,028, every trade the same as the published file. #71:
  660 trades, 0.84 / 1.49 / 1.02, whole 1.02, $1,098, $1,153. Both equal the numbers in ../../intraday11/I24/RESULTS.md. (#7's own first report used a 2-point
  cost: $1,067 a year, and the label on the testing page comes from that.)
- **No look-ahead**: tests change the gamma row of the day itself and everything later, and the same for VIX and the S&P, and no label moves. The day always uses the row before.
- C was rebuilt a second way from the raw minutes: 3,105 of 3,105 trades the same, 289 after gamma below zero, $1,852.
- #7 filled one minute later instead of at the check's close: $1,275 every day, $358 on gas days. Nothing changes.
- 3,170 Nasdaq days, 2,830 S&P days (the S&P minutes have more gaps). Every day had a gamma value. Tests: tests/test_gvB_core.py (16).

## What this cannot say
- The gamma file is one company's estimate for the S&P 500, possibly corrected later, with no flip price. Gamma during the day was not available.
- The stand-in calls gas on 62% of days since Aug 2024 against gamma's 38% (../PROXY.md).
- C has only 9 trades after gamma below zero since Aug 2024, so its last-period Sharpe means nothing.
- Dukascopy prices, not exchange futures. Nothing was run on TradingView.

Files: versions.csv (all versions, NQ and ES, by gamma, stand-in and VIX), report.json, shuffle_draws.csv. Code: scripts/research_bots/gamma_vwap/gvB_*.py.
