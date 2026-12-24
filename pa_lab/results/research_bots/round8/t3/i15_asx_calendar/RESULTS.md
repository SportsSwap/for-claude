# Idea 15 - ASX calendar sweep: plain-words result (R8-T3, 2026-12-24)

Full tables: RESULTS_tables.md (scripts/research_bots/round8/t3/r8t3_run15.py). Script to look at: candidate.pine (15a,
titled FAILED p3). Cheap checks with few trades, as expected.

## 15a - index event day: short the SPI into the close (2 versions)
Event days: the 3rd Friday of Mar/Jun/Sep/Dec (S&P/ASX quarterly rebalance) and the last ASX day of Feb/May/Aug/Nov
(MSCI review days, rule-of-thumb date; no MSCI file was available). Sell at 15:10 (or 15:40) Sydney, buy back at 16:12.
- Pick (15:10 entry): real-cost Sharpe (AP) p1 0.55, p2 0.38, p3 **-0.16** (all 0.46). TradingView way: the same
  (clock orders only). Mini SPI 0.42 / 0.25 / -0.32.
- 96 trades in 13 years (~7 a year; only 21 in p2 and 12 in p3 - too few to judge). A$634 a year on 1 AP (A$86 a
  trade, 49% winners), mini A$91 a year. Worst month -A$731, worst drop -A$3,400, losing run 5. Hold 62 minutes.
- Something is there: event days made +8.8 bp a trade before costs, while the same 15:10-16:12 short on all other
  Fridays made -1.0 bp (random-day placebo p 0.002). MSCI days (+10.5 bp) and S&P/ASX days (+7.1 bp) both helped.
  But it is small next to the SPI cost: with "bad fills" (+2 points a side) it is about zero, and it lost in 2024 and
  in p3 overall. t-test t 1.6 (Bonferroni p 0.22); deflated Sharpe 0.00; 10,000 reshuffles put the worst drop
  between A$2,300 (median) and A$3,700 (95%). Krueger's independent test also found the Australian version failed
  out of sample.
- Verdict: **FAILED** (passed the first screen; then Sharpe 0.46 < 0.5, lost in p3, too few trades in p2/p3).

## 15b - end of financial year: buy late June, sell in July (4 versions)
- Old-years gate on the ASX 200 index (^AXJO) 1993-2012: buying the 3rd-last June day worked there (+0.6-0.8% a year,
  65-70% winners), buying the LAST June day did not (-0.16% and 0.00% a year).
- The p1 pick by the robust rule (buy the last June day, sell the 5th July day; p1 Sharpe 0.78) lost money at the gate
  -> **DEAD at the old-years gate**, as declared.
- Honest note: in the lab window (12 trades, 2015 skipped for thin data) all four versions made money, and
  "buy the last June day, sell the 10th July day" won 12 of 12 (+1.6% a trade). But 12 trades cannot pass any luck
  test (placebo p 0.04 and 0.12 for the two versions checked), and the same rule earned nothing in 1993-2012. The sibling "buy the 3rd-last June day,
  sell the 10th July day" passed the gate and was positive in all three periods (p1 0.66 / p2 0.28 / p3 0.84, 83%
  winners, ~A$2,000 a year on 1 AP from one trade a year) - interesting as a once-a-year note, but it was not the pick
  and there are far too few trades to call it an edge.

## How the user would place them
15a: by hand mid-afternoon on ~8 days a year (sell 15:10, buy back 16:12). 15b: by hand at the ASX close, two days
a year.
