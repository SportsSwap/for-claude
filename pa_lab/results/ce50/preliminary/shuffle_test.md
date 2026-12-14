# CE50 slot-shuffle test (300 shuffles of periods 2+3, round 7's null)

Statistic: daily Sharpe over p2+p3 at 0.005% cost. Family-wise p = max over all listed picks.

| market | version | p2p3_sharpe_real | shuffle_median | shuffle_p95 | single_p | familywise_p | verdict |
|---|---|---|---|---|---|---|---|
| NQ | 08:30/trail/16:00/outside | 0.883 | -0.022 | 0.653 | 0.023 | 0.043 | does NOT hold up |
| NQ | 08:30/trail/16:00/none | 0.975 | -0.069 | 0.657 | 0.010 | 0.023 | HOLDS UP |
| ES | 08:30/trail/16:00/outside | -0.386 | -0.111 | 0.632 | 0.724 | 0.980 | does NOT hold up |
| ES | 08:30/trail/16:00/none | -0.217 | -0.209 | 0.507 | 0.508 | 0.920 | does NOT hold up |
