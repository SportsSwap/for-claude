# Running count of strategies checked on the confirmation markets
Each market used once per strategy. "Confirms" = profitable at 0.02% a round trip on at least 2 of the 3, unchanged.

| # | Date | Strategy (unchanged) | DAX | Nikkei | Russell | Verdict |
|---|---|---|---|---|---|---|
| 1 | 2026-12-14 | Supertrend Day Trade, 15m (lab rule) | -16.3% (Sharpe -0.26), 2013-10..2026-11 | -13.6% (-0.30), 2012-12..2026-11 | -25.5% (-0.60), 2019-03..2026-11 | DOES NOT CONFIRM (0 of 3) |

Two independent codes agree (Bot A: results/research_bots/bot_a/supertrend_confirm/; auditor:
results/research_bots/audit/confirm_markets.md). Data limits: Dukascopy DAX starts 2013-09-30, Russell 2019-03-20.
