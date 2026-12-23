# Round 8 brief (2026-12-23) - the same request again, after round 7

The user repeated the round 7 request word for word: find strategies as good as the ones they liked on the testing
page; follow every earlier instruction and addition; new ideas welcome (build on old ones only where it clearly
helps); holds from under a day (preferred, hard to find) up to about 2 weeks; about 20 candidates; deep research;
any skill; agents; resume after usage limits.

## Everything in round7/BRIEF.md and round6/BRIEF.md still applies (read both fully)
Data only to 31 Dec 2025 (2026 stays unseen for the user). Liked list + notes: pa_lab/scripts/make_testing_page.py.

## What rounds 6 and 7 taught (do not repeat these; build on the live parts)
- Variations and extra filters on the kept dip strategies did not beat plain IBS / dip + VIX (round 6, round 7).
- Dead in round 7: overnight weak-close bounce (failed on S&P), S&P-agreement filter on the noise area (removed
  winners), first-hour width switch, implied-move fade, NQ/ES gap pair, Asian-range breakout, time-of-day expansion
  bar, washout thrust, weekly opening range, bear-rally short as a hedge, month-end last-hour flow, flow-direction
  noise area, CPI/NFP morning follow (no better than random days).
- Live parts: the dip edge works as a resting-limit DAY trade (dip-limit, Sharpe ~1.2 all periods but rare); weekly
  IBS adds different trades; sizing up on pension-flow days picks better dips; FOMC press-conference reversal and
  the month-end dash-for-cash were good until 2024; the opening drive passes but hinges on the first minute.
- Independent testers (Krueger, the round 7 scouts) found plain intraday ORB/VWAP/momentum ~zero after costs.
  So: large average trade vs cost, structural reason, few parameters.

## New in round 8
- MARKETS: the user now also tests on GOLD and ASX (see results/research_bots/MARKETS_GOLD_ASX.md). Ideas built for
  gold (COMEX gold, XAUUSD) or the ASX 200 (SPI futures) are welcome alongside MNQ/MES - including ones that suit the
  user's Sydney hours (the ASX day session 09:50-16:30 Sydney; gold's Asian and London sessions are Sydney afternoon
  and evening). Lab data: Dukascopy XAUUSD and AUSIDXAUD minutes (a data agent is fetching Dec 2012 - Dec 2025; check
  round8/DATA.md). Gold costs: about $0.62/side + 1 tick (0.10) on MGC ($10/pt); ASX SPI: assume 1 tick (1 point,
  $25 on AP / $5 on mini) + A$3/side; state the cost used. Every Pine script must also follow MARKETS_GOLD_ASX.md.
- US ideas that pass should also be run unchanged on gold and the ASX 200 (report, don't pick on them).
- Day trades still first. Say how the user places each from Sydney.
