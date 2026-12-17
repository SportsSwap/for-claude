"""R5-C runner (DECLARATION.md): every declared version of ideas 4 (Donchian ensemble), 5 (BTC SMA filter + alts) and
6 (Turtles on BTC / ETH), at main / 2x / perp / perp-2x costs, with baselines. Writes
results/research_bots/round5/crypto/grid.csv, picks.json and daily returns (returns.npz) for the luck tests.

    .venv/bin/python -I scripts/research_bots/round5/crypto/r5c_run.py grid
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r5c_lib as L  # noqa: E402
import r5c_data as D  # noqa: E402

LAB = HERE.parents[3]
sys.path.insert(0, str(LAB / "scripts"))
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round5" / "crypto"
R_CLEAN = LAB / "vendor_cache" / "binance" / "clean"
START = pd.Timestamp("2018-09-01")     # addendum 1: common stats window (first portfolio month)
COST, COST2, PERP = 0.001, 0.002, 0.0005
SETS = {"fast": (5, 10, 20, 30, 60), "all": L.LOOKBACKS, "slow": (90, 150, 250, 360)}
SET_ORDER = ["fast", "all", "slow"]
BS = [5, 10, 20, 30]
THS = [0.0, 0.2]
EXITS = ["mid", "low"]
SMA_L = [20, 30, 50, 75, 100, 150, 200]
SMA_STOPS = [0.10, 0.15, 0.20, None]
T_STOPS = [1.0, 1.5, 2.0, 3.0, None]


# ------------------------------------------------------------------ stats
def stats(days, r, trades=None):
    d = pd.DatetimeIndex(days)
    m = d >= START
    d, r = d[m], np.asarray(r)[m]
    tr = d <= L.TRAIN_END
    te = ~tr
    p2 = (d >= "2021-10-01") & (d <= "2024-07-31")
    p3 = d >= "2024-08-01"
    s = pd.Series(r, d)
    yr = s.groupby(d.year).apply(lambda x: float(np.prod(1 + x) - 1))
    mo = s.groupby([d.year, d.month]).sum()
    out = {"sh_train": L.sharpe(r[tr]), "sh_test": L.sharpe(r[te]), "sh_p2": L.sharpe(r[p2]), "sh_p3": L.sharpe(r[p3]),
           "sh_full": L.sharpe(r), "cagr_full": L.cagr(r), "cagr_test": L.cagr(r[te]), "dd_full": L.max_dd(r),
           "dd_test": L.max_dd(r[te]), "ret_p2": float(np.prod(1 + r[p2]) - 1), "ret_p3": float(np.prod(1 + r[p3]) - 1),
           "usd_per_year_test": float(r[te].sum() * 10000 / 3), "worst_month_pct": float(mo.min() * 100),
           "losing_months_streak": int(_streak(mo.to_numpy() < 0))}
    for y, v in yr.items():
        out[f"y{y}"] = v
    k = max(1, int(round(0.01 * len(r))))
    keep = np.argsort(r)[:-k]
    out["sh_full_wo_top1pct_days"] = L.sharpe(r[np.sort(keep)])
    if trades is not None:
        tt = [t for t in trades if pd.Timestamp(days[t["xday"]]) >= START]
        rr = np.array([t["ret"] for t in tt])
        out["trades"] = len(rr)
        out["win_rate"] = float((rr > 0).mean()) if len(rr) else np.nan
        out["avg_trade_pct"] = float(rr.mean() * 100) if len(rr) else np.nan
        out["losing_trades_streak"] = int(_streak(rr < 0)) if len(rr) else 0
        if len(rr) >= 2:
            kk = max(1, int(round(0.01 * len(rr))))
            out["sum_trade_pct_wo_top1pct"] = float(np.sort(rr)[:-kk].sum() * 100)
            out["sum_trade_pct"] = float(rr.sum() * 100)
    return out


def _streak(b):
    best = cur = 0
    for x in b:
        cur = cur + 1 if x else 0
        best = max(best, cur)
    return best


# ------------------------------------------------------------------ setup
class Ctx:
    def __init__(self):
        P = D.load()
        self.P = P
        self.days = P["days"]
        self.names = P["names"]
        self.F = D.funding_matrix(P)
        self.me = D.month_end_mask(self.days)
        self.sel = {B: D.universe(P, B)[0] for B in BS}
        self.sel_alt = D.universe(P, 20, exclude=("BTCUSDT",))[0]
        cols = set(np.flatnonzero(self.sel[30].any(0))) | set(np.flatnonzero(self.sel_alt.any(0)))
        cols |= {self.names.index("BTCUSDT"), self.names.index("ETHUSDT")}
        self.cols = np.array(sorted(cols))
        self.cn = [self.names[j] for j in self.cols]
        self.C = P["c"][:, self.cols]
        self.R = np.r_[np.full((1, len(self.cols)), np.nan), self.C[1:] / self.C[:-1] - 1]
        self.Fc = self.F[:, self.cols]
        self.i_btc, self.i_eth = self.cn.index("BTCUSDT"), self.cn.index("ETHUSDT")
        self._combo = {}

    def S(self, B):
        return self.sel[B][:, self.cols]

    def combo(self, setname, exit_mode):
        key = (setname, exit_mode)
        if key not in self._combo:
            W = np.zeros_like(self.C); G = np.zeros(self.C.shape, bool)
            for j in range(self.C.shape[1]):
                c = self.C[:, j]
                ok = np.isfinite(c)
                if ok.sum() < 30:
                    continue
                a, b = np.flatnonzero(ok)[[0, -1]]
                cc = pd.Series(c[a:b + 1]).ffill().to_numpy()
                w, g = L.combo_weights(cc, SETS[setname], 0.25, 2.0, exit_mode)
                W[a:b + 1, j] = w; G[a:b + 1, j] = g
            self._combo[key] = (W, G)
        return self._combo[key]

    def coin(self, sym):
        j = self.names.index(sym)
        ok = np.isfinite(self.P["c"][:, j])
        return {k: self.P[k][:, j] for k in ("o", "h", "l", "c")}, ok, self.F[:, j]


def engine_costs(ctx, C, W, sel, B, thresh=0.0, sig=None, F=None):
    """Main, 2x, perp, perp-2x runs of the portfolio engine."""
    F = ctx.Fc if F is None else F
    out = {}
    for nm, cost, f in (("main", COST, None), ("x2", COST2, None), ("perp", PERP, F), ("perp_x2", 2 * PERP, 2 * F)):
        out[nm] = L.portfolio(C, W, sel, ctx.me, B, cost, thresh, sig, f)
    return out


def row_from(ctx, idea, version, runs, trades=None, extra=None):
    st = stats(ctx.days, runs["main"]["ret"], trades)
    for nm in ("x2", "perp", "perp_x2"):
        s2 = stats(ctx.days, runs[nm]["ret"])
        st[f"sh_test_{nm}"] = s2["sh_test"]; st[f"sh_full_{nm}"] = s2["sh_full"]; st[f"cagr_test_{nm}"] = s2["cagr_test"]
        st[f"sh_p2_{nm}"] = s2["sh_p2"]; st[f"sh_p3_{nm}"] = s2["sh_p3"]
    row = {"idea": idea, "version": version, **st}
    if extra:
        row.update(extra)
    return row


def gross_expo(res):
    V = np.cumprod(1 + res["ret"])
    return np.abs(res["hold"]).sum(1) / V


# ------------------------------------------------------------------ ideas
def idea4(ctx, rows, rets, weights):
    for B, sn, th, ex in itertools.product(BS, SET_ORDER, THS, EXITS):
        W, G = ctx.combo(sn, ex)
        runs = engine_costs(ctx, ctx.C, W, ctx.S(B), B, th, G)
        v = f"port B{B} {sn} th{int(th * 100)} {ex}"
        res = runs["main"]
        ge = gross_expo(res)
        m = ctx.days >= START
        nt = int((np.abs(np.diff(np.r_[np.zeros((1, res["hold"].shape[1])), res["hold"]], axis=0)) > 1e-12)[m].sum())
        rows.append(row_from(ctx, 4, v, runs, extra={
            "grid": (BS.index(B), SET_ORDER.index(sn), THS.index(th), EXITS.index(ex)), "family": "4port",
            "trades": nt, "days_above_1x_pct": float((ge[m] > 1.0).mean() * 100), "max_gross": float(ge[m].max()),
            "avg_gross": float(ge[m].mean()), "turnover_yr": float(res["turnover"][m].sum() / (m.sum() / 365))}))
        rets[v] = {k: runs[k]["ret"] for k in runs}
        weights[v] = res["hold"] / np.cumprod(1 + res["ret"])[:, None]
    for coin, ic in (("BTC", ctx.i_btc), ("ETH", ctx.i_eth)):
        sel = np.zeros_like(ctx.S(20)); sel[:, ic] = np.isfinite(ctx.C[:, ic])
        for sn, th, ex in itertools.product(SET_ORDER, THS, EXITS):
            W, G = ctx.combo(sn, ex)
            Wc = np.zeros_like(W); Wc[:, ic] = W[:, ic]
            runs = engine_costs(ctx, ctx.C, Wc, sel, 1, th, G)
            v = f"{coin} combo {sn} th{int(th * 100)} {ex}"
            ge = gross_expo(runs["main"]); m = ctx.days >= START
            rows.append(row_from(ctx, 4, v, runs, extra={
                "grid": (SET_ORDER.index(sn), THS.index(th), EXITS.index(ex)), "family": f"4{coin}",
                "days_above_1x_pct": float((ge[m] > 1.0).mean() * 100), "max_gross": float(ge[m].max())}))
            rets[v] = {k: runs[k]["ret"] for k in runs}
            weights[v] = runs["main"]["hold"] / np.cumprod(1 + runs["main"]["ret"])[:, None]


def idea5(ctx, rows, rets, weights):
    b, ok, f = ctx.coin("BTCUSDT")
    a = np.flatnonzero(ok)[0]
    for Ln, sp in itertools.product(SMA_L, SMA_STOPS):
        runs = {}
        trades = None
        for nm, cost, ff in (("main", COST, None), ("x2", COST2, None), ("perp", PERP, f), ("perp_x2", 2 * PERP, 2 * f)):
            r = np.zeros(len(ctx.days))
            rr, held, tr = L.sma_stop_sim(b["o"][a:], b["h"][a:], b["l"][a:], b["c"][a:], Ln, sp, cost,
                                         None if ff is None else ff[a:])
            r[a:] = rr
            runs[nm] = {"ret": r}
            if nm == "main":
                trades = [{**t, "eday": t["eday"] + a, "xday": t["xday"] + a} for t in tr]
                hw = np.zeros(len(ctx.days)); hw[a:] = held
        v = f"BTC SMA{Ln} stop{'none' if sp is None else int(sp * 100)}"
        rows.append(row_from(ctx, 5, v, runs, trades, extra={"grid": (SMA_L.index(Ln), SMA_STOPS.index(sp)),
                                                              "family": "5btc"}))
        rets[v] = {k: runs[k]["ret"] for k in runs}
        w = np.zeros_like(ctx.C); w[:, ctx.i_btc] = hw
        weights[v] = w
        rets[v]["_trades"] = trades
    # alt basket filtered by BTC > SMA
    sel = ctx.sel_alt[:, ctx.cols]
    cb = ctx.C[:, ctx.i_btc]
    for Ln, mode in itertools.product(SMA_L, ["btc", "both"]):
        btc_on = L.sma_weights(pd.Series(cb).ffill().to_numpy(), Ln)
        W = np.repeat(btc_on[:, None], ctx.C.shape[1], axis=1)
        if mode == "both":
            own = np.zeros_like(W)
            for j in range(ctx.C.shape[1]):
                cj = ctx.C[:, j]; okj = np.isfinite(cj)
                if okj.sum() > Ln:
                    a0, b0 = np.flatnonzero(okj)[[0, -1]]
                    own[a0:b0 + 1, j] = L.sma_weights(pd.Series(cj[a0:b0 + 1]).ffill().to_numpy(), Ln)
            W = W * own
        G = np.r_[np.ones((1, W.shape[1]), bool), np.diff(W, axis=0) != 0]
        runs = engine_costs(ctx, ctx.C, W, sel, 20, 0.0, G)
        v = f"ALT20 SMA{Ln} {mode}"
        rows.append(row_from(ctx, 5, v, runs, extra={"grid": (SMA_L.index(Ln), ["btc", "both"].index(mode)),
                                                      "family": "5alt"}))
        rets[v] = {k: runs[k]["ret"] for k in runs}
        weights[v] = runs["main"]["hold"] / np.cumprod(1 + runs["main"]["ret"])[:, None]


_HOURLY = {}


def hourly_sub(ctx, sym, a):
    """Round 4's Binance 1h bars (vendor_cache/binance/clean, cut at 2025-12-31) as Turtle sub-bars (addendum 2)."""
    key = (sym, a)
    if key not in _HOURLY:
        hb = pd.read_parquet(R_CLEAN / f"{sym}_1h.parquet")
        d0 = ctx.days[a].toordinal()
        hb = hb[(hb.day >= d0) & (hb.day <= L.LAST_DAY.toordinal())].sort_values("t")
        _HOURLY[key] = (hb.o.to_numpy(float), hb.h.to_numpy(float), hb.l.to_numpy(float), hb.c.to_numpy(float),
                        (hb.day.to_numpy(np.int64) - d0))
    return _HOURLY[key]


def turtle_runs(ctx, sym, sysn, stop, pyr, skip, side=1):
    b, ok, f = ctx.coin(sym)
    a = np.flatnonzero(ok)[0]
    sub = hourly_sub(ctx, sym, a)
    ent, ex = (20, 10) if sysn == "S1" else (55, 20)
    out = {}
    for nm, cost, ff, cap in (("main", COST, None, 1.0), ("x2", COST2, None, 1.0), ("perp", PERP, f, None),
                              ("perp_x2", 2 * PERP, 2 * f, None)):
        if side == -1 and nm in ("main", "x2"):
            continue
        res = L.turtle_sim(b["o"][a:], b["h"][a:], b["l"][a:], b["c"][a:], ent, ex, stop, pyr, skip, cost, cap,
                           None if ff is None else ff[a:], side=side, sub=sub)
        r = np.zeros(len(ctx.days)); r[a:] = res["ret"]
        e = np.zeros(len(ctx.days)); e[a:] = res["expo"]
        tr = [{**t, "eday": t["eday"] + a, "xday": t["xday"] + a} for t in res["trades"]]
        out[nm] = {"ret": r, "expo": e, "trades": tr}
    return out


def idea6(ctx, rows, rets, weights):
    combos = [("S1", st, py, sk) for st in T_STOPS for py in (4, 1) for sk in (True, False)] + \
             [("S2", st, py, False) for st in T_STOPS for py in (4, 1)]
    for sysn, st, py, sk in combos:
        per = {s: turtle_runs(ctx, s, sysn, st, py, sk) for s in ("BTCUSDT", "ETHUSDT")}
        v0 = f"{sysn} stop{'none' if st is None else st}N units{py} skip{'on' if sk else 'off'}"
        g = (["S1", "S2"].index(sysn), T_STOPS.index(st), [4, 1].index(py), int(sk))
        both = {nm: {"ret": 0.5 * (per["BTCUSDT"][nm]["ret"] + per["ETHUSDT"][nm]["ret"])} for nm in per["BTCUSDT"]}
        trades = sorted(per["BTCUSDT"]["main"]["trades"] + per["ETHUSDT"]["main"]["trades"], key=lambda t: t["xday"])
        rows.append(row_from(ctx, 6, "BTC+ETH " + v0, both, trades, extra={"grid": g, "family": "6both"}))
        rets["BTC+ETH " + v0] = {k: both[k]["ret"] for k in both}
        rets["BTC+ETH " + v0]["_trades"] = trades
        w = np.zeros_like(ctx.C)
        w[:, ctx.i_btc] = 0.5 * per["BTCUSDT"]["main"]["expo"]; w[:, ctx.i_eth] = 0.5 * per["ETHUSDT"]["main"]["expo"]
        weights["BTC+ETH " + v0] = w
        for s, nmc in (("BTCUSDT", "BTC"), ("ETHUSDT", "ETH")):
            runs = per[s]
            rows.append(row_from(ctx, 6, f"{nmc} {v0}", runs, runs["main"]["trades"],
                                 extra={"grid": g, "family": f"6{nmc}"}))
            rets[f"{nmc} {v0}"] = {k: runs[k]["ret"] for k in runs}


def turtle_ls(ctx, rows, rets, version_specs):
    """Long/short on perps for the given (sysn, stop, pyr, skip) specs: long side + short side, BTC+ETH 50/50."""
    for sysn, st, py, sk in version_specs:
        rr = {}
        for nm in ("perp", "perp_x2"):
            tot = 0
            for s in ("BTCUSDT", "ETHUSDT"):
                lo = turtle_runs(ctx, s, sysn, st, py, sk, 1)[nm]["ret"]
                sh = turtle_runs(ctx, s, sysn, st, py, sk, -1)[nm]["ret"]
                tot = tot + 0.5 * (lo + sh)
            rr[nm] = tot
        v = f"BTC+ETH LS-perp {sysn} stop{'none' if st is None else st}N units{py} skip{'on' if sk else 'off'}"
        st_ = stats(ctx.days, rr["perp"])
        st2 = stats(ctx.days, rr["perp_x2"])
        rows.append({"idea": 6, "version": v, "family": "6ls", **st_, "sh_test_perp_x2": st2["sh_test"]})
        rets[v] = {"perp": rr["perp"], "perp_x2": rr["perp_x2"]}


def baselines(ctx, rows, rets):
    ic = ctx.i_btc
    for coin, j in (("BTC", ctx.i_btc), ("ETH", ctx.i_eth)):
        sel = np.zeros_like(ctx.S(20)); sel[:, j] = np.isfinite(ctx.C[:, j])
        W = np.ones_like(ctx.C)
        runs = engine_costs(ctx, ctx.C, W, sel, 1)
        rows.append(row_from(ctx, 0, f"buy-and-hold {coin}", runs, extra={"family": "base"}))
        rets[f"buy-and-hold {coin}"] = {k: runs[k]["ret"] for k in runs}
    both = {k: 0.5 * (rets["buy-and-hold BTC"][k] + rets["buy-and-hold ETH"][k]) for k in rets["buy-and-hold BTC"]}
    rows.append(row_from(ctx, 0, "buy-and-hold 50/50 BTC+ETH", {k: {"ret": v} for k, v in both.items()},
                         extra={"family": "base"}))
    rets["buy-and-hold 50/50 BTC+ETH"] = both
    for nm, sel, B in (("equal-weight top-20 basket", ctx.S(20), 20),
                       ("equal-weight top-20 alt basket (no BTC)", ctx.sel_alt[:, ctx.cols], 20)):
        runs = engine_costs(ctx, ctx.C, np.ones_like(ctx.C), sel, B)
        rows.append(row_from(ctx, 0, nm, runs, extra={"family": "base"}))
        rets[nm] = {k: runs[k]["ret"] for k in runs}


# ------------------------------------------------------------------ picks
def pick(df, family):
    d = df[df.family == family]
    sh = {tuple(g): s for g, s in zip(d.grid, d.sh_train)}
    rb = lc.robust(sh)
    best = max(rb, key=rb.get)
    v = d[[tuple(g) == best for g in d.grid]].iloc[0].version
    return v, rb[best]


MAINS = {"4port": "port B20 all th20 mid", "4BTC": "BTC combo all th20 mid", "4ETH": "ETH combo all th20 mid",
         "5btc": "BTC SMA50 stopnone", "5alt": "ALT20 SMA50 btc",
         "6both": None, "6BTC": None, "6ETH": None}


def cmd_grid():
    ctx = Ctx()
    rows, rets, weights = [], {}, {}
    baselines(ctx, rows, rets)
    idea4(ctx, rows, rets, weights); print("idea4 done", flush=True)
    idea5(ctx, rows, rets, weights); print("idea5 done", flush=True)
    idea6(ctx, rows, rets, weights); print("idea6 done", flush=True)
    df = pd.DataFrame(rows)
    picks = {}
    for fam in ["4port", "4BTC", "4ETH", "5btc", "5alt", "6both"]:
        v, sc = pick(df, fam)
        picks[fam] = {"pick": v, "robust_train": sc, "main": MAINS[fam]}
    picks["6both"]["main"] = ["BTC+ETH S1 stop2.0N units4 skipon", "BTC+ETH S2 stop2.0N units4 skipoff"]
    pk = picks["6both"]["pick"].replace("BTC+ETH ", "").split()
    spec = lambda s, st, u, sk: (s, None if st == "stopnoneN" else float(st[4:-1]), int(u[5:]), sk == "skipon")
    ls_specs = {("S1", 2.0, 4, True), ("S2", 2.0, 4, False), spec(*pk)}
    turtle_ls(ctx, rows, rets, sorted(ls_specs, key=str))
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "grid.csv", index=False)
    (OUT / "picks.json").write_text(json.dumps(picks, indent=1))
    np.savez_compressed(OUT / "returns.npz", days=ctx.days.values.astype("datetime64[D]").astype(np.int64),
                        **{f"{v}||{k}": np.asarray(x) for v, d in rets.items() for k, x in d.items() if k != "_trades"})
    tr = {v: d["_trades"] for v, d in rets.items() if "_trades" in d}
    (OUT / "trades.json").write_text(json.dumps(tr, default=float))
    print(json.dumps(picks, indent=1))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "grid":
    cmd_grid()
