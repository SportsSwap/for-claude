# Idea 15 - Threshold-rebalancing front-run (60/40 drift, any day of the month) - DECLARATION

Declared 2026-12-22 by R7-T3 BEFORE any market data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
Source: Harvey, Mazzoleni & Melone, "The Unintended Consequences of Rebalancing", NBER w33554 (2025) (scout_papers.md
S1). Who pays: ~$20 trillion of pension / target-date / balanced money that rebalances to fixed stock-bond weights when
the drift crosses a band, in size and regardless of price; their trades are predictable from public prices.

## Signal (known at the 16:00 close of day t)
- Legs: stocks = SPY adjusted close (broad equities, total return); bonds = IEF adjusted close (from 30 Jul 2002) and,
  before that (gate only), the synthetic 10-year par bond built from ^TNX (round-3 d2lib.synthetic_bond_index).
- Four simulated 60/40 portfolios with bands delta in {0.5, 1.0, 1.5, 2.0}%: each drifts with the two legs and is reset
  to 60/40 at a close where |equity weight - 60%| >= delta. Th(t) = average over the four of (equity weight - 60%)
  measured at close t BEFORE that close's reset (the paper's threshold signal).
- Note made from the definition only (no data): Th can hardly exceed about +/-1.25% (the average of the four bands),
  so the scout's s = 1.5% would almost never trade. The grid below uses s in {0.25, 0.5, 0.75, 1.0}%.

## Rules (act at the 16:00 NY close; daily bars of the traded market from the minutes)
- Long at the close of day t when Th(t) <= -s (bonds beat stocks: rebalancers must BUY stocks); short when Th(t) >= +s
  (version "long only": no shorts).
- Exit at the first close where |Th| < s/2, or at the close N trading days after entry, whichever first.
  Disaster stop 3 x ATR14 from the entry close (resting; touch or gapped open, checked on the minutes).
- After a trade ends the rule is re-armed only once |Th| < s/2 has been seen at a close (a fresh signal is needed;
  a time exit is not followed by an immediate re-entry). A close beyond the opposite side (-s <-> +s) exits and, in
  "both", opens the opposite trade at the same close.
- Grid (ordered axes for the neighbour score): s in {0.25, 0.5, 0.75, 1.0}% x N in {3, 5, 10} x side in {both, long}
  = 24 versions per market. MAIN (scout) version: s = 0.5%, N = 5, both.

## Markets and pick
MES first (the paper's market): the pick is made on MES p1. MNQ is run with every version; the MES pick's MNQ result is
the "works on the Nasdaq too" check, and MNQ's own best p1 version is reported.

## Gate (Yahoo 1993 - Nov 2012, never mined for this rule)
The whole grid on SPY (and QQQ from 1999) daily bars, entries/exits at the close, the 3 x ATR stop on daily bars, cost
0.02% a round trip. The idea dies if the MAIN version loses money on SPY, or if fewer than half the versions make money
on SPY.

## Reports
Next-day return after a signal (the paper's main claim) as a check; month-end-week trades vs mid-month trades; high vs
low VIX (prior-day ^VIX above / below its 1-year median); buys vs sells; removed trades are not applicable (no filter).

## Luck tests
COMMON (c) day-shift placebo: the Th series is moved by a random 20-60 trading days (both directions), all 24 versions
re-run, 1,000 draws, family-wise. Sign-flip check: the same versions with the side reversed must lose.

## Hold, Sydney
Holds 1-10 trading days. All decisions at the NY close: by hand Oct-Mar (07:00-08:00 Sydney), automation or a
trade-at-settlement / alert order Apr-Sep (06:00 Sydney). The stop is a resting order.
