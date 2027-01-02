"""The TradingView stand-in for gamma: 10 candidates scored on p1 only. Writes proxy_daily.csv and proxy.json.
From pa_lab: LAB_UNLOCK=final_test .venv/bin/python -I scripts/research_bots/gamma_vwap/gvB_proxy.py"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gvB_core as G  # noqa: E402

K = G.K


def candidates(days):
    """{name: score known before the open, high = gas}; VIX-RV20's direction is set later, on p1."""
    sd, pr = G.part_ranks()
    s = {k: G.before(days, sd, v) for k, v in pr.items()}
    s["SPX/SMA20"] = 1 - s["SPX/SMA20"]
    return s


def build(days):
    """Labels of the picked stand-in and the whole score table. Everything is chosen on p1 days."""
    gm = G.gamma_labels(days)
    m = G.p1_mask(days)
    s = candidates(days)
    flip = {}
    for k in list(s):
        if k == "VIX-RV20":
            acc = []
            for x in (s[k], 1 - s[k]):
                acc.append(np.mean([G.bal_acc(np.where(x >= G.share_cut(x, gm[r], m), 1.0, -1.0)[m], gm[r][m])["balanced"]
                                    for r in ("half", "quarter")]))
            if acc[1] > acc[0]:
                s[k] = 1 - s[k]; flip[k] = True
    for a, b in itertools.combinations(G.PARTS, 2):
        s[f"{a} + {b}"] = (s[a] + s[b]) / 2
    rows, labs = [], {}
    nxt = {}                                                     # gamma row dated the day itself (report only)
    gd, g = G.gamma_series()
    rk = G.pct_rank(g)
    i = np.searchsorted(gd, days)
    same = np.where((i < len(gd)) & (gd[np.minimum(i, len(gd) - 1)] == days), rk[np.minimum(i, len(gd) - 1)], np.nan)
    nxt["half"] = np.where(np.isfinite(same), np.where(same < 0.5, 1.0, -1.0), np.nan)
    nxt["quarter"] = np.where(np.isfinite(same), np.where(same < 0.25, 1.0, -1.0), np.nan)
    for k, x in s.items():
        cuts = {r: G.share_cut(x, gm[r], m) for r in G.REGIMES}
        ok = m & np.isfinite(x)
        lowq = float(np.quantile(x[ok], 0.25))
        labs[k] = (x, cuts, lowq, G.score_labels(x, cuts, lowq))
        row = {"candidate": k, **{f"cut_{r}": cuts[r] for r in G.REGIMES}, "low_quarter_cut": lowq}
        for p, a, b in K.bounds():
            q = (days >= a) & (days < b)
            for r in G.REGIMES:
                z = G.bal_acc(labs[k][3][r][q], gm[r][q])
                row.update({f"{p}_{r}_{n}": z[n] for n in ("balanced", "agree", "hit", "right_when_flagged", "flagged", "true")})
            for r in ("half", "quarter"):
                row[f"{p}_{r}_sameday_balanced"] = G.bal_acc(labs[k][3][r][q], nxt[r][q])["balanced"]
            kk = q & np.isfinite(x) & np.isfinite(gm["rank"])
            row[f"{p}_rank_corr"] = float(pd.Series(x[kk]).corr(pd.Series(1 - gm["rank"][kk]), method="spearman"))
        row["p1_score"] = (row["p1_half_balanced"] + row["p1_quarter_balanced"]) / 2
        row["p2_score"], row["p3_score"] = ((row[f"{p}_half_balanced"] + row[f"{p}_quarter_balanced"]) / 2 for p in ("p2", "p3"))
        rows.append(row)
    t = pd.DataFrame(rows).sort_values("p1_score", ascending=False).reset_index(drop=True)
    return gm, s, labs, t, flip


def main():
    gd, _ = G.gamma_series()
    days = gd[gd >= K.d(2012, 12, 1)]
    gm, s, labs, t, flip = build(days)
    pick = t["candidate"][0]
    x, cuts, lowq, lab = labs[pick]
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 99)
    print("flipped", flip, "PICK", pick, cuts, lowq)
    print(t[["candidate", "p1_score", "p2_score", "p3_score", "p1_half_balanced", "p1_quarter_balanced", "p1_sign_balanced",
             "p1_rank_corr", "p2_rank_corr", "p3_rank_corr", "p1_half_sameday_balanced", "p1_quarter_sameday_balanced"]].round(3).to_string())
    for p in ("p1", "p2", "p3", "all"):
        print(p, {k[len(p) + 1:]: round(float(t[k][0]), 3) for k in t if k.startswith(p + "_")})
    import datetime as dt
    yr = np.array([dt.date.fromordinal(int(d)).year for d in days])
    py = {int(y): {r: G.bal_acc(lab[r][yr == y], gm[r][yr == y]) for r in G.REGIMES} for y in np.unique(yr)}
    for y in py:
        print(y, {r: (round(py[y][r]["agree"], 2), round(py[y][r]["balanced"], 2), round(py[y][r]["flagged"], 2),
                      round(py[y][r]["true"], 2)) for r in G.REGIMES})
    st = G.standin_labels(days)                               # the fixed formula the scripts use must give the same labels
    assert pick == G.STANDIN and all(np.array_equal(st[r], lab[r], equal_nan=True) for r in G.REGIMES)
    out = pd.DataFrame({"date": [dt.date.fromordinal(int(d)).isoformat() for d in days], "standin_score": np.round(x, 6),
                        **{f"standin_{r}": lab[r] for r in G.REGIMES}, "gex_prior_day": gm["gex"], "gex_rank": np.round(gm["rank"], 6),
                        **{f"gamma_{r}": gm[r] for r in G.REGIMES}})
    for c in out.columns[2:]:
        if c not in ("gex_prior_day", "gex_rank"):
            out[c] = out[c].astype("Int64")
    # the raw gamma numbers are SqueezeMetrics' file and may not be republished, so they are never saved in the repository
    out.drop(columns=["gex_prior_day", "gex_rank"]).to_csv(G.OUT / "proxy_daily.csv", index=False)
    t.round(5).to_csv(G.OUT / "proxy_candidates.csv", index=False)
    json.dump({"pick": pick, "flipped": flip, "cuts": cuts, "low_quarter_cut": lowq, "row": {k: (v if isinstance(v, str) else float(v)) for k, v in t.iloc[0].items()},
               "per_year": py}, open(G.OUT / "proxy.json", "w"), indent=1)


if __name__ == "__main__":
    main()
