"""Round 5: indicator strategies with stops and targets (see DECLARATION_R5.md)."""
import sys, json, time
from pathlib import Path
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
OUT = Path(__file__).resolve().parents[2] / "results" / "strategy_search"
sys.path.insert(0, str(HERE))
import engine as E      # noqa: E402
import run_search as R  # noqa: E402
import ind as I         # noqa: E402

# ------------------------------------------------------------------ raw signals (buy, sell) per indicator
def s_macd(d, cfg, zone):
    f, s, g = {"12/26/9": (12, 26, 9), "8/21/5": (8, 21, 5)}[cfg]
    m = I.ema(d.c, f) - I.ema(d.c, s); sg = I.ema(m, g)
    L, S = I.cross_up(m, sg), I.cross_dn(m, sg)
    if zone == "zero":
        L &= m < 0; S &= m > 0
    return L, S


def s_super(d, mult):
    dr = I.supertrend_dir(d.h, d.l, d.c, I.atr(d.h, d.l, d.c, 10), mult)
    return I.cross_up(dr, np.zeros(len(dr))), I.cross_dn(dr, np.zeros(len(dr)))


def s_stoch(d, lvl):
    k = 100 * (d.c - I.ll(d.l, 14)) / (I.hh(d.h, 14) - I.ll(d.l, 14))
    k = I.sma(k, 3); dd = I.sma(k, 3)
    with np.errstate(invalid="ignore"):
        return I.cross_up(k, dd) & (k < lvl), I.cross_dn(k, dd) & (k > 100 - lvl)


def s_dmi(d, adxmin):
    up = np.r_[0, np.diff(d.h)]; dn = np.r_[0, -np.diff(d.l)]
    pdm = np.where((up > dn) & (up > 0), up, 0.0); ndm = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = I.rma(I.true_range(d.h, d.l, d.c), 14)
    pdi = 100 * I.rma(pdm, 14) / tr; ndi = 100 * I.rma(ndm, 14) / tr
    with np.errstate(invalid="ignore", divide="ignore"):
        dx = 100 * np.abs(pdi - ndi) / (pdi + ndi)
    adx = I.rma(np.nan_to_num(dx), 14)
    return I.cross_up(pdi, ndi) & (adx > adxmin), I.cross_dn(pdi, ndi) & (adx > adxmin)


def s_squeeze(d, kc):
    m = I.sma(d.c, 20); sd = pd.Series(d.c).rolling(20).std(ddof=0).to_numpy()
    e = I.ema(d.c, 20); a = I.atr(d.h, d.l, d.c, 20)
    with np.errstate(invalid="ignore"):
        on = (m + 2 * sd < e + kc * a) & (m - 2 * sd > e - kc * a)
    fire = np.r_[False, on[:-1] & ~on[1:]]
    mom = d.c - ((I.hh(d.h, 20) + I.ll(d.l, 20)) / 2 + m) / 2
    with np.errstate(invalid="ignore"):
        return fire & (mom > 0), fire & (mom < 0)


def s_psar(d, cfg):
    a0, am = {"0.02/0.2": (0.02, 0.2), "0.01/0.1": (0.01, 0.1)}[cfg]
    dr = I.psar_dir(d.h, d.l, a0, am)
    return I.cross_up(dr, np.zeros(len(dr))), I.cross_dn(dr, np.zeros(len(dr)))


def s_ha(d, nprev):
    c4 = (d.o + d.h + d.l + d.c) / 4; ho = I.ha_open(d.o, c4)
    g = c4 > ho; r = c4 < ho
    L = g.copy(); S = r.copy()
    for j in range(1, nprev + 1):
        L &= np.r_[np.zeros(j, bool), r[:-j]]; S &= np.r_[np.zeros(j, bool), g[:-j]]
    return L, S


def s_ichi(d, cloud):
    tk = (I.hh(d.h, 9) + I.ll(d.l, 9)) / 2; kj = (I.hh(d.h, 26) + I.ll(d.l, 26)) / 2
    sa = np.r_[np.full(26, np.nan), ((tk + kj) / 2)[:-26]]
    sb = np.r_[np.full(26, np.nan), ((I.hh(d.h, 52) + I.ll(d.l, 52)) / 2)[:-26]]
    L, S = I.cross_up(tk, kj), I.cross_dn(tk, kj)
    if cloud == "on":
        with np.errstate(invalid="ignore"):
            L &= d.c > np.fmax(sa, sb); S &= d.c < np.fmin(sa, sb)
    return L, S


def s_cci(d, kind):
    tp = (d.h + d.l + d.c) / 3
    with np.errstate(invalid="ignore", divide="ignore"):
        cci = (tp - I.sma(tp, 20)) / (0.015 * I.mean_dev(tp, 20))
    lv = -100.0 if kind == "reversal" else 100.0
    return I.cross_up(cci, np.full(len(tp), lv)), I.cross_dn(cci, np.full(len(tp), -lv))


def s_kelt(d, mult):
    e = I.ema(d.c, 20); a = I.atr(d.h, d.l, d.c, 20)
    return I.cross_up(d.c, e + mult * a), I.cross_dn(d.c, e - mult * a)


def s_hull(d, n):
    hm = I.wma(2 * I.wma(d.c, n // 2) - I.wma(d.c, n), int(np.sqrt(n)))
    sl = np.r_[0, np.diff(hm)]
    return I.cross_up(sl, np.zeros(len(sl))), I.cross_dn(sl, np.zeros(len(sl)))


def s_willr(d, lvl):
    w = -100 * (I.hh(d.h, 14) - d.c) / (I.hh(d.h, 14) - I.ll(d.l, 14))
    return I.cross_up(w, np.full(len(w), lvl)), I.cross_dn(w, np.full(len(w), -100 - lvl))


IND = {
    "I1_macd": (s_macd, {"cfg": ["12/26/9", "8/21/5"], "zone": ["any", "zero"]}),
    "I2_supertrend": (s_super, {"mult": [2.0, 3.0, 4.0]}),
    "I3_stoch": (s_stoch, {"lvl": [20, 30]}),
    "I4_dmi": (s_dmi, {"adxmin": [20, 25]}),
    "I5_squeeze": (s_squeeze, {"kc": [1.5, 2.0]}),
    "I6_psar": (s_psar, {"cfg": ["0.02/0.2", "0.01/0.1"]}),
    "I7_heikin": (s_ha, {"nprev": [1, 2]}),
    "I8_ichimoku": (s_ichi, {"cloud": ["off", "on"]}),
    "I9_cci": (s_cci, {"kind": ["reversal", "breakout"]}),
    "I10_keltner": (s_kelt, {"mult": [1.5, 2.0, 2.5]}),
    "I11_hull": (s_hull, {"n": [20, 55]}),
    "I12_willr": (s_willr, {"lvl": [-80, -90]}),
}
SHARED = {"filt": ["none", "ema200"], "dir": ["long", "both"], "stop": [1.0, 1.5, 2.0, 3.0], "tgt": [1.0, 1.5, 2.0, 3.0, "signal"]}
DAY = [("stock", "5m"), ("stock", "15m")]
SWING = [("fut", "1h"), ("fut", "4h"), ("fut", "1D"), ("stock", "1h"), ("stock", "1D")]


def make_family(name):
    sigfn, own = IND[name]

    def fam(d, **prm):
        ownp = {k: prm[k] for k in own}
        key = (name, json.dumps(ownp))
        cache = d.__dict__.setdefault("_sig", {})
        if key not in cache:
            L, S = sigfn(d, **ownp)
            cache[key] = (np.asarray(L, bool), np.asarray(S, bool))
        if "_atr14" not in d.__dict__:
            d._atr14 = I.atr(d.h, d.l, d.c, 14); d._e200 = I.ema(d.c, 200)
            d._warm = np.arange(len(d.c)) >= 200
        L, S = cache[key]
        L = L & d._warm; S = S & d._warm
        if prm["filt"] == "ema200":
            L = L & (d.c > d._e200); S = S & (d.c < d._e200)
        if prm["dir"] == "long":
            S = np.zeros(len(L), bool)
        intraday = d.tf in ("5m", "15m")
        flat_k = 380 if d.tf == "5m" else 10_000
        sig_exit = prm["tgt"] == "signal"
        tr = 0.0 if sig_exit else float(prm["tgt"])
        return I.sim(d.o, d.h, d.l, d.c, d._atr14, L, S, d.k, d.lastofday, intraday, 0, 270, flat_k,
                     float(prm["stop"]), tr, sig_exit, 100)
    return fam


for nm, (fn, own) in IND.items():
    E.FAMILIES[nm] = (make_family(nm), {**own, **SHARED})
    E.WHERE[nm] = DAY + SWING


def is_day(tf):
    return tf in ("5m", "15m")


def perm_task(args):
    fam, market, kind, tf, real = args
    d = R.make(market, kind, tf)
    rng = np.random.default_rng(R.SEED)
    d1 = d.slice_p1()
    ge = 0
    for _ in range(R.NPERM):
        s = R.permute(d1, is_day(tf), rng)
        s.__dict__.pop("_sig", None); s.__dict__.pop("_atr14", None)
        if R.best_robust(s, fam) >= real:
            ge += 1
    return (ge + 1) / (R.NPERM + 1)


def chart_task(args):
    market, kind, tf = args
    d = R.make(market, kind, tf)
    b = R.bh(d)
    rows = []
    for fam in IND:
        rows += R.rows_for(d, fam, market, {"bh_p1": b[0], "bh_p2": b[1], "bh_p3": b[2]})
    return rows


def main():
    t0 = time.time()
    tasks = [(m, k, t) for m in ("NQ", "ES") for k, t in DAY + SWING]
    rows = []
    with Pool(4) as pool:
        for r in pool.imap_unordered(chart_task, tasks):
            rows += r
            print(f"{time.time()-t0:6.0f}s", r[0]["market"], r[0]["kind"], r[0]["tf"], flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "all_versions_r5.csv", index=False)
    lo = df[df.cost == E.COSTS[0]]
    picks = lo.sort_values("robust_p1").groupby(["family", "market", "kind", "tf"]).tail(1).copy()
    picks["holds"] = (picks.p2_sum > 0) & (picks.p3_sum > 0) & (picks.p2_sharpe >= 0.5) & (picks.p3_sharpe >= 0.5)
    picks["long_only"] = picks.params.str.contains('"dir": "long"')
    picks["beats_bh"] = ~picks.long_only | ((picks.p2_sharpe > picks.bh_p2) & (picks.p3_sharpe > picks.bh_p3))
    picks["perm_p"] = np.nan
    todo = picks[picks.holds & picks.beats_bh]
    print(len(picks), "picks;", int(picks.holds.sum()), "hold;", len(todo), "hold and beat B&H", flush=True)
    if len(todo):
        with Pool(4) as pool:
            ps = pool.map(perm_task, [(r.family, r.market, r.kind, r.tf, r.robust_p1) for _, r in todo.iterrows()])
        picks.loc[todo.index, "perm_p"] = ps
    picks.to_csv(OUT / "picks_r5.csv", index=False)
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
