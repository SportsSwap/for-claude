"""The reel's own comparison (addendum gvA-3): buying the range low above BOTH lines against below BOTH, four boxes.
Same runs again with the stand-in's labels: gvA_boxes.py <NQ|ES> [proxy]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gvA_core as G  # noqa: E402
import gvA_run as U  # noqa: E402


def boxes(D, R):
    out = {}
    for rng in G.RANGES:
        for ab in (False, True):
            s = G.sig_a(D, rng, line=None, absorb=ab)
            for ex in G.EXITS:
                t = G.trades(D, s, ex)
                for g in G.REG:
                    q = {}
                    for i, k in enumerate(("brake", "gas")):
                        x = G.keep(t, R[g, k])
                        for a in (True, False):
                            q[f"{k}, {'above' if a else 'below'} VWAP"] = U.boot(x[x["above"] == a].reset_index(drop=True), seed=2 * i + a)
                    q["above both minus below both"] = U.diff(q["brake, above VWAP"], q["gas, below VWAP"])
                    out[f"{g} | {rng} | absorption {'on' if ab else 'off'} | {ex}"] = {k: U.strip(v) for k, v in q.items()}
    return out


if __name__ == "__main__":
    mk = sys.argv[1]; px = len(sys.argv) > 2
    D = G.Day5(G.load(mk), mk)
    if px:
        import gvA_proxy as X
        R = X.regimes(D.days)
    else:
        R = G.regimes(D.days)
    b = U.clean(boxes(D, R))
    json.dump(b, open(G.SCR / f"boxes_{mk}{'_proxy' if px else ''}.json", "w"), indent=1)
    f = lambda q: f"{q['n']} {q.get('gross_pts') or 0:.1f}[{q.get('gross_lo') or 0:.1f},{q.get('gross_hi') or 0:.1f}]"  # noqa: E731
    for k, q in b.items():
        if "off" in k:
            x = q["above both minus below both"]
            print(k, *[f(v) for n, v in q.items() if "VWAP" in n], f"| bp {x['bp']:.1f}[{x['bp_lo']:.1f},{x['bp_hi']:.1f}]")
