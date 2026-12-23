# Idea 1 - Four-market dip-limit book, sized by stretch (SHORTLIST 1, scout_designs.md C-D1) - DECLARATION

Declared 2026-12-23 by R8-T1 before any market data was read for it. Shared rules: ../COMMON_RULES.md (family DAY).

## Who pays
The next session's early flush after a weak close (late sellers, margin calls, stops), bought with a resting limit and
sold on the snap-back. Round 7 (dip_limit_day) held in every period but was rare (~8 a year) because the stretch was a
GATE; here the stretch is a SIZE and the rule runs on four markets.

## Rules (each market m on its own session; decided at its session close C_t)
- Signal: IBS_t < 0.25 (session bar).
- Order for m's next session: buy LIMIT at C_t - k x ATR14, live from the session's first bar to 5 minutes before its
  close (US 09:30-15:55 NY; gold COMEX 08:20-13:25 NY; ASX 09:50-16:25 Sydney). Unfilled = cancelled.
- Exit: X1 = the session close (close of its last bar); X2 = resting target at C_t (traded through), else the close.
  No stop (data-hole rule only).
- Mode: A = only when the stretch is on, 1 contract (the round-7 rule); B = every signal, 1 contract;
  C = every signal, 2 contracts when the stretch is on, else 1.
- Book: K1 = NQ + gold + ASX; K2 = NQ + ES + gold + ASX (1 MNQ, 1 MES, 1 MGC, 1 mini SPI per contract unit).
  Book Sharpe = equal-weight mean of the legs' daily % (contracts included); book dollars = sum of 1-unit dollars
  (A$ x 0.70).
## Grid
Per market: mode {A, B, C} x k {0.25, 0.5} x exit {X1, X2} = 12 (48 market runs). Book versions: the same setting on
every leg x book {K1, K2} = 24. Ordered: k. Categorical: mode, exit, book.
Pick on the p1 BOOK Sharpe (robust, >= 30 book trades in p1). Main version (gate): B | k 0.25 | X2 | K2.
Reported, not picked: gold-24h-day variant of the gold leg (signal at the 16:59 NY close, limit live 18:00-16:55,
exit at 16:59); ATR-equalised book (leg weights 1 / prior calendar year's mean ATR14 %, normalised).

## Gate (Yahoo daily)
Each leg on its Yahoo index (^NDX, ^GSPC 1993-2012; GC=F 2000-08 .. 2012-11; ^AXJO 1993-2012) with the round-7 daily
limit rule (fill if the next day's open < L at the open, or low < L at L; target only if high AND close > target, else
the close). Modes A/C need the vol index: gold ^GVZ from 2008, ASX ^AXVI from 2008 (earlier days: stretch off).
Book gate = equal-weight daily % of the legs with data on that day.

## Report extra
Trades per market per year; share of book trades on days with no US (NQ) dip signal and their average; correlation of
the legs' daily pnl; fill rate and next-session close-to-close return of unfilled signals per market; mode B vs C;
signal days vs non-signal days (the same limit order placed after EVERY close: does IBS < 0.25 matter, or is it the
limit doing the work?); touch-fill variant; buys only (long-only idea).
Hold: hours (fill to the session close).
