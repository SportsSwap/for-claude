# Idea 9: front-running pension 60/40 month-end rebalancing - DECLARATION

Declared 2026-12-15 by R3-D2 BEFORE any market data (stocks or bonds) for this idea was read. Shared rules:
../COMMON_RULES.md. Source: Harvey, Mazzoleni & Melone (2025) "The Unintended Consequences of Rebalancing" (NBER
w33554); settlement-cycle timing: Etula, Rinne, Suominen & Vaittinen (2020, RFS). Details: ../../scout_papers.md A1.

**Who pays us:** pension / target-date / balanced funds that must rebalance back to fixed stock-bond weights near
month-end, in size and regardless of price. Selling (buying) pressure in the last days of a month after stocks beat
(lagged) bonds, which reverses at the turn of the month.

## Data
- Stocks: see COMMON_RULES (QQQ/SPY/^NDX/^GSPC gate; NQ/ES CFD daily 16:00 bars for p1-p3).
- Bonds, gate: a synthetic 10-year par Treasury from Yahoo ^TNX (10-year yield): daily return = y(t-1)/252 +
  (price of a 10-year bond with coupon y(t-1), semi-annual, revalued at y(t)) - 1. Checked against IEF where both exist
  (2002-07 .. 2012): share of month-end signals with the same sign is reported.
- Bonds, p1-p3: Yahoo IEF adjusted close (total return; ETF closes 16:00 NY), days aligned to the stock days (a missing
  IEF day carries the last value). Version check (reported only, not a grid version): TLT instead of IEF.

## Signal (the paper's "Calendar" signal, equity-only leg)
- Month-to-date returns from the close of the last trading day of the previous month to the close of day t:
  Re(t) stocks, Rb(t) bonds. 60/40 equity weight drift = 0.6(1+Re)/(0.6(1+Re)+0.4(1+Rb)) - 0.6, whose sign is the sign
  of Re - Rb. Position = -sign(Re - Rb): stocks beat bonds -> SHORT stocks; bonds beat stocks -> LONG.
- L = last trading day of the month (trading-day calendar known in advance).

## Family A: calendar rule (the paper)
Dimensions (ordered as listed):
- W in {3, 4, 5}: enter at the close of day L-W with the signal measured at that close.
- last in {hold, skip}: exit at the close of L (hold the last day) or at the close of L-1 (funds avoid the last day).
- rev in {off, on}: on = also the paper's reversal day: the opposite position from the close of L to the close of the
  first trading day of the new month (same signal; if last = skip the position is flat over day L).
- mag in {off, on}: on = trade the month only if |Re - Rb| at entry is above the median of the same quantity over the
  previous 12 months' entries (bigger drift, bigger flows). Trades it removes are reported (CLAUDE.md item 6).
- exit grid: the 6 COMMON combinations (stop none/3/2 ATR x target none/2R).
= 3 x 2 x 2 x 2 x 6 = 144 versions.
**MAIN version (paper):** W=5, last=hold, rev=off, mag=off, no stop, no target.

## Family B: threshold rule (the paper's second signal)
- 11 simulated 60/40 portfolios with bands delta in {0, 0.25, ..., 2.5}% that rebalance to 60% at a close when their
  equity weight is more than delta away from 60% (the first one starts at 60/40 on the first day of data).
  Th(t) = average over the 11 of (equity weight at close t before that close's rebalance - 60%).
- Position for the next day: SHORT if Th(t) > x, LONG if Th(t) < -x, else flat; re-decided every close (same-side days
  merge into one trade). x in {0.5%, 1.0%, 1.5%} x the 6 exit combinations = 18 versions.

## Family C: "dash for cash" settlement-dated turn of month (Etula et al.; long only)
- s = US equity settlement lag: 5 days before 7 Jun 1995, 3 until 5 Sep 2017, 2 until 28 May 2024, 1 after.
- entry in {L-(s+1), L-s} (close), exit in {first, third} trading day of the new month (close).
  2 x 2 x 6 exit combinations = 24 versions. Reported next to the lab's earlier unconditional turn-of-month result.

Total: 186 versions per market. Robust neighbours only within a family; the pick is the best robust p1 score over all
three families (per market).

## Trades a year, pass bar
About 12 (family A, +12 with rev) and 12 (C) a year, so a period has 30-110 trades; Family B more. The "at least 30
trades per period" rule applies (p3 = 27 months -> ~27 family-A trades: if under 30 it is reported as "too few to judge"
rather than passed). Pass bar: COMMON_RULES / BRIEF, unchanged.

## Placing it from Sydney
Signal at the 16:00 NY close of day L-W (needs month-to-date stock and bond returns: can be read at 15:50 NY), exit at a
known close. Calendar known weeks ahead; only the direction is decided on the day.
