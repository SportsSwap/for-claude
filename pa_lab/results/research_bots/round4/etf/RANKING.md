# R4-E ranking of round-4 ideas 1-7 (data to 31 Dec 2025; 2026 kept unseen for the user)

How judged: the video's own rule (MAIN), real costs (ETFs 0.02% a side, MNQ 1.12 points a round trip), train <= 2022,
test 2023-2025, lab periods p1/p2/p3. To count, it has to beat BOTH buy-and-hold and MACD(12,144,9) on the same market
in the test years (Sharpe, i.e. return for the risk taken). Details in each idea folder's RESULTS.md; rules in
DECLARATION.md (with the 2026-12-16 addendum about the data cap). 144 versions logged in TRIALS.csv.

Plain summary: none of the seven is a real winner. Over 2023-2025 simply holding QQQ / SPY / MNQ beat every one of
them. Most rules do make money and lose much less in crashes (worst drops 6-24% against 36-83% for holding), but they
sit in cash most of the time, so they make far less. Only the tiny IWM June trade beat both baselines, and it does not
pass the luck tests.

| rank | idea | what happened (MAIN rule, real costs) | verdict |
|---|---|---|---|
| 1 | 5. IWM end of June | Sharpe 0.50; positive in every period; test 0.92 vs hold 0.71 / MACD 0.41. Only 26 trades (3 in test). ~+1.5% of capital a year, about $69 a year on 1 micro Russell. | PASSED all but luck test (t-test with allowance p 0.08, deflated Sharpe fail; shuffled-market p 0.04 passes). Kept, candidate.pine. Too small to matter alone. |
| 2 | 4. QQQ 2-day MFI < 10 | Best money of the seven. MNQ: Sharpe 0.88 (p1 0.97, p2 0.85, p3 0.55), $2,073 a year, $4,375 a year in 2023-25, worst drop $4,474. QQQ: Sharpe 0.59. All 15 versions positive. | Fails: test Sharpe 1.08 just below MACD 1.12 and well below holding 1.52. Closest near-miss for an MNQ trader. |
| 3 | 6. Faber SPY/GLD/TLT 3 vs 10 months | Sharpe 0.88, worst drop 14% (hold 23%), test 1.35. | Fails: equal-thirds buy-and-hold did better (test 1.70). Lowers drops, not returns. |
| 4 | 3. Rubber band (SPY) | SPY Sharpe 0.58, MNQ 0.60 ($1,433 a year); positive in all periods; 77% winners on SPY. | Fails: well below holding in the test years (0.74 vs 1.43 on SPY). |
| 5 | 1. Connors RSI(2), Nasdaq-100 | QQQ Sharpe 0.41, MNQ 0.58 ($811 a year). All 15 versions positive. The 200-day filter REMOVED the better trades (trades below the SMA200 averaged +1.1% vs +0.4% kept). The 4-position member version looks great (Sharpe 1.0) but uses today's members only - survivorship-biased, NOT a result. | Fails: far below holding QQQ/MNQ. |
| 6 | 2. Turn of the month (SPY) | Fine until 2024, then lost money: p3 Sharpe -0.49 on SPY, -0.17 on MNQ. | Fails: p3 negative, below both baselines in test. Matches the lab's earlier finding that this effect has faded. |
| 7 | 7. XLP weekly RSI(2) | Good before 2021 (p1 Sharpe 1.14) then lost: test -0.42, p3 -0.27. | Fails: negative in test and p3. |

Biased check stated plainly: point-in-time Nasdaq-100 members are not available with prices (Yahoo has no prices for
removed or delisted companies), so idea 1 was judged on QQQ and MNQ; the members version is shown only as a flagged,
survivorship-biased check.
