# Confirmation markets (declared 2026-12-14, before any of their data is downloaded or looked at)

The Nasdaq/S&P 2021-2026 periods have been looked at in many rounds, so they can no longer confirm a new rule on
their own. From now on, any strategy that passes on Nasdaq must ALSO be run, unchanged (same rule, same settings,
picked on Nasdaq 2013-2021 only), on these confirmation markets, which nobody has looked at:
  DAX (DEUIDXEUR), Nikkei 225 (JPNIDXJPY), Russell 2000 (USSC2000IDXUSD), Dukascopy 1-minute, 2013 - 6 Nov 2026.
Rule: it confirms if it is profitable after costs (0.02% a round trip stand-in) on at least 2 of the 3, over the
whole 2013-2026 span, with no re-tuning. Times are each market's own cash session where a rule uses the open/close.
Each market may be used to confirm a strategy ONCE per strategy; every strategy run on them is counted in
TRIALS.md so later p-values allow for all of them.
