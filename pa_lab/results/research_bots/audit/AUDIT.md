# Auditor's notes on the research bots (independent checks)

Written 2026-12-14 by the lab assistant acting as AUDITOR for Bot A and Bot B (results/research_bots/BRIEF.md).
The bots do not mark their own homework: anything they report as a survivor is re-built here from its rule text,
without importing or copying the bot's (or the lab's) strategy code, and the numbers must match.
No data after 2026-11-06 was read. Every read of 2021-09-26 .. 2026-11-06 went through the logged
`lab.guard.unlock("final_test")` (results/sealed_access_log.jsonl).

## 1. Independent Supertrend Day Trade (the lab's one survivor) - Nasdaq-100

**Code** (written from the rule text only): `scripts/research_bots/audit/supertrend_independent.py`;
tests `tests/test_audit_supertrend.py` (28 tests, written first). Each rule was also checked by breaking it on
purpose and watching a test fail (stop gap fill, band ratchet, ATR seed, EMA weight, session-close exit,
opposite-flip exit, no entry on the last bar). A no-look-ahead test (results before a cut-off do not change when
later bars are removed) passes. Full lab suite: 231 passed, 1 skipped.

**Rule as implemented.** 15-minute bars of the cash session (bars with no minutes do not exist). Supertrend on
(high+low)/2, ATR 10 (Wilder), x3; it flips at a bar close. Buy on a flip up when the close is above the 200-bar
EMA of 15-minute closes; sell short on a flip down when below it; fill at that bar's close. Stop 1 x ATR(14)
(Wilder) from the entry, fixed; fills at the stop on a touch or at the bar's open if it gaps through; not checked
on the entry bar. Any opposite flip closes the trade at that close and reverses if the EMA side allows and the
bar may open trades. New trades on bars starting 09:30-13:45 (first 4h15m; 13:45 included). Flat at the last
bar's close each day. Indicators run continuously across days. Daily P&L in % of entry price, every session day
counts (zero days too), Sharpe annualised with sqrt(252).

**Random-walk check** (lab_checks.random_walk_bars, 8 runs x 1,500 days): mean Sharpe -0.06 before costs
(spread 0.37 between runs), -0.18 at 0.005%; 80 trades a year, 31% winners. The simulator makes no edge out of noise.

### Result (cache data USATECHIDXUSD, 2012-12-03 .. 2026-11-06)

| | lab published | audit, rule as written | audit, lab conventions* |
|---|---|---|---|
| Sharpe p1 2013-Sep 2021 (0.005%) | 1.12 | **1.18** | 1.21 (1.12 with prices rounded to 0.25) |
| Sharpe p2 Oct 2021-Jul 2024 | 1.49 | **1.46** | 1.52 |
| Sharpe p3 Aug 2024-6 Nov 2026 | 1.24 | **1.11** | 1.25 (1.24 rounded) |
| trades a year | ~79 | 77.9 | 78.7 |
| winners | 36% | 36.0% | 36.2% |

\* lab conventions = the lab's strategy-search habits found in its code AFTER the independent version was finished:
(a) its data starts 2013-05-23 (the free data has a hole 2013-02-25 .. 2013-05-22; the cache has the same hole),
(b) it drops "short" days (fewer than 300 of 390 minutes or a late first minute: 139 days, mostly half-days and
data gaps), (c) only a full opposite SIGNAL (flip AND right side of the EMA) closes a trade, not any flip,
(d) prices rounded to the 0.25 tick, and a slightly different minute-data vintage.
Adding them one at a time (`scripts/research_bots/audit/explain_nq_gap.py`):

| step | p1 | p2 | p3 | trades/yr | win % |
|---|---|---|---|---|---|
| A. rule as written | 1.18 | 1.46 | 1.11 | 77.9 | 36.0 |
| B. A + data from 2013-05-23 | 1.24 | 1.46 | 1.11 | 78.1 | 36.3 |
| C. A + drop short days | 1.15 | 1.57 | 1.25 | 78.5 | 36.1 |
| D. A + exit only on the filtered opposite signal | 1.17 | 1.43 | 1.10 | 77.9 | 35.8 |
| E. B + C + D + 0.25 rounding | **1.12** | **1.52** | **1.24** | 78.4 | 36.0 |

**Verdict: MATCH.** With the lab's conventions the independent code gives 1.12 / 1.52 / 1.24 against the published
1.12 / 1.49 / 1.24, same trade count and win rate. As literally written, it is within 0.13 in every period
(1.18 / 1.46 / 1.11). The differences come from data handling, not from the trading rule. Note for the user: the
result moves by about +/-0.1 Sharpe on details as small as tick rounding or keeping half-days, so read
"1.1 - 1.5" as the honest range, not the second decimal.

Two things in the rule text are ambiguous and should be fixed in the Pine/declaration wording:
1. "Opposite signal closes": any opposite Supertrend flip (this audit) or only a full opposite signal with the
   EMA (the lab). It hardly matters: only 18 of 1,088 trades ended on a flip; 61% end at the stop, 38% at the close.
2. "Bars starting 09:30-13:45": 13:45 is included (an auditor bug that excluded it was caught and fixed;
   excluding it gives 1.20 / 1.49 / 1.18).

### Real MNQ cost (1.12 points a round trip), dollars per 1 MNQ ($2 a point) - rule as written

| | Sharpe @0.005% | @0.02% | @MNQ cost | trades | win % | $ | $ a year | worst drop $ |
|---|---|---|---|---|---|---|---|---|
| p1 | 1.18 | 0.96 | 0.93 | 663 | 37.1 | 6,204 | 709 | 1,619 |
| p2 | 1.46 | 1.28 | 1.41 | 231 | 33.8 | 7,576 | 2,615 | 1,552 |
| p3 | 1.11 | 0.93 | 1.12 | 194 | 35.1 | 8,129 | 3,502 | 2,275 |

Per year ($, 1 MNQ): 2013 -265, 2014 607, 2015 714, 2016 184, 2017 13, 2018 2,906, 2019 673, 2020 101,
2021 1,672, 2022 6,714, 2023 25, 2024 1,350, 2025 1,350, 2026 (to 6 Nov) 5,864. Total $21,908.
Worst month -$1,246 (March 2020); worst drop $2,275; longest losing streak 14 trades; without the best 1% of
trades (11) the total is $9,853 (so 55% of the profit came from 11 trades). Buys: 679 trades, $6,530;
sells: 409 trades, $15,378 - the short side earns most of the money.
(Lab-convention version: $22,470 total, worst drop $2,173, streak 13, without best 1% $11,144.)

Files: `supertrend_NQ.json` / `supertrend_NQ_trades.csv.gz` (as written), `supertrend_NQ_labconv.*`.

## 2. Bot A Job 1 cross-check: DAX, Nikkei, Russell 2000 - PENDING (downloads not finished)

Status at 2026-12-14 09:16 UTC (need ~4,300 day files each):
- DEUIDXEUR (DAX): 141 files, up to 2013-05-29, all empty so far (no Dukascopy data yet for those dates).
- JPNIDXJPY (Nikkei): 225 files, up to 2013-09-01, all with data.
- USSC2000IDXUSD (Russell 2000): 39 files, up to 2013-02-01, all empty so far.
At ~100 days per 4-5 minutes, DAX and Nikkei need about 3 more hours; Russell is slower.
If DAX or Russell data only starts years after 2012, their period 1 will be short: say so in the result.

Ready to run, unchanged code, when the downloads finish (check with `--status`):

    cd /home/user/for-claude/pa_lab
    .venv/bin/python -I scripts/research_bots/audit/supertrend_independent.py --status
    LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/audit/supertrend_independent.py --confirm

This runs DAX (Europe/Berlin 09:00-17:30, new trades 09:00-13:15), Nikkei (Asia/Tokyo 09:00-15:00, new trades
09:00-13:15, lunch-break bars kept when the CFD trades them) and Russell (New York 09:30-16:00) at 0.02% a round trip
(0.005% shown as "light"), 2013 .. 2026-11-06, and writes `confirm_markets.md` / `.csv` (Sharpe per period and year,
trades, win rate) plus `supertrend_<market>_confirm.json` and trade lists. Session handling was checked on the
Nikkei data already downloaded (Dec 2012 - Aug 2013): 24 bars on a normal day, 21-22 when lunch is not traded.
Note: Tokyo moved its close to 15:30 on 5 Nov 2024; the declared rule keeps 15:00.
Compare with Bot A's numbers (results/research_bots/bot_a/supertrend_confirm/); pass = profitable unchanged on at
least 2 of 3 (results/confirmation_markets/DECLARATION.md).

## 3. How any later survivor is re-run here

1. Read only the bot's DECLARATION.md (rules, versions, costs, periods). Do not open the bot's code.
2. Write a fresh implementation in `scripts/research_bots/audit/<idea>_independent.py` with unit tests first,
   reusing only generic parts of `supertrend_independent.py` (session_bars, add_pnl, daily, sharpe, report).
3. Run the frozen pick on the same data; it MATCHES if every period's Sharpe is within about 0.15 and trades
   within about 5%. If not, read the bot's code only then, list each difference and its effect (as in section 1).
4. Random-walk run of the auditor's simulator must show no edge; the period-1 pick and p2/p3 numbers are
   recorded here with the date.
