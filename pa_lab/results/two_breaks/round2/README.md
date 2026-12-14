# 2 Breaks 1 Tap, round 2: "tried to make it better" (2026-12-14)

207,360 versions of the details the video leaves out (DECLARATION.md), MNQ and MES, 5m/15m/30m/1h, 2013-2026,
real micro-futures costs, dollars per 1 contract. Code: scripts/two_breaks/round2/ (tb2.py search, analyse.py judging).
Random-walk check: random_walk_check.txt (no edge on random prices, as it should be).

Result: no version holds up. Best per chart (picked on 2013-2021) on 2021-2026 (picks_judged.csv):
MNQ 5m +$2,276 (lost 2024-26), 15m -$2,176, 30m +$284, 1h +$2,634 on 63 trades (closest: Sharpe 0.21 / 0.75,
deflated-Sharpe probability 0.003, needs 0.95); MES 5m -$2,467, 15m -$512, 30m -$2,829, 1h -$123.
Round 1's luck test (../preliminary/luck_test.log): none of 16 picks passed; MES 30m family-wise p = 0.68.
Data: days downloaded so far (~100% Nasdaq, ~87% S&P).
