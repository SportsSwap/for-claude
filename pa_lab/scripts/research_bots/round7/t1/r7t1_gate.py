"""R7-T1 stage 1: the gate on Yahoo daily ^NDX / ^GSPC, entries 1993-01-04 .. 2012-11-30 (COMMON_RULES.md, each
idea's DECLARATION "Gate" section). Daily bars are the path (one bar = one day), conservative fills.

    python -I scripts/research_bots/round7/t1/r7t1_gate.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r7t1_data as rd  # noqa: E402
import r7t1_engine as en  # noqa: E402
import r7t1_ideas as ri  # noqa: E402

G0, G1 = pd.Timestamp("1993-01-04"), pd.Timestamp("2012-11-30")
GATED = ["weak_close_night", "dip_limit_day", "close_pressure_fade", "pre_holiday"]


def ydata(mk):
    d = rd.load_yahoo(rd.MARKET[mk]["yahoo"], end=G1)
    F = rd.daily_features(d.assign(), mk)
    n = len(d)
    P = {"po": d.open.to_numpy(float), "ph": d.high.to_numpy(float), "pl": d.low.to_numpy(float),
         "pc": d.close.to_numpy(float), "gap": np.zeros(n, bool)}
    yr = d.date.dt.year.to_numpy()
    stale = pd.Series(np.r_[False, d.open.to_numpy()[1:] == d.close.to_numpy()[:-1]]).groupby(yr).mean()
    bad_years = {int(y) for y, v in stale.items() if v > 0.20}
    win = ((d.date >= G0) & (d.date <= G1)).to_numpy()
    return d, F, P, win, bad_years, stale


def gate_requests(idea, p, d, F, win, bad_years):
    """Daily-bar version of the idea's order (None = not gateable)."""
    n = len(d)
    t = np.arange(n)
    ok = win & (t < n - 2)
    yr = d.date.dt.year.to_numpy()
    o, h, l, c = F["o"], F["h"], F["l"], F["c"]
    tab = ri.base_table(n)
    tab["a"] = t.copy(); tab["b"] = t.copy()
    openx = False
    if idea == "weak_close_night":
        if p["E"] != "E1":
            return None
        cp, c2, c3 = np.r_[np.nan, c[:-1]], np.r_[np.nan, np.nan, c[:-2]], np.r_[np.nan, np.nan, np.nan, c[:-3]]
        ib, r = F["ibs"], F["r"]
        big = r <= -F["sig20"]
        lc3 = (c < cp) & (cp < c2) & (c2 < c3)
        s = {"T1": ib < 0.1, "T2": ib < 0.2, "T3": (ib < 0.1) & big, "T4": (ib < 0.2) & big, "T5": lc3,
             "T6": (o < ri._prevmin(l, 4)) & (c > o), "T7": (lc3 | (ib < 0.2)) & F["tom"]}[p["T"]]
        if p["G"] == "G1":
            s = s & F["stretch"]
        tab["x"] = t + 1
        if p["X"] in ("X1", "X2", "X3", "X4"):
            tab["xo"][:] = True; openx = True
        elif p["X"] == "X5":
            tab["toff"] = 0.2 * F["atr10"]
        elif p["X"] == "X6":
            tab["toff"] = 0.4 * F["atr10"]
        elif p["X"] == "X7":
            tab["toff"] = 0.5 * F["atr14"]
        else:
            tab["tabs"] = (h + l) / 2
        if p["S"] == "S1":
            tab["sd"] = 2.5 * F["atr14"]
        sig = np.where(s, 1, 0)
    elif idea == "close_pressure_fade":
        if p["F"] != "off":
            return None
        r = F["r"]
        big = np.abs(r) >= p["z"] * F["sig20"]
        sig = np.where(big & (r < 0), 1, np.where(big & (r > 0), -1, 0))
        if p["sides"] == "long":
            sig = np.where(sig > 0, 1, 0)
        tab["x"] = t + 1; tab["xo"][:] = True; openx = True
        tab["sd"] = 1.5 * F["atr14"]
    elif idea == "pre_holiday":
        s = ri.holiday_events(d.date)
        if p["C"] == "C2":
            s = s & (F["ibs"] < 0.5)
        sig = np.where(s, 1, 0)
        if p["X"] == "X1":
            tab["x"] = t + 1; tab["xo"][:] = True; openx = True
        elif p["X"] == "X2":
            tab["x"] = t + 1
        else:
            tab["x"] = t + 2
        tab["sd"] = 2.0 * F["atr14"]
    else:
        raise KeyError(idea)
    if openx:
        ok = ok & ~np.isin(yr, list(bad_years))
    tab["valid"] = ok & np.isfinite(F["atr14"]) & np.isfinite(F["atr10"])
    return ri.to_requests(tab, np.where(tab["valid"], sig, 0))


def gate_dip_limit(p, d, F, win):
    """Idea 2 on daily bars: limit on the next bar, stop first, target only if high AND close are above it."""
    n = len(d)
    o, h, l, c, at, ib = F["o"], F["h"], F["l"], F["c"], F["atr14"], F["ibs"]
    s = {"L1": ib < 0.15, "L2": ib < 0.25, "L3": F["rsi2"] < 10,
         "H1": (ib > 0.85) & (c < F["sma200"]), "H2": (ib > 0.75) & (c < F["sma200"])}[p["T"]]
    if p["G"] == "G1":
        s = s & F["stretch"]
    sg = 1 if p["side"] == "long" else -1
    out = []
    for t in np.flatnonzero(s & win & np.isfinite(at)):
        if t + 1 >= n:
            continue
        j = t + 1
        L = c[t] - sg * p["k"] * at[t]
        L = np.floor(L * 4) / 4 if sg > 0 else np.ceil(L * 4) / 4
        if sg > 0:
            fill = o[j] if o[j] < L else (L if l[j] < L else np.nan)
        else:
            fill = o[j] if o[j] > L else (L if h[j] > L else np.nan)
        if not np.isfinite(fill):
            continue
        sd = {"S0": np.nan, "S1": 1.0 * at[t], "S2": 1.5 * at[t]}[p["S"]]
        tg = {"X1": np.nan, "X2": c[t], "X3": fill + sg * 0.5 * at[t], "X4": fill + sg * 1.0 * at[t]}[p["X"]]
        px = c[j]
        if np.isfinite(sd) and ((sg > 0 and l[j] <= fill - sd) or (sg < 0 and h[j] >= fill + sd)):
            px = fill - sg * sd
        elif np.isfinite(tg) and sg * (tg - fill) > 0 and ((sg > 0 and h[j] > tg and c[j] > tg) or
                                                            (sg < 0 and l[j] < tg and c[j] < tg)):
            px = tg
        out.append((t, j, fill, sg * (px - fill)))
    return pd.DataFrame(out, columns=["sig", "i_out", "px_in", "pts"])


def stats(d, tr_sig, tr_out, px_in, pts, mk):
    n = len(d)
    rows = {"trades": len(pts)}
    for lab, pct, ptc in (("0.02%", 0.0002, 0.0), ("0.005%", 0.00005, 0.0), ("pts", 0.0, rd.MARKET[mk]["pts"])):
        net = (pts - pct * px_in - ptc) / px_in * 100
        daily = np.zeros(n); np.add.at(daily, tr_out, net)
        w = ((d.date >= G0) & (d.date <= G1)).to_numpy()
        rows[f"sum_{lab}"] = float(net.sum()); rows[f"sh_{lab}"] = rd.lc.sharpe(daily[w])
    return rows


def run():
    res = []
    D = {mk: ydata(mk) for mk in ("NQ", "ES")}
    for idea in GATED:
        for p in ri.versions(idea):
            row = {"idea": idea, "version": p["name"]}
            okv = True
            for mk, (d, F, P, win, bad, _) in D.items():
                if idea == "dip_limit_day":
                    if p.get("W") == "W2":
                        okv = False; break
                    tr = gate_dip_limit(p, d, F, win)
                    st = stats(d, tr.sig.to_numpy(), tr.i_out.to_numpy(), tr.px_in.to_numpy(float),
                               tr.pts.to_numpy(float), mk)
                else:
                    R = gate_requests(idea, p, d, F, win, bad)
                    if R is None:
                        okv = False; break
                    tr = en.simulate(P, R)
                    st = stats(d, tr.sig.to_numpy(), tr.i_out.to_numpy(), tr.px_in.to_numpy(float),
                               tr.pts.to_numpy(float), mk)
                for k, v in st.items():
                    row[f"{mk}_{k}"] = v
            if okv:
                res.append(row)
    G = pd.DataFrame(res)
    G.to_csv(rd.OUT / "gate.csv", index=False)
    lines = ["# R7-T1 gate on Yahoo daily ^NDX / ^GSPC (entries 1993-01-04 .. 2012-11-30)", "",
             "Daily bars are the path; stops first whenever a day's range reaches them; morning exits = next 09:30 "
             "open; idea 2's W1 and W2 are the same on daily bars (W1 rows shown). % of price per trade, Sharpe from "
             "daily pnl on exit days. Survival (COMMON_RULES): MAIN version > 0 at 0.02% on ^NDX and ^GSPC, and >= half "
             "of the gateable versions > 0 at 0.02% on ^NDX.", ""]
    for mk, (_, _, _, _, bad, stale) in D.items():
        lines.append(f"- {rd.MARKET[mk]['yahoo']}: years left out of open-based versions (stale opens > 20%): "
                     f"{sorted(bad) if bad else 'none'}")
    lines.append("")
    verdict = {}
    for idea in GATED:
        g = G[G.idea == idea]
        main = ri.MAIN[idea]
        m = g[g.version == main]
        npos = int((g["NQ_sum_0.02%"] > 0).sum())
        mpos = bool(len(m) and m["NQ_sum_0.02%"].iloc[0] > 0 and m["ES_sum_0.02%"].iloc[0] > 0)
        surv = mpos and npos >= len(g) / 2
        verdict[idea] = surv
        lines += [f"## {idea}: {'SURVIVES' if surv else 'DIES'}", "",
                  f"Gateable versions {len(g)}; positive at 0.02% on ^NDX {npos}, on ^GSPC "
                  f"{int((g['ES_sum_0.02%'] > 0).sum())}. Main version `{main}`: "
                  + (", ".join(f"{c} {m[c].iloc[0]:.3f}" for c in ["NQ_trades", "NQ_sum_0.02%", "NQ_sh_0.02%",
                                                                     "ES_trades", "ES_sum_0.02%", "ES_sh_0.02%"])
                     if len(m) else "not gateable"), "",
                  "Top 6 on ^NDX by Sharpe at 0.02% (shown only; the pick is made on Dukascopy p1):", "",
                  rd.md(g.sort_values("NQ_sh_0.02%", ascending=False).head(6)[
                      ["version", "NQ_trades", "NQ_sum_0.02%", "NQ_sh_0.02%", "ES_trades", "ES_sum_0.02%",
                       "ES_sh_0.02%"]], 3), ""]
    (rd.OUT / "GATE.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:12])); print(verdict)
    return verdict


if __name__ == "__main__":
    run()
