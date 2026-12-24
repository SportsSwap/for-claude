# weekly_flush4 pick `Z=Z2|gold=out|relay=on` - independent verification (2026-12-24)

Verifier: own re-implementation written from DECLARATION.md (+ addenda) and ../COMMON_RULES.md; no tester strategy code
imported. Code: scripts/research_bots/round8/verify/r8v_flush4.py (sessions, weekly flush, breadth by UTC close time,
relay, trades, book), r8v_flush4_checks.py (timing, trade match, relay concentration and baselines),
r8v_flush4_extra.py (holiday-week relays, Pine-mismatch impact, thin-day impact). Outputs in the scratchpad
(r8v/main.json, checks.json, extra.json). Data: NQ/ES minute path from the lab round-7 cache read inside
`unlock("final_test")` (ends 2025-12-31 15:59 NY); gold/ASX via r8_markets.load_minutes (2026 dropped, asserted).
NYSE holiday/half-day dates from the round-7 calendar helper (dates only). 2026 was never read.

## Verdict: KEEP as "PASSED all but luck test"
Numbers reproduce (book within 0.02 Sharpe, trades match one for one). The breadth look-ahead fix is complete. The relay
result is not a few lucky trades and not just Monday drift. Caveats: the relay is a second bet on the same S&P signal
as the ES leg; the luck tests still fail (not re-run here); the Pine script needs two small fixes before it matches
the lab (below).

## 1. Look-ahead in timing - OK (two tiny data-quality effects noted)
(a) Breadth - OK. My code counts a market only if its week flushed and its week's last close (UTC time of the close
bar) is at or before the leg's entry. Result, trade by trade, identical to the tester (sizes match on all 140 NQ and
123 ES trades):
- NQ leg: 110 of 140 at 2 contracts. Others counted: ES 103 times (the same 16:00 bar), ASX 49 times (ASX Friday 16:29
  Sydney = 05:29/06:29 UTC, always 13.5+ hours before the US Friday close in every DST combination), gold 0.
- ES leg: 110 of 123 at 2 contracts (NQ 106, ASX 48, gold 0).
- ASX leg: 0 of 134 at 2 contracts. With the old look-ahead count it would be 73. Gold never counts for anyone
  (its 16:59 NY close is after every US/ASX Friday close; no week where gold's week closed first).
- Other direction: no US week counts for the ASX leg (the US Friday close is ~15 h after the ASX Friday close). In
  weeks where the US week ends Thursday (US Friday holiday) and the ASX trades Friday, the UTC test correctly lets the
  closed US week count for the ASX leg; no such week had both flushes, so 0 cases. Nothing in the breadth uses the ASX
  Monday open, so the "ASX Monday before US Monday" side cannot leak.
- Note (lab convention, not a look-ahead): NQ and ES count each other at the SAME 16:00 close. Placing it needs both
  weekly IBS values a minute before the close (a market-on-close order needs to be placed earlier, ~15:50).
(b) Relay - OK. All 112 relay entries are after the US signal close (asserted in code). 98 enter Monday 10:09
Sydney; 2 enter on an ASX Friday after a US week that ended Thursday (US Friday holiday: 2014-04-11, 2018-12-28;
entry 2-4 h after the US Thursday close, signal fully known); 12 enter Tuesday because the ASX Monday was a holiday
(signal known since the Friday; they enter after the US Monday session, stale but not look-ahead). Good-Friday weeks
(US week ends Thursday) were checked. DST combinations: the US Friday close is Saturday 06:00-09:00 Sydney, always
before Monday 10:10.
(c) Weekly IBS - OK: high/low over the week's sessions, close of the week's last session, evaluated only on that
session.
Small data-quality selection effect (PROBLEM, minor, not in the tester's favour overall): "last session of the week"
and "next ASX session" use only KEPT sessions, and whether a session is kept (>= 80% minutes, last bar near 16:29;
US: data to 15:50) is known only after that session ends. Cases: 7 ASX weekly entries made before the week's last
day with data (2013-01-08, 2014-03-20, 2014-04-14, 2014-06-04, 2014-12-23, 2014-12-30, 2023-09-06), 1 relay moved from
a thin Monday to Tuesday (2022-02-22, A$-2,306), 1 NQ Thursday entry because Friday 2018-02-02 had data only to 15:49
(that trade lost $750). Removing the 8 ASX/relay trades: book 1.03 / 0.79 / 1.95 (vs 1.09 / 0.78 / 1.95). Immaterial.
(d) Fills - OK: entries and exits are market orders at the close price of the close bar (10:09 bar close for the
relay); no stop or target in this rule, so touch-vs-through cannot matter. One ASX trade exits at the last close
before a > 5-day data gap, as the rule says.

## 2. Reproduction - OK (all differences <= 0.04 Sharpe)
| | p1 | p2 | p3 | all | trades p1/p2/p3 |
|---|---|---|---|---|---|
| Book real cost, tester | 1.07 | 0.78 | 1.95 | 1.13 | 325/130/55 (510) |
| Book real cost, mine | 1.09 | 0.78 | 1.95 | 1.14 | 324/130/55 (509) |
| Book 0.02%, mine | 1.11 | 0.78 | 1.94 | 1.15 | |
| NQ leg, mine (tester) | 1.00 (1.00) | 0.88 (0.88) | 1.58 (1.58) | 1.05 | 85/39/16 (same) |
| ES leg, mine (tester) | 0.84 (0.84) | 0.38 (0.38) | 1.93 (1.93) | 0.89 | 82/28/13 (same) |
| ASX weekly leg, mine (tester) | 0.33 (0.29) | 0.10 (0.10) | -0.02 (-0.02) | 0.26 | 87/33/14 (88/33/14) |
| Relay, mine (tester) | 0.89 (0.89) | 0.62 (0.62) | 1.53 (1.53) | 0.90 | 70/30/12 (same) |
Trade match: NQ 140/140, ES 123/123, relay 112/112 identical entry date, exit date, size and net points (NQ net 21,600
pts x size, ES 4,885.2, relay 3,862.4 - same totals). ASX 133 of 135 identical; the difference is the very first ASX
week (Jan 2013): the tester warms the 5-day average with Yahoo ^AXJO closes, mine starts with no average, so my first
trade is held longer and blocks one later Jan-2013 trade. Dollars: NQ $3,302 a year (tester $3,311; same total, a
slightly different year count), relay total A$96,561 identical (A$7,381 a year over 13.1 years; the tester's A$7,502
uses a shorter span). Holding NQ+ES+ASX equal weight: 0.98 / 0.61 / 1.05 (tester 1.00 / 0.61 / 1.05).

## 3. Relay - OK: not a handful of trades, not just the ASX catching up
- 112 trades, A$862 average, MEDIAN A$831, 77% winners, 34.5 net points = about 0.60% of price a trade (the ES leg
  makes 0.61% a contract a trade: the big A$ number is the size of the SPI AP contract, about A$160k, not a bigger
  edge).
- Top 5: 2020-03-23 A$16,168; 2025-04-07 A$12,370; 2021-02-01 A$5,188; 2020-05-04 A$5,072; 2022-10-03 A$4,921 = 45%
  of the total. Without the best 1% (1 trade): A$80,392 total. Without the best 5: A$52,842, A$494 a trade.
- Per year A$ (1 SPI AP): 2013 695, 2014 4,970, 2015 3,019, 2016 9,523, 2017 1,376, 2018 4,401, 2019 -1,061,
  2020 21,559, 2021 17,720, 2022 7,029, 2023 -906, 2024 6,710, 2025 21,527 (11 of 13 years positive; 2020, 2021, 2025
  carry about 63%).
- Baselines, same 10:09 entry and exit rule (avg net pts / Sharpe p1, p2, p3):
  | Monday set | trades | avg pts | A$ a trade | Sharpe p1 / p2 / p3 |
  |---|---|---|---|---|
  | S&P flush week (the pick) | 112 | 34.5 | 862 | 0.89 / 0.62 / 1.53 |
  | every week (unconditional) | 520 | 5.5 | 137 | 0.49 / -0.17 / 1.63 |
  | any down S&P week | 215 | 13.0 | 326 | 1.07 / -0.44 / 1.72 |
  | S&P up week | 331 | 1.2 | 31 | -0.06 / 1.37 / 0.29 |
  | S&P week IBS >= 0.25 | 436 | -1.2 | -29 | 0.04 / -0.54 / 0.67 |
  The flush condition is what earns: ~6x the unconditional Monday trade and positive in p2, where both baselines lose.
- Catch-up: the ASX has already FALLEN on average 42 points (median 27) from its Friday close to the Monday 10:09
  entry, so the relay buys after the ASX has priced the weak US week and earns the rebound; it does not capture a
  gap. It is, however, a second bet on the same S&P signal as the ES leg: the book without the relay is 0.98 / 0.72 /
  1.73, so the relay adds about 0.1-0.2 Sharpe partly by doubling one signal. Dropping the weak ASX weekly leg would
  help slightly (1.09 / 0.80 / 1.96), but that is a post-hoc change, not a pick.

## 4. candidate.pine - mostly right, 2 real mismatches to fix
OK: same entry/exit rules (weekly IBS < 0.25 at the week's last close, first close above SMA5 or the 10th close; relay
at the candle ending 10:10 Sydney, its own position, that day's close counts as close 1, 1 contract; breadth x2 at
>= 2); other markets via request.security(daily, lookahead_on) guarded by `time_close` of the daily bar <= the chart
candle's close, else the previous (completed) bar - no look-ahead found; process_orders_on_close fills at the close
candle; no `x != na`; all na comparisons guarded with `na(x) or`; title 116 characters with "UNTESTED - needs to be
backtested" and the luck label; Market block present (adds a "Gold 24h day" option and maps Auto gold to it -
deviates from MARKETS_GOLD_ASX.md's COMEX default, but stated and gold is off by default). v6 syntax reads valid.
Bugs / mismatches:
1. Tuesday relays are lost (PROBLEM). When the ASX Monday is a holiday (Australia Day, Easter Monday, King's Birthday;
   Good-Friday weeks), at Tuesday 10:10 Sydney the latest closed SP:SPX day is the US Monday, which is not the last
   of its week, so `spLast` is false and the relay never fires that week. The lab takes these 12 trades (A$+2,900).
   Book effect small (p1 1.09 -> 1.08), but it is a lab/script mismatch. Fix: remember the last COMPLETED S&P week's
   flush (set when `spLast` is seen on a later chart bar) and fire at the first ASX 10:10 after it.
2. Half-day weeks (PROBLEM, small). `fullSession()` treats half-days as non-sessions and the US half-day has no
   16:00 candle, so in Thanksgiving weeks (and a Dec 24 / Jul 3 half-day ending a week) the script ends the US week
   on Wednesday and enters at Wednesday's close; the lab ends it at the Friday 13:00 close (lab signals 2018-11-23
   and 2021-11-26 on both NQ and ES). The relay can also fire early (Thursday 10:10 Sydney, on a Mon-Wed week) and
   then skip the Monday. Half-days are also not counted as exit closes.
3. Minor: no re-entry at the same close where the weekly trade exits (the lab allows it: 2 ASX trades).
4. Check on TradingView (cannot be checked here): x2 sizing on US charts needs the other index's daily `time_close`
   to be <= 16:00 NY on the chart's 16:00 candle; if TradingView stamps NDX/SPX daily closes later, the x2 trades from
   the other US market (the main source of x2) silently disappear. Compare the "flush x2" labels with the lab's list.
   The breadth/relay references are index daily bars (NDX, SPX, XJO cash 10:00-16:00), not the lab sessions - stated
   in the header; a rare week can differ.
