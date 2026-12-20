# Idea 13 - Noise area on trend-prone / stretched days (declared 2026-12-20, before reading data)

Sources: Zarattini, Aziz & Barbon (2024/25) sections 4.1-4.5 (NR4 / triangle days, VIX, RSI(5) gamma proxy);
scout_combos 6, scout_social 2, scout_papers P1. Common rules: ../COMMON_DECLARATION.md.

## Engine (round-5 noise area, unchanged)
Day open O = 09:30 open, prior close C1. sigma(k) = mean over the previous L days of |close at minute k / that day's
open - 1|. Upper = max(O, C1) x (1 + VM x sigma), lower = min(O, C1) x (1 - VM x sigma). Checks at the closes of
10:00, 10:30, ..., 15:30. Flat: close > upper -> buy at that close; close < lower -> sell. Long stop = max(upper,
VWAP); short stop = min(lower, VWAP). Flat at 16:00. Round-5 addendum rules (stop first judged at the next check).

## New: day filter D (all from completed days / prior closes), in this order
- D0 none (control = the round-5 near-miss)
- D1 prior day NR4: the prior day's high-low range is the smallest of the last 4 days' ranges (ties count)
- D2 prior day "triangle": prior high < both of the 2 earlier highs and prior low > both of the 2 earlier lows
- D3 RSI(5) (Wilder, daily closes) at the prior close < 50 (gamma proxy)
- D4 VXN prior close > the median of its last 252 closes (VIX for the S&P)
- D5 VXN prior close >= 1.05 x its 10-day SMA (fear stretch)
- D6 prior day's true range >= 1.2 x ATR20 (ATR of the 20 days ending the prior day)
- D7 (D1 or D2) and D3 (compression + gamma proxy, the paper's combination)

## Grid (128 versions), dimension order for the robust score
D {D0..D7} x VM {1.0, 1.5} x L {14, 20} x entries {all (flips allowed, as round 5), first (only the first entry of
the day; after it exits, flat for the day)} x exit {check (stop judged at the checks), check+2R (also a resting
target at 2 x the initial risk, traded through; touch variant reported)}.

## Report extra
Average trade in points vs the 1.12-pt cost, per period; the days each filter REMOVES (their results should be
near zero or negative after costs in p2 and p3 too, not only p1). KEY luck test: the placebo day filter (random
days, same number kept per year; family-wise over D1-D7) in addition to the family-wise slot shuffle.
Hold: minutes to hours, flat daily. Needs automation (NY session).
