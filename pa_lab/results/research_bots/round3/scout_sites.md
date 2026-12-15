# Scout 3: strategy websites and well-known systems (round 3, 2026-12-15)

Web research only. No lab market data was read or run. To check overlap I read only the lab's own
declarations: results/strategy_search/DECLARATION*.md and README.md.

## Read this first: what the web actually offers for NQ/ES swing trading

1. **Most well-documented index swing edges are daily "buy a short dip in an uptrend" systems.** They come from
   Connors/Alvarez, QuantifiedStrategies, StrategyQuant and Oxford Capital. They hold for 1-7 days, and the
   average trade is 0.3%-1.5%. At ~1.1 NQ points per round trip, cost is under 0.05% of price in 2013
   (NQ ~2,700) and under 0.01% at today's levels (NQ ~20,000+). Cost is not the problem for these. The problems
   are the small number of trades (5-30 a year per market) and multiple testing.
2. **The lab has already tested the core of this family.** Round 2 G1, "dip in an uptrend", is the Connors
   RSI(2) system: close > SMA(T), RSI(p) < x, exit at the first close above SMA(e), on 1h/4h/1D. Round 2 G2
   ("down streak") is close to Connors' "Multiple Days Down". Both held up in p2/p3 but failed the shuffle test.
   The near-miss, "S&P buy after 3 down days", is in this family. Plain RSI(2) should therefore **not** be
   re-run unchanged. The ideas below that are new to the lab use a **different signal**: IBS (where the close
   sits in the day's range), 7-day-low/7-day-high exits, lower-highs-AND-lower-lows, narrow range, VIX stretch
   or a Monday filter. Others use a **different trade structure**: scale-in (TPS, RSI-25), a time stop, or
   pooling signals across NQ+ES.
3. **I found no well-documented, independently replicated 15m-4h swing system for NQ/ES.** Published
   intraday-bar systems are mostly vendor products (Unger Academy, Build Alpha, paid Substacks), have no
   readable rules, or failed when others tried to reproduce them (Zarattini VWAP). The honest route to "hours
   to days on 1h/4h bars" is to keep the **daily** signal and refine the entry on 1h/4h, or to run a declared
   1h/4h version of a daily rule. Unger's view is that short bars are "mainly useful for refining entries,
   not for profit".
4. **Suggestion for step 2:** declare ONE pooled "short-term dip ensemble" (IBS + Double 7 + 3-day HL +
   RSI-25, on both NQ and ES, long only) next to the single strategies. Quantpedia's 2026 study found
   single-ETF Sharpe of only 0.11-0.22 but 0.95 when signals were pooled. Pooling raises the trade count,
   which is what the shuffle test lacked, and it costs one Bonferroni slot instead of four.

Cost yardstick used below: NQ 1.1 pt / ES 0.75 pt per round trip. A 0.5% average trade is ~13 NQ pts in 2013
and ~100+ NQ pts now.

---

## 1. IBS (Internal Bar Strength) mean reversion, Nasdaq first

- **Source:** QuantifiedStrategies (several posts since ~2013). The IBS effect in ETFs is usually credited to
  A. Pagonidis' NAAIM paper "The IBS Effect: Mean Reversion in Equity ETFs"; I could not open it this session.
  Also Alpha Algo Trading (ES/NQ/YM) and a TradingView open-source script by AlgoTradeKit.
  Links: https://quantifiedstrategies.substack.com/p/the-internal-bar-strength-ibs-indicator ,
  https://quantifiedstrategies.substack.com/p/s-and-p-500-mean-reversion-using-541 ,
  https://in.tradingview.com/script/C6uAEwxB-IBS-Internal-Bar-Strength-Trading-Strategy-for-SPY-and-NDQ ,
  https://algotr.substack.com/p/the-mean-reversion-portfolio-that
- **Published result:** QS reports QQQ 1998-2026 for two versions: $10k grew to $43.6k with a 13% max drawdown
  (QQQ buy-and-hold drawdown was 82%), and $10k grew to $256k with a 45% drawdown. The exact QQQ rules are
  paywalled. QS says IBS "works better on Nasdaq than other asset classes" and credits a "highly mean-reverting
  market" for two decades of results. Alpha Algo reports IBS profitable on ES, NQ and YM futures (one author,
  no independent check). A blog test noted it "would only work in highly liquid US index futures" after
  1-3 ticks of slippage.
- **Still works after publication?** Partly. QS has re-shown it on data to 2024-2026, with the edge stated as
  continuing. I found no independent hold-out test.
- **Rules (public versions):** daily bars. IBS = (Close - Low) / (High - Low).
  - V1 (classic): buy at the close when IBS < 0.2; sell at the close when IBS > 0.8.
  - V2 (QS S&P): buy at the close when IBS < 0.25 AND RSI(21) < 45; sell at the first close above the prior
    day's close.
  - V3 (common QS exit): buy when IBS < 0.2; sell at the first close above the prior day's high.
  - Options to declare: 200-day SMA filter on/off (QS often uses none); a time stop of 3-5 days; thresholds
    0.1/0.15/0.2/0.25.
  - No stop in the published versions.
- **Holding / frequency / size:** 1-3 days. Roughly 30-60 trades a year, invested ~15-25% of the time. Average
  trade is typically ~0.3-0.6% on QQQ, so cost is small on NQ.
- **Why it might work:** a close near the day's low reflects forced or late-day selling (index arbitrage,
  liquidity demand). Market makers supply that liquidity and are paid by the next-day bounce. Index daily
  returns have shown negative autocorrelation since the late 1990s (Michael Harris, Price Action Lab).
- **Overlap with the lab:** not tested. The lab's RSI, Bollinger, down-streak and reversal rules use
  close-to-close moves. IBS uses where the close sits within the day's range, which is different information:
  a day can be up and still close near its low. Main extra test: report IBS trades that RSI(2) < 10 would
  also have taken against those it would not (the filter check in CLAUDE.md rule 6).
- **Red flags:** QS rules are partly paywalled. Many variants are in circulation, so declare a small grid. The
  QQQ result spans the 2000-02 crash, where the 13% drawdown is impressive but may depend on parameters.
- **Score 4/5:** a simple, distinct signal with a long public record and a Nasdaq tilt, never tested here.

## 2. Double 7s (Connors & Alvarez)

- **Source:** *Short Term Trading Strategies That Work* (2008/09). Independent re-tests by StrategyQuant (2026)
  and QuantifiedStrategies.
  Links: https://strategyquant.com/blog/larry-connors-double-7-strategy-tested-on-spy-and-8-other-markets/ ,
  https://quantifiedstrategies.substack.com/p/larry-connors-double-seven-trading-bad
- **Published result:** the book (SPY from 1993) reported 153 trades, 80.4% winners and a 0.85% average trade;
  QQQ from 1999 had 68 trades and 79.4% winners. StrategyQuant SPY Jan 1993-Sep 2026, no costs: 333 trades,
  PF 2.35, Sharpe 0.85, max DD ~12.5%, ~28% exposure. QS: "still works, but Connors has better ones".
- **Still works after publication?** Yes, as far as anyone shows. The StrategyQuant test covers 17 years after
  publication. No split by period was given.
- **Rules:** daily bars. Close > SMA(200). Buy at the close when the close is the lowest close of the last 7
  bars (including today). Sell at the close when the close is the highest close of the last 7 bars. No stop,
  no target, no time exit. Versions: N = 5/7/10; 200-SMA filter on/off.
- **Holding / frequency / size:** about 3-8 days. About 10 trades a year per market. The average trade is
  ~0.8%, far above cost.
- **Why:** same mean-reversion reason as IBS. The exit waits for strength (a 7-day-high close) rather than
  for "close above SMA5", so it lets winners run longer.
- **Overlap with the lab:** close to G1/G2 in spirit, but the entry (an N-day low close) and the exit (an N-day
  high close) are not in the lab's grid. A real but modest variation.
- **Red flags:** very few trades. StrategyQuant is a software vendor and ran with zero costs. The equity curve
  was flat in some long stretches (e.g. 2017).
- **Score 4/5:** checked independently over the 17 years after publication; simple; few parameters.

## 3. 3-Day High/Low method and "Multiple Days Down" (Connors & Alvarez)

- **Source:** *High Probability ETF Trading* (2009) for 3-Day High/Low; *Short Term Trading Strategies That
  Work* for Multiple Days Down (MDD). Re-tested by Alpha Algo Trading on ES and NQ futures, by
  QuantifiedStrategies (2024, "still works pretty well") and by EdgeRater.
  Links: https://algotr.substack.com/p/this-2009-trading-strategy-still ,
  https://quantifiedstrategies.substack.com/p/larry-connors-3-day-highlow-method ,
  https://sanzprophet.netlify.app/7-winning-trading-systems-reviewed-3-day-highlow ,
  https://academy.edgerater.com/?p=68
- **Published result (MDD on futures, Alpha Algo):**
  - ES daily from 1997: 206 trades, 75.2% winners, PF 2.60, average trade $558.
  - NQ daily from 1999: 188 trades, 75.0% winners, PF 3.33, average trade $1,054 (NQ $20/pt, so ~53 pts).
  - Both were in the market ~9% of the time, with at most 3 losses in a row. The combined max drawdown was
    $19.4k, and 20 of 24 years were positive (losing years 2008, 2011, 2019, 2022).
  - 3-Day HL book test: in-sample 2002-09 CAR/MDD 1.22 on ~20 ETFs. EdgeRater: +0.55% mean per entry.
- **Still works after publication?** Yes, per Alpha Algo: more than half of the ES/NQ record (~17 years) came
  after the rules were public. No separate out-of-sample statistics were given.
- **Rules:**
  - MDD: close > SMA(200); close < SMA(5); at least 4 of the last 5 closes were down closes. Buy at the close.
    Exit at the first close > SMA(5).
  - 3-Day HL: close > SMA(200); close < SMA(5); 3 days in a row of a lower high AND a lower low. Buy at the
    close. Exit at the first close > SMA(5).
  - Optional "aggressive" add of a second unit if it closes lower again. No stop in the book.
  - Alpha Algo's futures version adds an ATR-based stop (details paywalled).
- **Holding / frequency / size:** 2-6 days. About 7-8 trades a year per market. The average trade is ~0.7-1.5%.
- **Why:** several down days below a short average in an uptrend is a stretched pullback. Dip buyers and
  rebalancing flows pull it back.
- **Overlap with the lab:** **high**. G2 (down streak with a 200-SMA filter, exit after H bars or the first up
  close) and the S&P near-miss are the same idea. The differences are the lower-highs AND lower-lows
  condition, "4 of 5" instead of "N in a row", and the SMA(5) exit. Bring it back only as a declared
  variation, ideally inside the pooled ensemble with ES+NQ together.
- **Red flags:** the ES/NQ figures come from a paywalled newsletter. The universe of ~20 survivor ETFs adds
  survivorship bias to the 3-Day HL book test.
- **Score 4/5:** the only source here with NQ futures numbers and a long post-publication record, but close
  to a lab test.

## 4. RSI-25 with a second unit (Connors 2018 "Does mean reversion still work?")

- **Source:** Larry Connors, *Connors Research Traders Journal* Vol. 1 (April 2018).
  Link: https://tradingmarkets.com/?p=1593757
- **Published result (SPY):**
  - 1993-2008: 85 trades, 88.2% winners, +1.50% average trade, 5.1-day average hold.
  - **2009-2017 (after the earlier books): 62 trades, 96.8% winners, +1.32% average, 4.5-day hold.** Every
    year 2009-2017 was profitable.
  - Connors says his short-term ETF mean-reversion strategies "kept performing about as well after
    publication", and that the "sweet spot is 3-7 days".
- **Still works after publication?** Yes, per Connors to 2017 (his own report, no costs). Nothing independent
  after 2017 was found.
- **Rules:** daily bars. Close > SMA(200) and RSI(4) < 25: buy 1 unit at the close. If RSI(4) closes < 20
  while in the trade, buy a 2nd unit. Exit everything when RSI(4) closes > 55. No stop.
- **Holding / frequency / size:** 3-7 days. About 6-9 trades a year. Average trade 1.3-1.5%, so cost is
  irrelevant.
- **Why:** as above. The scale-in buys more as the stretch deepens.
- **Overlap with the lab:** G1 used RSI period 4 with a threshold of 25, but exited on a close above SMA(e)
  with **no scale-in**. The new parts are the 2nd unit and the RSI(4) > 55 exit. With 1 MNQ unit plus an
  optional 2nd, results must be reported in dollars both per position and per unit.
- **Red flags:** the author's own report; a 97% win rate on 62 trades means the rare loss sets the risk. A
  scale-in without a stop can be large in a 2008/2020/2022-type slide. Declare a disaster stop (e.g. 6×ATR(20)
  or a 2-unit cap) as a variant.
- **Score 4/5:** one of the few strategies with a stated post-publication record; the scale-in is genuinely
  new to the lab.

## 5. TPS: Time, Price, Scale-in (Connors & Alvarez)

- **Source:** *High Probability ETF Trading* (2009). Tracked by TuringTrader (tables did not render).
  Links: https://turingtrader-com.web.app/portfolios/connors-tps ,
  https://tradingstrategyguides.com/tps-trading-strategy/
- **Published result:** book figures for ETFs show high win rates. I found no clean independent SPY/QQQ
  numbers this session.
- **Rules:** daily bars. Close > SMA(200). RSI(2) < 25 for 2 days in a row: buy 10% of the full position at
  the close. Each later close below the last entry price adds 20%, then 30%, then 40% (4 tranches total).
  Exit all when RSI(2) > 70. No stop. Shorts are mirrored in the book; long only is advised for indices.
- **Holding / frequency / size:** 2-8 days. About 8-12 signals a year.
- **MNQ issue:** a 10/20/30/40 split needs 10 micro contracts for one "full" position. With a small account,
  a 1-1-2 or 1-2 MNQ ladder is the realistic version (declare it).
- **Why:** time-diversified entries average into the stretch. It wins more often but has a fat left tail.
- **Overlap with the lab:** RSI(2) entry as in G1, but the scale-in and the RSI exit are new.
- **Red flags:** average-down structure (martingale-like). Few independent tests. The results depend on the
  tranche sizes.
- **Score 3/5:** sound idea but redundant with #4, which is simpler. Test it only if #4 shows the scale-in adds
  value.

## 6. Cumulative RSI (Connors & Alvarez)

- **Source:** *Short Term Trading Strategies That Work*; Arthur Hill (StockCharts) re-tested it on SPY, QQQ
  and IJR in 2016.
  Links: https://stockcharts.com/articles/arthurhill/2016/12/systemtrader---testing-and-tweaking-an-rsi-mean-reversion-system-for-spy-qqq-and-ijr.html ,
  https://cn.tradingview.com/script/nI9Csm8g-Cumulative-RSI-Strategy
- **Published result:** book, SPY 1993-2007: with the threshold at 50 it "captured most of SPY's gains while
  in the market ~20% of the time". No independent QQQ figures were found.
- **Rules:** daily bars. Close > SMA(200). The sum of RSI(2) over the last 2 days < 35 (book also tests 45/50):
  buy at the close. Exit when RSI(2) closes > 65.
- **Holding / frequency / size:** 2-5 days. About 15-20 trades a year. Average trade ~0.5-1%.
- **Overlap with the lab:** **very high.** It is G1 with a smoothed RSI. Only worth it as one cell of the
  pooled ensemble.
- **Red flags:** in-sample book numbers; a close cousin of a failed lab test.
- **Score 2/5:** do not bring back as a stand-alone strategy.

## 7. ConnorsRSI pullback (Connors Research, 2012+)

- **Source:** "ConnorsRSI Pullbacks Guidebook" and the ETF versions.
  Link: https://c.mql5.com/forextsd/forum/119/connorsrsi-pullbacks-guidebook.pdf
- **Indicator:** CRSI(3,2,100) = mean of [RSI(close,3), RSI(up/down streak length,2), percent rank of the
  1-day return over 100 days].
- **Rules (ETF form):** close > SMA(200); CRSI < 10 (versions 5/10/15): buy at the close. Exit at CRSI > 70
  (or the first close > SMA(5)). The stock version adds a limit entry X% below the close; that limit is not
  needed for indices.
- **Published result:** guidebook tables (stocks, in-sample). No independent SPY/QQQ hold-out test was found.
  A TradingView re-implementation reports a QQQ variant with PF ~2.5, 148 trades and a 0.9% average.
- **Overlap with the lab:** high (G1 family). The streak and percent-rank parts are new information.
- **Red flags:** sold product; the three-part indicator gives many degrees of freedom.
- **Score 2/5:** worth it only inside the ensemble if at all.

## 8. Turnaround Tuesday (Monday weakness), with an IBS filter

- **Source:** QuantifiedStrategies (first posted 2012, updated); Alpha Algo Trading (ES futures 1997-2026);
  S2N Navigator (S&P index back to 1970).
  Links: https://www.quantifiedstrategies.com/turnaround-tuesday-strategy/ ,
  https://quantifiedstrategies.substack.com/p/turnaround-tuesday-strategy-backtest ,
  https://algotr.substack.com/p/turnaround-tuesday-the-one-day-edge ,
  https://s2nnavigator.substack.com/p/turnaround-tuesday-an-anomaly-that
- **Published result:**

  | Version (SPY, QS) | Trades | Avg trade | Winners | CAGR | Exposure |
  |---|---|---|---|---|---|
  | Basic | 212 | +0.30% | 56% | 1.8% | 2.5% |
  | Filtered | — | +0.33% | 57% | 2.7% | — |
  | Longer hold | — | +0.45% | 60% | 6.5% | — |
  | Filters plus flexible exits | — | +0.46% | 69% | 7% | — |

  - Alpha Algo on ES 1997-Apr 2026: buy Monday's close if it is below Friday's close, exit at Tuesday's close
    (Wednesday's at the latest), 2×ATR(14) stop. Average trade $188, PF 1.48. The early years were choppy.
  - S2N: holds on the S&P back to 1970, but with a 4,712-day drawdown.
  - An MQL5 test on forex and gold found no edge without filters, so it is not a universal effect.
- **Rules to declare:**
  - V1: Monday's close < Friday's close (or at least 1% below): buy at Monday's close, sell at Tuesday's close.
  - V2 (QS improved): also Monday close < Monday open AND Monday IBS < 0.2; exit at the first close above the
    prior day's high or after 4 days.
  - Long only.
- **Holding / frequency / size:** 1-4 days. 15-40 trades a year. Average trade 0.3-0.45% (~60-90 NQ pts now,
  ~8-12 pts in 2013), so the cost is ~10% of the edge early in the sample.
- **Why:** weekend news is digested on Monday, retail and institutional selling cluster on Mondays, and the
  rebound comes as liquidity returns. Documented weekday seasonality (the "Monday effect" reversed).
- **Overlap with the lab:** the lab tested "after a down day" (overnight hold) and down streaks, but not the
  weekday condition or Monday+IBS.
- **Red flags:** small edge per trade; long flat stretches; QS filters are partly paywalled.
- **Score 3/5:** cheap to test, many trades, and a different angle (weekday). Expect a weak stand-alone
  result.

## 9. NR7 / narrow-range day (Toby Crabel, 1990)

- **Source:** Crabel, *Day Trading with Short Term Price Patterns and Opening Range Breakout* (1990);
  QuantifiedStrategies' NR7 posts (SPY); Oxford Capital Strategies' replication (42 futures 1980-2016).
  Links: https://quantifiedstrategies.substack.com/p/nr7-trading-strategy-the-narrow-range-b35 ,
  https://oxfordstrat.com/?p=3707
- **Published result:**
  - QS SPY from 1993: the long-only NR7 "works reasonably well" and complements mean reversion. The figures
    were not visible.
  - Oxford (Crabel's breakout version): better when the NR lookback is ≥ 6 and with longer holds, but "not
    tradeable after $50 round-turn costs without more rules". Rating C.
- **Rules:**
  - V1 (QS swing): today's range is the smallest of the last 7 days. Buy at the close; sell at the first
    close above the prior day's high.
  - V2 (Crabel): after an NR7 day, place a buy stop at next open + 2 × 10-day average "noise" (the smaller of
    High-Open and Open-Low), with a mirrored sell stop. Exit at the close of day N (N 1-10), or at the
    opposite stretch level. 6×ATR disaster stop.
- **Holding / frequency / size:** V1 1-3 days, ~20-35 a year; V2 1-10 days.
- **Why:** volatility clusters and mean-reverts. A quiet day is often followed by a range expansion, and in an
  up-drifting index the expansion is more often up.
- **Overlap with the lab:** the lab tested breakouts (Donchian, ORB, prior-day ranges) but not a
  "narrow-range day" condition. V1 is new; V2 overlaps the lab's ORB/range-breakout work.
- **Red flags:** Oxford's multi-market test shows the edge is thin after costs. QS figures are paywalled.
- **Score 3/5 for V1, 2/5 for V2.**

## 10. VIX stretch / CVR3 (Connors; Connors & Landry)

- **Source:** *Short Term Trading Strategies That Work* ("VIX stretches"); Connors-Landry CVR3 (StockCharts
  ChartSchool); QuantifiedStrategies' VIX strategy.
  Links: https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/cvr3-vix-market-timing ,
  https://www.tradingview.com/script/M5sJBicO/ ,
  https://quantifiedstrategies.substack.com/p/vix-trading-strategy-for-the-s-and
- **Published result:**
  - QS (rules paywalled): 328 trades, 75% winners, 5.2% CAGR, 13% exposure, 23% max drawdown on SPY.
  - CXO notes the S&P/VIX results "are more replicable" than Connors' stock results.
  - Alpha Algo says a VIX filter raised its ES RSI(2) profit factor from 2.15 to 2.99 (unverified).
- **Rules:**
  - V1 VIX stretch (as I remember the book; not re-checked online): S&P close > SMA(200); VIX closed ≥ 5%
    above its 10-day SMA for 3+ days in a row. Buy at the close; exit when RSI(2) > 65.
  - V2 CVR3: VIX low > its 10-day SMA AND VIX close ≥ 10% above it. Buy at the close; exit when VIX trades
    below the prior day's 10-day SMA (or after a 7-12 day time stop).
  - Used as a FILTER instead: allow #1-#4 entries only when the VIX stretch is on.
- **Data need:** daily VIX (free from CBOE; for Nasdaq, VXN is better). Not in the Dukascopy data, so the lab
  must add a VIX file, using only completed daily closes (no look-ahead).
- **Holding / frequency / size:** 2-10 days. 10-20 trades a year. Average trade ~0.5-1%.
- **Why:** a high VIX against its own recent average means fear has spiked. Option-implied volatility tends
  to overshoot, and the hedging flows unwind as fear fades (the volatility risk premium).
- **Overlap with the lab:** none. The lab has no VIX data. The lab tested volatility-*managed* holding, which
  is different.
- **Red flags:** needs a second data source; parameters vary between versions (5% vs 10%).
- **Score 3/5:** a different input. Its best use may be as a filter on the dip ensemble.

## 11. Williams %R short lookback / Smash Day (Larry Williams)

- **Source:** QuantifiedStrategies (%R, QQQ); RogueQuant (Smash Day, 15 futures 2014-2024).
  Links: https://quantifiedstrategies.substack.com/p/profitable-williams-r-strategy-for ,
  https://roguequant.substack.com/p/i-backtested-larry-williams-trading
- **Published result:**
  - QS %R(5) on QQQ: 72% winners, 21% time in market, 11.5% a year since inception (rules paywalled).
  - QS SPY sweep over lookbacks 2-25: short lookbacks are best.
  - RogueQuant Smash Day, S&P longs 2014-24 with $15 cost per contract: 80% winners, PF 6.94, but a small
    sample. Indices favoured longs; stops made results worse on most markets.
- **Rules:**
  - V1 %R (as commonly reconstructed, not the paywalled QS text): %R(2..5) < -90, buy at the close; exit when
    %R > -20 or at the first close above the prior day's high.
  - V2 Smash Day buy: a day closes below the prior day's low (best when it also breaks the lowest low of the
    last 3-8 days). Next day, buy stop 1 tick above that day's high. Exit on the opposite signal, or a time
    exit of 3-5 days (declare one).
- **Overlap with the lab:** V1 is mathematically close to RSI(2)/IBS (the lab's G1 family). V2 is a reversal
  confirmed by a stop entry, which the lab has not tested on daily bars.
- **Red flags:** paywalled and reconstructed rules; small samples; no hold-out test.
- **Score 2/5:** test V2 only, and only if there is room.

## 12. Holy Grail pullback (Linda Raschke & Larry Connors, *Street Smarts*, 1995)

This is the one natively intraday-bar swing idea here.

- **Links:** https://therighttrader.com/learn/trading-strategies/holy-grail-setup ,
  https://www.tradingview.com/script/DAHFic0E-Linda-Raschke-Holy-Grail-Pullback-Jayadev-Rana/
- **Published result:** none reliable. Even the descriptions say "no reliable published figure".
- **Rules:** works on any bar size (Raschke uses 60m and daily).
  - Setup: ADX(14) > 30 and rising.
  - Wait for price to pull back to touch the 20 EMA. Buy stop 1 tick above the high of the bar that touched
    it (mirror for shorts).
  - Initial stop below the pullback low. Target the recent swing high, or trail.
  - Proposed for the lab: 1h and 4h NQ; versions ADX 25/30; target = swing high vs 2R vs a trailing stop;
    time stop of 20 bars.
- **Holding / frequency / size:** on 1h, a few hours to 2 days; ~20-40 trades a year. The average trade
  should be checked against 1.1 pts (on 1h at today's level, ~0.3% ≈ 60 pts).
- **Why:** strong trends (high ADX) persist, and the first pullback to a moving average is where late buyers
  enter. This is the "trend + pullback" structure many discretionary pros use.
- **Overlap with the lab:** the lab tested trend indicators (EMA cross, Supertrend, ADX-like filters in round
  5) with ATR stops. The ADX-gated pullback-to-EMA entry is a different trigger. The lab's Supertrend survivor
  shows NQ intraday trend is real; this would be a swing cousin.
- **Red flags:** no published backtest anywhere; "Holy Grail" is a marketing name; many free parameters.
- **Score 2/5:** included because it is the best-known 1h/4h swing pattern from a respected trader. Declare it
  tightly.

## 13. Larry Williams volatility breakout (open ± k × yesterday's range)

- **Links:** https://www.whselfinvest.de/en/trading_strategies_56_volatility_break_out_larry_williams_free.php ,
  https://www.tradingview.com/script/ZHInQrDP-Larry-Williams-Volatility-Breakout-Jayadev-Rana/
- **Published result:** broker and indicator pages only ("profits vary, none negative"). No independent
  S&P/NQ statistics were found. Williams' own 1980s-90s S&P results are in-sample.
- **Rules:**
  - Buy stop at today's open + k × yesterday's range (k 0.25-0.6); sell stop at open - k × range.
  - Classic exit: the next day's open (Williams), or a stop and target at 2 × the stretch with a flat at the
    close (WH SelfInvest, 5m chart).
  - Swing variant: hold to the first profitable open, plus a 3-day time stop.
- **Overlap with the lab:** **high**: the noise-band momentum, ORB and prior-day range tests cover most of it.
  Only the overnight-hold version is new.
- **Score 1/5:** skip unless the overnight-hold version is wanted as a cheap side test.

### Seen but not recommended (one line each)

- **Connors/Alvarez %b (5-day, 1 sd; 3 days < 0.2; exit > 0.8):** QS could not replicate it and found very few
  trades; Oxford's 42-futures test rated it **D**. https://oxfordstrat.com/?p=5109
- **Larry Williams Oops (gap below the prior low, buy stop at that low):** single market, under 200 trades
  since 1987. Out-of-sample average trade ~34% below in-sample (The Chartist). Decayed on DAX (Unger Academy).
  The lab's gap tests failed. https://www.thechartist.com.au/the-oops-pattern-in-sample-out-of-sample/
- **Turtle Soup (Raschke):** fade a new 20-day low when the prior 20-day low is at least 4 days old. No
  published index backtest was found. It mirrors the lab's failed Donchian breakout.
- **Zarattini & Aziz VWAP trend (QQQ 1-min, long above VWAP, short below):** the paper claims Sharpe 2.1 for
  2018-23. QuantConnect users could not reproduce it, it was "very sensitive to the minimum-distance filter",
  and it was much weaker out of sample with real spreads. It is also a day trade close to the lab's
  noise-band test.
  https://www.quantconnect.com/forum/discussion/16706/bear-bull-traders-039-paper-on-quot-the-holy-grail-quot-not-so-fast/
- **Turtle/Donchian, Clenow/Radge trend following:** they need a multi-market portfolio, and the single-index
  versions were already tested (Donchian, 12m momentum, Faber).
- **Kevin Davey "15-min Nasdaq mean-reversion entry" (ProRealCode):** the attribution and results are
  unverified. https://www.prorealcode.com/topic/5-entries-from-kevin-davey
- **TradingView most-liked strategies** (ChartArt's "Bollinger + RSI Double", "MACD + SMA200", Supertrend):
  either already in the lab's 12-indicator round or shown only with the strategy tester's default settings
  (no costs, in-sample). I found nothing with a credible hold-out test.

---

## Independent replication of the core idea (RSI(2) + 200-day filter) — what it tells us

These are useful as a reality check on everything above.

- **Oxford Capital, RSI(2) on 5 index futures (DJ, MD, NK, NQ, SP), 1980-2016, $50 round turn:**
  - Base Connors (RSI < 5, exit close > SMA5): Sharpe 0.28, PF 1.40.
  - Best of 4 (RSI < 10, exit SMA10): Sharpe 0.56, PF 1.71, 75.5% winners.
  - Preferred zone: entry 5-13, exit SMA 8-13. Exiting on RSI > 75 vs on the SMA is "not significantly
    different".
  - Rating **C**; "underperforms alternative momentum models".
  - https://oxfordstrat.com/?p=16240 , https://oxfordstrat.com/?p=16273
- **Backtrex, S&P CFD 2016-2026, RSI(2) < 5:** 73 trades, PF 1.43, +1.7% a year vs 13.5% buy-and-hold. 2018
  was the worst year (-9.8%; oversold got more oversold below a still-rising 200-day line).
  https://backtrex.com/en/backtests/connors-rsi-2-sp-500
- **CXO Advisory hold-out, Jan 2007-Mar 2009 (after publication):** SPY +0.69% a trade with 83% winners; XLK
  +0.25%. Verdict "mixed".
  https://www.cxoadvisory.com/technical-trading/out-of-sample-tests-of-bullish-regime-2-day-rsi-signals
- **"15 million RSI tests" (TradingView, 16 assets, daily to Jan 2025):** zero tests significant after
  Bonferroni. US equity indices had the only positive median edge, which the author puts down to drift.
  - A Bonferroni over 1.4M combinations is extremely harsh, but it matches the lab's own finding: the
    dip-buying edge is real-looking but statistically fragile.
  - https://www.tradingview.com/chart/NQ1!/sFWPbpFO-15-Million-Tests-Zero-Edge-The-RSI/

**What this means for step 2:** expect Sharpe ~0.3-0.6 per single daily dip strategy per market. Pass bar 8
needs Sharpe ≥ 0.5 and a shuffle p ≤ 0.05. A single strategy is unlikely to clear that with ~10 trades a year.
Pooling (one declared ensemble, NQ+ES) is the most promising way to get enough trades.

---

## Rules that improve strategies (with the evidence found)

1. **Trend filter on long dip-buys (close > SMA200).**
   - For: Connors 2018 says it "remains one of the better ways" to split bull and bear. Every Connors and
     Oxford version uses it. In the Quantpedia 2026 study the 200-day was the best of the 50-200 lengths
     tried.
   - Against: Backtrex's 2018 loss happened above the 200-day line.
   - Lab note: G1/G2 already include it, so it is not new, but keep it in every dip test.
2. **No tight stops on mean reversion; a wide disaster stop only.**
   - Connors (all US stocks, 15 years) tested stops from 1% to 50%: every stop lowered performance, even 50%.
   - RogueQuant: stops hurt Smash Day on most markets.
   - Oxford uses a 6×ATR(20) disaster stop in all its replications.
   - Basso/Tharp's coin-flip test: the exit and the sizing made a random entry profitable on trending markets.
     Exits matter, and the right exit depends on the type of system.
   - The lab's round 5 put ATR stops and targets on RSI/Bollinger: by this evidence, the wrong exit for mean
     reversion.
   - Sources: https://tradingmarkets.com/?p=1597528 , https://www.nasdaq.com/articles/revisiting-tom-basso-how-important-your-entry-trading-part-2-2016-11-12
3. **Exit on strength, not on a fixed target.** Close > SMA5, close > prior high, IBS > 0.8 and RSI > 55-70 are
   the published exits. Oxford found the RSI exit and the SMA exit statistically alike, so the exit choice is
   robust (good: fewer things to tune).
4. **Time stop.**
   - Quantpedia (SPY/EEM/IEF/FXE/GLD/DBC, 2006-2025): "the mean-reversion edge is heavily concentrated in the
     first trading day". Sharpe fell from 0.95 with a 1-day hold to 0.54 with a 7-day hold.
   - Connors: the sweet spot is 3-7 days. QS Turnaround Tuesday uses a 4-day cap.
   - Declare a time stop (e.g. 5 days) as a variant on every dip rule.
   - https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/
5. **Scaling in on mean reversion** (TPS, RSI-25 2nd unit). Connors' published figures improve with it, but
   the worst case grows too. Always pair it with a unit cap and a disaster stop.
6. **Volatility filter:** mean-reversion edges are larger when volatility is high (VIX stretch / CVR3; Alpha
   Algo PF 2.15 to 2.99 with a VIX filter, unverified). Trend systems usually prefer the opposite. Needs VIX
   data.
7. **Long only on index mean reversion.**
   - Index shorts did poorly in RogueQuant's Smash Day test and in every Connors book (shorts need a bear
     regime).
   - Unger: the S&P is a mean-reverting market, so use counter-trend logic there.
   - All 19-20 of the lab's round-1/2 "held up" picks were long only.
8. **Pool many weak edges instead of perfecting one.** Quantpedia: single-ETF Sharpe 0.11-0.22, pooled 0.95.
   With volatility targeting, the max drawdown fell from 25% to 17% (Sharpe 0.98). Unger runs several logics
   on many markets and timeframes.
9. **Use mean reversion to time entries in a trend system.** Concretum's 2026 "Fast Alphas" paper (5-min SPY,
   2007-2026): a short-horizon mean-reversion signal that loses money on its own improved an intraday trend
   strategy when used to time entries. Possibly relevant to the lab's Supertrend NQ 15m survivor, as a
   declared add-on. https://concretumgroup.com/papers/
10. **Regime watch.** Harris (Price Action Lab): the S&P's 1-day return autocorrelation (252-day window)
    turned negative in late 1997 and has mostly stayed there, which is why dip-buying works. He warns of a
    switch back to momentum. A rolling-autocorrelation "off switch" is a reasonable declared filter.
    https://priceactionlab.com/Blog/?p=53291
11. **Parameter humility.**
    - Bergstrom (Build Alpha) picks "middle-of-the-pack" parameters.
    - Unger checks that small parameter changes stay profitable and perturbs the data slightly.
    - Harris warns that mean reversion has a huge optimisation space.
    - The lab's robust score with grid neighbours already does this, so keep grids small.

## Mindset and discipline rules from these system builders

- **Davey (Strategy Factory):**
  - Optimise in-sample, test out-of-sample once, and never go back to re-tune.
  - If out-of-sample is not in line with in-sample, discard the strategy.
  - Then incubate (watch it live with no money) for 6-12 months before trading it.
  - Costs turn many "working" ideas into losers, so prefer longer holds.
  - https://www.interactivebrokers.com/campus/ibkr-quant-news/algo-advantage-036-kevin-davey-part-i-its-all-about-process-in-algo-trading/
- **Unger (4× World Cup champion):**
  - Start with a simple, logical idea and only add rules that make market sense, never "blind optimisation".
  - Risk about 1% per trade, sized from the worst historical case.
  - Make sure the average trade clearly beats costs before adding size.
  - Review monthly, and retire failing strategies rather than patching them.
  - https://algoadvantage.substack.com/p/038-andrea-unger-672-returns-sure
- **Connors:** "a tendency, not a rule": oversold can get more oversold. Size so that the 2008/2018/2020/2022
  slides are survivable. Accept that a 90% winner still has a large rare loss.
- **Basso / Van Tharp:** the entry matters least; the exit and the position size decide the outcome. Think
  of each trade as a multiple of the risk taken (R).
- **Pre-commit an "off switch"** (common practice among these authors): before going live, write the
  drawdown or losing streak at which you stop (e.g. 1.5× the worst backtest drawdown or the worst Monte Carlo
  5% case). Then follow it without debate.
- **Practical for an Australian MNQ trader:** daily-close entries happen at 16:00 ET, which is 08:00 AEDT. A
  daily dip system can be run from TradingView alerts plus one order placed in the morning, with no screen
  time overnight. This suits the user better than a 1h system that fires at 2 a.m. Sydney time.

## Suggested shortlist for the lab assistant (my ranking)

1. IBS (NQ first, then ES): new signal, Nasdaq tilt.
2. Pooled "short-term dip ensemble" (IBS + Double 7 + 3-day HL/MDD + RSI-25; NQ+ES; long only; 5-day time
   stop; 6×ATR disaster stop): one Bonferroni slot, enough trades.
3. RSI-25 with a 2nd unit: post-publication record; the scale-in is new.
4. Double 7s: independent post-publication record.
5. VIX stretch as a filter on 1-4, if a VIX/VXN file can be added.
6. Turnaround Tuesday + IBS: many trades, weekday angle.
7. NR7 long swing (V1).
8. Holy Grail on 1h/4h NQ: the only native intraday swing candidate. Low prior.
