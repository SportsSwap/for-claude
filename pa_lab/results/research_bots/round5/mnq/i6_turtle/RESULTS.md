# Idea 6 - Turtle System 1 and 2 on the Nasdaq-100 (results 2026-12-17)

18 versions (S1: 3 stops x pyramid on/off x skip rule on/off; S2: 3 stops x pyramid on/off). All 18 made a little
money in 1986-2012, but only 7 of 18 were positive in p1 and none reached Sharpe 0.3 in p1.
- System 2 pick (55/20-day, 1.5N stop, 1 unit): Sharpe -0.04 / 0.34 / 0.39; 1 MNQ ~$970 a year; worst drop -$4,581;
  buys +$22,112, sells -$9,711 (the shorts lose, as with most index trend rules). Day-shift placebo p 0.89.
- System 1 pick (20/10-day, 1.5N, 1 unit, skip rule): Sharpe 0.08 / 0.02 / -0.42; ~$70 a year. Placebo p 0.96.
- The source's own 4-unit pyramiding was worse: every 4-unit S1 version lost money 2013-2025.
**Fate: DEAD at the first screen.** Note a simulator fix logged in DECLARATION.md (day path order for same-day
entry/stop), found by the random-walk test before any real result.
