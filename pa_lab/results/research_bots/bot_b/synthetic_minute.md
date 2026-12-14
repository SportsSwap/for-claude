# Bot B minute ideas on RANDOM-WALK minutes (simulator check: no edge may appear)

## RW1 on_range: mean avg R gross -0.0172 (min -0.0587, max +0.0235); versions with positive Sharpe at MNQ cost 0/12; mean Sharpe at 0.005% -0.360
| version | trades | avg_R_gross | avg_R_net | sharpe_low | sharpe_mnq |
|---|---|---|---|---|---|
| mode=break,s=0.5,target=close | 1496 | -0.042 | -0.078 | -0.627 | -0.768 |
| mode=break,s=0.5,target=1R | 1496 | -0.044 | -0.080 | -0.991 | -1.221 |
| mode=break,s=0.5,target=2R | 1496 | -0.059 | -0.095 | -0.902 | -1.078 |
| mode=break,s=1.0,target=close | 1496 | 0.013 | -0.006 | -0.097 | -0.209 |
| mode=break,s=1.0,target=1R | 1496 | 0.000 | -0.018 | -0.258 | -0.394 |
| mode=break,s=1.0,target=2R | 1496 | 0.013 | -0.005 | -0.065 | -0.181 |
| mode=fade,s=0.5,target=close | 1495 | -0.043 | -0.079 | -0.445 | -0.588 |
| mode=fade,s=0.5,target=1R | 1495 | 0.023 | -0.013 | 0.166 | -0.064 |
| mode=fade,s=0.5,target=2R | 1495 | -0.014 | -0.050 | -0.276 | -0.451 |
| mode=fade,s=1.0,target=close | 1495 | -0.022 | -0.040 | -0.316 | -0.431 |
| mode=fade,s=1.0,target=1R | 1495 | -0.007 | -0.025 | -0.180 | -0.315 |
| mode=fade,s=1.0,target=2R | 1495 | -0.025 | -0.044 | -0.334 | -0.453 |

## RW1 ib_range: mean avg R gross -0.0104 (min -0.0824, max +0.0462); versions with positive Sharpe at MNQ cost 6/12; mean Sharpe at 0.005% -0.314
| version | trades | avg_R_gross | avg_R_net | sharpe_low | sharpe_mnq |
|---|---|---|---|---|---|
| mode=break,s=0.5,target=close | 1469 | 0.031 | -0.002 | 0.316 | 0.156 |
| mode=break,s=0.5,target=1R | 1469 | 0.046 | 0.013 | 0.573 | 0.349 |
| mode=break,s=0.5,target=2R | 1469 | 0.023 | -0.010 | 0.298 | 0.118 |
| mode=break,s=1.0,target=close | 1469 | 0.037 | 0.020 | 0.522 | 0.384 |
| mode=break,s=1.0,target=1R | 1469 | 0.034 | 0.017 | 0.553 | 0.403 |
| mode=break,s=1.0,target=2R | 1469 | 0.031 | 0.015 | 0.449 | 0.310 |
| mode=fade,s=0.5,target=close | 1468 | -0.082 | -0.116 | -1.163 | -1.331 |
| mode=fade,s=0.5,target=1R | 1468 | -0.053 | -0.087 | -1.228 | -1.452 |
| mode=fade,s=0.5,target=2R | 1468 | -0.074 | -0.107 | -1.157 | -1.338 |
| mode=fade,s=1.0,target=close | 1468 | -0.044 | -0.061 | -1.029 | -1.171 |
| mode=fade,s=1.0,target=1R | 1468 | -0.035 | -0.051 | -0.931 | -1.082 |
| mode=fade,s=1.0,target=2R | 1468 | -0.039 | -0.056 | -0.973 | -1.114 |

## RW1 weekend_gap: mean avg R gross -0.0007 (min -0.0397, max +0.0372); versions with positive Sharpe at MNQ cost 7/16; mean Sharpe at 0.005% -0.084
| version | trades | avg_R_gross | avg_R_net | sharpe_low | sharpe_mnq |
|---|---|---|---|---|---|
| mode=fade,g=0.1,k=0.5,exit=mon08 | 259 | 0.022 | 0.007 | 0.208 | 0.104 |
| mode=fade,g=0.1,k=0.5,exit=mon16 | 259 | -0.032 | -0.047 | -0.227 | -0.274 |
| mode=fade,g=0.1,k=1.0,exit=mon08 | 259 | 0.011 | 0.003 | 0.204 | 0.100 |
| mode=fade,g=0.1,k=1.0,exit=mon16 | 259 | -0.016 | -0.023 | -0.219 | -0.260 |
| mode=fade,g=0.25,k=0.5,exit=mon08 | 226 | 0.018 | 0.003 | 0.122 | 0.027 |
| mode=fade,g=0.25,k=0.5,exit=mon16 | 226 | -0.040 | -0.054 | -0.241 | -0.283 |
| mode=fade,g=0.25,k=1.0,exit=mon08 | 226 | 0.009 | 0.001 | 0.118 | 0.023 |
| mode=fade,g=0.25,k=1.0,exit=mon16 | 226 | -0.016 | -0.024 | -0.192 | -0.228 |
| mode=follow,g=0.1,k=0.5,exit=mon08 | 259 | -0.024 | -0.039 | -0.472 | -0.571 |
| mode=follow,g=0.1,k=0.5,exit=mon16 | 259 | 0.037 | 0.022 | 0.147 | 0.107 |
| mode=follow,g=0.1,k=1.0,exit=mon08 | 259 | -0.011 | -0.019 | -0.449 | -0.548 |
| mode=follow,g=0.1,k=1.0,exit=mon16 | 259 | 0.028 | 0.020 | 0.222 | 0.186 |
| mode=follow,g=0.25,k=0.5,exit=mon08 | 226 | -0.019 | -0.034 | -0.366 | -0.458 |
| mode=follow,g=0.25,k=0.5,exit=mon16 | 226 | 0.012 | -0.003 | -0.002 | -0.039 |
| mode=follow,g=0.25,k=1.0,exit=mon08 | 226 | -0.009 | -0.016 | -0.345 | -0.438 |
| mode=follow,g=0.25,k=1.0,exit=mon16 | 226 | 0.021 | 0.013 | 0.141 | 0.107 |

## RW2 on_range: mean avg R gross -0.0084 (min -0.0241, max +0.0060); versions with positive Sharpe at MNQ cost 0/12; mean Sharpe at 0.005% -0.246
| version | trades | avg_R_gross | avg_R_net | sharpe_low | sharpe_mnq |
|---|---|---|---|---|---|
| mode=break,s=0.5,target=close | 1497 | -0.024 | -0.061 | -0.373 | -0.522 |
| mode=break,s=0.5,target=1R | 1497 | 0.006 | -0.031 | -0.233 | -0.474 |
| mode=break,s=0.5,target=2R | 1497 | -0.013 | -0.050 | -0.365 | -0.548 |
| mode=break,s=1.0,target=close | 1497 | -0.023 | -0.041 | -0.449 | -0.569 |
| mode=break,s=1.0,target=1R | 1497 | -0.008 | -0.026 | -0.360 | -0.501 |
| mode=break,s=1.0,target=2R | 1497 | -0.023 | -0.041 | -0.490 | -0.615 |
| mode=fade,s=0.5,target=close | 1497 | 0.002 | -0.035 | 0.027 | -0.120 |
| mode=fade,s=0.5,target=1R | 1497 | -0.022 | -0.059 | -0.525 | -0.765 |
| mode=fade,s=0.5,target=2R | 1497 | -0.003 | -0.040 | -0.115 | -0.295 |
| mode=fade,s=1.0,target=close | 1497 | 0.002 | -0.016 | -0.002 | -0.121 |
| mode=fade,s=1.0,target=1R | 1497 | -0.002 | -0.020 | -0.125 | -0.266 |
| mode=fade,s=1.0,target=2R | 1497 | 0.004 | -0.015 | 0.057 | -0.065 |

## RW2 ib_range: mean avg R gross -0.0214 (min -0.0760, max +0.0191); versions with positive Sharpe at MNQ cost 1/12; mean Sharpe at 0.005% -0.487
| version | trades | avg_R_gross | avg_R_net | sharpe_low | sharpe_mnq |
|---|---|---|---|---|---|
| mode=break,s=0.5,target=close | 1466 | -0.043 | -0.077 | -0.557 | -0.734 |
| mode=break,s=0.5,target=1R | 1466 | 0.014 | -0.020 | -0.031 | -0.264 |
| mode=break,s=0.5,target=2R | 1466 | -0.002 | -0.036 | -0.184 | -0.372 |
| mode=break,s=1.0,target=close | 1466 | 0.001 | -0.016 | -0.011 | -0.160 |
| mode=break,s=1.0,target=1R | 1466 | 0.019 | 0.002 | 0.293 | 0.135 |
| mode=break,s=1.0,target=2R | 1466 | 0.007 | -0.010 | 0.078 | -0.071 |
| mode=fade,s=0.5,target=close | 1466 | -0.073 | -0.107 | -1.141 | -1.319 |
| mode=fade,s=0.5,target=1R | 1466 | -0.024 | -0.058 | -0.675 | -0.908 |
| mode=fade,s=0.5,target=2R | 1466 | -0.076 | -0.110 | -1.189 | -1.382 |
| mode=fade,s=1.0,target=close | 1466 | -0.024 | -0.041 | -0.774 | -0.922 |
| mode=fade,s=1.0,target=1R | 1466 | -0.026 | -0.043 | -0.783 | -0.942 |
| mode=fade,s=1.0,target=2R | 1466 | -0.030 | -0.047 | -0.874 | -1.026 |

## RW2 weekend_gap: mean avg R gross -0.0064 (min -0.0640, max +0.0244); versions with positive Sharpe at MNQ cost 4/16; mean Sharpe at 0.005% -0.135
| version | trades | avg_R_gross | avg_R_net | sharpe_low | sharpe_mnq |
|---|---|---|---|---|---|
| mode=fade,g=0.1,k=0.5,exit=mon08 | 259 | -0.007 | -0.022 | -0.253 | -0.362 |
| mode=fade,g=0.1,k=0.5,exit=mon16 | 259 | -0.054 | -0.070 | -0.483 | -0.534 |
| mode=fade,g=0.1,k=1.0,exit=mon08 | 259 | -0.003 | -0.011 | -0.240 | -0.349 |
| mode=fade,g=0.1,k=1.0,exit=mon16 | 259 | -0.027 | -0.034 | -0.439 | -0.484 |
| mode=fade,g=0.25,k=0.5,exit=mon08 | 210 | -0.009 | -0.025 | -0.249 | -0.343 |
| mode=fade,g=0.25,k=0.5,exit=mon16 | 210 | -0.064 | -0.079 | -0.463 | -0.506 |
| mode=fade,g=0.25,k=1.0,exit=mon08 | 210 | -0.004 | -0.012 | -0.235 | -0.330 |
| mode=fade,g=0.25,k=1.0,exit=mon16 | 210 | -0.030 | -0.038 | -0.402 | -0.440 |
| mode=follow,g=0.1,k=0.5,exit=mon08 | 259 | 0.007 | -0.008 | 0.002 | -0.104 |
| mode=follow,g=0.1,k=0.5,exit=mon16 | 259 | 0.019 | 0.004 | 0.107 | 0.062 |
| mode=follow,g=0.1,k=1.0,exit=mon08 | 259 | 0.005 | -0.003 | 0.031 | -0.075 |
| mode=follow,g=0.1,k=1.0,exit=mon16 | 259 | 0.017 | 0.010 | 0.199 | 0.159 |
| mode=follow,g=0.25,k=0.5,exit=mon08 | 210 | 0.005 | -0.010 | -0.026 | -0.119 |
| mode=follow,g=0.25,k=0.5,exit=mon16 | 210 | 0.024 | 0.009 | 0.130 | 0.089 |
| mode=follow,g=0.25,k=1.0,exit=mon08 | 210 | 0.003 | -0.005 | -0.015 | -0.108 |
| mode=follow,g=0.25,k=1.0,exit=mon16 | 210 | 0.016 | 0.008 | 0.171 | 0.134 |

