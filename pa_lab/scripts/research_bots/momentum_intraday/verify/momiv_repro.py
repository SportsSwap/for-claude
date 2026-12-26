"""Bar stamp check, 12-version sample (chosen before the tester's numbers existed), random walk.
Run: LAB_UNLOCK=final_test .venv/bin/python -I <this file>"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import momiv_data as D, momiv_sim as S

OUT = D.LAB / "results" / "research_bots" / "momentum_intraday"
SAMPLE = [(1, 10, 2.0, "S1", "F0", "L"), (1, 20, 1.5, "S1", "F1", "LS"), (1, 50, 1.0, "S2", "F0", "L"),
          (1, 50, 2.0, "S2", "F1", "L"), (5, 10, 1.0, "S1", "F1", "L"), (5, 20, 2.0, "S1", "F1", "LS"),
          (5, 50, 1.5, "S2", "F0", "L"), (5, 50, 2.0, "S2", "F1", "LS"), (15, 10, 1.5, "S1", "F0", "L"),
          (15, 20, 1.0, "S1", "F1", "LS"), (15, 50, 1.0, "S2", "F1", "L"), (15, 50, 2.0, "S2", "F0", "L")]


def grid():
    for tf in (1, 5, 15):
        for k in (10, 20, 50):
            for z in (1.0, 1.5, 2.0):
                for s in ("S1", "S2"):
                    for f, d in (("F0", "L"), ("F1", "L"), ("F1", "LS")):
                        yield tf, k, z, s, f, d


def run(bars, vs, cost=1.12):
    rows = []
    for tf, k, z, s, f, d in vs:
        b, tr = bars[tf]
        pos, ei, xi, sd = S.simulate(b, k, z, s, f, d, tr)
        rows.append({"tf": tf, "k": k, "z": z, "session": s, "filter": f, "dir": d, **S.summary(b, ei, xi, sd, cost)})
    return pd.DataFrame(rows)


def bars_of(m):
    out = {}
    for tf in (1, 5, 15):
        b = D.make_bars(m, tf); out[tf] = (b, D.day_trend(b))
    return out


if __name__ == "__main__":
    m = D.load_nq()
    print(len(m), m.ts_event.min(), m.ts_event.max())
    loc = m.ts_event.dt.tz_convert(D.NY); md = loc.dt.hour * 60 + loc.dt.minute; rg = m.high - m.low
    print("median range by NY minute", {x: round(float(rg[md == x].median()), 2) for x in (568, 569, 570, 571, 958, 959, 960)})
    B = bars_of(m)
    t = time.time(); r = run(B, SAMPLE); g = run(B, SAMPLE, 0.0)
    r["gross_sh_all"] = g["sh_all"]
    r.to_csv(OUT / "verify_sample.csv", index=False); print(time.time() - t); print(r.to_string())
    # random walk: same clock as the real minutes, driftless, no edge expected
    lc = np.diff(np.log(m.close.to_numpy()), prepend=np.log(m.close.iloc[0]))
    lc[np.abs(lc) > .05] = 0
    acc, acg = [], []
    for sd in range(30):
        rng = np.random.default_rng(sd)
        s = np.log1p(np.expm1(lc) * rng.choice([-1, 1], len(lc)))   # real move sizes, random signs, zero drift
        p = 10000 * np.exp(np.cumsum(s))
        w = pd.DataFrame({"ts_event": m.ts_event, "open": p, "high": p, "low": p, "close": p})
        BW = bars_of(w)
        acg.append(run(BW, SAMPLE, 0.0)); acc.append(run(BW, SAMPLE, 1.12))
    G = np.array([a.sh_all for a in acg]); N = np.array([a.sh_all for a in acc])
    print("random walk gross mean/ max", G.mean().round(3), G.max().round(3), "net", N.mean().round(3), N.max().round(3))
    G_se = G.mean(1).std(ddof=1) / len(G) ** .5; print("se of gross mean", round(G_se, 3)); print("gross per version", G.mean(0).round(2)); print("net per version", N.mean(0).round(2))
