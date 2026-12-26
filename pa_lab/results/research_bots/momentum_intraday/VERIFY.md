# Intraday momentum threshold cross - independent verification (2026-12-26)

Verifier's own code, written from DECLARATION.md (with its addendum) before any momi_* file was opened:
scripts/research_bots/momentum_intraday/verify/ momiv_data.py, momiv_sim.py, momiv_test.py (hand cases), momiv_repro.py
(12-version sample, random walk), momiv_grid.py (all 162), momiv_compare.py, momiv_pick.py (check 4), momiv_header.py
(facts quoted in the script), momiv_shuffle.py (quick luck check of the pick). The only tester code read was
split_kept / filter_effects in momi_run.py, after the comparison, to find the bug in check 5.
2026 never used (last minute 31 Dec 2025 21:13 UTC).

## Verdict
The tester's numbers are right (all 162 versions match). The pick is honestly computed, but it is a NEAR-MISS, not
"passed all but the luck test": Sharpe Aug 2024 - Dec 2025 is 0.43, under the 0.5 bar. It is a swing trade (held about
2 days), not a day trade, and it does not beat holding MNQ on Sharpe. Two statements in RESULTS.md must be corrected
(checks 5 and 6).

## 1. Engine and data - OK
- Bars are start-stamped (median range of the 09:30 New York minute 11.1 points, 09:29 3.6).
- Hand cases all pass: flat at 16:00 on 1/5/15m and at the last bar on an early-close day; entry window 09:30-15:55;
  the threshold does not change when the current bar changes; the daily filter ignores the day's own prices; fill at
  the signal bar's close; flat before the 2013 hole; the filter blocks entries, never exits.
- Random walk (30 walks, real move sizes with random signs, 12 versions): mean Sharpe -0.01 before costs (standard
  error 0.03), -0.44 after. No false edge.

## 2. Comparison - OK
Sample chosen before the tester's grid existed (verify_sample.csv). Trades and Sharpe (verifier's; the tester's
Sharpe is the same in every cell, and trade counts are the same or 1 apart):
| version | p1 | p2 | p3 |
|---|---|---|---|
| 1m k10 z2 S1 F0 L | 5244, -0.88 | 1670, 0.22 | 814, 1.07 |
| 1m k20 z1.5 S1 F1 LS | 5655, -1.13 | 1814, 0.45 | 875, 0.17 |
| 1m k50 z1 S2 F0 L | 11863, -1.03 | 4735, -0.03 | 2356, 0.47 |
| 1m k50 z2 S2 F1 L | 3204, 0.12 | 1097, 0.65 | 659, 1.53 |
| 5m k10 z1 S1 F1 L | 3028, -0.57 | 963, 1.01 | 559, -0.15 |
| 5m k20 z2 S1 F1 LS | 1548, -0.01 | 600, 1.42 | 295, 0.76 |
| 5m k50 z1.5 S2 F0 L | 1385, 0.80 | 567, -0.12 | 294, 0.90 |
| 5m k50 z2 S2 F1 LS | 965, -0.06 | 391, 0.09 | 199, 0.14 |
| 15m k10 z1.5 S1 F0 L | 1259, 0.32 | 468, 1.05 | 215, 0.25 |
| 15m k20 z1 S1 F1 LS | 1169, 0.12 | 423, 0.19 | 214, -0.54 |
| 15m k50 z1 S2 F1 L | 583, 0.69 | 177, 1.13 | 113, 0.57 |
| 15m k50 z2 S2 F0 L | 288, 0.52 | 114, 0.67 | 58, 0.42 |
| PICK 15m k50 z1.5 S2 F1 L | 356, 0.95 | 119, 0.94 | 74, 0.43 |
All 162: largest Sharpe gap 0.0000 (4 decimals); total trades identical. Period counts differ by at most 1: the
tester counts a trade by its EXIT day, the verifier by its ENTRY day (P&L not affected; not a bug).
Same pick, same robust score 0.85, same counts of positive versions (84 / 127 / 125, 68 in all three). All 549 entry
and exit times of pick_trades.csv match.

## 3. Pick, robustness
- $ per year (1 MNQ, real cost): 2013 -10, 2014 -344, 2015 292, 2016 -431, 2017 2,194, 2018 488, 2019 1,027,
  2020 7,215, 2021 1,525, 2022 913, 2023 4,513, 2024 4,780, 2025 905. Total $23,068, worst drop $4,750.
- Without the best 1% (6 trades) $12,535; without the best 5% (28 trades) **-$9,491**.
| | p1 | p2 | p3 | whole | total $ |
|---|---|---|---|---|---|
| real cost | 0.95 | 0.94 | 0.43 | 0.88 | 23,068 |
| +1 tick a side | 0.90 | 0.92 | 0.42 | 0.85 | 22,519 |
| +2 ticks a side | 0.86 | 0.91 | 0.41 | 0.82 | 21,970 |
| entry one bar later | 0.91 | 1.12 | 0.44 | 0.90 | 23,596 |
| entry and exit one bar later | 0.89 | 1.11 | 0.47 | 0.89 | 23,810 |
| always long on daily up-trend days, no costs | 1.00 | 0.54 | 0.95 | 0.87 | - |
| buy and hold | 1.03 | 0.52 | 0.96 | 0.89 | 44,504 |
Extra slippage and a 15-minute delay do not hurt it.

## 4. Random entries (same trade count, time of day and hold lengths; 1,000 draws; real cost)
Share of random draws with a Sharpe at least as good as the pick (random median in brackets):
| | p1 | p2 | p3 | whole |
|---|---|---|---|---|
| any day | 14% (0.67) | 10% (0.32) | 65% (0.70) | 7.8% (0.59) |
| only daily up-trend days | 9% (0.63) | 9% (0.38) | 78% (0.86) | 6.6% (0.59) |
Better than most random entries before Aug 2024, worse than typical since. This does not count that it was the best of
162. Quick shuffle of the pick alone (15m moves swapped within time slot and year, 1,000 draws): p 0.038 whole span,
0.058 in p1, shuffled median Sharpe 0.50. That is a single test; the tester's family-wise test over 162 will be weaker.

## 5. Bug found - PROBLEM: "what the filter removes" (RESULTS.md, CLAUDE.md item 6)
RESULTS.md says F1 skips 215 trades averaging -55 points and keeps 549 averaging +47, so it "mainly removes losers".
This is hindsight: split_kept() calls a no-filter trade "kept" if the filtered version was long at ANY later moment of
that trade, and credits it with the whole no-filter profit. Trades that went on to win last longer, so they get a late
filtered entry and are counted as kept. (The "kept" 549 total $52,058, but the pick's 549 trades made $23,068.)
Split by what was known at entry:
- entered on an up-trend day (kept): 488 trades, +25.6 points each, $24,994
- entered on another day (blocked): 276 trades, +5.8 points each, +$3,216, 41% winners
- late entries the filter adds inside blocked trades: 61, -15.8 points each, -$1,925
So the filter removes weaker but still slightly PROFITABLE trades; total falls from $28,209 to $23,068. The S1 line
("165 trades that S1 never takes part in averaged -69 points") uses the same function and has the same fault.

## 6. Other points on RESULTS.md
- PROBLEM, pass bar: CLAUDE.md item 8 asks Sharpe >= 0.5 in p2 and p3 (rounds 7 and 8 judged it that way). The table
  shows only "positive in p2 and p3: PASS". p3 is 0.43, so that row should say FAIL and the status NEAR-MISS. The
  report-only "no entries 15:00-17:00" row (p3 0.51) must not be used to rescue it.
- PROBLEM, data gap: DECLARATION and RESULTS say the New York-day versions are not affected by the missing 2015-2018
  overnight minutes. They are: momentum and threshold use all 24-hour bars. On 15m, k = 50 spans 22.2 hours at New
  York-session bars in 2015-2017 instead of 12.5.
- The 15m no-filter rows of all periods were already seen in #54, so p2 and p3 are not fully unseen for this pick
  (the declaration says so; RESULTS.md should repeat it).
- Not finished when this was written: the family-wise shuffle; __SHUF / __VERDICT / __LUCK placeholders still open.

## 7. candidate_intraday.pine - read only (no Pine compiler here); no code bug found
OK: Pine v6; no `!= na`; stdev window ends at the previous bar; crosses as declared; daily filter = close[1] /
close[1 + 20] with lookahead_on, which is yesterday's finished day (no look-ahead); process_orders_on_close; exits never
filtered; 16:00 exit lands on the 15:59 / 15:55 / 15:45 candle and the last entry closes 15:55 (15:45 on 15m); margin 0;
Auto = 1 contract. Every lab number checked in its header matches (hold time, Sydney shares, S1 row, shorts -$9,313,
ATR stop 0.81/1.21/0.43, cut-off 0.97/0.99/0.51).
To fix or add:
1. __STATUS_LINE__ and __TITLE__ are still placeholders: title length (<= 120) and "UNTESTED" could not be checked.
2. Early-close days with "New York day only": the position is closed on the first candle after the halt (about 18:15
   New York), not at 13:00-13:15. The header admits it. It does not touch the pick (whole day).
3. Contract rolls: the pick holds for days and MNQ1! jumps at each quarterly roll, which can create false crosses and
   false profit. Advise turning on back-adjustment (B-ADJ) for the test.
4. MNQ1! has no history before May 2019: use NQ1! for a longer test.
5. The defaults are the 15-minute settings; nothing on the chart warns if it is put on 1m or 5m.
