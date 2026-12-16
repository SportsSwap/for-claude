# R4-C declaration - ideas 8-13 (4h / 8h indicator systems) - written 2026-12-16 BEFORE any data was downloaded or read

Tester R4-C. Ideas as sent (results/research_bots/round4/ROUND4_IDEAS.md, items 8-13). The video rules are the MAIN
version of each idea. Nothing below changes after data is seen; later changes only as dated addenda at the end.

## Markets
**A) Crypto (as sent).** Declared list, Binance spot USDT pairs: BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT, ADAUSDT,
DOGEUSDT, LTCUSDT. Source: data.binance.vision public 1-hour kline zips (monthly up to 2026-10, daily 2026-11-01..06;
nothing after 2026-11-06 is downloaded or kept). Stored in vendor_cache/binance/ (gitignored), treated as untrusted,
parsed with `python -I`. Each coin from its first Binance month. 4h bars = 00/04/08/12/16/20 UTC, 8h bars = 00/08/16 UTC
(Binance/TradingView anchoring), both built from the 1h klines; volume = base-asset volume summed. Trades are walked on
the 1h bars (finer fills). Days = UTC dates; Sharpe annualised with sqrt(365) (crypto trades every day).
Portfolio: each coin can hold one trade at a time; max 8 open trades (one per coin, so never binding); equal size =
1/8 of the account per trade (a coin not yet listed is cash). Portfolio daily % = sum of coin trade % / 8.
Shorts (ideas 11, 12) are booked as if the coin could be shorted at the same cost (spot cannot be shorted; no funding or
borrow charged) - flagged in the results; long-only versions are also run.
Costs: main 0.1% taker fee + 0.05% slippage per side = 0.30% a round trip; stress 0.2% per side = 0.40% a round trip.
Periods: user's split train = start..2022-12-31 (PICK HERE ONLY), test = 2023-01-01..2026-11-06; also lab p1/p2/p3 and
per year.

**B) Nasdaq-100 (because the user trades MNQ).** Dukascopy USATECHIDXUSD minutes, Dec 2012..2026-11-06 (read inside the
logged `final_test` unlock). 1h base bars on the lab's 23h session (18:00-17:00 New York, weekdays, labelled by the end
date). Declared anchoring: 4h bars 18-22, 22-02, 02-06, 06-10, 10-14, 14-17 (last bar of a session is 3h); 8h bars
18-02, 02-10, 10-17 (last bar 7h). Indicators run continuously across sessions. Same rules unchanged.
Costs: real MNQ 1.12 index points a round trip ($2/pt), plus 0.005% and the 0.02% stress cost. $ per 1 MNQ.
Periods: lab p1 (Dec 2012-Sep 2021, NQ pick here only) / p2 / p3 and the user's split; per year.
Volume: Dukascopy volume is a tick-count proxy, not exchange volume. NQ MAIN = the volume filters (ideas 8, 11) OFF.
The rolling VWAP (idea 11) uses Dukascopy volume as weights (only relative weights inside the window matter).
An info version with the Dukascopy-volume filter ON is reported for the pick of ideas 8 and 11.
Sharpe on NQ uses session days, sqrt(252).

## Common rules (all ideas)
- Indicators TradingView-style: EMA seeded at the first value, RSI/ATR Wilder (RMA), ATR(14), MACD(12,26,9) on EMAs,
  BB(20,2) with population st.dev., Vortex(14), ROC(10) in %, RSI(14), RVGI(10) (Pine: sum(swma(c-o),10)/sum(swma(h-l),10)).
  Nothing used before 200 bars of history exist for a coin (EMA200 warm-up).
- Entry at the close of the signal bar (4h or 8h). Signal exits act at a bar close, checked from the first bar after
  entry. After an exit at a close, a new entry at that same close is allowed (so long/short rules can flip).
- Stop = entry -/+ (multiple x ATR14 of the signal bar), fixed. Fills on a touch on the 1h bars, or at the 1h open if
  price gaps through. Target (R grid) fills only if price trades THROUGH it (crypto: 0.01% beyond; NQ: 1 tick 0.25);
  touch-fill variant reported for the pick. Stop and target inside the same 1h bar = stop first.
- R per trade = net pnl / (stop distance); for versions without a stop R uses 2 x ATR14 as the unit.
- Positions still open at 2026-11-06 close at the last close.

## The ideas (MAIN rule as sent)
8. **Vortex + MACD, 4h, long.** Close > EMA200, VI+ > VI-, and a VI+ cross above VI- OR a MACD cross above its signal
   in the last 3 bars (this bar and the 2 before), volume > SMA20(volume). Exit: VI- > VI+ on 2 closes in a row, or
   close < EMA200. Stop 1.5 ATR.
9. **BB squeeze, 8h, long.** Close > EMA200; BB width ((upper-lower)/mid) of at least one of the last 15 bars was at or
   below the 25th percentile of the 50 widths ending at that bar; close > upper BB(20,2); ROC(10) > 4%. Exit close < BB
   mid. Stop 2 ATR.
10. **RSI(14) vs EMA9 of RSI, 4h, long.** Close > EMA200 and either (a) RSI crosses above its EMA9 while EMA9 > 50, or
   (b) pullback: RSI was > 56 on one of the previous 10 bars and this bar RSI moves into 44-55 from above 55.
   Exit: EMA20 < EMA50 at a close. Stop 1.5 ATR.
11. **Rolling VWAP + MACD, 4h, long/short.** Long: close crosses above the rolling VWAP (prior close at or below), a MACD
   bull cross in the last 5 bars, histogram rising, RSI > 50, volume > SMA20(volume), close > EMA200. Short = mirror.
   Exit: 2 closes in a row back through the VWAP. Stop 3 ATR. Rolling VWAP = sum(hlc3 x vol) / sum(vol) over the last
   7 days (42 bars at 4h, 21 at 8h).
12. **EMA 34/55/200, 4h, long/short.** Long: EMA34 crosses above EMA55 with close > EMA55 and close > EMA200; short
   mirror. Exit on the cross back. Stop 2 ATR (video says 2-3x; 2 is main). Long-only also run.
13. **3 green candles, 8h, long.** Three closes > opens in a row, close > EMA200, EMA200 rising (above its previous
   value). Exit: RVGI(10) < 0 at a close. No stop (as sent).

## Versions (grid) - per idea, per market
- bar size: the video's (main) and the other one (4h <-> 8h): 2
- stop (x ATR14): ideas 8, 10: {1.0, 1.5, 2.0}; 9, 12: {1.5, 2.0, 3.0}; 11: {2.0, 3.0, 4.0}; 13: {none, 2.0, 3.0}: 3
- target: {none (video), 2R, 3R}: 3   (for idea 13 with no stop the R unit is 2 ATR)
- video signal exit: {on (video), off}: 2; "off + no target" is not a valid version (left empty in the grid)
- => 36 cells, 30 valid versions per idea. Ideas 11 and 12 also run the whole grid long-only (direction axis) = 60.
- Total: 4 x 30 + 2 x 60 = 240 versions per market, 480 overall (all logged in TRIALS.csv).
- Crypto pick: highest robust score on TRAIN (own portfolio Sharpe averaged with its +/-1 grid neighbours on every
  axis, empty cells skipped), at main cost, needs >= 30 train trades. NQ: (i) the crypto pick and the MAIN rule unchanged,
  (ii) the NQ robust pick on p1 at real MNQ cost. Report how many versions are positive.

## Baselines (same market, same costs)
- Buy-and-hold: crypto equal 1/8 per coin from its listing (one round trip); NQ 1 MNQ held (one round trip).
- MACD(12,144,9): long while MACD > signal, at bar closes, on the same bar size, same portfolio and costs; long/short
  version for ideas 11 and 12.
- "Beats a baseline" = higher Sharpe in the TEST period (crypto) / p2+p3 (NQ) at main cost.

## Luck tests (for any pick that beats both baselines in the test period)
(a) t-test on net R per trade, Bonferroni n = all versions run for that idea on that market; (b) trade-order reshuffle
Monte Carlo, 10,000 runs, drawdown range; (c) market-structure null: round-7 slot shuffle of the 1h bars (slot = hour
of day; crypto per coin, volume moves with its bar) from the start of the test period, the whole grid of all 6 ideas
re-run on each shuffle, family-wise max over all picks, statistic = test-period Sharpe; (d) a random-walk run of the
simulator shows no edge (pytest).

## Holds up only if
Sharpe >= 0.5 at main cost in BOTH train and test (crypto) / p2 and p3 positive with Sharpe >= 0.5 overall (NQ, CLAUDE.md
item 8), positive at stress cost, beats both baselines in the test period, shuffle p <= 0.05 (family-wise).

## Addendum 1 (2026-12-16, same day, before any strategy was run or any market statistic was looked at)
The user's new instruction: the lab stops at 31 Dec 2025; all of 2026 is kept unseen for the user's own TradingView
test. So every data read is capped at 2025-12-31. Periods now: train <= 2022-12-31, test 2023-01-01..2025-12-31;
lab p3 = Aug 2024 - 31 Dec 2025. Everything else unchanged.
Honest note on what touched 2026: (i) the Nasdaq-100 1h base-bar build had already decoded Dukascopy minutes up to
2026-11-06 into a cache file (no indicator, signal, trade or statistic was computed on it; nobody looked at the
prices); that cache was cut to <= 2025-12-31 straight away. (ii) The Binance downloader had already fetched some 2026
monthly zips (not opened or parsed); they are deleted unread and the loader also drops anything >= 2026-01-01.
No idea's results use any 2026 data.
