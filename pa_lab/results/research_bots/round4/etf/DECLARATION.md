# R4-E declaration - round-4 ideas 1-7 (daily / weekly / monthly ETF and index rules)

Written 2026-12-16 BEFORE any strategy was run on market data (only file dates were looked at to check downloads).
Later changes go in dated addenda at the bottom, never silent edits.

## Common to all seven
- Long only, as in the videos. Signals use only bars that are complete at the decision time (no look-ahead).
- Entries "at the close" fill at that close; "next open" fills at the next day's open (09:30 New York).
- Exits "at the close" fill at the close of the day the exit condition is true.
- Optional stop (exit grid): k x ATR(14) below the entry price (ATR = simple mean of 14 true ranges, known at entry).
  Fills on a touch; if a bar opens through the stop it fills at that open. Optional target = entry + R x stop
  distance, filled only if price trades THROUGH it (high > target; open above it fills at the open); a touch-fill
  variant ("price stopped on the line") is reported for any version that uses a target. If stop and target are both
  inside one daily bar, the stop is assumed first (worst case).
- Prices: ETFs use Yahoo daily bars scaled to total return (dividends reinvested: open/high/low/close multiplied by
  adjclose/close) for signals and pnl, buy-and-hold uses the same. MNQ uses Dukascopy Nasdaq-100 minute data turned
  into 16:00 New York daily bars (close = last minute before 16:00; next-open = 09:30 open; stops checked on the whole
  span from the previous 16:00 close, overnight included), warmed up with ^NDX Yahoo bars before Dec 2012.
- Costs: ETFs 0.02% per side (commission + slippage, i.e. 0.04% a round trip) = MAIN; 0.05% per side = stress.
  MNQ: 1.12 Nasdaq points a round trip (= $1.24 commission + 1 tick each side), $2 per point = MAIN; 0.02% a round
  trip = lab stress. Positions are fully invested (1 unit of capital, or 1 MNQ contract); cash earns nothing.
- Periods: user split train = start .. 2022-12-31, test = 2023-01-01 .. 2026-11-06; lab p1 Dec 2012-Sep 2021,
  p2 Oct 2021-Jul 2024, p3 Aug 2024-6 Nov 2026; per year. Nothing after 2026-11-06 is read.
- Report per version: CAGR, Sharpe (daily returns, all days, sqrt 252), worst drop, trades, win rate, time in market;
  MNQ also $ per year for 1 contract, worst month, worst drop $, longest losing streak, without the best 1% of trades.
  Buys vs sells: long only, so sells are "none".
- Baselines on the same instrument and costs: buy-and-hold; MACD(12,144,9) long when MACD line > signal line
  (decided and traded at the close).
- The video's rule (MAIN) is what is judged. The neighbour grid is picked on the TRAIN part only by the robust score
  (own Sharpe averaged with +/-1 grid neighbours); the p1-only pick is also shown. Count of positive versions given.
- Luck tests for anything whose MAIN or picked version beats BOTH baselines (higher Sharpe) in the test period:
  (a) t-test on % return per trade with Bonferroni over all versions of that idea x instruments; (b) trade-order
  reshuffle, 10,000 runs, for the drawdown range; (c) market-structure null: daily bars rebuilt from randomly
  resampled real daily moves (gap, high/low/close vs open) - 500 runs, family-wise max of Sharpe over all versions of
  the idea; (d) a random-walk run of the simulator must show no edge (pytest). Deflated Sharpe counting all versions.
- Holds up only if (CLAUDE.md 8 + round-4 brief): Sharpe >= 0.5 and positive in p2 and p3, positive at the stress
  cost, shuffle p <= 0.05, and it beats buy-and-hold and MACD (Sharpe) in the test period.
- Exit grid used where marked "EXIT5": (no stop, no target) = main; stop 2 x ATR; stop 3 x ATR; stop 2 x ATR + 2R
  target; stop 3 x ATR + 2R target.

## 1. Connors RSI(2), Nasdaq-100 daily
Rule: close > SMA(200), close < SMA(5), RSI(2) < 10 (Wilder) at the close -> buy at the next open; exit at the close
when close > SMA(5). Max 4 positions, lowest RSI first.
Versions: RSI threshold {5, 10 (main), 15} x EXIT5 = 15 per instrument.
Instruments: QQQ (single instrument, so 1 position), MNQ (1 contract). Point-in-time Nasdaq-100 member prices are not
available (Wikipedia has the change history but Yahoo has no prices for delisted members), so the 4-position
member version runs ONLY as a clearly flagged SURVIVORSHIP-BIASED check on the members as of 6 Nov 2026
(results/research_bots/round4/etf/ndx_members_2026-11-06.txt), 25% of capital per position, RSI thresholds
{5,10,15}, main exit only (3 versions). It is never presented as the result.
Filter report: signals removed by the SMA(200) filter (close below SMA200) and how they would have done.

## 2. Turn of the month, SPY
Rule: buy at the close of the 5th-last trading day of the month, sell at the close of the 3rd trading day of the
next month. Versions: entry {6th, 5th (main), 4th}-last day x exit {2nd, 3rd (main), 4th} day = 9, plus the main
calendar with stop 2 x ATR and 3 x ATR = 11. Instruments: SPY, MNQ. Trading days from the exchange calendar.

## 3. Rubber band, SPY daily
Rule: ATR = 5-day mean of (high - low); buy at the close when close < highest high of the last 5 days - 2.5 x ATR;
exit at the close when close > the prior day's high. Versions: multiplier {2.0, 2.5 (main), 3.0} x EXIT5 = 15.
Instruments: SPY, MNQ.

## 4. QQQ 2-day MFI
Rule: MFI(2) < 10 at the close -> buy at that close; exit at the close when close > prior day's high, or at the close
of the 10th day held. MFI uses typical price (H+L+C)/3 x volume. Versions: threshold {5, 10 (main), 15} x EXIT5 = 15.
Instruments: QQQ; MNQ traded on the QQQ signal (QQQ volume; Dukascopy has no real volume) at the NQ 16:00 close.

## 5. IWM end of June
Rule: buy at the close of the first trading day after 23 June, sell at the close of the first trading day of July.
Versions: entry {1 day earlier, main, 1 day later} x exit {1st (main), 2nd, 3rd July trading day} = 9. Instrument
IWM (2000 on). About 26 trades in all - flagged as too few to judge on its own.

## 6. Faber monthly SPY / GLD / TLT
Rule: at each month-end close, hold each asset for the next month if SMA(3 monthly closes) > SMA(10 monthly closes),
else that third sits in cash; equal thirds (re-set each month; cost charged on each third bought or sold, and on the
re-weighting trades). Versions: fast {2, 3 (main), 4} x slow {8, 10 (main), 12} = 9. Common history from Nov 2004
(GLD start). Baselines: equal-third buy-and-hold rebalanced monthly; MACD(12,144,9) per asset on daily closes, a
third each. No MNQ version (not a Nasdaq rule).

## 7. XLP weekly RSI(2)
Rule: weekly bars (week's last trading day close); 2-week RSI (Wilder RSI(2) on weekly closes) < 15 -> buy at that
weekly close; exit at the weekly close when RSI(2) > 20. Versions: entry {10, 15 (main), 20} x exit {20 (main), 35,
50} = 9, plus main with stop 2 x and 3 x weekly ATR(14) = 11. Instrument XLP (1998 on).

## Ranking
RANKING.md ranks the seven in plain words by: passes/fails the bar, test-period Sharpe vs both baselines, MNQ $ per
year where applicable.

## Addendum 2026-12-16 (user instruction: the lab now stops at 31 Dec 2025)
- All of 2026 is kept unseen for the user's own TradingView test. Every data read in this study is now capped at
  2025-12-31. Periods: train <= 2022-12-31, test 2023-01-01 .. 2025-12-31; lab p3 = Aug 2024 - 31 Dec 2025.
- What of 2026 was touched before the instruction arrived (stated honestly): the Yahoo files I downloaded (IWM, GLD,
  XLP, the Nasdaq-100 members) and the Nasdaq-100 minute data were loaded up to 6 Nov 2026, and one full grid run over
  all seven ideas was computed through 6 Nov 2026. Its output file was deleted WITHOUT being opened; no strategy
  result containing 2026 was seen. The only 2026 numbers seen were raw prices from data checks (last rows of files).
  My downloaded files were trimmed to 2025-12-31 and the MNQ daily cache was rebuilt to 2025-12-31.
- Clarification (not a rule change): in idea 3 the "5-day highest high" includes today's bar.
