# I24 Early trend + efficiency ratio - independent check (i11w, 2026-12-28 Sydney)

Own code written from DECLARATION.md and run before any i11b file was opened: `scripts/research_bots/intraday11/verify/i11w_*.py`
(data, core, run1 = versions, run2 = cuts / map / robustness, run3 = #7 and I09, shuf + luck = shuffle, diff + jul3 = comparison).
Data to 31 Dec 2025 only. Nothing was run on TradingView.

**Verdict: the PASSED label stands under the declared rule. No bug or look-ahead was found. It is not confirmed on clean years: the
version as sent made only $126 a year on Dec 2012 - Apr 2019 (Sharpe 0.35, t 0.9), which cannot be told apart from zero.**

## 1. Reproduction - OK

| | trades | U Dec 12-Apr 19 | May 19-Dec 25 | p1 | p2 | p3 | whole | $ a year | $ a trade | worst drop |
|---|---|---|---|---|---|---|---|---|---|---|
| Pick, mine | 659 | 0.72 | 1.24 | 0.82 | 1.49 | 0.96 | 1.01 | $1,081 | $21.45 | $1,153 |
| Pick, mine with the tester's two data habits | 660 | 0.73 | 1.26 | 0.84 | 1.49 | 1.02 | 1.02 | $1,098 | $21.75 | $1,153 |
| As sent, mine | 774 | 0.35 | 0.98 | 0.48 | 1.14 | 1.04 | 0.71 | $783 | $13.23 | $1,231 |
| As sent, same habits | 775 | 0.36 | 1.01 | 0.49 | 1.14 | 1.12 | 0.73 | $806 | $13.60 | $1,231 |

- The gaps (at most 0.08 for the as-sent p3, 0.06 for the pick's p3) come from two harmless choices: I had left out the half day
  3 Jul 2025 (209 of 210 minutes) and I skip empty 5-minute bars where the tester fills them flat (a 20-minute hole a day in Oct 2013 -
  Mar 2014, a few later days). With the tester's choices my code gives the reported figures for all 9 versions.
- Strict = TradingView way: true by construction (no target; the fill is at a bar's open; only the stop can be hit).
- $ a year here divides by 13.08 calendar years, as the tester does.

## 2. No look-ahead - OK
Both versions, 60 random trades each: data cut at the signal bar's close gave the same averages, 8-bar high/low, ATR, efficiency
ratio, noise and signal (0 differences); data after the fill replaced by random prices changed no signal (0); data cut at random
moments inside trades changed no earlier exit (0). A plain loop that only uses the stop known at the previous bar's close gave the same
exit on all 774 + 659 trades. The noise band uses the 14 earlier days only.

## 3. The pick - OK as declared; a plateau with one soft edge
Own p1 robust scores (rows ER 0.3 / 0.4 / 0.5, columns trail 2.5 / 3.5 / 5): 0.40 0.39 0.47 | 0.55 0.53 0.62 | 0.65 0.67 **0.71**.
Same winner as the tester. All 9 are above zero in U, p1, p2 and p3.

Wider map (report only, never a pick):
- Whole-span Sharpe at trail 5 for ER 0.30 to 0.70 in steps of 0.05: 0.57 0.70 0.79 0.96 1.01 0.95 0.80 0.85 0.79. Trail 2 to 8 at ER 0.5: 0.92 to 1.02.
- p3 is the soft edge: ER 0.45 / 0.50 / 0.55 = 0.79 / 0.96 / 0.70, then ER 0.60 = 0.05 and 0.70 = -0.28. Only 83 trades, so noisy,
  but p3 depends on ER staying near 0.4-0.55.
- Average 12 to 24 bars: 0.99 to 1.02. Breakout 6 to 12 bars: identical trades (only today's bars ever decide it). These two hardly matter.
- Last entry 09:50 / 09:55 / 10:00 / 10:05 / 10:10 / 10:15: 0.76 / 0.88 / 1.01 / 0.81 / 0.87 / 0.90. 10:00 is the best, but all are fine.
- 675 wide versions: above zero in U 93%, p1 100%, p2 100%, p3 58%; 26% would meet the three Sharpe bars.

## 4. Luck - OK for the pick, borderline as sent, no support from the clean years alone
Own shuffle, 500 draws (same minute, same calendar year, day gaps kept). My null matches the tester's (medians within 0.03).

| | alone | 9 versions | all 82 versions |
|---|---|---|---|
| Pick, whole span | 0.002 (the floor) | 0.002 | **0.006** (0.008 with my own nine) |
| As sent, whole span | 0.002 | 0.008 | **0.050 to 0.062** |
| Pick, U only | 0.002 | 0.010 | - |
| As sent, U only | 0.036 | 0.108 | - |

- How the 82 were combined: the three testers used different seeds and grids, so their rows are NOT the same draws. Each group's
  best-of-group is still valid, so I multiplied the three (treats groups as unrelated); the sum of the three p values, a
  ceiling that needs no assumption, gives the same 0.006. Re-pairing rows at random 200 ways: 0.004 each time for the pick; 0.040 to
  0.064 for the version as sent.
- Label rule (worst family-wise p <= 0.05): the pick passes. The version as sent sits on the line.
- The shuffle does not count the sender's ~95 tries. The t-test with 177 tries does: pick on R p 0.015; on % 0.061 with my day list,
  0.048 with the tester's - one trade moves it across the line. As sent: 0.33 on R, 1.0 on %.
- On the years the sender searched, the version as sent has t 2.5 (p 0.011). Times 95 tries that is about 1: the best of 95 worthless
  rules would look this good. So the sender's own result is no evidence by itself.
- Clean years alone, as sent: Sharpe 0.35, t 0.86 (p 0.39), random buy/sell on the same entries p 0.16; two extra ticks a side bring
  it to 0.02; without its best 1% of trades -0.03. Rough 95% range for the true Sharpe -0.5 to 1.2. It neither confirms nor refutes the rule.
- The pick on U (0.72, t 1.8, random direction p 0.03) is better but not clean: U is inside p1, where the setting was picked.

## 5. Robustness - OK, with thin spots

| | Pick: U / p1 / p2 / p3 / whole | As sent |
|---|---|---|
| Base | 0.72 / 0.82 / 1.49 / 0.96 / 1.01 | 0.35 / 0.48 / 1.14 / 1.04 / 0.71 |
| +1 tick a side | 0.60 / 0.72 / 1.46 / 0.93 / 0.93 | 0.19 / 0.35 / 1.10 / 1.00 / 0.62 |
| +2 ticks a side | 0.48 / 0.62 / 1.42 / 0.90 / 0.86 ($980 a year) | 0.02 / 0.22 / 1.05 / 0.97 / 0.52 |
| One 5-minute bar late | 0.68 / 0.86 / 1.04 / 1.64 / 1.00 | 0.24 / 0.56 / 0.66 / 1.40 / 0.69 |
| Without the best 1% | 0.33 / 0.50 / 1.26 / 0.96 / 0.76 ($9,608 of $14,137 left) | -0.03 / 0.15 / 0.88 / 0.80 / 0.42 |
| Without the best 5% | -0.46 / -0.15 / -0.04 / 0.21 / -0.08 (-$926) | whole -0.48 (-$5,280) |
| Buys | 358 trades, $8,896; 0.37 / 0.66 / 1.46 / 1.02 / 0.93 | $6,886, whole 0.75 |
| Sells | 301 trades, $5,240; 0.62 / 0.54 / 0.65 / 0.32 / 0.55 | $3,357, whole 0.29 |

- Pick, $ by year 2013-2025: -36, 22, 669, 186, 201, 570, 493, 967, 3317, 4378, 153, 2832, 386. 2021, 2022 and 2024 made 74% of it.
- 33 trades in 13 years carry the whole profit. Normal for a trend rule, but missing a few trades matters.
- Random direction, same entries and exits, 1,000 draws: median 0.19, 95% 0.56; the pick beats all (p 0.001). As sent p 0.002.
- Random time 09:45-10:00 on the same days and side: median 1.54, always better than the rule. This is hindsight (it knows the side
  before the signal), so it is not a fair rival. Fair version, a random bar from the signal to 10:00: median 1.01, the same as the rule.
  The exact minute does not matter; the choice of day and side does.
- Every day at a random time in the window, riding the move since the open, same exits: median 0.43, best of 200 0.69.

## 6. More than the noise area (#7)? - partly: a cousin that adds a little
My own rebuild of #7: 1,626 trades, whole-span Sharpe 0.75 (the tester's 1,773 and 0.70; day lists and details differ).
- 69% same day and side, 1% opposite, 30% no #7 trade; I24 is in first on 93% of the shared ones. Shared trades $53 each, the rest about -$50.
  Matches the tester. It cannot be used as a filter: #7 comes later. Daily correlation 0.38.
- Extra return of the pick beyond #7: t 2.75 whole span, but 1.1 on U, 1.6 in p2, 1.0 in p3. As sent: 1.7 whole span, 0.2 on U.
- One of each: 1.03 against 0.75 for #7 alone. It is the same trend-day idea entered earlier with a tighter stop, not a separate edge.
- The efficiency ratio is the part that earns: without it whole span 0.60 and p3 -0.24. The noise band adds little (0.99 without it).
  At this hour the ratio looks back mostly at yesterday's last bars and the overnight gap (median 38% of the path), and 85% of trades go
  the same way as the gap: $26 a trade against -$3 for the rest.

## 7. I09 quick rebuild - OK
Pick 15:00, 2 stdev: 0.78 / 0.67 / 1.16, 136 trades (91 / 27 / 18), $427 a year, worst drop $696 - matches. As sent 0.57 on U and 0.24 whole
span, matches. NEAR-MISS (fewer than 30 trades in p2 and p3) is right.

## Label
**"PASSED the declared bar" for the pick (ER 0.5, trail 5)**, with these words beside it: "as sent only $126 a year on the clean years
(Sharpe 0.35, not distinguishable from luck); close cousin of #7". The version as sent on its own would be "borderline on the luck
test" (0.05 to 0.06 over the 82 versions).
To fix in RESULTS.md: it says the all-rules luck value was not worked out; it is 0.006 to 0.008.

## Not checked
TradingView itself (the Pine script was read against the rules and no mismatch was seen, but it was not run); real CME futures prices; real
fills at 09:45-10:00; the sender's own data; the other testers' rules behind the 82-version value, whose draws were taken as they are.
2026 was not read.
