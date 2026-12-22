# Running count of strategies checked on the confirmation markets
Each market used once per strategy. "Confirms" = profitable at 0.02% a round trip on at least 2 of the 3, unchanged.

| # | Date | Strategy (unchanged) | DAX | Nikkei | Russell | Verdict |
|---|---|---|---|---|---|---|
| 1 | 2026-12-14 | Supertrend Day Trade, 15m (lab rule) | -16.3% (Sharpe -0.26), 2013-10..2026-11 | -13.6% (-0.30), 2012-12..2026-11 | -25.5% (-0.60), 2019-03..2026-11 | DOES NOT CONFIRM (0 of 3) |

Two independent codes agree (Bot A: results/research_bots/bot_a/supertrend_confirm/; auditor:
results/research_bots/audit/confirm_markets.md). Data limits: Dukascopy DAX starts 2013-09-30, Russell 2019-03-20.

| # | Date | Strategy (unchanged) | DAX | Nikkei | Russell | Verdict |
|---|---|---|---|---|---|---|
| 2 | 2026-12-15 | R3-D1 IBS dip buy, daily (IBS < 0.2 at the close; out at the first close above the 5-day average or after 15 days; 6 x ATR stop) - run as the round-3 D1 near-miss (it failed the D1 shuffle and deflated-Sharpe tests) | +1.0% (Sharpe 0.01), 2013-10..2026-11 | +127.5% (0.63), 2012-12..2026-11 | +55.9% (0.46), 2019-03..2026-11 | CONFIRMS by the rule (3 of 3 profitable; DAX only barely) - results/research_bots/round3/d1_dip/ibs/CONFIRM.md |

| # | Date | Strategy (unchanged) | DAX | Nikkei | Russell | Verdict |
|---|---|---|---|---|---|---|
| R7-T2 | 2026-12-22 | R7-T2 idea 11 opening drive: first 5 minutes >= 1.5 x their 20-day average size, enter at minute 5 in that direction, stop 0.10 x ATR(14), target 3R, out at the session close (data to 31 Dec 2025 only) | +2.2% (Sharpe 0.08), 2013-10..2025-12 | +10.5% (0.49), 2012-12..2025-12 | -3.2% (-0.16), 2019-03..2025-12 | CONFIRMS by the rule (2 of 3; DAX only barely) - results/research_bots/round7/t2/i11_open_drive/summary_i11.json |
