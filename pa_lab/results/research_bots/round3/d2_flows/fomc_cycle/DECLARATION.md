# Idea 10: stock returns over the FOMC cycle, even weeks - DECLARATION

Declared 2026-12-15 by R3-D2 BEFORE any market data for this idea was read (only the Fed's meeting calendar was
downloaded). Shared rules: ../COMMON_RULES.md. Source: Cieslak, Morse & Vissing-Jorgensen (2019) "Stock Returns over
the FOMC Cycle", Journal of Finance 74(5). Details: ../../scout_papers.md A4.

**Who pays us:** a risk-premium timing idea (weaker than a flow): the paper ties high returns in even weeks of the FOMC
cycle to the Fed's informal communication (board meetings, leaks); holders who are under-exposed or hedged in those
weeks give up that premium. The lab already tested the pre-FOMC drift (day -1 to 0); weeks 2/4/6 are new.

## FOMC calendar (dates known in advance)
- Day 0 = the announcement day (last day) of each SCHEDULED FOMC meeting. Unscheduled meetings and conference calls are
  left out. 1994-2012: from the Fed's historical pages (federalreserve.gov/monetarypolicy/fomchistoricalYYYY.htm, saved in
  scripts/research_bots/round3/d2_flows/fomc_dates.csv with the heading text); 2003-09-15 is dropped (a special session
  with no policy statement; the scheduled meeting with a statement was 16 Sep). 2013-2026: the lab's
  data/news/fomc_history.csv + news_calendar.csv list, checked against the Fed pages in data/news/sources/.
- March 2020: the scheduled 17-18 March meeting was cancelled (replaced by unscheduled 3 and 15 March moves). As the
  cycle must use dates known in advance, 18 Mar 2020 stays as a cycle day 0 (declared; the effect on the result of using
  15 Mar instead is reported, not judged).
- The paper starts in 1994 (first year with same-day statements), so the gate for this idea is 1994-01-03 .. 2012-11-30.

## Cycle weeks (trading days)
For each trading day d: k = trading days since the most recent day 0 (day 0 itself has k = 0), m = trading days until the
next day 0 (m = 0 on day 0). The day's week (the return of day d = close d-1 to close d):
- m in 1..1 (day -1) or k in 0..3 -> week 0; m in 2..6 -> week -1 (these take priority over the counts from the last
  meeting);
- else by k: 4-8 week 1, 9-13 week 2, 14-18 week 3, 19-23 week 4, 24-28 week 5, 29-33 week 6, 34+ week 7 (flat).
The target position of day d is known at the close of day d-1 (the calendar is known in advance). Runs of days with the
same target become one trade (entry at the close before the run, exit at its last close).

## Versions (ordered as listed)
- weeks in {246: long weeks 2/4/6 (the new part), 0246: long weeks 0/2/4/6 (the paper), 0246+odd: long 0/2/4/6 and short
  weeks 1/3/5, 246+odd: long 2/4/6 and short 1/3/5}.
- trend in {none, sma200}: sma200 = a long run is taken only if the close at entry is above its 200-day average, a short
  run only if below it.
- exit grid: the 6 COMMON combinations (stop none/3/2 ATR x target none/2R).
= 4 x 2 x 6 = 48 versions per market. **MAIN version:** weeks=246, trend=none, no stop, no target (the user's ask,
"long in even weeks 2/4/6, flat otherwise"). The paper's own (0246) is reported next to it.
Reported, not judged: average return per cycle week (-1..6) per period, so the pattern itself can be seen.

## Trades a year, pass bar
About 8 meetings x 3 even weeks = ~24 trades a year (more with odd-week shorts). Pass bar unchanged (COMMON_RULES).
Extra luck test for this idea (reported next to the slot shuffle): a placebo-calendar null where every meeting date in
p2+p3 is moved by the same random number of trading days (-15..+15, not 0), 1,000 draws, family-wise over the 48.

## Placing it from Sydney
Pure calendar: every entry and exit date is known weeks ahead, so orders only need to be done at (or near) the NY close
on known days; easiest of the three.
