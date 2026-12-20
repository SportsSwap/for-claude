# R6-T1b scoreboard - daily dip family B (SHORTLIST ideas 6-12), data to 31 Dec 2025

Plain-words summary. Rules: DECLARATION.md (declared before any data). All 624 versions are one long-only daily
family; entries and exits at the 16:00 New York close (about 06:00-08:00 Sydney), stops rest overnight. Real costs
(MNQ 1.12 points a round trip at $2/pt, MES 0.75 points at $5/pt). Sharpe = Nasdaq, p1 2013-Sep 2021 (pick here only)
/ p2 Oct 2021-Jul 2024 / p3 Aug 2024-Dec 2025. Nothing from 2026 was read.

Old-years gate (Yahoo 1993-2012): all seven survive (GATE.md). First screen: all seven picks pass (p1 Sharpe >= 0.3).
Luck tests (LUCK.md): every pick FAILS the family-wise day-shuffle test (p 0.76-1.00) and the day-shift placebo, and
the deflated Sharpe (all < 0.5). This is the same result the round-3 dip rules got: dip-buying the Nasdaq works, but
a test this strict cannot tell one dip rule from 624 cousins. Random walk: no edge (RANDOM_WALK.md).

| rank | idea | status | Sharpe p1/p2/p3 | $/yr 1 MNQ | $/yr 1 MES | worst drop MNQ | hold (avg/max days) | script |
|---|---|---|---|---|---|---|---|---|
| 1 | 10 Three-index washout vote | PASSED all but luck test (single p 0.08) | 1.23 / 1.12 / 1.47 | 2,678 | 1,496 | 3,552 | 2.8 / 7 | vote3/candidate.pine |
| 2 | 12 Month-end flow dip | PASSED all but luck test (p3 just 0.50; MES p3 0.28) | 1.65 / 1.06 / 0.50 | 2,094 | 987 | 4,547 | 2.3 / 5 | month_flow/candidate.pine |
| 3 | 11 Noise-band washout | PASSED all but luck test (p2 just 0.53) | 1.32 / 0.53 / 0.96 | 1,573 | 1,082 | 3,661 | 2.8 / 5 | noise_wash/candidate.pine |
| 4 | 7 Lower band + IBS | NEAR-MISS - failed Sharpe 0.5 in p3 (0.28); luck | 1.26 / 1.30 / 0.28 | 2,071 | 1,091 | 4,567 | 3.0 / 10 | band_ibs/candidate.pine |
| 5 | 8 MFI-2 guarded | NEAR-MISS - failed p3 (-0.04, lost money), MFI loss-cut bar; luck | 1.31 / 1.26 / -0.04 | 1,615 | 815 | 3,884 | 3.1 / 10 | mfi_guard/candidate.pine |
| 6 | 9 Williams VIX Fix dip | NEAR-MISS - failed Sharpe 0.5 in p2 (0.44); luck | 0.95 / 0.44 / 0.97 | 1,296 | 1,116 | 3,287 | 3.3 / 9 | vix_fix/candidate.pine |
| 7 | 6 Volume-confirmed dip | NEAR-MISS - failed Sharpe 0.5 in p2 (0.00); luck | 1.18 / 0.00 / 0.84 | 1,054 | 381 | 4,457 | 3.4 / 10 | vol_dip/candidate.pine |

Baselines on the same data and costs (must be beaten for the new part to add something):
B1 round-3 "Dip buy + VIX stretch": 1.21 / 1.33 / 1.13 (whole span 1.21), $1,712 a year. B2 plain IBS < 0.2:
1.84 / 1.03 / 1.92 (whole span 1.60), $3,450 a year. NONE of the seven beats plain IBS over the whole span; only the
month-end dip beats B1 on whole-span Sharpe (1.36 vs 1.21). The vote ties B1 on Sharpe (1.20) with more dollars and
the steadiest periods. Holding the Nasdaq: whole-span Sharpe 0.95 (five of the seven beat it).

What the parts did (each RESULTS.md has the tables):
- Vote (10): trades only the vote takes (not plain IBS dips) lost a little in p1 (-$1,165) but made $4,834 in
  p2+p3; dips where all three indices closed near the low made the bulk of the money. On TradingView the "other
  index" vote uses SPY / QQQ IBS (the lab used the S&P / Nasdaq index bars) - almost the same thing.
- Volume (6): the user-relevant finding - after 2021 the volume condition REMOVED the winners (removed dips averaged
  +$187, kept dips +$1.50). Quiet-dip control (volume < 0.8x) made $291 a year vs $1,054 - so loud dips were better
  before 2021, not after. The volume story does not hold up now.
- MFI guarded (8): the user's worry ("loses a lot when it loses") was NOT fixed: the pick (regime guard R2, no
  stop) has the same worst trade and worst drop as the round-4 MFI rule and a 27% worse worst month; the failed-bounce
  and ATR stops scored worse in p1. p3 (Aug 2024-Dec 2025) lost money.
- Noise-band washout (11): adds nothing over IBS - the trades it takes that plain IBS does not lost money.
- Month-end dip (12): the in-window looser dips made most of the money; it faded in p3 like turn-of-month did.
- VIX Fix (9): a price-only VIX copy; weaker than the real VIX stretch (B1) in every period except p3.

Files: DECLARATION.md, GATE.md, gate_verdicts.csv, screen.csv, LUCK.md, luck.json, RANDOM_WALK.md; per idea
<idea>/RESULTS.md, versions.csv, gate.csv, pick_summary.json, pick_trades_MNQ.csv, pick_trades_MES.csv, candidate.pine.
Code scripts/research_bots/round6/t1b/r6t1b_{core,data,ideas,shuffle,run,pine}.py; tests tests/test_r6_t1b_*.py.
Every version is logged in ../../TRIALS.csv (bot R6-T1b).
