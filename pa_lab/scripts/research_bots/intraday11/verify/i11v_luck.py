"""Step 5: re-count the all-rules luck p from the three testers' saved shuffle draws (whole span, strict)."""
import numpy as np, pandas as pd
S = "/tmp/claude-0/s/721108676186/scratchpad/"
z = np.load(S + "i11a/shuffles_i11a.npz", allow_pickle=True); per = list(z["periods"]); va = [str(x) for x in z["versions"]]
A = pd.DataFrame(z["X"][:500, :, 0, per.index("all")], columns=va)
B = pd.read_csv(S + "i11b/shuf_1.csv").drop(columns="draw").iloc[:500]; C = pd.read_csv(S + "i11c/shuf_1.csv").iloc[:500]
X = pd.concat([A, B, C], axis=1); print("versions", X.shape[1])
mx = X.max(1); who = X.idxmax(1).str[:3].value_counts(normalize=True).round(2).to_dict()
print("which rule holds the shuffled maximum:", who); print("mean shuffled Sharpe by rule:", X.mean().groupby(X.columns.str[:3]).mean().round(2).to_dict())
Z = (X - X.mean()) / X.std(); mz = Z.max(1)
for n, r in (("I17 noSMA 5m 10R", .666), ("M01 5m 3R", .871), ("M01 15m 5R", .92)):
    own = X[[c for c in va if c[:3] == n[:3]]].max(1); q = (r - X[n].mean()) / X[n].std()
    p = lambda a, b: (1 + (a >= b).sum()) / 501
    print(f"{n}: single {p(X[n], r):.3f}  own rule {p(own, r):.3f}  33 versions {p(A.max(1), r):.3f}  all 82 {p(mx, r):.3f}  | all 82, each version measured against its own shuffles {p(mz, q):.3f} (z {q:.2f})")
