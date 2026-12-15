# S2 setups - rules shared by ideas 17, 18, 19 (declared 2026-12-15, before any market data was read)

Tester: R3-S2. Code: scripts/research_bots/round3/s2_setups/. Tests: tests/test_r3_s2_*.py.

## Data
- Nasdaq-100 Dukascopy minute CFD (USATECHIDXUSD) = main market, MNQ costs. S&P 500 (USA500IDXUSD) = second market,
  MES costs, run with the same grid; the Nasdaq pick is reported unchanged on S&P.
- All 24-hour minutes are used (like the MNQ futures chart). A "session day" starts 18:00 New York (as CME); minutes
  17:00-18:00 belong to the day they are in (normally there are none).
- Days 2012-12 to 2026-11-06 only, read inside the logged `lab.guard.unlock("final_test")`.
- Bars of 30m/1h/2h/4h (and 15m) for ideas 17 and 18 are built on the New York clock aligned to 18:00 (4h bars:
  18-22, 22-02, 02-06, 06-10, 10-14, 14-18), as TradingView/CME show NQ1!. Idea 19 bars (1m/3m/5m) are aligned to
  the clock. Indicators use completed bars only; a signal at a bar's close acts from the next minute.

## Honest fills (CLAUDE.md item 2) - exits are walked on the 1-minute bars
- Market entry at a bar close = that bar's last close. Buy/sell STOP entries fill on a touch at the level, or at the
  minute's open if it opened beyond. LIMIT entries fill only if price trades THROUGH the level (touch-fill variant
  reported for the pick), at the level or at a better open.
- Stop-loss fills on a touch (or at the open if gapped through). Target fills only if traded THROUGH (touch variant
  reported). If a minute reaches both stop and target, the stop is assumed first. In the entry minute of a stop or
  limit entry only the stop is checked (assumed hit if that minute's range reaches it); no target that minute.
- Planned risk R = |order level - stop|. Target = level + m x R. Break-even (when on): after a minute trades at or beyond
  fill + 1R, the stop moves to the fill price from the next minute. Trailing (when on): at each signal-timeframe bar
  close the stop moves to (best price since entry - 1R) if that is tighter. Time stop N: exit at the close of the N-th
  signal-timeframe bar close after entry. Ideas 17/18 swing: may hold overnight and over weekends (gaps fill at the
  open); a safety cap exits after 100 signal bars. Idea 19: flat at the 15:59 minute close (16:00 NY).
- One position at a time per version; a new setup is ignored while a trade is open.

## Costs and reports
- Main number: real MNQ cost 1.12 index points a round trip ($2/pt, so $2.24); S&P: MES 0.75 pts ($5/pt).
  Also 0.005% and 0.02% of price a round trip.
- Daily P&L in % of price is marked to market at each session day's last close (swing trades spread over days);
  Sharpe = daily, x sqrt(252), all session days counted (zeros on flat days).
- Periods: p1 Dec 2012 - Sep 2021 (pick only here), p2 Oct 2021 - Jul 2024, p3 Aug 2024 - 6 Nov 2026; per year too.
- Dollars on 1 contract: per year, worst month, worst drop, longest losing streak, without best 1% of trades, buys
  vs sells; trade-order Monte Carlo (10,000) for the drop range.

## Pick and screen
- Every version is run; the pick per idea is the version with the best robust score = its own p1 real-cost Sharpe
  averaged with its +/-1 grid neighbours on every dimension (lab_checks.robust), in the declared dimension order.
  Versions with fewer than 30 p1 trades cannot be the pick (they still count as neighbours and as trials).
- Report how many versions are positive at real cost in p1 (and p2, p3).
- First screen: if the pick's own p1 real-cost Sharpe is < 0.3 the idea is dead (no rescue filters).

## Luck tests (only for ideas that pass the screen)
- Bonferroni t-test on R per trade (real cost) with n = every version of all three ideas.
- Deflated Sharpe (Bailey & Lopez de Prado) with n = all versions of the idea (and of the three ideas).
- Slot-shuffle null (lab_checks.slot_shuffle on the minute bars, slot = minute of day, p2+p3 shuffled); statistic =
  p2+p3 real-cost Sharpe; family-wise p = share of shuffles whose MAX over all versions of the idea beats the
  pick (at least 200 shuffles, more if time allows).
- Random-walk run of the simulator must show no edge (test file).

## Pass bar (unchanged, BRIEF.md)
p2+p3 Sharpe >= 0.5 at real cost AND positive in p2 and in p3 separately; positive at 0.02% cost; family-wise
shuffle p <= 0.05; then the confirmation markets (2 of 3 profitable, unchanged) and beats buy-and-hold
risk-adjusted. Anything else is reported as failed with the reason.
