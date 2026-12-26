"""All 162 versions with the verifier's engine + robust pick on p1 (own Sharpe averaged with one-step neighbours)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import momiv_data as D, momiv_repro as R

if __name__ == "__main__":
    B = R.bars_of(D.load_nq())
    g = R.run(B, list(R.grid()))
    ax = {"tf": [1, 5, 15], "k": [10, 20, 50], "z": [1.0, 1.5, 2.0]}
    key = ["session", "filter", "dir"]
    rob = []
    for _, r in g.iterrows():
        q = g[(g[key] == r[key]).all(axis=1)]
        dist = sum(abs(q[a].map(v.index) - v.index(r[a])) for a, v in ax.items())
        rob.append(q.loc[dist <= 1, "sh_p1"].mean())
    g["robust_p1"] = np.round(rob, 4)
    g.to_csv(R.OUT / "verify_grid.csv", index=False)
    print(g.sort_values("robust_p1", ascending=False).head(12).to_string())
    for p in ("p1", "p2", "p3"):
        print(p, "positive", int((g["sh_" + p] > 0).sum()), g.groupby("tf")["sh_" + p].apply(lambda x: int((x > 0).sum())).to_dict())
    al = (g[["sh_p1", "sh_p2", "sh_p3"]] > 0).all(axis=1); print("all three", int(al.sum()), al.groupby(g.tf).sum().to_dict())
