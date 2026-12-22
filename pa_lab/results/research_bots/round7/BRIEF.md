# Round 7 brief (2026-12-22) - more like the kept ones, plus new ideas, with day trades first

The user, summarised: do the whole search again for strategies as good as the ones they kept on the testing page;
follow every earlier instruction and addition; ideas do NOT have to build on earlier strategies (new ones are
welcome; build on old ones only where that clearly helps); try hard to find strategies that hold LESS THAN A DAY
(day trades), while holds up to about 2 weeks are still fine and long holds are to be avoided unless excellent;
aim for about 20 candidates; deep research; any skill; agents; resume after usage limits.

## Everything in round6/BRIEF.md still applies
(read it: liked list and the user's notes, all standing rules, data ONLY to 31 Dec 2025, Pine rules for any
MNQ/MES/QQQ/SPY chart, margin 0, Position size, UTC dates, scaled thresholds, daily-data warm-ups.)

## New since round 6 (all required)
- Round 6 lesson: 25 variations of the kept strategies did not beat the originals (plain IBS, dip + VIX); extra
  filters mostly hurt; intraday ideas are very cost-sensitive. So: favour ideas with a LARGE average trade versus
  cost, few moving parts, and a clear reason; do not stack filters to rescue a weak rule.
- Costs and fills: main MNQ cost $0.62/side + 1 tick/side; also report 2x cost and a "bad fills" run (+2 ticks a
  side on every stop and market order); limits fill only when traded through. Report average $ per trade.
- NNQ (CME E-nano Nasdaq-100, $0.20/point, 0.5-point tick, launched 24 Aug 2026) and NES (E-nano S&P, $0.50/pt)
  exist now. Every Pine script must work on NNQ/NES as well (History symbol input: Auto = CME_MINI:MNQ1! on NNQ,
  CME_MINI:MES1! on NES, for any lookback longer than a few weeks; see round3/d1_dip/ibs/candidate.pine).
- Data: Dukascopy minute data has a hole 22 Feb - 22 May 2013 - close any position before a gap > 5 days
  (results/research_bots/DATA_HOLE_NOTE.md). Dukascopy has no real volume (label volume ideas, or use QQQ/SPY volume).
- Script titles must stay under 120 characters (TradingView's limit is 128).
- Day trades: state whether the user (Sydney; asleep ~00:30-07:00 = New York morning) can place it or it needs
  automation; prefer rules with resting orders (brackets/limits/stops) that can be set ahead.
