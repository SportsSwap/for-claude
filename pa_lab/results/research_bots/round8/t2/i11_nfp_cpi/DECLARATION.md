# Idea 11 - Gold reaction to NFP / CPI, follow to the settle (P-G4) - DECLARATION
Written 2026-12-24 before any gold price data was read. Shared rules: ../COMMON_DECLARATION.md.
Source: scout_papers.md G4. Round 7 found the NQ CPI/NFP morning follow no better than random days, so gold must beat
its own placebo days.

## Event dates
- NFP and CPI rows of data/news/news_calendar.csv, Dec 2012 - Dec 2025 (BLS Employment Situation and CPI release
  archives, saved at data/news/sources/bls_empsit_archive.htm and bls_cpi_archive.htm; release time 08:30 NY; the
  2025 shutdown dates as published: Sep-2025 CPI on 24 Oct, Sep-2025 NFP on 20 Nov, Nov-2025 NFP on 16 Dec, no
  Oct-2025 CPI). Nothing is missing, so no new calendar is built (checked: 12 + 12 a year 2012-2024, 11 + 11 in 2025).

## Rules (gold minutes, New York)
- P0 = the 08:29 bar close (last price before the release). Reaction m = P(08:30 + E) / P0 - 1, E in {5, 15}
  minutes, where P(08:30 + E) = close of the bar before 08:30 + E (08:34 / 08:44 bar close).
- Gate: |m| >= c x sd(m over the prior 12 events with data, same E); c in {0 (every event), 1.0}. m = 0 -> no trade.
- Entry in the direction of m, market at that same bar close.
- Exit: X1 = price at 11:30 (London close); X2 = 13:29 bar close (COMEX settle).
- Stop: none, or back through P0 (long stop at P0, short stop at P0).
- Grid: E 2 x c 2 x exit 2 x stop 2 = 16 versions. Fade mirror (against m) E 2 x c 2 x exit 2, no stop = 8 rows,
  reported and counted, never picked.
- A day trades only if its 08:00-exit window is >= 80% real minutes and the 08:29 and entry bars exist.

## Pick, reports, luck
- Robust p1 pick over the 16, among versions with >= 30 p1 trades. NFP and CPI reported apart; per year.
- PLACEBO (the key check): the same 16 versions on random non-event gold days (no NFP, CPI or FOMC day; COMEX full
  days only), the same number per calendar year as the real events, 1,000 draws, family-wise max over the 16 (the
  gate's sd uses the prior 12 placebo days of that draw). Also reported: the average |08:29 -> 08:35| move on event
  days vs other days (the release is real) and the mean follow-through on events vs placebo days.
- Bonferroni 24 (16 + 8 fade). First screen, pass bar: common declaration (>= 30 trades per period, else "too few").

## Placing it from Sydney
08:35 / 08:45 NY = 22:35 / 22:45 Sydney in winter (by hand, with a resting stop at P0 and a broker time exit),
00:35 / 00:45 in summer (by hand if awake, else automation). Exit 11:30 NY = 03:30 / 01:30 Sydney: time exit.
