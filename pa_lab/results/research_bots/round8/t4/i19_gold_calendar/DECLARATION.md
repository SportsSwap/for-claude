# Idea 19 - Gold calendar sweep: month-end (social S-3), festival drift (papers H3), COMEX options-expiry short (social S-11) - DECLARATION

Declared 2026-12-23 by R8-T4 BEFORE any market price data for this idea was read. Shared rules: ../COMMON_DECLARATION.md.
A "calendar sweep" card: run cheaply, report, expect few trades. Three sub-cards, each picked on its own p1; the luck
tests and Bonferroni count all 12 versions together. Gold days = gold 24h days (18:00-17:00 NY) that have data, dated
by their 17:00 close; "close" = 16:59 bar close, "settle" = 13:29 bar close. No stops (as the cards).

## 19a Month-end long (Seasonax via IBKR)
- Hold {last2: buy close of the 3rd-last gold day of the month, sell close of the last; last3: buy close of the
  4th-last, sell close of the last; last2+first1: buy close of the 3rd-last, sell close of the 1st day of next month}
  x entry/exit clock {17:00 close, 13:30 settle} = 6 versions.
## 19b Festival drift (Quantpedia 2025)
- Festival dates as listed in round8/scout_papers.md H3 (Lunar New Year, Diwali, Eid al-Fitr 2013-2025; Christmas
  25 Dec), some +/-1 day uncertain by country (stated). D0 = first gold day on or after the festival date.
- Start {D0-2, D0-1} (buy at that gold day's 17:00 close) x festivals {all four, Asian three} ; sell at the 17:00
  close of D0+2 = 4 versions.
## 19c COMEX options-expiry short (folklore)
- OG monthly expiry = 4 business days before the end of the month preceding the contract month (NYSE business days
  as the CME stand-in), moved one business day earlier if it falls on a Friday or the day before a holiday.
- Short at the 17:00 close 5 gold days before expiry, cover at the expiry day's 17:00 close.
- Months {all, active delivery months only (expiries in Jan/Mar/May/Jul/Sep/Nov)} = 2 versions.
## Pick, gate, reports
- Each sub-card: robust p1 pick (>= 20 p1 trades; 19b has ~35-45). Gate on Yahoo GLD daily 2004-2012 (close-to-close
  stand-in for both clocks; MGC cost scaled as % of price): the pick must not lose money there.
- Report the random baseline (same hold, same side, random gold days, same count per year) beside each.
- Overlap note: 19a and 19c share days near month-end; they are not both read as edges if they share days.
## Luck
Placebo dates (random start days, same count per year, same hold), 1,000 draws, family-wise over all 12; Bonferroni
t; deflated Sharpe; MC; random walk (d2lib.random_walk_daily through the same daily code).
## Hold, Sydney
2-4 days (19a/19b), 5 days (19c). By hand at the 17:00 NY close = 09:00 Sydney (summer) / 07:00 (winter); the 13:30
settle clock = 05:30 / 03:30 Sydney (resting/timed orders).
