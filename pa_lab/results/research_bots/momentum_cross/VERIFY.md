# Momentum threshold cross - independent verification (2026-12-26)

Verifier's own code, written from DECLARATION.md only (no momx_* code used):
scripts/research_bots/momentum_cross/verify/momxv_data.py (minutes -> bars), momxv_sim.py (signals, simulator,
daily mark-to-market), momxv_test.py (hand checks, all pass), momxv_repro.py (checks 1-2), momxv_checks.py (3-5).
Data: bot_a common.load_minutes("USATECHIDXUSD") inside the logged unlock, cut before 1 Jan 2026 00:00 New York
(last minute used 31 Dec 2025 21:13 UTC). 2026 never used.

## 1. Bars and rules - OK (one data caveat)
- Minutes are start-stamped: median range of the 09:30 NY minute 11.1 pts vs 3.6 for 09:29 (the cash-open jump
  sits on the minute stamped 09:30).
- 4h buckets of New York wall-clock time anchored at 18:00 (so DST is handled): bars open at 18, 22, 02, 06, 10,
  14 NY; minutes in the 17:00 NY hour dropped (futures halt; keeping them: p1 0.85, p2/p3 unchanged).
- M = c/c[k] - 1; theta = z x population stdev of M over the 200 bars ending at t-1 (test: changing bar t's close
  leaves theta_t unchanged); crosses M[t-1] <= th[t-1] and M[t] > th[t] (and mirror); fill at the signal bar's
  close; position closed at the last close before a gap > 5 days. No look-ahead found.
- Sample stdev (ddof 1) instead: p1 0.86, p2 0.74, p3 1.00 - no difference.
- DATA CAVEAT (not in RESULTS.md): Dukascopy has NO overnight minutes (16:15 - 02:00 NY) for most of 2015, all of
  2016-2017 and early 2018 (about 4 bars a day instead of 6). In those years k = 50 bars spans ~12.5 days instead of
  ~8.3, and every bar boundary differs from a TradingView MNQ1! chart. The pick's weak years (2015, 2016, 2018) sit
  in this stretch, so the user's own TradingView run will differ most there.

## 2. Reproduction - OK (exact)
| | p1 | p2 | p3 | whole |
|---|---|---|---|---|
| Sharpe, daily % mark to market, real MNQ cost | 0.861 | 0.743 | 1.004 | 0.844 |
| Sharpe, daily points basis | 0.84 | 0.75 | 0.85 | 0.75 |
| trades (by entry) | 88 | 29 | 18 | 135 |
All 135 entry times match the tester's pick_trades.csv; prices agree within 0.005. $31,505 total, $2,409 a year,
$233 a trade, win 50%, per-year $ identical. Gap to tester: 0.000.

## 3. Is it just "long the Nasdaq most of the time"? - YES, mostly
- In a position on 66.6% of days (63.4% of 4h bars).
- Buy-and-hold NQ Sharpe: p1 1.03, p2 0.52, p3 0.95, whole 0.89 (pick 0.86 / 0.74 / 1.00 / 0.84).
- Return per 4h bar while HELD vs while FLAT (no look-ahead: held = position set at the previous close):
  p1 0.0126% vs 0.0207%; p2 0.0129% vs 0.0014%; p3 0.0134% vs 0.0142%; whole 0.0128% vs 0.0146% (t -0.19).
  The rule does not pick better bars than the ones it skips - no timing skill on average.
- Per day in market the pick earns 0.065%; buy-and-hold earns 0.073% per day on all days. Sum of daily %:
  pick 143% vs buy-and-hold 241%.
- Random entries, same number of trades and same hold lengths, random non-overlapping placement, 1,000 draws, real
  cost. Share of random draws whose Sharpe >= the pick: p1 47%, p2 18%, p3 44%; whole span 22% (random median 0.72).
- Only plus: worst drop. Pick $5,948 vs random-entry median $10,275 (only 1.3% of random draws had a drop this
  small) and buy-and-hold $11,768. This rests mostly on one episode (stepping aside in 2022), single test.

## 4. Robustness - report only
- $ per year (1 MNQ, mark to market): 2013 645, 2014 725, 2015 -599, 2016 -372, 2017 684, 2018 -320, 2019 3,220,
  2020 8,094, 2021 4,560, 2022 -4,098, 2023 9,235, 2024 5,187, 2025 4,542.
- Without best 1% (2 trades): $21,596; without best 5% (7 trades): $7,955 of $31,505. Best trade $6,320.
- Nearby versions, Sharpe p1 / p2 / p3 (all long-only, opp exit, real cost):
  k30 0.72/0.32/0.40; k40 1.13/0.48/0.20; k50 0.86/0.74/1.00; k60 0.81/0.90/0.66; k70 0.81/0.71/0.17;
  z0.25 0.92/0.60/0.53; z0.75 0.83/0.69/0.63; 2h 0.78/0.11/0.54; 3h 0.93/0.83/0.35; 6h 0.90/0.67/0.40.
  All positive everywhere; the pick's p3 1.00 is at the top of its neighbours (k40/k70 p3 ~0.2).
- Anchor shift (4h bars): 17:00 0.91/0.57/0.81; 19:00 0.98/0.48/0.67; 20:00 0.96/0.57/0.64. Does not hinge on the
  anchor (but the same is true of simply being long).

## 5. Random walk - OK (no edge)
200 walks each on the real 4h bar clock, pick rule, real cost, whole-span Sharpe:
- normal, same volatility, zero drift: mean 0.015 (0.055 before cost = the tiny drift of a zero-log-drift walk),
  95th percentile 0.52; 0.5% of walks reach the pick's 0.84.
- real bar sizes with random signs: mean 0.03, 95th pct 0.48; 0% reach 0.84.
- same volatility WITH Nasdaq's drift: mean 0.64, 97% positive, 25% reach 0.84 -> the drift alone explains most
  of the result.

## candidate.pine review
OK: Pine v6 header; no `!= na`/`== na`; `ta.stdev(m, sdLen)[1]` (population, ends at the previous bar, as the lab);
`ready` uses na(); crosses match the declaration; process_orders_on_close = true (fills at the signal close);
margin_long/short 0; Auto = 1 contract on futures via syminfo.type; NNQ/NES history from MNQ1!/MES1! with
lookahead_off; gold/ASX header line present; "UNTESTED - needs to be backtested" in the title (109 chars, < 120);
Sydney close times correct for both DST halves; reversal in LS done by strategy.entry; status and buy-hold caveat
stated honestly. No syntax errors found by reading (no compiler here).
Points to fix or add:
1. 4h on non-24h symbols (QQQ, SPY, stocks, ASX shares): TradingView makes about 2 bars per regular session, so
   k = 50 is ~25 trading days and the 200-bar stdev ~100 days - a different rule from the tested ~8-day one. The
   header says "any symbol runs" but should warn of this (e.g. QQQ needs extended hours or a smaller k).
2. Header does not mention the 2015-2018 missing overnight data (see check 1): the user's TradingView backtest of
   those years will differ.
3. "% of equity" sizing uses math.max(1, floor(raw)): forces at least 1 share even when equity is too small (minor).
4. Default commission 0.003% a side is ~$1.50 a side on MNQ at 25,000 vs the real $0.62 (header says to set it;
   harmless, slightly pessimistic).
5. Realtime: request.security with lookahead_off on the same timeframe is fine on history; on a live bar it is only
   used at bar close (calc_on_every_tick off), so no repaint in the backtest.

## Verdict
The tester's numbers are reproduced exactly by independent code. The rule is honest and has no look-ahead. But the
result is "be long Nasdaq about two-thirds of the time": held bars earn no more than skipped bars, random entries
with the same exposure match it about half the time in p1 and p3, and a drifting random walk gives a mean Sharpe of
0.64 by itself. Agrees with "PASSED all but the luck test" and "not better than buy and hold"; its one real-looking
plus is a smaller worst drop (2022). Not a timing edge.
