# The stand-in for gamma on TradingView (chosen 2 Jan 2027 on Dec 2012 - Sep 2021 only)

**What it is.** TradingView has no gamma history, so the scripts need something it does have. The best of 10 tries is the average
of two things, both from yesterday's close:
1. how high the VIX is compared with its own last year (0 = lowest, 1 = highest);
2. how weak the S&P 500 is against its own 20-day average, compared with the last year (1 = weakest).

High score = the "gas pedal" (low gamma). Low score = the "brake" (high gamma). In plain words: it says "gas" when the VIX is
high and the S&P has been falling. **It is a fear-and-weakness gauge, not gamma.** It is a good copy of the gamma file, not of what dealers hold.

**How often it agrees with the real gamma file**

| Split | Period | Agrees on | Of gamma's gas days, it caught | When it said gas, it was right | Gas days: gamma / stand-in |
|---|---|---|---|---|---|
| Lower half | 2012-2021 (used to choose) | 79% | 77% | 77% | 46% / 46% |
| | Oct 2021 - Jul 2024 | 87% | 83% | 88% | 44% / 42% |
| | Aug 2024 - Dec 2025 | 71% | 93% | 58% | 38% / 62% |
| Lowest quarter | 2012-2021 | 89% | 77% | 77% | 23% / 23% |
| | Oct 2021 - Jul 2024 | 92% | 83% | 81% | 23% / 23% |
| | Aug 2024 - Dec 2025 | 85% | 96% | 57% | 19% / 33% |
| Below zero | 2012-2021 | 94% | 58% | 58% | 7% / 7% |
| | Oct 2021 - Jul 2024 | 85% | 34% | 73% | 19% / 9% |
| | Aug 2024 - Dec 2025 | 93% | 100% | 26% | 3% / 10% |

Balanced accuracy (50% = a coin flip), half / quarter: 79% / 85% (2012-21), 87% / 89% (2021-24), 75% / 89% (2024-25).

**Where it fails**
- **Aug 2024 - Dec 2025 it calls gas too often**: 62% of days against gamma's 38%. About 4 in 10 of its gas days were not gas in the gamma file.
- **Below zero**: do not trust it there. In 2022 gamma was below zero on 41% of days; the stand-in said so on 20%. "Agrees on 94%" means little, because
  such days are rare.
- High-gamma (brake) quarter: it finds 51% / 77% / 23% of them in the three periods, and is right 66% / 69% / 89% of the time.
- 2012 - 2015 is its weakest stretch for the half split (71-73% agreement in 2013 and 2015).
- It is built from VIX, so it cannot prove that gamma adds anything to VIX.

**The exact formula (same numbers the lab used)**
- Inputs: daily closes of CBOE:VIX (TVC:VIX is the same index) and SP:SPX, always the last day BEFORE today.
- vixRank = share of the 251 earlier VIX closes at or below it. spxRank = the same for close / 20-day average of the S&P.
- score = (vixRank + 1 - spxRank) / 2
- Gas: score >= 0.456 (half), >= 0.700 (quarter), >= 0.910 (below zero). Brake: score < 0.456 (half), < 0.276 (top quarter), < 0.910 (above zero).

```pine
// yesterday's finished values, known before the open. If today's daily candle is not there yet, the newest one IS yesterday's.
nyDay(int t) => year(t, "America/New_York") * 10000 + month(t, "America/New_York") * 100 + dayofmonth(t, "America/New_York")
vRank = ta.percentrank(close, 251)
sRank = ta.percentrank(close / ta.sma(close, 20), 251)
[v1, v0, vT] = request.security("CBOE:VIX", "D", [vRank[1], vRank, time], lookahead = barmerge.lookahead_on)
[s1, s0, sT] = request.security("SP:SPX",   "D", [sRank[1], sRank, time], lookahead = barmerge.lookahead_on)
float vixRank = nyDay(vT) == nyDay(time) ? v1 : v0
float spxRank = nyDay(sT) == nyDay(time) ? s1 : s0
float gasScore = (vixRank + 100 - spxRank) / 200        // 0 to 1, high = gas
```
Read it on a candle that opens at 09:30 New York or later and keep that value for the day. On such candles of past days the value is v1 / s1,
so no same-day value is used. This code has NOT been compiled or run on TradingView.

**How it was chosen.** Score = average of the two p1 balanced accuracies (half, quarter), each cut set so the stand-in says gas on as many p1 days as gamma.

| Candidate | 2012-21 (chosen on this) | 2021-24 | 2024-25 |
|---|---|---|---|
| **VIX + S&P against its 20-day average** | **81.8%** | 87.7% | 82.1% |
| S&P against its 20-day average alone | 80.6% | 88.7% | 83.6% |
| VIX/VIX3M + S&P against its 20-day average | 80.6% | 86.9% | 86.8% |
| VIX + VIX/VIX3M | 77.9% | 82.2% | 84.3% |
| VIX alone | 75.9% | 79.8% | 79.5% |
| VIX/VIX3M alone | 75.6% | 82.1% | 83.5% |
| the four with VIX minus realised volatility | 52-65% | 56-76% | 55-68% |

The top three are close; the choice between them is partly luck. Against the gamma row of the day itself (not known in time) the pick scores
74% / 80% in 2012-21.

**proxy_daily.csv**: one row per trading day D, Dec 2012 - 31 Dec 2025. Every value is known before D's open (from rows dated before D). `standin_*` and
`gamma_*`: 1 = gas, -1 = brake / opposite, 0 = neither. All candidates and periods: proxy_candidates.csv. Nothing from 2026 was read.
