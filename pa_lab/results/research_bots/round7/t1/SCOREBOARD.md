# R7-T1 scoreboard - close-to-next-day engine, MNQ + MES (2026-12-22)

Seven ideas (SHORTLIST 1-7), all decided at or near the 16:00 New York close and out by the next session (pre-holiday:
two closes). One shared engine (scripts/research_bots/round7/t1/r7t1_engine.py: market entries at a bar close,
resting limits that must trade through, touch/gap stops, through-only targets, the Feb-May 2013 data-hole exit).
1,128 declared versions in all, every one logged in TRIALS.csv; 680 of them ran on Dukascopy minutes (Dec 2012 -
31 Dec 2025; 2026 never read). Real costs: MNQ 1.12 points ($2/pt), MES 0.75 points ($5/pt) a round trip.

**No idea held up, and none "passed all but the luck test". All six that reached stage 2 passed the first screen and
are NEAR-MISSES with a labelled candidate.pine. Idea 1 died at the 1993-2012 gate.**

| rank | idea | status | real-cost Sharpe p1 / p2 / p3 (Nasdaq) | 2x cost / bad fills p3 | 1 MNQ $/yr | avg $/trade | 1 MES $/yr | hold | script |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Dip-day limit day trade (IBS < 0.25 + VXN/VIX stretch, buy limit close - 0.25 ATR next session, target = prior close, flat 16:00) | NEAR-MISS - too few trades (29 / 8 in p2 / p3), S&P lost in p1 (-0.03) | 1.22 / 1.25 / 1.24 | 1.23 / 1.24 | 612 | 79 | 181 | 2.0 h avg (0.8 median), day trade | dip_limit_day/candidate.pine |
| 2 | Last-hour fade, buys only (last hour fell >= 1.5 sd -> buy 16:00, sell next 16:00) | NEAR-MISS - too few trades (25 / 11), below holding the index; luck fails | 0.53 / 0.62 / 0.85 | 0.85 / 0.85 | 709 | 80 | 331 | 1 night (24 h median) | last_hour_fade/candidate.pine |
| 3 | Two weak opening half-hours + IBS < 0.5, buy the close (out next 16:00) | NEAR-MISS - lost in p2 (-0.45) | 0.55 / -0.45 / 0.84 | 0.82 / 0.82 | 347 | 15 | 386 | 1 night | weak_mornings/candidate.pine |
| 4 | Pre-holiday close (out 2 closes later), judged pooled NQ+ES | NEAR-MISS - lost in p2 (pooled 0.59 / -1.05 / 1.04), S&P | 0.73 / -0.90 / 1.14 | 1.14 / 1.14 | 203 | 23 | -80 | 2-5 days (long weekends) | pre_holiday/candidate.pine |
| 5 | High-VIX night window 23:30-03:30 NY (VIX >= 70th pct of 252 days) | NEAR-MISS - lost in p2, p3 0.14, S&P | 0.75 / -0.25 / 0.14 | -0.05 / -0.03 | 317 | 6 | 119 | 4 h (user awake) | fear_night/candidate.pine |
| 6 | Closing-pressure overnight fade (move >= 2 sd, last 30 min same way; out 10:00) | NEAR-MISS - lost in p3 (-0.37), p2 0.12 | 0.54 / 0.12 / -0.37 | -0.38 / -0.38 | 303 | 28 | 320 | 1 night (18 h median) | close_pressure_fade/candidate.pine |
| 7 | Dip-day limit, SHORT mirror (IBS > 0.75 below SMA200) | NEAR-MISS - lost in p2 and p3 | 0.35 / -0.19 / -0.79 | -0.80 / -0.79 | -34 | -3 | -129 | 6 h | option (off) in dip_limit_day/candidate.pine |
| - | Overnight weak-close bounce (C-D1 + S-1, 448 versions) | DEAD at the 1993-2012 gate: main version lost on the S&P (2007-2011 real opens) | - | - | - | - | - | - | none |

NNQ view (2.25 points a round trip, $0.20/pt): #1 about $59 a year ($8 a trade), #2 $69, #3 $29, #4 $18, #5 $20, #6 $28.
The two best ideas have large trades (about 40 Nasdaq points each), so 2x cost, bad fills and NNQ costs barely move
them; the night-window idea (#5, about 3 points a trade) is cost-sensitive and fails at 2x cost.

## Luck tests (family = all 680 stage-2 versions; Bonferroni / deflated Sharpe over all 286,807 TRIALS.csv rows)
- #1 dip-day limit: day-shift placebo family-wise **p 0.011 (passes)**, single p 0.002; t-test t 4.35 (Bonferroni over
  the 680 family versions p 0.022, over all TRIALS rows 1.0); deflated Sharpe 0.25 (fails). The only result in this
  group that beats every shifted-day version of the whole family.
- #2 last-hour fade: family-wise p 0.92 (single 0.049), t 2.1. Others: family-wise p 0.98-1.0.
- Random-walk run (SYNTHETIC.md + tests): no idea shows an edge on synthetic random-walk minutes (|t| <= 1.6 over 8
  independent walks; the best result's settings -0.4 to -1.2 bp a trade on 24 more walks). The engine's fills are clean.

## What the user should know (plain words)
- **Best new day trade: #1.** On weak-close days when the VXN/VIX is stretched (about 8 a year), a buy limit a little
  under the close fills about 58% of the time, the next day, and is usually out within an hour at the prior close
  (82% winners, ~$79 a trade on 1 MNQ). It is the user's IBS + VIX-stretch dip squeezed into a few hours: it keeps
  about 18% of the multi-day dip's points while holding ~2 hours instead of ~3 days. Too few trades to judge in
  2024-2025 (8), and on the S&P it only worked after 2021. The limit MISSES the best bounces (unfilled signal days
  went on to rise +1.6% the next session) - the same lesson as round 6.
- **#2 the last-hour fade** is a cousin of IBS (74% of its trades are IBS < 0.2 days, but the other 26% made money too);
  positive in all periods on both Nasdaq and S&P, but small samples recently and well below simply holding the index.
- The other four are period-dependent (each lost money in 2021-2024 or 2024-2025).
- Nothing here beats the user's kept daily IBS / dip + VIX (round 3: about $3,300 / $2,000 a year on 1 MNQ).

## How the user places them from Sydney
- #1: signal at the 16:00 NY close (08:00 Sydney Nov-Mar / 06:00 Apr-Oct); the limit and target are RESTING orders
  for the next NY session (placed before bed); the "flat by 16:00" exit is by hand at 08:00 Sydney Nov-Mar, and
  needs a timed order / Trade-at-Settlement / alert Apr-Sep.
- #2, #3, #4: entry and exit at the 16:00 close = by hand 08:00 Sydney Nov-Mar; Apr-Sep needs TAS or an alert; stops rest.
- #5: 23:30-03:30 NY = 15:30-19:30 Sydney (Nov-Mar) / 13:30-17:30 (Apr-Oct): fully by hand while awake.
- #6: entry at the close as above; the 10:00 NY exit is 02:00 Sydney Nov-Mar (needs automation), 00:00 Apr-Oct.

## Not run / notes
- Survivors for the confirmation markets: none (nothing passed every non-luck check).
- Idea 5 version B (signed-volume order flow) not run: no real volume in the CFD data and no QQQ/SPY minute volume.
- The ontology (curated.yaml / map) and the testing page are left to the lab assistant (rule 11: no commits).

Files: per idea DECLARATION.md, RESULTS*.md, stage2_versions.csv, pick_trades_*.csv, pick_summary*.json,
candidate.pine; family COMMON_RULES.md (with the data addendum), GATE.md + gate.csv, stage2_screen.csv,
picks_summary.json, SYNTHETIC.md, PROGRESS.md.
Code: scripts/research_bots/round7/t1/ (r7t1_engine, _data, _ideas, _gate, _run, _luck, _report, _synth, _pine).
Tests: tests/test_r7_t1_engine.py, tests/test_r7_t1_data.py, tests/test_r7_t1_ideas.py.
