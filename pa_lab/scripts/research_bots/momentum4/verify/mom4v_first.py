import json
from mom4v_data import *
from mom4v_rules import *
m = minutes(); b = daily(m)
print(len(b), b.index[0], b.index[-1], b.iloc[0].to_dict()); print("small days", (b.n < 600).sum())
print("gaps", [(str(b.index[i-1].date()), str(b.index[i].date())) for i in range(1, len(b)) if (b.index[i]-b.index[i-1]).days > 5])
c = close_series(b); vol = ewvol(c)
i0 = b.index[0]; k = c.index.get_loc(i0)
print("returns round the splice", c.pct_change().iloc[k-3:k+4].round(4).to_dict())
print("vol round the splice", vol.iloc[k-3:k+4].round(4).to_dict())
for nm, w in [("hold", pd.Series(1.0, b.index)), ("M07", contracts(exposure(m07(c), vol)).loc[b.index]),
              ("M06", contracts(exposure(m06(c), vol)).loc[b.index]),
              ("M06 q=1-2/T", contracts(exposure(m06(c, decay="lin"), vol)).loc[b.index])]:
    print(nm, summary(simulate(b, w)))
