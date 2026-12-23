"""R8-T1 stage 1: the old-years gate on Yahoo daily bars (COMMON_RULES "Gate survival"), ideas 1, 3, 4, 5
(idea 2 is not gateable). Gate years: ^NDX/^GSPC/^AXJO 1993-01-04 .. 2012-11-30, GC=F 2000-08-30 .. 2012-11-30.

    python -I scripts/research_bots/round8/t1/r8t1_gate.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8t1_core as co  # noqa: E402
import r8t1_grids as gr  # noqa: E402

rd = co.rd
G0, G1 = pd.Timestamp("1993-01-04"), pd.Timestamp("2012-11-30")
YSYM = {"NQ": "^NDX", "ES": "^GSPC", "GOLD": "GC=F", "ASX": "^AXJO"}
EXCLUDE_FLAT = True
IV = {"NQ": ("^VXN", "^VIX"), "ES": ("^VIX",), "GOLD": ("^GVZ",), "ASX": ("^AXVI",)}


def ydata(mk):
    d = rd.load_yahoo(YSYM[mk], end=G1)
    dates = pd.DatetimeIndex(d.date)
    iv = rd.iv_series(dates, IV[mk])
    F = rd.daily_features(d, "NQ", iv=iv, vix=iv)
    c = F["c"]
    F["sma100"] = rd.sma(c, 100)
    F["ret63"] = np.r_[np.full(63, np.nan), c[63:] / c[:-63] - 1]
    F["pdh"] = np.r_[np.nan, F["h"][:-1]]
    nxt = np.r_[(dates[1:] - dates[:-1]).days, 0]
    F["brk"] = nxt > 5
    win = ((d.date >= G0) & (d.date <= G1)).to_numpy()
    F["flat"] = (F["h"] == F["l"])
    yr = d.date.dt.year.to_numpy()
    share = pd.Series(F["flat"].astype(float)).groupby(yr).transform("mean").to_numpy()
    if EXCLUDE_FLAT:
        win = win & (share <= 0.20)                    # addendum 2026-12-23: years with > 20% high == low bars left out
    F["bad_years"] = sorted({int(y) for y, v in zip(yr, share) if v > 0.20 and G0.year <= y <= G1.year})
    return d, F, win


def daily_pct(n, t_out, net_pct):
    x = np.zeros(n)
    np.add.at(x, np.asarray(t_out, np.int64), net_pct)
    return x


def net_pct(px_in, px_out, size, pct):
    px_in, px_out, size = (np.asarray(v, float) for v in (px_in, px_out, size))
    return size * ((px_out - px_in) - pct * px_in) / px_in * 100 if len(px_in) else np.zeros(0)


def leg_series(d, F, win, tr, size, pct=0.0002):
    """trades [(t_in, t_out, px_in, px_out, ...)] -> daily % Series on the gate dates (entries inside win)."""
    size = np.asarray(size, float) if np.ndim(size) else np.full(len(tr), float(size))
    keep = [i for i, x in enumerate(tr) if win[x[0]]]
    if not keep:
        return pd.Series(np.zeros(win.sum()), index=d.date[win]), 0
    a = np.array([tr[i][:4] for i in keep], float)
    x = daily_pct(len(d), a[:, 1].astype(np.int64), net_pct(a[:, 2], a[:, 3], size[keep], pct))
    return pd.Series(x[win], index=d.date[win]), len(keep)


# ------------------------------------------------------------------ idea 1 (dip_book)
def dip_trades(F, k, X, mode):
    o, h, l, c, at, ib = F["o"], F["h"], F["l"], F["c"], F["atr14"], F["ibs"]
    s = ib < 0.25
    st = np.asarray(F["stretch"], bool)
    if mode == "A":
        s = s & st
    out, size = [], []
    for t in np.flatnonzero(s & np.isfinite(at)):
        j = t + 1
        if j >= len(c) or F["brk"][t]:
            continue
        L = c[t] - k * at[t]
        fill = o[j] if o[j] < L else (L if l[j] < L else np.nan)
        if not np.isfinite(fill):
            continue
        px = c[j]
        if X == "X2" and c[t] > fill and h[j] > c[t] and c[j] > c[t]:
            px = c[t]
        out.append((t, j, fill, px))
        size.append(2.0 if (mode == "C" and st[t]) else 1.0)
    return out, size


def gate_dip_book(D):
    rows = []
    for v in gr.dip_book_versions():
        legs = {}
        for mk in gr.BOOKS[v["book"]]:
            d, F, win = D[mk]
            tr, sz = dip_trades(F, v["k"], v["X"], v["mode"])
            legs[mk] = leg_series(d, F, win, tr, sz)
        row = {"version": v["name"]}
        for mk, (s, n) in legs.items():
            row[f"{mk}_trades"] = n; row[f"{mk}_sum"] = float(s.sum()); row[f"{mk}_sh"] = co.lc.sharpe(s.to_numpy())
        book = pd.concat([s for s, _ in legs.values()], axis=1).mean(axis=1)
        row["book_trades"] = sum(n for _, n in legs.values())
        row["book_sum"] = float(book.sum()); row["book_sh"] = co.lc.sharpe(book.to_numpy())
        rows.append(row)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ idea 3 (weekly_flush4)
def week_flush(d, F):
    """Per row: True at the last row of a calendar week whose weekly IBS < 0.25; also the week key."""
    dates = pd.DatetimeIndex(d.date)
    wk = (dates - pd.to_timedelta(dates.weekday, unit="D")).normalize()
    g = pd.DataFrame({"wk": wk, "h": F["h"], "l": F["l"], "c": F["c"]}).groupby("wk")
    H, L = g.h.transform("max").to_numpy(), g.l.transform("min").to_numpy()
    last = np.r_[wk[1:] != wk[:-1], True]
    with np.errstate(invalid="ignore", divide="ignore"):
        wibs = np.where(H > L, (F["c"] - L) / np.where(H > L, H - L, 1), 0.5)
    return last & (wibs < 0.25), wk


def flush_trades(d, F, sig, entry_px=None, entry_idx=None):
    ok = F["c"] > F["sma5"]
    tr = co.daily_swing(F["o"], F["h"], F["l"], F["c"], sig, ok, 10, np.full(len(d), np.nan), F["brk"])
    return tr


def gate_weekly_flush4(D):
    W = {}
    for mk in ("NQ", "ES", "GOLD", "ASX"):
        d, F, win = D[mk]
        fl, wk = week_flush(d, F)
        W[mk] = (fl, wk)
    # breadth per calendar week (all four counted)
    cnt = pd.concat([pd.Series(W[mk][0].astype(int), index=W[mk][1]).groupby(level=0).max() for mk in W],
                    axis=1).fillna(0).sum(axis=1)
    rows = []
    g0 = pd.Timestamp("2000-08-30")
    per_mk = {}
    for v in gr.weekly_flush4_versions():
        legs = {}
        mks = ["NQ", "ES", "ASX"] + (["GOLD"] if v["gold"] == "in" else [])
        for mk in mks:
            d, F, win = D[mk]
            fl, wk = W[mk]
            tr = flush_trades(d, F, fl)
            B = cnt.reindex(wk[[x[0] for x in tr]]).to_numpy() if tr else np.zeros(0)
            thr = {"Z0": 99, "Z3": 3, "Z2": 2}[v["Z"]]
            sz = np.where(B >= thr, 2.0, 1.0)
            w2 = win & (d.date >= g0).to_numpy()
            legs[mk] = leg_series(d, F, w2, tr, sz)
            if v["Z"] == "Z0" and v["relay"] == "off" and v["gold"] == "in":
                per_mk[mk] = {"all": leg_series(d, F, win, tr, 1.0), "trades": len(tr)}
        if v["relay"] == "on":
            dE, FE, _ = D["ES"]; fE, _ = W["ES"]
            dA, FA, winA = D["ASX"]
            fri = pd.DatetimeIndex(dE.date[fE])
            ia = np.searchsorted(pd.DatetimeIndex(dA.date), fri, "right")
            ia = ia[ia < len(dA)]
            sig = np.zeros(len(dA), bool); sig[ia] = True
            # entry at the Monday open: model as entry at the previous ASX close shifted to the open price
            okA = FA["c"] > FA["sma5"]
            tr = []
            free = -1
            for j in np.flatnonzero(sig):
                if j <= free:
                    continue
                u = j if okA[j] else co.swing_exit(okA, j, 9)
                tr.append((j, u, FA["o"][j], FA["c"][u])); free = u
            w2 = winA & (dA.date >= g0).to_numpy()
            legs["RELAY"] = leg_series(dA, FA, w2, tr, 1.0)
        row = {"version": v["name"]}
        for mk, (s, n) in legs.items():
            row[f"{mk}_trades"] = n; row[f"{mk}_sh"] = co.lc.sharpe(s.to_numpy()); row[f"{mk}_sum"] = float(s.sum())
        ser = {k_: s_ for k_, (s_, _) in legs.items() if k_ != "RELAY"}
        if "RELAY" in legs:
            ser["ASX"] = ser["ASX"] + legs["RELAY"][0]
        book = pd.concat(list(ser.values()), axis=1).mean(axis=1)
        row["book_trades"] = sum(n for _, n in legs.values())
        row["book_sh"] = co.lc.sharpe(book.to_numpy()); row["book_sum"] = float(book.sum())
        rows.append(row)
    pm = {mk: {"trades": v["all"][1], "sum": float(v["all"][0].sum()), "sh": co.lc.sharpe(v["all"][0].to_numpy())}
          for mk, v in per_mk.items()}
    return pd.DataFrame(rows), pm


# ------------------------------------------------------------------ idea 4 (gold_dip)
def gold_signals(F, FE_ret, FE_sig):
    return {"T0": np.ones(len(F["c"]), bool), "T1": F["c"] > F["sma100"], "T2": F["ret63"] > 0,
            "D1": F["ibs"] < 0.2, "D2": F["rsi2"] < 10,
            "MC": (FE_ret <= -1.5 * FE_sig) & (F["r"] < 0)}


def gate_gold_dip(D):
    d, F, win = D["GOLD"]
    dE, FE, _ = D["ES"]
    al = pd.DataFrame({"r": FE["r"], "s": FE["sig20"]}, index=pd.DatetimeIndex(dE.date)).reindex(pd.DatetimeIndex(d.date))
    er, es = al.r.to_numpy(), al.s.to_numpy()
    sg = gold_signals(F, er, es)
    ok = {"X1": F["c"] > F["pdh"], "X2": F["c"] > F["sma5"]}
    rows = []
    for v in gr.gold_dip_versions():
        stop = 2.5 * F["atr14"] if v["S"] == "S1" else np.full(len(d), np.nan)
        if v["src"] == "S1":
            sig = sg[v["T"]] & sg[v["D"]] & np.isfinite(F["atr14"])
            tr = co.daily_swing(F["o"], F["h"], F["l"], F["c"], sig, ok[v["X"]], 10, stop, F["brk"])
            sz = [2.0 if (v["Q"] == "Q2" and sg["MC"][x[0]]) else 1.0 for x in tr]
        else:
            if v["H"] == "H1":
                continue                                    # needs an overnight price: not gateable
            with np.errstate(invalid="ignore"):
                sig = (er <= -v["k"] * es)
                if v["C"] == "C1":
                    sig &= F["r"] > 0
                elif v["C"] == "C2":
                    sig &= F["r"] < 0
            sig &= np.isfinite(F["atr14"])
            tr = co.daily_swing(F["o"], F["h"], F["l"], F["c"], sig, np.zeros(len(d), bool),
                                int(v["H"][1:]), stop, F["brk"])
            sz = [1.0] * len(tr)
        s, n = leg_series(d, F, win, tr, sz)
        rows.append({"version": v["name"], "src": v["src"], "trades": n, "sum": float(s.sum()),
                     "sh": co.lc.sharpe(s.to_numpy())})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ idea 5 (asx_super)
def asx_windows(dates):
    dates = pd.DatetimeIndex(dates)
    n = len(dates)
    w1 = np.zeros(n, bool)
    for y in sorted(set(dates.year)):
        for m in (1, 4, 7, 10):
            i = np.searchsorted(dates, pd.Timestamp(y, m, 28), "left")
            if i < n and dates[i] < pd.Timestamp(y, m, 28) + pd.Timedelta(days=10):
                w1[i:i + 10] = True
    ym = dates.year * 12 + dates.month
    pos = pd.Series(np.ones(n)).groupby(ym).cumsum().to_numpy()
    cnt = pd.Series(np.ones(n)).groupby(ym).transform("size").to_numpy()
    w2 = (pos <= 3) | (pos > cnt - 2)
    return {"W1": w1, "W2": w2, "W3": w1 | w2}


def gate_asx_super(D):
    d, F, win = D["ASX"]
    W = asx_windows(d.date)
    ok = {"Epdh": F["c"] > F["pdh"], "Esma": F["c"] > F["sma5"]}
    rows = []
    for v in gr.asx_super_versions():
        stop = 2.5 * F["atr14"] if v["S"] == "S1" else np.full(len(d), np.nan)
        sig = (F["ibs"] < 0.2) & np.isfinite(F["atr14"])
        tr = co.daily_swing(F["o"], F["h"], F["l"], F["c"], sig, ok[v["E"]], 10, stop, F["brk"])
        sz = [2.0 if (v["Q"] == "Q2" and W[v["W"]][x[0]]) else 1.0 for x in tr]
        s, n = leg_series(d, F, win, tr, sz)
        rows.append({"version": v["name"], "trades": n, "sum": float(s.sum()), "sh": co.lc.sharpe(s.to_numpy())})
    return pd.DataFrame(rows)


def verdict(df, main, key_sum, key_list=None):
    m = df[df.version == main]
    mpos = bool(len(m)) and all(m[k].iloc[0] > 0 for k in (key_list or [key_sum]))
    npos = int((df[key_sum] > 0).sum())
    return {"main_positive": mpos, "versions": int(len(df)), "positive": npos,
            "survives": bool(mpos and npos >= len(df) / 2)}


def run():
    D = {mk: ydata(mk) for mk in YSYM}
    info = {mk: {"rows_in_gate": int(w.sum()), "first": str(d.date[w].iloc[0].date()),
                 "share_high_eq_low": float(F["flat"][w].mean()),
                 "stretch_days": int(np.nansum(np.asarray(F["stretch"], float)[w])),
                 "years_left_out": F["bad_years"]} for mk, (d, F, w) in D.items()}
    res = {"data": info}
    g1 = gate_dip_book(D)
    g1.to_csv(co.OUT / "dip_book" / "gate.csv", index=False)
    res["dip_book"] = verdict(g1, gr.MAIN["dip_book"], "book_sum",
                              ["NQ_sum", "ES_sum", "GOLD_sum", "ASX_sum"])
    g3, pm = gate_weekly_flush4(D)
    g3.to_csv(co.OUT / "weekly_flush4" / "gate.csv", index=False)
    res["weekly_flush4"] = verdict(g3, gr.MAIN["weekly_flush4"], "book_sum")
    res["weekly_flush4"]["per_market_1993_2012"] = pm
    g4 = gate_gold_dip(D)
    g4.to_csv(co.OUT / "gold_dip" / "gate.csv", index=False)
    res["gold_dip_S1"] = verdict(g4[g4.src == "S1"], gr.MAIN["gold_dip_S1"], "sum")
    res["gold_dip_H2"] = verdict(g4[(g4.src == "H2") & ~g4.version.str.contains("C=C2")], gr.MAIN["gold_dip_H2"], "sum")
    g5 = gate_asx_super(D)
    g5.to_csv(co.OUT / "asx_super" / "gate.csv", index=False)
    res["asx_super"] = verdict(g5, gr.MAIN["asx_super"], "sum")
    (co.OUT / "gate_verdicts.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))
    return res


if __name__ == "__main__":
    run()
