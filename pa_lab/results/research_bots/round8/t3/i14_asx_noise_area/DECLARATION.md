# Idea 14 - ASX day-session noise area (C-D7) with the early-bird baseline (P-G5) (declared 2026-12-24, before data)

Shared rules: ../COMMON_DECLARATION.md.

**Why it might work (D7):** the Nasdaq noise-area logic (follow a move well outside its normal size for the time of
day) in the market the user can watch all day; US-driven re-pricing and China data (11:30 / 12:00 Sydney) push local
trend flow. **Against:** the literature finds little ASX intraday momentum (Ho-Lv-Schultz 2021; Baltussen et al.
Table B1: SPI weakest of 17); the noise area did not travel to the S&P; ASX costs are heavy.
**G5 early bird:** Jayawardena-Omura-Li 2019 (buy the first half hour, sell the last); mostly a baseline.

## Family D7 - noise area (16 versions)
- Anchor O = P(10:10) on day d. Checks at tau = 10:30, 11:00, ..., 15:30 (11 checks, price at tau).
- move(tau) = mean over the prior N ASX days that are valid for this rule of |P(tau) / O - 1| (those days' own
  anchors). Bands U = O x (1 + m x move(tau)), L = O x (1 - m x move(tau)).
- At a check: flat and price > U -> buy; flat and price < L -> sell short. Long and price <= U -> exit (back inside),
  and if price < L at that check -> reverse to short. Short mirror. Positions still open after the 15:30 check are
  closed at P(T).
- Side: both; or "with the overnight gap only" = only trades whose side equals sign(O - C(d-1)) (a filter: the trades
  it removes are reported).
- No stop. Fills at the check prices (market orders at bar closes).
- Grid m {1.0, 1.5} x N {14, 20} x T {16:05, 16:25} x side {both, with gap} = 16; neighbour axes in that order.
- Needed window: 10:10 - T has bars in >= 80% of its minutes; the move averages use only days valid by the same test.

## Family G5 - early bird (6 versions, baseline)
- Buy at E1 P(10:10) or E2 P(10:30); sell at X1 P(15:30), X2 P(16:05), X3 P(16:30). No stop. Every valid day.
- Grid E2 x X3 = 6 (neighbour axes E, X). Needed window 10:10 - 16:30 >= 80% full.

## Pick and tests
- D7 pick = best robust p1 score among its 16 (>= 20 p1 trades); G5 reported as the baseline with its own robust best.
  Both are first-screened.
- Extra: average trade in SPI points vs 2.24 (AP) / 3.2 (mini); entries 11:30-12:30 (China data hour) vs the rest;
  buys vs sells.
- Luck: slot shuffle (200 draws) on the forward-filled 09:50-16:29 grid, family-wise over all 22 versions; random walk;
  t-test (Bonferroni 22, and 230); MC; deflated Sharpe. No limits/targets: strict and TradingView way are the same.
- Placed from Sydney: by hand with TradingView alerts at the :00 / :30 checks from 10:30 to 15:30, flat by 16:05/16:25.
