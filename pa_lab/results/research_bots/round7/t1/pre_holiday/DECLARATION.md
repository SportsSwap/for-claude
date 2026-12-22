# Idea 6 - Pre-holiday close (C-D7) - DECLARATION

Declared 2026-12-22 by R7-T1 before any data was read for it. Shared rules: ../COMMON_RULES.md.
Source: round7/scout_designs.md D7 (Ariel 1990; Lakonishok & Smidt 1988; Kim & Park 1994). The lab's earlier
"pre-holiday" calendar rule (strategy search round 3) held close-to-close; this is the scout's version with
open / close / 2-close exits and the IBS condition - a real variation, declared as such.
Who pays: shorts and hedgers who will not carry risk over a closure cover into the last close before it.

## Rules (long only)
Event sessions: the last session before each NYSE full-day market holiday (a weekday with no session, excluding
unplanned closures: 11-14 Sep 2001, 11 Jun 2004, 2 Jan 2007, 29-30 Oct 2012, 5 Dec 2018, 9 Jan 2025) and the
session before each half-day (13:00 close). Half-days: lab window = sessions whose regular hours end by 13:00;
gate = the rule list (day after Thanksgiving; 24 Dec and 3 Jul when they are Mon-Thu sessions).
Entry: buy at the event session's close (13:00 if it is itself a half-day).
Exit: X1 the next session's 09:30 open; X2 the next session's close (13:00 on half-days); X3 the close 2 sessions later.
Condition: C1 all events; C2 only if the event session's IBS < 0.5.
Stop: resting 2 x ATR14.
Grid: X 3 x C 2 = 6. Ordered: X, C. Judged POOLED NQ + ES (equal-weight daily % pnl; trades counted NQ + ES),
because there are only ~10-12 events a year.
Main version: C1, X2.

## Gate (Yahoo 1993-2012)
All 6 versions on daily bars (X1 = next open; stop on the following daily bars, stop first).
Hold: 1 night to 2 days.
