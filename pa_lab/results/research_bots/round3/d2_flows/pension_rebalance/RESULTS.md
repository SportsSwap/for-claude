# Idea 9: front-running pension 60/40 month-end rebalancing - RESULTS (R3-D2, 2026-12-15)

**Fate: FAILS.** It is the best near-miss of group D2: it made money in all three periods on the S&P (MES), but it is
too weak in p3, does not beat simply holding the S&P, and the luck test says a pick this good is easy to find by
chance among 186 versions.

Rules: DECLARATION.md (written before any data was read) and ../COMMON_RULES.md. Detail files: gate.md (1993-2012),
screen.md (p1 only), full.md (p1-p3 and luck tests), *_all_versions.csv, trades_pick_ES.csv.

## The idea in plain words
In the last 5 trading days of each month, look at how stocks did against Treasury bonds since the start of the month.
If stocks did better, pension funds must sell stocks to get back to 60/40, so go SHORT; if bonds did better, go LONG.
The version picked on p1 also flips the position for the first day of the new month (the paper's "reversal day"), and
trades only months where the stock-bond gap is bigger than its 12-month median (bigger gap, bigger fund trades).

## Steps
1. **Yahoo gate 1993-2012: passed.** Paper version (W=5, no extras) at 0.02% cost: QQQ Sharpe 0.33, SPY 0.54.
   All 186 versions made money on QQQ and SPY. (The bond leg built from the 10-year yield agrees with IEF 98% of months.)
2. **p1 screen (Dec 2012 - Sep 2021, real cost):**
   - Nasdaq (MNQ): **dead by the declared rule.** The best robust version (threshold rule, x = 1.5%) had only 15 trades
     in p1 (fewer than 30). The paper version had p1 Sharpe 0.22 on MNQ. p2/p3 for MNQ were NOT read.
   - S&P (MES): pick **A: W=5, hold the last day, reversal day on, magnitude filter on, no stop, no target**:
     p1 Sharpe 0.85, 88 trades, about $900 a year on 1 MES. 176 of 186 versions positive in p1.
3. **Full run, MES pick (real cost, MES 0.75 points a round trip, $5 a point):**

| period | trades | Sharpe | $ total | $ a year | holding the S&P, Sharpe |
|---|---|---|---|---|---|
| p1 Dec 2012-Sep 2021 | 88 | 0.85 | +6,028 | +901 | 0.85 |
| p2 Oct 2021-Jul 2024 | 34 | 0.76 | +2,699 | +1,032 | 0.59 |
| p3 Aug 2024-6 Nov 2026 | 28 | 0.31 | +1,026 | +507 | 0.88 |

   - At the 0.02% stress cost it still makes money (Sharpe 0.76 over all periods).
   - Worst month -$748, worst drop -$1,455, longest losing streak 3 trades. Without the best 1% of trades: +$7,284.
   - **Buys vs sells:** buys +$10,076, sells -$324. Since Oct 2021 the shorts lost (p2 -$823, p3 -$734); all the profit
     came from the long side (months when bonds beat stocks).
   - The magnitude filter: in p1 the removed months still made money (+$2,716), in p2 they lost (-$2,703), in p3 they
     made +$421. So the filter is not clearly removing losers.
   - Doing it one hour late (at 16:59 New York, see below): $8,489 instead of $9,752.
   - The paper's own plain version (no reversal day, no filter) on MES: p1 0.63, p2 -0.07, p3 0.00. It does not work
     on its own after 2021.
4. **Luck tests:** t-test p = 0.002 before the allowance for 1,116 trials, 1.0 after it (p2+p3 only: p = 0.31).
   Slot shuffle of p2+p3: single p 0.073, **family-wise p 0.745** (need <= 0.05). Deflated Sharpe: 68% chance the
   true Sharpe is above zero (the best of 372 tries would show about 0.69 by luck alone). Trade-order reshuffle: real
   drawdown 5.2R, typical 5.3R, 95% range up to 8.5R.

## Why it fails
p3 Sharpe 0.31 (< 0.5); only 28 trades in p3 (< 30); family-wise shuffle p 0.745 (> 0.05); lower Sharpe than simply
holding the S&P in p3. Not sent to the confirmation markets.

## Can the user place it from Sydney?
Yes, with effort: about 2 trades a month (the entry 5 trading days before month-end and the flip on the last day), each
at the 16:00 New York close = 08:00 Sydney in the southern summer but 06:00 Sydney from April to October (while asleep).
Doing it at 16:59 New York instead (07:00 Sydney) cost about 13% of the profit in the backtest.

Near-miss Pine script (not tested in TradingView, not on the PA Lab page): candidate.pine.
