# Idea 15 - ASX calendar sweep: index-rebalance close short (S-8) + end of financial year (S-10)
(declared 2026-12-24, before any data was read). Cheap check, few trades expected. Shared: ../COMMON_DECLARATION.md.

## 15a - index event day: short into the closing auction (S-8, 2 versions)
- Why: index funds trade the S&P/ASX quarterly rebalance (effective after the close of the 3rd Friday of Mar/Jun/Sep/
  Dec) and MSCI reviews at the close. Krueger: FTSE confirmed; Australia +12.6 bp search, -3.5 bp holdout (not
  confirmed). The CFD follows the SPI, which has no auction print, so only part of the effect may show.
- Event days: the 3rd Friday of Mar/Jun/Sep/Dec (if not an ASX day: the ASX day before it) + MSCI review days =
  the last ASX day of Feb/May/Aug/Nov (the usual MSCI "as of the close of the last business day" effective date;
  no MSCI release file is in the repo, so this rule-of-thumb date is used and said).
- Sell the SPI at P(15:10) (V1) or P(15:40) (V2); buy back at P(16:12). Window 15:10 - 16:12 >= 80% full.
- Placebo: the same rule on all other Fridays (and on all other ASX days), reported side by side.
- S&P days vs MSCI days reported apart (information, not versions).
- Pick on p1 (>= 5 p1 trades; too few to judge is expected).

## 15b - end of financial year (S-10, 4 versions)
- Why: Australian tax-year seasonals (June tax-loss selling, July rebound; Brown-Keim-Kleidon-Marsh 1983), fading.
- Trading-day calendar from Yahoo ^AXJO dates. Buy at the day close C (P(16:30), Dukascopy) of the 3rd-last (V1/V2)
  or the last (V3/V4) ASX trading day of June; sell at C of the 5th (V1/V3) or 10th (V2/V4) ASX trading day of July.
  If Dukascopy has no valid session on an entry/exit date, that year is skipped (reported).
- Old-years gate FIRST for all 4 versions on ^AXJO daily closes 1993-2012 with the AP cost as a share of price
  (2.24 / index level): the p1 pick dies if it lost money there.
- Placebo: the same 2-week hold started on random ASX days of other months (1,000 draws).
- ~13 trades in the lab window: no luck test can pass; reported honestly.

## Pick and tests
6 versions in all (counted with the rest of t3). Daily Sharpe as the common declaration (15b marked only at exit:
whole trade on the exit day). t-test, placebo, MC; candidate.pine only if a pick passes the first screen.
- Placed from Sydney: 15a by hand mid-afternoon (sell 15:10/15:40, buy back 16:12) on the listed days; 15b by hand
  at the ASX close on two days a year.
