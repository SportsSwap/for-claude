# Independent check of M07 (AHL sigmoid) and M06 (cubic trend), 2026-12-26

Checker's own code: scripts/research_bots/momentum4/verify/mom4v_*.py (data, rules, first, compare, deep, pine).
My rules and first numbers (mom4v_data, mom4v_rules, mom4v_first) were written from DECLARATION.md before opening any
tester code. I did know the tester's headline Sharpes, because they were in the task. Only after that did I open the
tester's files for the comparison. All dollars are for the 0-2 MNQ sizing at real MNQ cost, 3 Dec 2012 - 31 Dec 2025.

## Verdict
| | M07 AHL sigmoid | M06 cubic trend |
|---|---|---|
| 1 Reproduced | OK | OK |
| 2 No look-ahead | OK (one data-hole distortion, noted) | OK (depends on how much old history it is fed, noted) |
| 3 "Beats holding MNQ" | PROBLEM: higher, but not proven; interval includes zero | PROBLEM: same |
| 4 Timing or sizing | Timing only; volatility sizing adds nothing | Same |
| 5 Robustness | OK: stays 0.92-1.17, all periods positive | OK, weaker: 0.87-0.99, p3 falls to 0.58 in two cases |
| 6 Pine script | OK as read (not compiled) | OK as read (not compiled) |

## 1. Reproduction - OK
| | p1 | p2 | p3 | whole | $ a year | worst drop | contracts changed (days with a change) |
|---|---|---|---|---|---|---|---|
| M07 mine | 1.00 | 0.89 | 1.06 | 0.98 | 3,744 | 8,658 | 116 (115) |
| M07 tester | 1.01 | 0.89 | 1.06 | 0.99 | 3,749 | 8,658 | 114 (113) |
| M06 mine | 0.90 | 1.13 | 0.92 | 0.95 | 4,517 | 8,661 | 100 (98) |
| M06 tester | 0.91 | 1.09 | 0.92 | 0.95 | 4,467 | 8,661 | 98 (96) |
| Holding 1 MNQ, mine | 1.05 | 0.53 | 0.94 | 0.90 | 3,412 | 11,768 | 4 |

- No Sharpe gap is over 0.05. The biggest is M06 p2 (1.13 vs 1.09), and it is nobody's error. I tied Yahoo to NQ at the
  first NQ open; the tester tied it at the first day's close. That moves a few borderline roundings.
- Contracts held differ on 45 of 3,313 days (M07) and 18 (M06). With the tester's splice constant in my code this falls
  to 5 and 6, and every Sharpe matches to two decimals. The remaining days come from slightly different bar closes (I
  keep the minutes stamped 17:00-17:14, mostly 2013-14; the tester drops them).
- The M06 gap shows how much one rounding matters: 2 different days in 2023 move that year by about $700.
- The tester's contracts run through my simulator give the tester's numbers, so fills, costs and the hole rule agree.

## 2. No look-ahead - OK
- Cut-off test: data cut at 9 dates (Feb 2013 to Apr 2025, including Aug 2015, Mar 2020, Aug 2024, Apr 2025) and
  everything recomputed. Of 14,788 day-values per rule, 0 changed in my code and 0 in the tester's. A deliberately
  peeking control did change (31 values), so the test can fail.
- This covers the EMAs, rolling stdevs, the volatility and its 2-year floor, and M06's scaling average.
- Splice: no fake jump. The tester's join-day return is -0.23% (Yahoo's own close-to-close move) and volatility moves
  smoothly. The constant uses the first NQ day's close, which is known at the first decision.
- NOTE, the Feb-May 2013 hole: no trade spans it, but the indicators see three months as one +9.8% day. Volatility jumps
  from 14% to 39% and takes weeks to fade. It is a distortion, not a leak. With Yahoo closes filling the hole
  (indicators only), M07 goes to 0.95 in p1 and 0.95 whole (from 1.01 and 0.99); M06 to 0.94 and 0.95 (from 0.91 and
  0.95). M07 is a little flattered. TradingView has no hole.
- NOTE, M06 needs very old history: its scale is the average of ALL past forecasts. Started in 1985: 0.95. In 1999: 0.96.
  In 2009: 0.87 (p3 0.59). With only 600 warm-up days: 0.87 (p3 0.64). The last two are below holding. M07 barely cares
  (0.97-0.99).
- NOTE, "next open" is not always 18:00 New York: the data usually starts at 09:30 in Dec 2012 and at 02:00 in 2015-2017.

## 3. Is "beats holding MNQ" real? - NOT PROVEN
Paired circular block bootstrap, 10,000 draws, on daily % P&L:
| | Sharpe gap to holding | 95% interval, 63-day blocks | share of draws at or below zero | 21- and 126-day blocks |
|---|---|---|---|---|
| M07 | +0.08 | -0.37 to +0.52 | 38% | -0.40 to 0.56; -0.37 to 0.55 |
| M06 | +0.05 | -0.31 to +0.40 | 41% | -0.35 to 0.44; -0.29 to 0.39 |

**Both intervals include zero, by a wide margin.** Same average exposure (holding scaled to the rule's average contracts):
| | average contracts | $ a year, rule / holding | worst drop $ | worst drop, sum of daily % |
|---|---|---|---|---|
| M07 | 0.88 | 3,744 / 2,991 | 8,658 / 10,315 | **39.8 / 34.8 (rule is worse)** |
| M06 | 1.25 | 4,517 / 4,278 | 8,661 / 14,755 | 39.5 / 49.8 |

- The smaller dollar drop of M07 is partly a matter of when it fell. In % terms its worst spell was Aug 2015 - Jun 2016,
  when the index was low and it held 2 contracts at times.
- Almost all of the edge is 2022 (M07 -$1,264, M06 -$3,845, holding -$10,769). Without 2022: M07 1.04, M06 1.04, holding
  1.19. In p1 both are below holding (1.00 and 0.90 vs 1.05). M06 is also a hair below it in p3.

## 4. Timing or volatility sizing? - timing; the sizing adds nothing
| Sharpe | p1 | p2 | p3 | whole | $ a year | worst drop $ |
|---|---|---|---|---|---|---|
| Holding 1 MNQ | 1.05 | 0.53 | 0.94 | 0.90 | 3,412 | 11,768 |
| Volatility sizing, no signal (average 1.25) | 0.89 | 0.44 | 0.86 | 0.78 | 3,173 | 13,252 |
| Same, scaled to M07's average 0.88 | 0.95 | 0.95 | 0.41 | 0.88 | 2,519 | 8,045 |
| Same, scaled to M06's average 1.25 | 0.89 | 0.49 | 0.86 | 0.79 | 3,277 | 13,257 |
| M07 | 1.00 | 0.89 | 1.06 | 0.98 | 3,744 | 8,658 |
| M06 | 0.90 | 1.13 | 0.92 | 0.95 | 4,517 | 8,661 |
| M07 signal only, flat 1 contract when it is in | 1.16 | 1.13 | 1.12 | 1.15 | 2,981 | 5,546 |
| M06 signal only, flat 1 contract when it is in | 0.94 | 1.09 | 0.83 | 0.96 | 2,912 | 5,546 |

- Volatility sizing alone is no better than holding. What the rules add comes from the signal: +0.20 (M07) and +0.17
  (M06) Sharpe over plain volatility sizing, or +0.10 and +0.16 at matched average contracts. All four intervals include
  zero too (63-day blocks: -0.21 to 0.61; -0.13 to 0.46; -0.33 to 0.54; -0.14 to 0.45).
- Regression on volatility sizing: extra 8.6% a year, t 2.2 (M07); 7.7%, t 2.0 (M06). Mildly encouraging, before any
  allowance for picking the two best of many versions.
- "Signal only" was thought of after the results. It is a description, not a new pick.

## 5. Robustness (report only, nothing re-picked)
| Whole-span Sharpe (p1 / p2 / p3) | M07 | M06 |
|---|---|---|
| Base | 0.98 (1.00 / 0.89 / 1.06) | 0.95 (0.90 / 1.13 / 0.92) |
| Filled one day later | 0.95 (0.96 / 0.92 / 0.98) | 0.96 (0.93 / 1.13 / 0.92) |
| Rounds up from 0.4 | 1.17 (1.17 / 1.21 / 1.16) | 0.87 (0.87 / 0.94 / 0.77) |
| Rounds up from 0.6 | 0.92 (0.95 / 0.89 / 0.83) | 0.95 (0.92 / 1.15 / 0.81) |
| Volatility span 25 | 0.95 (0.94 / 0.90 / 1.06) | 0.89 (0.86 / 1.02 / 0.86) |
| Volatility span 50 | 0.99 (0.97 / 0.88 / 1.26) | 0.99 (0.96 / 1.10 / 0.96) |
| Day starts 17:00 | 0.98 (1.00 / 0.89 / 1.06) | 0.95 (0.91 / 1.11 / 0.92) |
| Day starts 19:00 | 0.95 (0.96 / 1.00 / 0.86) | 0.92 (0.94 / 1.07 / 0.58) |
| 2x cost | 0.97 | 0.95 |

Changes of this size swing the result by more than the gap to holding (0.90), M06 in particular. The 17:00 start barely
differs from 18:00 because the data has almost no prices between 17:15 and 18:00.

| Without the best days | M07 | M06 | Holding |
|---|---|---|---|
| Best 1% (34 days): Sharpe, $ a year | 0.43, 388 | 0.45, 771 | 0.33, 491 |
| Best 5% (166 days): Sharpe, $ a year | -1.12, -5,994 | -0.97, -6,842 | -1.06, -5,658 |

| $ per year | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M07 | -31 | 870 | 1,865 | 0 | -523 | 3,471 | 2,338 | 4,473 | 8,055 | 272 | -1,264 | 10,276 | 7,808 | 11,346 |
| M06 | -23 | 2,561 | 1,420 | -1,406 | -28 | 5,120 | -717 | 4,414 | 9,176 | 8,353 | -3,845 | 9,528 | 16,073 | 8,439 |
| Holding | -23 | 1,320 | 1,363 | 721 | 465 | 3,063 | -117 | 4,812 | 8,279 | 6,918 | -10,769 | 11,730 | 8,420 | 8,430 |

## 6. Pine scripts - read only, NOT compiled
Read: M07/candidate.pine (233 lines) and M06/candidate.pine (212 lines), as they stood on 2026-12-26 (M07 saved 07:47 UTC, M06 saved 07:52 UTC). There is no Pine
compiler here. I found no concrete code bug.
- I rewrote both scripts bar by bar in Python from the Pine text and ran them on the tester's closes: contracts are the
  same on all 3,313 days for both, and the largest exposure difference is below 1e-12. So the formulas match.
- Version 6; no `!= na` or `== na`; request.security with lookahead off; decided at the close, filled at the next open
  (process_orders_on_close false or default); margin 0 both ways; Auto = round half up, 0-2 contracts on futures;
  titles 103 characters each; brackets balance.
- Shorter history on the chart: from 1999 (about NQ1!'s start, per the script header) M07 matches the lab's contracts on
  100% of days since Oct 2021 and M06 on 97%; from May 2019, 99.8% and 89%. The M06 header says the same.
- Suggested fixes to the text (not code bugs):
  1. Both headers say the rule beats holding on risk. Add "the difference is not statistically proven, and it comes
     mostly from 2022".
  2. Both say to test on NQ1! for years before 2019, but starting capital is $10,000 and 1 NQ is 10 MNQ (worst drop about
     $87,000 in the lab). Tell the user to set about $200,000 there. I could not check how TradingView behaves when
     equity goes below zero.
  3. "The lab's day ends about 16:15" holds for 2018 on. It was about 17:00 on many days in 2013-14 (the tester drops
     later minutes) and 16:00 on most days in 2015-17.

## What I could not check
- Whether the scripts compile or how they trade on TradingView; real NQ futures prices (all of this is Dukascopy CFD
  data plus Yahoo ^NDX); the contract-roll jumps in NQ1!; the header's claim about when NNQ started trading.
- The tester's luck tests, old-years gate and 4-hour versions were not re-run; they were not part of this check.
- 2026: load_minutes reads one cached file that runs to Nov 2026. I set its end date to 31 Dec 2025, so those rows were
  dropped inside that function and never saved, looked at or used. Yahoo reading stopped at Dec 2012 in my code (May
  2013 for the hole test) and at the first 2026 line in the tester's reader.

Run (from pa_lab): mom4v_first, mom4v_compare and mom4v_pine need LAB_UNLOCK=final_test; all need the verify folder on
the Python path.
