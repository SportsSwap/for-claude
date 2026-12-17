# R5-C declaration - round 5 ideas 4, 5, 6 on crypto (written 2026-12-16, BEFORE any price data was read)

Tester R5-C. Code: scripts/research_bots/round5/crypto/r5c_*.py, tests tests/test_r5_c_*.py.
Only the Binance symbol LIST (data.binance.vision S3 listing, names only) had been fetched when this was written.
Changes after this point are dated addenda at the bottom; nothing above is edited.

## Common to all three ideas
- **Data**: Binance spot daily klines (data.binance.vision monthly zips, `1d`), USDT pairs. Cut at 2025-12-31 before any
  computation; no 2026 file is downloaded or kept. Daily bar = 00:00-24:00 UTC. Price = close; volume in dollars =
  the kline "quote asset volume" (USDT). Downloads live in vendor_cache/binance/ (untrusted, gitignored), read with python -I.
- **Funding** (perpetual versions): Binance USDT-M `fundingRate` monthly zips per symbol. Funding is charged on the
  position held at each funding time (long pays a positive rate). Where no perp/funding exists for a coin-day
  (before its perp listed, or never listed), a declared approximation of +0.01% per 8 hours (0.03%/day, Binance's
  base rate) is charged to longs and paid to shorts. Perp prices are approximated by spot closes (basis ignored; declared).
- **Execution**: signals use the day's close; trades happen at that same close (lab rule: an entry on a bar's close
  happens at that close). Intraday stop/entry orders (Turtle, SMA stop grid): fill at the level when the day's range
  touches it, or at the open if the open is already through it. Within one daily bar the order of high and low is
  unknown, so the pessimistic order is used: for a long, entries/adds (needing the high) come first, then stops
  (needing the low) are checked on the same bar. No look-ahead: every indicator uses completed days only.
- **Costs**: spot 0.10% per side on every change of position (turnover x 0.10%) = MAIN; 2x cost rerun = 0.20% per side;
  perpetual version = 0.05% taker per side + funding. 2x rerun also for perps (0.10% + 2x funding).
- **Periods**: train = start..2022-12-31 (all picks here only), test = 2023-01-01..2025-12-31 (main). Also per year, and
  the lab periods p2 = Oct 2021-Jul 2024, p3 = Aug 2024-Dec 2025.
- **Stats**: daily returns of the account (all coins, cash earns 0). Sharpe = mean/std x sqrt(365) (crypto trades 365
  days). CAGR (compounded), worst drop (compounded equity), trades, per-year return, worst month, longest losing streak,
  without the best 1% of trades (or of days for the ensemble), buys vs sells where both exist.
  Dollars: per $10,000 account at fixed size (daily returns x $10,000, not compounded), per year.
- **Baselines** (same days): buy-and-hold BTC; equal-weight basket of the same point-in-time universe (top 20 by volume,
  monthly re-weighted, 0.10% cost on re-weighting). For ideas 5 and 6 also buy-and-hold ETH where relevant.
- **Pick rule**: robust score = own train Sharpe averaged with its +/-1 grid neighbours on each dimension (lab_checks.robust).
- **Pass bar** (CLAUDE.md item 8 mapped to crypto): test Sharpe >= 0.5 at main cost; positive in lab p2 and p3;
  positive in test at 2x cost; day-shift placebo p <= 0.05 (family-wise over that idea's versions). Also reported, as a
  separate flag: beats buy-and-hold BTC AND the equal-weight basket on test Sharpe ("beats holding").
  Failing ONLY the luck test = "passed all but the luck test", kept with a labelled candidate.pine.
- **Luck tests** (long-only trend systems, so no direction shuffle):
  (a) t-test on per-trade returns (Turtle, SMA) or on daily returns (ensemble), Bonferroni for the idea's versions;
  (b) trade-order (or day-order for the ensemble) reshuffle Monte Carlo, 10,000, for the worst-drop range;
  (c) DAY-SHIFT PLACEBO: the strategy's daily position (weight) series is circularly shifted against the returns by k days
      (k drawn from 60..N-60, 1,000 draws; same k for every coin of a portfolio and for every version of the idea).
      Time in market, run lengths and cross-section are kept; only the timing is broken. Statistic = full-period
      Sharpe (costs from the shifted turnover). p = (1 + #shifted >= real) / (1 + n), single and family-wise (max over
      all the idea's versions per draw);
  (d) stationary block bootstrap (mean block 20 days, 5,000) of daily returns: 95% range of test Sharpe and of
      (strategy - buy-and-hold BTC) Sharpe, with a one-sided p;
  (e) deflated Sharpe (Bailey & Lopez de Prado) counting ALL rows in results/research_bots/TRIALS.csv after my append;
  (f) random-walk run: every simulator on driftless random-walk daily bars must show no edge (|t| < 2 pooled).
- Every version run is logged in results/research_bots/TRIALS.csv (bot R5-C) in ONE append.

## Idea 4 - Donchian ensemble (Zarattini, Pagani, Barbon 2025, "Catching Crypto Trends", SFI RP 25-80)
Rules from the paper (Sections 4, 5.1, 7), MAIN version:
- Per coin, per lookback n in {5, 10, 20, 30, 60, 90, 150, 250, 360}: Up = max of the last n closes (incl. today),
  Down = min of the last n closes, Mid = (Up + Down)/2 (the paper's printed formula drops brackets; the midpoint is meant).
  Pos = 1 when Close = Up (new n-day closing high); Pos = 0 when Close <= trailing stop; else Pos(t-1).
  Trailing stop: set to Mid at entry; then stop(t+1) = max(stop(t), Mid(t)); never lowered.
- Size: w_n = min(0.25 / sigma_t, 2.0) x Pos_n, sigma_t = 90-day annualised (sqrt 365) stdev of daily close-to-close returns.
  Combo weight = average of the 9 w_n. Return(t) = w(t-1) x coin return(t).
- 20% rebalance threshold: a change of weight caused by volatility only is traded only if |target - current| > 20%
  (read as 20 percentage points of the sleeve's weight, i.e. 0.20 in weight units; declared reading). Any signal change
  (entry / stop exit in any sub-model) trades immediately to the new target.
- Universe (Section 7): at each month end, eligible = listed >= 365 days, not a stablecoin / wrapped / leveraged token /
  fiat pair, median daily dollar volume over the last 30 days >= $2M. Rank by that median volume, keep the top B (MAIN B = 20).
  Each selected coin's sleeve gets 1/B of the account at the month start and drifts during the month (paper's AUM formula);
  unused sleeves stay in cash. Mid-month removal: if a held coin's 30-day median volume < $1M or its 30-day median
  absolute daily price change < 0.5%, its sleeve goes to cash for the rest of the month.
- POINT-IN-TIME APPROXIMATION (declared): the paper ranks by CoinMarketCap volume over 21,616 assets incl. dead ones.
  Here the universe is every Binance USDT spot pair (delisted ones included, as data.binance.vision keeps them), ranked
  by Binance's own USDT volume at that time. No market caps are needed (the paper ranks by volume). Binance USDT pairs
  start Aug 2017, so with the 365-day listing rule the portfolio starts ~Aug 2018 (paper: 2015).
  Excluded symbols: stablecoins/fiat (USDC BUSD TUSD PAX USDP DAI FDUSD USDS UST SUSD EUR GBP AUD TRY BRL RUB BIDR IDRT
  NGN UAH ZAR AEUR EURI USDE PYUSD XUSD BFUSD RLUSD USD1 PAXG(gold) and any base ending in USD), wrapped (WBTC WBETH BETH
  WETH), leveraged tokens (bases ending UP / DOWN / BULL / BEAR).
- Spot leverage note: the paper allows up to 200% per coin; above 100% needs margin. Results are shown as the paper's
  rules on spot costs, with the share of days the account is above 1x reported; the perp version (funding) is the
  realistic way to hold it.
Grid (picked on train by the robust score; MAIN = paper):
  B in {5, 10, 20, 30} x lookback set in {all 9 (paper), fast 5-60, slow 90-360} x threshold in {0, 20%} x
  exit in {Mid trailing (paper), n-day lower band Down (the user's exit grid: wider exit)} = 48 portfolio versions.
  Single-coin Combo on BTC and on ETH (as the paper's Section 5/6): lookback set x threshold x exit = 12 each.

## Idea 5 - BTC above SMA(50) else cash, and an alt-coin version
- MAIN: hold BTC (100% of account) from the close of a day whose close > SMA(50) of closes (incl. that day);
  go to cash at the close of a day whose close <= SMA(50).
- Grid on BTC: SMA length in {20, 30, 50, 75, 100, 150, 200} x stop in {none (MAIN), 10%, 15%, 20% below the entry
  close, filled on touch / open-gap}. After a stop the system waits for the close to go back below and then above the
  SMA (a fresh cross) before re-entering. 28 versions.
- Alt version: equal-weight basket of the top 20 non-BTC coins of the idea-4 universe (same point-in-time volume
  ranking, monthly), held only while BTC's close > SMA(L); variant "both" also needs each alt's own close > its SMA(L)
  (that alt's share stays in cash otherwise). L in {20, 30, 50, 75, 100, 150, 200} x {BTC filter only, both} = 14 versions.
  MAIN alt = L 50, BTC filter only. Baseline for the alt version = the same alt basket held always.
- Perp version of the MAIN and the picks (0.05% + funding, long pays).

## Idea 6 - Turtle System 1 (20/10) and System 2 (55/20) on BTC and ETH
Source rules (Faith, "Way of the Turtle"; original Turtle rules), long side MAIN on spot:
- N = Wilder 20-day ATR: N(t) = (19 N(t-1) + TR(t)) / 20, started with the 20-day mean TR.
- Unit = 1% of account equity / N (coins), i.e. a 1N move = 1% of equity. Spot: total position capped at 1x equity.
- S1: buy stop at the 20-day high (prior 20 completed days); exit at the 10-day low (prior 10 days). Skip rule: an S1
  breakout is skipped if the last S1 breakout (taken or not) would have been a winner (hypothetical trade tracked).
  S2: buy stop at the 55-day high, exit at the 20-day low, no skip rule.
- Pyramiding: add 1 unit at each +0.5N above the last fill, max 4 units. Stop = 2N below the last fill for all units.
- Fills: stop orders fill at the level on touch, or at the open if gapped through (pessimistic intrabar order above).
Grid (picked on train by the robust score on the 50/50 BTC+ETH account, each coin also reported):
  system {S1, S2} x stop in {1N, 1.5N, 2N (MAIN), 3N, none} x pyramid {4 units (MAIN), 1 unit} x S1 skip rule
  {on (MAIN), off} (S1 only) = 30 versions.
- Long/short on perps (shorts mirror the rules) for MAIN S1 and S2 and the pick: 0.05% + funding.
- Accounts: BTC alone, ETH alone, and 50/50 BTC+ETH (daily returns averaged). Baselines: buy-and-hold BTC, ETH, 50/50.

## Addendum 1 (2026-12-16, written before any strategy result was seen; from building the code and the universe)
- Common stats window: 2018-09-01 .. 2025-12-31 for every version and baseline (the first point-in-time portfolio month
  is Sep 2018: Binance USDT pairs start Aug 2017 and need 365 days of listing). Train = 2018-09..2022, test = 2023-2025.
  The day-shift placebo shifts inside this same window.
- Turtle channel breaks follow the source wording: entry when price EXCEEDS the 20/55-day high, channel exit when it
  trades BELOW the 10/20-day low (strict); the N stop fills on a touch (lab rule).
- Universe check (data, not results): Sep 2018 has 2 eligible coins, Dec 2018 5, 20 from 2020. Unused slots = cash.
- 565 Binance USDT coins after exclusions (delisted ones included), 3,059 days 2017-08-17..2025-12-31.

## Addendum 2 (2026-12-17, AFTER the first grid run - stated openly)
- The first grid showed the Turtle 1N-stop / 4-unit versions at Sharpe -4 to -6. Cause: the declared pessimistic
  same-bar order on daily bars (adds at the high, then stop at the low) stops every unit out on most up days when the
  stop is only 1N (a day's range is about 1N). That is an artefact of not knowing the order inside the day, not a
  property of the rules. Fix: Turtle orders are now worked through round 4's Binance 1-hour bars for BTC and ETH
  (vendor_cache/binance/clean, already cut at 2025-12-31); N and the channel levels still come from completed days;
  the pessimistic order now applies only inside one hour. All 30 Turtle versions were rerun this way; the daily-bar
  numbers are not used. No version was added or dropped; TRIALS.csv already holds every version name.
- Random-walk generator: the first version drew highs/lows independent of the close, which makes any stop-entry
  system lose (a touch is followed by a lower close more often than a real path allows). It now builds each day from a
  288-step (5-minute) random path. Checks at 24, 288 and 1,440 steps show the discretisation bias shrinking to zero.
