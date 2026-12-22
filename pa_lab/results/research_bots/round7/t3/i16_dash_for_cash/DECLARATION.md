# Idea 16 - Dash-for-cash turn of the month, moved with the settlement rule - DECLARATION

Declared 2026-12-22 by R7-T3 BEFORE any market data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
Source: Etula, Rinne, Suominen & Vaittinen, "Dash for Cash", RFS 33(1) 2020 (scout_papers.md S2). Who pays: funds that
sell stocks to raise month-end cash on the last day that still settles before month-end, then buy back; low returns in
the selling window predict high returns into the turn of the month.

## Calendar
- T = last NYSE trading day of the month. Settlement lag s: 5 days before 7 Jun 1995, 3 until 5 Sep 2017, 2 until
  28 May 2024, 1 after (round-3 d2lib.settlement_lag). Dash day D = T - s trading days (T-3 / T-2 / T-1 in the lab
  window; T-5 before Jun 1995, gate only).
- Placebo calendar (evidence, not a candidate): D fixed at T - 3 throughout.
- Selling window W = the 5 trading days ending at the close of D-1 (return from the close of D-6 to the close of D-1).

## Rules (long only)
- Condition: return(W) <= theta, theta in {0, -0.5 x sigma5}; sigma5 = standard deviation of overlapping 5-day close-to-
  close returns over the 252 trading days before D-1 (known at that close).
- Entry in {close of D-1, 12:00 ET on D (close of the 11:59 bar; the paper's "sell in the morning, buy in the afternoon")}.
- Exit in {close of T-1, close of T+3}. If the exit day is not after the entry, the trade is skipped.
- Disaster stop 3 x ATR14 from the entry price (resting; minutes).
- Grid (ordered axes): theta (2) x entry (2) x exit (2) x calendar {settlement-adjusted, fixed T-3 placebo} = 16 versions
  per market; only the 8 adjusted versions are candidates for the pick; the 8 placebo rows are reported beside them.

## Markets and pick
Pooled MES + MNQ (scout: too few trades per market). The pick is the best robust pooled p1 score among the 8 adjusted
versions (neighbours along theta, entry, exit). Each market reported separately too.

## Gate (Yahoo 1993 - Nov 2012)
Close-entry versions only (the 12:00 entry needs minutes), SPY and QQQ daily bars, daily-bar stop, 0.02% cost. The idea
dies if the MAIN version (theta 0, close of D-1, exit T+3, adjusted) loses money on SPY, or fewer than half the
adjusted close-entry versions make money on SPY.

## Reports
Each settlement era apart (Dec 2012 - Aug 2017, Sep 2017 - May 2024, Jun 2024 - Dec 2025), adjusted vs fixed-T-3
calendar (does the effect MOVE with the settlement rule?), the trades the theta filter removes (months it skips) and
their result, the lab's earlier unconditional turn of month for comparison.

## Luck tests
COMMON (c) day-shift placebo: every month's calendar (D, W, T) moved by the same random 20-60 trading days in a draw,
all 16 versions re-run, 1,000 draws, family-wise over the 8 candidate versions.

## Hold, Sydney
2-6 trading days. Close entries/exits: by hand Oct-Mar, automation Apr-Sep. The 12:00 ET entry = 03:00-04:00 Sydney:
automation (a TradingView alert or a timed order).

## Addendum 2026-12-22 (before any data was read): same-day trades
"Exit day not after the entry -> skipped" means: a CLOSE entry whose exit close is the same close is skipped; a 12:00
entry on D whose exit is the close of the same day (D = T-1 after May 2024 with exit "T-1") is kept as a 4-hour trade.
