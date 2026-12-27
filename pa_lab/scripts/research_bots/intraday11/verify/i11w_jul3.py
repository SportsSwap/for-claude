"""check 1b: tester's day rule for half days (>=195 minutes, last >= 12:55) and flat-filled missing minutes, in my engine."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from i11w_core import *
src = Path(D.__file__).read_text().replace("209 in ks and sum(1 for x in ks if x < 210) >= 199", "sum(1 for x in ks if x < 210) >= 195 and max(x for x in ks if x < 210) >= 205")
D.GRID = D.SCR / "rth_b.npz"; ns = {"__name__": "x", "__file__": D.__file__}; exec(src, ns); ns["GRID"] = D.GRID; ns["build"]()
g = dict(np.load(D.GRID)); print("days", len(g["days"]), "half", (g["L"] == 210).sum())
for fill in (False, True):
    if fill:
        ii = np.arange(390)[None] < g["L"][:, None]; c = pd.DataFrame(g["c"]).ffill(axis=1).to_numpy()
        for k in "ohl": g[k] = np.where(np.isnan(g[k]) & ii, c, g[k])
        g["c"] = np.where(ii, c, np.nan)
    f = flat(g); p = prep(f); days = f["days"]
    for v in GRID9 if fill else ((.4, 3.5), (.5, 5.)):
        T = trades(p, *signals(p, v[0]), v[1]); u = usd(T); print("filled" if fill else "gaps", v, len(T), {k: round(float(x), 3) for k, x in psh(daily(T, days), days).items()}, "$/tr %.2f $/yr %.0f dd %.0f" % (u.mean(), u.sum() / 13.08, dd(u)))
