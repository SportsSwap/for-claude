# CE50 slot-shuffle test (100 shuffles of periods 2+3, round 7's null)

Statistic: daily Sharpe over p2+p3 at 0.005% cost. Family-wise p = max over all listed picks.

| market | version | p2p3_sharpe_real | shuffle_median | shuffle_p95 | single_p | familywise_p | verdict |
|---|---|---|---|---|---|---|---|
| RW1 | 08:30/trail/16:00/outside | -0.091 | 0.005 | 0.614 | 0.594 | 0.812 | does NOT hold up |
| RW1 | 08:30/trail/16:00/none | -0.435 | -0.264 | 0.396 | 0.693 | 0.970 | does NOT hold up |
| RW2 | 08:30/trail/16:00/outside | 0.209 | -0.122 | 0.704 | 0.257 | 0.475 | does NOT hold up |
| RW2 | 08:30/trail/16:00/none | -0.117 | -0.212 | 0.692 | 0.406 | 0.842 | does NOT hold up |
