# Published strategies, tested as published (13 Dec 2026)

Rules fixed by each paper (DECLARATION.md, written before any data was downloaded); judged only on the years
after publication, which the authors never saw. Yahoo daily total-return prices; 0.05% per position change.
Code: scripts/paper_strategies/ (fetch_yahoo.py, run_papers.py). Full table: results.csv; settings next to the
published ones: neighbours.csv.

| Strategy (paper) | After publication | Strategy CAGR / Sharpe / worst drop | Buy and hold |
|---|---|---|---|
| Faber GTAA 10-month MA, 5 ETFs (SSRN 2007) | 2008-2026 | 4.9% / 0.47 / -15% | 6.0% / 0.38 / -46% |
| Antonacci Dual Momentum GEM (SSRN 2012) | 2013-2026 | 8.0% / 0.47 / -34% | SPY 14.1% / 0.77 / -34% |
| Moreira-Muir volatility-managed SPY (SSRN 2015) | 2016-2026 | 12.9% / 0.65 / -22% | 13.8% / 0.70 / -34% |
| Moreira-Muir volatility-managed QQQ | 2016-2026 | 20.4% / 0.83 / -24% | 18.2% / 0.76 / -35% |
| Time-series momentum 12m SPY (2012) | 2013-2026 | 10.2% / 0.60 / -34% | 14.1% / 0.77 / -34% |
| Time-series momentum 12m QQQ | 2013-2026 | 16.7% / 0.81 / -29% | 18.8% / 0.84 / -35% |
| Overnight only SPY / QQQ (2008) | 2009-2026 | loses after 0.05% costs; even near zero cost below holding | |
| Pre-FOMC drift SPY / QQQ (2011) | 2013-2026 | -0.3% / -0.65 ; 0.8% / -0.22 | |
| Turn of the month SPY / QQQ (2008) | 2009-2026 | 2.2% / 0.15 ; 4.0% / 0.33 | |
| Halloween Nov-Apr SPY / QQQ (2002) | 2003-2026 | 6.0% / 0.38 ; 6.4% / 0.37 | |

None met the declared bar (higher Sharpe AND smaller worst drop than holding AND bootstrap p <= 0.10). Closest:
volatility-managed QQQ (better on all three, p = 0.31) and Faber's GTAA (far smaller drops, p = 0.26). The
calendar effects (overnight, pre-FOMC, turn of month, Halloween) did not survive publication on these ETFs.
Pine script for the volatility-managed QQQ: tradingview/palab_volmanaged_qqq.pine.
