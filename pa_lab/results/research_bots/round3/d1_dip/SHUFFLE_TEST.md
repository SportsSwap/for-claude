# R3-D1 day-shuffle luck test (round 7's null for daily bars)

1000 shuffles of p2+p3 (Oct 2021 - 6 Nov 2026); NQ and ES take the same random source day. Statistic: p2+p3 Sharpe at real cost on the daily-bar simulator (NQ for ideas 1-6, pooled NQ+ES for 7-8). Family-wise over ALL 3820 D1 versions: the max of each shuffle has median 1.46, 95th percentile 2.02.

| idea | pick | p2p3_sharpe_daily_sim | null_median | null_p95 | single_p | familywise_p_picks | familywise_p_all_versions |
|---|---|---|---|---|---|---|---|
| ibs | side=1,sub=long,theta=0.2,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 1.198 | 0.404 | 1.305 | 0.065 | 0.181 | 0.767 |
| double7 | side=1,sub=-,N=7,trend=0,kind=rt,H=10,k=2.0,R=3.0 | 0.402 | 0.415 | 1.115 | 0.513 | 0.845 | 1.000 |
| three_day_hl | side=1,sub=3DHL,trend=1,kind=rt,H=10,k=2.0,R=1.5 | 0.129 | 0.205 | 0.878 | 0.567 | 0.972 | 1.000 |
| rsi25_tps | side=1,sub=4a,x=30,units=1,kind=rsi,H=3,k=2.0,R=0.0 | 0.655 | 0.178 | 0.898 | 0.149 | 0.653 | 0.997 |
| turnaround_tue | side=1,sub=-,d=0.005,filt_on=1,kind=ma5,H=7,k=6.0,R=0.0 | 0.928 | 0.208 | 1.040 | 0.082 | 0.409 | 0.955 |
| nr7 | side=1,sub=-,N=7,trend=0,kind=pdh,H=7,k=6.0,R=0.0 | -0.121 | 0.324 | 1.174 | 0.837 | 0.999 | 1.000 |
| dip_ensemble | side=1,sub=-,m=1,trend=0,kind=rsi,H=7,k=2.0,R=0.0 | 0.702 | 0.496 | 1.257 | 0.313 | 0.612 | 0.996 |
| vol_filter | side=1,sub=-,filt=F2,m=1,trend=0,kind=ma5,H=15,k=6.0,R=0.0 | 1.739 | 0.335 | 1.291 | 0.007 | 0.019 | 0.205 |
