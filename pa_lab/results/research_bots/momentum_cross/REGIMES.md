# Momentum threshold cross - regimes and grid anatomy (REPORT ONLY)

Written 2026-12-26 by an analyst, after the tester's grid. Nothing here changes the pick, which was made on p1 by
the declared rule: **4h bars, k = 50, z = 0.5, long only, exit on the opposite signal** (4h_k50_z0.5_L_opp).
Code: scripts/research_bots/momentum_cross/analysis/momxa_regimes.py (imports the tester's engine read-only, reads
the tester's bar cache cut at 31 Dec 2025; 2026 is never read). Re-run check: the pick gives $31,504.69 on
1 MNQ at real cost (1.12 pts a round trip), the same as pick_report.json.
All $ are 1 MNQ ($2/pt), daily mark to market. Buy and hold (B&H) = 1 MNQ held all the time, no costs, no rolls.
Dollar figures grow over time because NQ went from ~2,700 to ~21,000 points; the cost in points is fixed.

## 1. Regimes: up years vs down years

| Year | NQ % | Pick $ | B&H $ | Pick worst drop | B&H worst drop | Time in market |
|---|---|---|---|---|---|---|
| 2013 | +34.9 | 645 | 1,860 | 213 | 316 | 54% |
| 2014 | +19.0 | 725 | 1,363 | 550 | 711 | 64% |
| 2015 | +8.4 | -599 | 721 | 821 | 1,317 | 51% |
| 2016 | +5.0 | -372 | 465 | 1,031 | 1,369 | 60% |
| 2017 | +31.5 | 684 | 3,063 | 737 | 620 | 74% |
| 2018 | -0.9 | -320 | -117 | 1,955 | 3,604 | 55% |
| 2019 | +38.0 | 3,220 | 4,812 | 1,232 | 1,723 | 75% |
| 2020 | +47.3 | 8,094 | 8,279 | 2,080 | 5,479 | 75% |
| 2021 | +26.8 | 4,560 | 6,918 | 1,882 | 3,070 | 69% |
| 2022 | -32.9 | -4,098 | -10,769 | 5,771 | 11,615 | 41% |
| 2023 | +53.5 | 9,235 | 11,730 | 1,692 | 3,313 | 68% |
| 2024 | +25.0 | 5,187 | 8,420 | 1,977 | 5,546 | 66% |
| 2025 | +20.0 | 4,542 | 8,432 | 4,357 | 10,107 | 66% |
| **All** | | **31,505** | **45,108** | **5,948** | **11,768** | **63%** |

Named falls and the rebounds after them:

| Window | NQ % | Pick $ | B&H $ | Pick drop | B&H drop | In market |
|---|---|---|---|---|---|---|
| Jul 2015 - Feb 2016 (China/oil) | -15.0 | -1,106 | -1,402 | 1,529 | 1,566 | 43% |
| 2018 Q4 fall (1 Oct - 24 Dec) | -23.1 | -1,083 | -3,528 | 1,339 | 3,552 | 29% |
| rebound 26 Dec 2018 - Apr 2019 | +32.7 | 2,179 | 3,840 | 471 | 414 | 87% |
| 2020 crash (20 Feb - 23 Mar) | -27.9 | -594 | -5,421 | 594 | 5,479 | 8% |
| rebound 24 Mar - Aug 2020 | +72.8 | 6,823 | 10,208 | 1,164 | 991 | 90% |
| 2022 bear (22 Nov 2021 - 28 Dec 2022) | -35.5 | -5,947 | -11,768 | 5,947 | 11,768 | 42% |
| 2023 recovery | +57.3 | 9,235 | 12,262 | 1,692 | 3,313 | 68% |
| 2025 tariff fall (19 Feb - 8 Apr) | -22.8 | -2,133 | -10,085 | 2,133 | 10,085 | 27% |
| rebound 9 Apr - Dec 2025 | +47.6 | 7,199 | 16,292 | 2,944 | 4,101 | 75% |

Every NQ fall of 10% or more (12 of them, daily closes, peak -> trough, then trough -> back at the old peak):
B&H lost $50,204 in the falls and the pick lost $17,826 (35%); B&H made $51,347 in the climbs back and the pick
$29,446 (57%). The pick lost money in all 12 falls - it never shorts - but less each time.
Month by month: in the 101 up months it made 58% of what B&H made ($52.1k of $89.2k); in the 54 down months it
took 47% of B&H's loss (-$20.6k of -$44.1k).

Plain words: it does get out of most big falls (2020: out 92% of the crash; 2025: out 73%; 2018 Q4: out 71%),
but slow grinding bears hurt it - in 2022 it kept buying bounces, was in the market 41% of the year and lost
$5.9k, which is the strategy's worst drop (half of B&H's). It misses roughly 25-55% of each rebound because
it needs momentum to build back up before it buys. Overall it earned 70% of B&H's dollars with half the worst
drop and 63% time in market. In flat/choppy years (2015, 2016, 2018) it loses a little while B&H is near flat.

## 2. Long-short vs long-only

Checked in code: in every one of the 72 LS versions the long trades are exactly the trades of the matching L
version (same entries and exits). So **LS = L + a short leg**, and LS did worse only because the short legs lose.

| Timeframe | Short legs positive p1 / p2 / p3 (of 18) | Avg short-leg $ p1 / p2 / p3 | Positive in 2022 | Positive over the 4 big falls* | Short win rate |
|---|---|---|---|---|---|
| 15m | 0 / 6 / 2 | -11,663 / -2,343 / -4,606 | 18 | 18 | 32% |
| 1h | 1 / 2 / 3 | -8,332 / -4,967 / -4,436 | 16 | 17 | 31% |
| 4h | 0 / 2 / 0 | -7,953 / -4,404 / -6,514 | 16 | 18 | 27% |
| 1D | 0 / 3 / 5 | -7,077 / -3,045 / -2,090 | 17 | 18 | 21% |

*2018 Q4, 2020 crash, 22 Nov 2021 - 28 Dec 2022, 2025 tariff fall (windows as above).
No short leg is positive in all three periods (0 of 72). Shorts do make money in falling markets: 67 of 72 are
positive in 2022 (best: 15m_k50_z1_LS_opp +$9,280) and 71 of 72 over the four falls together - but they give it
all back, and more, in the rising years. The pick's own mirror (4h_k50_z0.5_LS_opp): 135 shorts, 26% winners,
p1 -$8,255, p2 -$126, p3 -$4,686, yet +$6,671 in 2022 and +$21,045 over the four falls. The shorts are a
crash hedge that costs more than it pays in a market that rose about 8-fold.

## 3. "Fade" exit (also exit when momentum crosses back through 0) vs opposite-signal exit

The fade version is only ever in the market when the opp version is (checked in code), so the difference is
exactly the bars fade sits out. Per opp trade, "left on the table" = the part fade sat out that was a gain;
"loss avoided" = the part that was a loss. Averages per version over Dec 2012 - Dec 2025, $ on 1 MNQ:

| Timeframe, dir | Left on table | Loss avoided | Extra cost | Net effect of fade | Versions where fade is better |
|---|---|---|---|---|---|
| 15m L | 107,802 | 94,497 | 3,409 | **-16,714** | 0 of 9 |
| 1h L | 60,315 | 54,136 | 955 | **-7,134** | 2 of 9 |
| 4h L | 37,623 | 28,929 | 258 | **-8,952** | 1 of 9 |
| 1D L | 19,230 | 9,698 | 56 | **-9,588** | 2 of 9 |
| 15m LS | 192,226 | 186,249 | 5,868 | -11,845 | 1 of 9 |
| 1h LS | 103,580 | 105,157 | 1,564 | +14 | 3 of 9 |
| 4h LS | 59,388 | 53,911 | 398 | -5,875 | 3 of 9 |
| 1D LS | 23,521 | 20,651 | 71 | -2,942 | 3 of 9 |

On the pick: fade would cut 121 of its 135 trades and make 215 trades; it would leave $19,199 of gains and avoid
$15,715 of losses, and pay $179 more cost: net $3,663 worse. Plain words: momentum dipping below zero is close
to a coin flip about what comes next - fade dodges almost as much loss as it gives up in gain, so it mostly adds
trades. It hurts most on daily bars, where it cuts the big trends short.

## 4. By timeframe (36 versions each, $ at real MNQ cost vs gross = no cost)

| Timeframe | Positive net p1 / p2 / p3 | Positive gross p1 / p2 / p3 | All three net / gross | Median gross pts per trade (p1 / p2 / p3) | Median trades |
|---|---|---|---|---|---|
| 15m | 19 / 27 / 25 | 36 / 31 / 29 | 18 / 25 | 1.23 / 2.11 / 4.20 | 3,836 |
| 1h | 30 / 25 / 22 | 32 / 27 / 22 | 16 / 19 | 4.28 / 5.80 / 13.2 | 1,004 |
| 4h | 30 / 27 / 20 | 30 / 28 / 20 | 15 / 16 | 16.6 / 22.7 / 29.5 | 274 |
| 1D | 33 / 29 / 33 | 33 / 29 / 33 | 26 / 26 | 67.6 / 119 / 628 | 54 |

Cost is 1.12 points a round trip. On 15m the typical trade made only 1.23 points gross in p1 - the cost ate
nearly all of it, so 17 of the 36 p1-positive-gross versions turn negative after cost. That is the only timeframe
where cost is the killer, and mostly in p1 (when NQ was 3,000-9,000 points, 1.12 points was a bigger share).
On 1h the cost flips only 0-2 versions per period; on 4h at most 1 and on daily none - those versions that
lose, lose before cost. Across all timeframes the long-only side carries the result (15m: L versions average
+$15.2k over the span, LS -$3.4k), i.e. most of the "edge" is being long a rising index part of the time.
Note these counts are by $; the tester's grid counts by Sharpe, so totals can differ by a version or two.

## 5. Concentration of the pick

- 135 trades, $31,505 total. Best 5 trades = $19,061 (**60%** of the profit); best 10 = $29,311 (**93%**).
  Without the best 10 trades the other 125 make $2,194 over 13 years.
- The best five entries: 17 Apr 2025 (+$6,320), 25 Mar 2020 (+$3,589), 2 Nov 2023, 1 May 2023, 9 Jan 2023 -
  all buys after a big fall, riding the rebound.
- Longest flat stretch (no new equity high): **about 3 years, 28 Nov 2014 - 28 Nov 2017**. Next: 19 months
  (19 Nov 2021 - 13 Jun 2023, the 2022 bear) and 12 months (12 Mar 2018 - 21 Mar 2019).

Plain words: this is a classic trend-follower - many small losses and flat years, paid for by a handful of big
rebound rides. Missing one or two of those (a skipped signal, a late fill from Sydney) changes the result a lot.
