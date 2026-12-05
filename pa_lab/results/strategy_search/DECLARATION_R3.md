# Strategy search, round 3: event days (declared 2026-12-05, after rounds 1-2 were run, before anything below)

Rounds 1-2 tested chart patterns. Round 3 tests dated events, using the lab's verified calendars
(data/news: FOMC 2013-2026 from federalreserve.gov, NFP and CPI from bls.gov). Stock-style 5-minute bars,
regular hours, 2013-2026 (holding past 16:00 earns the overnight gap). Same periods, costs, engine, robust pick on
period 1, "holds up" rule, and for long-only versions "beats buy-and-hold Sharpe in periods 2 and 3".
The permutation test is replaced by a PLACEBO-DATE test (fits dated events better than shuffling bars): the same
number of event days per year drawn at random from non-event days, the whole grid re-run, best robust score kept;
200 draws; p = share at least as good as the real dates. Survivor = holds up + beats B&H if long only + p <= 0.05.

H1 Pre-FOMC drift (long only): buy at [16:00 the day before, 09:35 on the day], sell at [13:55, 16:00] on the
   FOMC day (statement at 14:00).
H2 FOMC reaction (long/short): direction of the move from 13:55 to [14:05, 14:15, 14:30] -> [follow, fade] it until 16:00.
H3 Report-day open (NFP and CPI days, 08:30 releases; long/short): the overnight gap's direction at the 09:35 close,
   [follow, fade], exit after [60, 180, 385] minutes; events [NFP, CPI, both].
H4 Pre-holiday (long only): hold from the close 1 or 2 trading days before a weekday market holiday until the close
   before the holiday [1, 2 days held]; holidays = weekdays with no regular session (known in advance).
About 8 picks (4 families x NQ/ES). Results: all_versions_r3.csv / picks_r3.csv.
