# Idea 19 - Month-end last-hour pension flow - DECLARATION

Declared 2026-12-22 by R7-T3 BEFORE any market data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
Source: scout_papers.md D9 (Harvey, Mazzoleni & Melone 2025 calendar signal; Etula et al. 2020 month-end timing; the
lab's daily Pension 60/40 near-miss). Who pays: calendar rebalancers that execute at or into the last close of the month
(MOC orders); a large month-to-date stock/bond gap means a large one-sided order into 16:00.

## Rules
- T = last NYSE trading day of the month (half days skipped: the Friday after Thanksgiving is often T in November).
- Drift D = month-to-date SPY adjusted-close return minus IEF adjusted-close return, from the previous month-end close
  to the close of T-1 (known the evening before). Note: D is the RETURN gap (Re - Rb), not the weight drift; the
  weight drift is about 0.24 x D.
- If D >= +c (stocks overweight): SELL at price(E) on day T. If D <= -c: BUY. c in {1%, 2%}, E in {14:30, 15:00}.
- Exit at the 16:00 close (close of the 15:59 bar). Disaster stop 0.5 x ATR14 (prior completed day) from the entry.
- Scope in {all month-ends, quarter-ends only (Mar/Jun/Sep/Dec)}.
- Grid (ordered axes): c (2) x E (2) x scope (2) = 8 versions per market. MAIN: c = 1%, E = 15:00, all month-ends.

## Markets and pick
Pooled MES + MNQ (MES is the flow's market; ~12 chances a year). Pick = best robust pooled p1 score. Each market apart.

## Luck tests
COMMON (c) placebo dates: the same rule on random non-month-end trading days (D measured month-to-date to the day
before, the same way), the same count per year as real month-ends, 1,000 draws, family-wise over the 8 versions.
Sign-flip check (the opposite side must lose).

## Hold, Sydney
1-1.5 hours. 15:00 ET = 07:00 Sydney Nov-Mar (by hand: enter at waking, the 16:00 exit at 08:00 Sydney); 14:30/15:00
ET = 04:30-05:00 Sydney Apr-Oct: automation (alert / timed order). The direction is known the evening before.
