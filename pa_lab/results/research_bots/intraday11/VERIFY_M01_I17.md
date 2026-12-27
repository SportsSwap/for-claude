# Independent check of M01 (as sent) and I17 (no 200-day average)

Own code: `scripts/research_bots/intraday11/verify/i11v_*.py`. The rules were rebuilt and run before any i11a_* file or
result was opened. Data to 31 Dec 2025 only, inside the logged unlock. Nothing of the testers was changed.

## Verdicts
- **M01: numbers OK. Label "FAILED - first screen" OK.** The gain is not a data fault. It starts in 2021, not 2019.
- **I17 without the average: numbers OK. Label "PASSED all but luck test" OK by the letter of the declaration, but it is fragile.**

## 1. Same numbers? OK
3,169 days (52 dropped). Sharpe on daily %, 1.12 points a round trip, 1 MNQ. $ a year = total / (days / 252); the tester uses calendar
years, so its dollars are 1-2% different.

| | Trades | Dec 2012 - Apr 2019 | May 2019 - Dec 2025 | p1 | p2 | p3 | Whole |
|---|---|---|---|---|---|---|---|
| M01 strict | 1,730 | 0.05, $109 | 1.38, $3,942 | 0.04, $114 | 1.83, $4,557 | 2.36, $9,275 | 0.87, $2,133 |
| M01 TradingView way | 1,730 | 0.06, $109 | 1.38, $3,942 | 0.04, $114 | 1.83, $4,557 | 2.36, $9,275 | 0.87, $2,133 |
| I17 strict | 1,537 | 0.30, $293 | 0.90, $2,242 | 0.49, $660 | 0.76, $1,763 | 1.34, $4,373 | 0.67, $1,322 |
| I17 TradingView way | 1,537 | 0.30, $293 | 0.90, $2,267 | 0.49, $660 | 0.76, $1,763 | 1.35, $4,490 | 0.67, $1,335 |

Trades by period (U / seen / p1 / p2 / p3): M01 793 / 937 / 1,115 / 406 / 209; I17 691 / 846 / 987 / 358 / 192.
- Trade by trade against the tester's saved lists: same days, sides and entries for every trade; TradingView-way exits all the same.
- Strict exits differ on 3 trades per rule: price opened beyond the target, the tester takes that open, I take the target (stricter).
  Biggest: 9 Apr 2025, $163. Neither is an error. No base Sharpe gap is above 0.01.
- One gap above 0.05 in the side checks: I17 candle from 09:33, U 0.23 (me) against 0.09. It is one trade, 24 Aug 2015, when 09:31-09:36
  is missing: I build the candle from the minutes that exist, the tester fills the hole with the last price. Not in the main results.

## 2. No look-ahead: OK
- Data cut at 30 Jun 2014, 15 Mar 2017, 30 Apr 2019, 30 Sep 2021 and 31 Jul 2024: all earlier trades identical (both rules, both fills).
- All prices from the entry minute on scrambled (entry open kept): every entry, side and stop distance unchanged.
- Every fill is the open of the first minute after the closed 5-minute bar. The box uses 09:00-09:29, the filter 09:25-09:29.
- Start-stamped, confirmed: raw files run from second 0 to 86,340; the 09:30 minute is the first big one every year (about 10-13% of a normal
  day's range against 3-5% for 09:29), and 08:30 stands out from 08:29.

## 3. Is the jump real or a data fault?
**A data fault is unlikely. The evidence points to a real change at 09:25 in 2021, but it cannot prove one.**

| | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Missing minutes 09:00-09:29, % | 22.7 | 3.3 | 0.4 | 0.0 | 0.5 | 0.3 | 0.0 | 1.4 | 0 | 0 | 0 | 0 | 0.1 |
| Minutes with no change, % | 0.9 | 1.1 | 0.3 | 0.8 | 3.7 | 1.4 | 1.4 | 0.2 | 0.2 | 0.1 | 0.1 | 0.2 | 0.1 |
| Box, % of a normal day's range | 14.8 | 14.1 | 13.5 | 12.8 | 13.2 | 12.8 | 13.8 | 13.0 | 13.7 | 13.8 | 14.0 | 14.5 | 13.9 |
| First 5 minutes, same unit | 18.7 | 19.6 | 20.5 | 17.9 | 19.6 | 19.9 | 20.1 | 21.5 | 23.3 | 20.5 | 20.1 | 19.8 | 20.3 |
| M01 a trade before costs, same unit | -0.7 | 2.6 | -1.3 | 5.6 | 2.9 | 2.9 | 3.9 | -1.9 | 5.6 | 8.4 | 6.1 | 10.1 | 8.1 |
| I17 a trade before costs, same unit | 0.5 | 1.0 | -2.8 | 6.6 | 4.1 | 8.9 | 4.7 | 1.9 | 8.8 | 5.4 | 1.8 | 6.5 | 5.5 |
| Cost a trade, same unit | 3.8 | 3.0 | 2.2 | 2.4 | 2.7 | 1.2 | 1.3 | 0.7 | 0.6 | 0.4 | 0.6 | 0.5 | 0.4 |

Data:
- Only 2013 (36 days without a usable box) and early 2014 are patchy. From June 2014 the U years are still weak: M01 0.26, I17 0.40.
- The price step changes over the years but is always tiny next to a minute's range.
- Ask-side files for 66 sample days (some were refused): the spread before the open is about 2.2 points in 2013-14, 1 in 2015-17, 3 since 2018. After
  09:30 it is 1.0-1.5 since 2016. No spread change falls in 2019-2022. The lab trades bid prices.
- Open-to-close moves match QQQ (Yahoo) with correlation 0.97-1.00 every year. That does not check single minutes before the open.
- Recent prices made as rough as 2013-14 (bounce, holes, rounding): M01 still 1.18-1.33 (was 1.38), I17 0.80-0.96 (was 0.90). Early
  noise of that kind does not hide the edge.

Results in units of the day's normal range (Sharpe, after costs):
- M01: U 0.01, seen 1.47; May 2019 - 2021 only 0.45; 2022-2025 2.08. I17: U 0.29, seen 1.11; 0.99 and 1.19.
- Costs explain part, not all. Before costs: M01 0.68 against 1.63, I17 0.89 against 1.26. With U's cost share, M01's seen years give 1.00.
- Seen minus U, before costs: M01 p = 0.07, I17 p = 0.51. **I17 shows no proven jump: its early years mostly lost to costs.**
- M01's best single break is April 2021 (p 0.02 after allowing for the search).

What happened then (found AFTER seeing the yearly table, so a lead, not a proof):
- **Nasdaq moved its first opening-auction data from 09:28 to 09:25 on 17 May 2021** (trader notice ETA2021-29). In the lab's data the
  09:25 minute grows from about 1.05-1.1 to 1.5 times the calm minutes during 2021 and 09:28 shrinks from about 1.9 to 1.3; weaker on the S&P CFD.
  Not a perfect fit: 09:25 was already rising a little from late 2020 (1.26-1.31), and 09:28 grew again in 2024-25 (1.5-1.7).
- M01 before that date: -0.03, -$19 a year, 1,064 trades. After: 1.99, $5,859 a year, 666 trades. I17: 0.38 and 1.06.
- M01's 09:25 filter: before, kept and removed trades are equal (2.1 against 2.4); after, 7.9 against 1.2 (t 2.75). None of the five other
  5-minute bars from 09:00 does this for M01. For I17 it is less clean: the 09:05 and 09:15 bars also "work" after 2021.
- The breakout without the filter also got better, so the auction change is not the whole story.

What the evidence cannot say:
- The sender picked M01 from about 95 versions on 2019-2025. The best of 95 unrelated no-edge versions would show about 0.95 there; 1.38 or
  more happens about 2% of the time. So probably not pure luck, but the true figure is likely well below 1.38.
- U is 6 years: its Sharpe is uncertain by about +-0.8. No second source of minute prices was available for U. Only 2026 is a clean test.
- On the S&P CFD M01 also improves (-0.74 to 0.55 after costs); I17 is about nothing there (0.13).

## 4. I17 fragility (strict): PROBLEM - it depends on details
| | U | Seen | p1 | p2 | p3 | Whole |
|---|---|---|---|---|---|---|
| Base | 0.30 | 0.90 | 0.49 | 0.76 | 1.34 | 0.67 |
| First candle from 09:31 | 0.29 | 0.67 | 0.32 | 0.28 | 1.75 | 0.51 |
| from 09:32 | 0.10 | 0.43 | 0.20 | 0.51 | 0.28 | 0.29 |
| from 09:33 | 0.23 | 0.35 | 0.05 | 0.36 | 1.43 | 0.29 |
| from 09:34 | -0.25 | 0.36 | -0.34 | 0.61 | 1.29 | 0.12 |
| Average of the five start minutes | 0.14 | 0.54 | 0.15 | 0.50 | 1.22 | 0.38 |
| +1 tick a side | 0.08 | 0.84 | 0.32 | 0.71 | 1.30 | 0.55 |
| +2 ticks a side | -0.15 | 0.78 | 0.15 | 0.66 | 1.26 | 0.43 |
| Fill 1 minute late | 0.24 | 0.88 | 0.40 | 0.62 | 1.67 | 0.63 |
| Without the best 1% of each period | 0.22 | 0.10 | -0.02 | 0.20 | 0.88 | 0.15 |

- Without the best 16 trades the 13-year total falls from $16,626 to $2,627.
- Random direction, same days, stop and target (1,000 draws): whole span 0.05 in the middle against 0.67 real, p 0.002; p1 p 0.005; **p2 p 0.20 and
  p3 p 0.055.** In p2 and p3 a coin flip already makes 0.41 and 0.43, so part of the recent gain comes from a tight stop with a far
  target, not from the direction. (M01, same test: whole p 0.001, p2 0.002, p3 0.007.)

## 5. Is the label right? OK
- p1 score: 0.32 (needs 0.30; four neighbours are my own runs, the 200-day-average one is the tester's 0.28). p2 0.76, p3 1.34. At 0.02% cost all periods
  positive (0.49 / 0.59 / 1.07). Trades 987 / 358 / 192, far above 30. The same with both fill counts.
- Luck, re-counted from the testers' saved shuffles (500 draws): own 12 versions 0.010, 33 versions 0.020, **all 82 versions 0.094**. The declaration
  asks for "over all rules", so the luck test fails and "PASSED all but luck test" is right.
- That fail is a close call: with each version measured against its own shuffles (all 82) p is 0.032. This is my own later variant, not declared; it
  does not change the label. M01 passes both ways (0.008 and 0.002).
- The pass rests on a score 0.02 above the line. Any start minute other than 09:30 has a lower p1 Sharpe. The card should say so.
- M01: the pick (15-minute, 5R) scores 0.14 on p1, so "FAILED - first screen" is right.

## Not checked
- The 200-day-average versions of I17, the Pine scripts, and the shuffle code itself (only its saved draws were re-counted).
- Real MNQ futures minutes: none in the lab. 2026 was not read.
