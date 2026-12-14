# Research bots brief (2026-12-14) - from the user's request and the LLM council's verdict

The user (Australian retail trader, MNQ micro futures, small account, NOT a programmer, asleep 00:30-07:00 Sydney
i.e. during the New York open) asked for two research bots to find strategies that are consistent winners,
"like" the two he likes: Bot A like the Supertrend Day Trade, Bot B like the Daily Fair Value Gap. He gave full
use of the internet and skills. The council (5 advisors + peer review) set these rules. Read /home/user/for-claude/CLAUDE.md
(the lab's standing checklist) too: everything there applies.

## Shared rules
- At most 10 ideas per bot, at most 50 versions per idea. Each idea gets a one-page DECLARATION (rules, versions,
  pass bar) written BEFORE its data is looked at, in results/research_bots/<bot>/<idea>/DECLARATION.md.
- Each idea needs a reason: who loses money to us, and why they keep doing it (hedgers, close-auction / rebalancing
  flows, overnight risk premium, vol-targeting funds, leveraged-ETF rebalancing, trend-following behaviour...).
  YouTube / Instagram / blogs are idea sources only, never proof. Published papers: expect ~1/3 less after publication.
- First screen: Sharpe below 0.3 on p1 (2013 - Sep 2021) at REAL MNQ cost = dead. No adding filters to rescue it.
- Every version run is logged in results/research_bots/TRIALS.csv (bot, idea, version, data window, date). Family-wise
  luck tests must allow for ALL trials in that file plus earlier rounds.
- Results in plain dollars per 1 contract: per year, per month, worst month, worst drop, longest losing streak;
  without the best 1% of trades; buys vs sells. Real costs: MNQ 1.12 index points a round trip ($1.24 commission +
  1 tick slippage each side), MES 0.75 points; MNQ $2/point, MES $5/point. Also the 0.02% stress cost.
- Can the user place it? Prefer rules whose orders can be set before bed (bracket/limit orders) or that act in
  the last New York hour (that is about 06:00-08:00 Sydney depending on daylight saving). An intraday rule that
  needs action at 09:30 NY is still allowed but must be flagged "needs automation".
- "Found nothing" is a valid, reportable result. The bar is never lowered.

## Bot A: intraday (flat by 16:00 New York), like the Supertrend Day Trade
- Job 1 (once the DAX/Nikkei/Russell downloads finish): run the Supertrend Day Trade UNCHANGED on them (each market's
  own cash session) and report. The rule: Supertrend(ATR 10, x3) flip at a 15-minute bar close, with price above/below
  the 200 EMA; stop 1 x ATR(14); opposite signal flips; new trades on bars starting 09:30-13:45; out by 16:00
  (code: scripts/strategy_search/ind.py, run_r5.py, run_r6.py; results/strategy_search/).
- Then published, reason-backed intraday ideas, e.g. intraday momentum (first half hour predicts the last half hour:
  Gao, Han, Li & Zhou 2018; Baltussen, Da, Lammers & Martens 2021), flows into the close, Supertrend mechanics on
  other bar sizes. No searches the size of the 31,000-version grid.

## Bot B: higher-timeframe levels, like the Daily Fair Value Gap (does not need to trade every day)
- Levels: prior day high/low, overnight range, weekly open, daily gaps, etc. Orders placed before bed.
- FIRST test on Yahoo daily data 1993-2012 (never mined; scripts/paper_strategies/fetch_yahoo.py, data/yahoo/;
  QQQ/SPY/^NDX/^GSPC). If it loses money there at real cost, it dies that day. Only then minute data.
- At least 30 trades in each period or the result is not judged.

## Pass bar (all)
Sharpe >= 0.5 and profitable in p2 (Oct 2021 - Jul 2024) and p3 (Aug 2024 - 6 Nov 2026) at real MNQ cost; profitable
at 0.02% cost; slot-shuffle luck test p <= 0.05 counting all trials; profitable UNCHANGED on at least 2 of the 3
confirmation markets (results/confirmation_markets/DECLARATION.md); beats simply holding MNQ (risk-adjusted);
an independent re-run (the lab assistant, not the bot) matches. Then 3 months paper / 1 MNQ before real money, and
a stop rule: stop if live losses exceed the worst backtest drop.

## Data
- Minute bars from the download cache (no ingest needed): pa_lab/scripts/two_breaks/round2/cache_loader.py
  cached_minutes(SYMBOL) -> DataFrame ts_event (UTC), open, high, low, close, volume. Symbols: USATECHIDXUSD (Nasdaq-100,
  complete), USA500IDXUSD (S&P 500, ~90%, finishing), DEUIDXEUR (DAX), JPNIDXJPY (Nikkei), USSC2000IDXUSD (Russell)
  - these three are still downloading (check vendor_cache/dukascopy/<SYM> file counts; ~4,300 days when complete).
  Reading days in the lab window must be inside `with lab.guard.unlock("final_test"):` with env LAB_UNLOCK=final_test
  (it is logged). Never read days after 2026-11-06 (fresh holdout).
- Shared checks: pa_lab/scripts/lab_checks.py (periods, robust score, t-test, trade-order MC, slot_shuffle,
  familywise_p, random_walk_bars). Example of a full study: pa_lab/scripts/ce50/ce50.py and tests/test_ce50.py.
- Python: pa_lab/.venv/bin/python (numba, numpy, pandas, scipy, pytest). Do not install heavy packages.
