# Bot A idea 2: overnight drift at the European open (declared 2026-12-14, before any data for it was read)

Source: Boyarchenko, Larsen & Whelan (RFS 2023): US index futures earned most of their return 02:00-03:00 New York
(European open), more so after end-of-day sell-offs (dealer inventory unloaded when liquidity returns). The authors'
July 2026 update says the drift was about flat in 2021-25 for ES and NQ - so p2/p3 are expected to fail; tested
because it is the one rule the user could place while awake (17:00-19:00 Sydney).
Related earlier lab test: round 2 G3 held from the 16:00 close to 03:00/08:00/09:30 (2019+ only); this is the
paper's one-hour window, from 2013.

## Rule (Nasdaq-100 CFD 24-hour minutes, USATECHIDXUSD, New York time; long only)
- Day t (Mon-Fri): entry = close of the last minute bar starting in [01:50, 02:00) NY; exit = close of the last
  bar starting in [X - 10 min, X), X = exit time. No trade if either is missing. No stop, no target.
- Previous session = the latest regular session (09:30-16:00, the same "day used" test as idea 1) dated before t.
  "Prior day down": its 16:00 price < the 16:00 price of the session before it. "Prior last hour down": its
  16:00 price < its 15:00 price (proxy for selling into the close).

## Versions (6): exit X in {03:00 (paper), 04:00} x condition in {always, prior day down, prior last hour down}

## Costs, periods, judging: identical to idea 1's declaration (real MNQ 1.12 points/$2 a point, 0.005%, 0.02%;
pick on p1 by robust Sharpe at real MNQ cost; screen < 0.3 = dead; survivors get the full checklist and the same
pass bar). Night-session MNQ spreads are wider than 1 tick, so real costs here are if anything understated.

## Addendum 2026-12-14 (after checking data COVERAGE only; no returns looked at)
The Nasdaq CFD has no quotes before 02:00 NY in most of 2015-2017 (data starts at 02:00), so a bar in
[01:50, 02:00) is missing for about three years of p1. Entry is therefore changed, for all years alike, to the OPEN
of the first minute bar starting in [02:00, 02:10) NY (the same price moment, 02:00). Exit unchanged. Coverage of
the 02:00-04:00 window: 2013 about half the days, 2014 onward nearly every weekday.
