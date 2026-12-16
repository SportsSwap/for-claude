"""R4-C runs (DECLARATION.md): data -> all versions -> picks -> baselines -> reports -> luck tests.

    cd pa_lab; [LAB_UNLOCK=final_test] .venv/bin/python -I scripts/research_bots/round4/crypto4h/r4c_run.py <cmd>

commands: nqbase | cbase | grid crypto|nq | report | luck | shuffle N SEED | rw
"""
import datetime as dt
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[3]
for p in (HERE, LAB, LAB / "scripts", LAB / "scripts" / "two_breaks" / "round2"):
    sys.path.insert(0, str(p))
import r4c_data as D  # noqa: E402
import r4c_sig as S   # noqa: E402
import r4c_sim as M   # noqa: E402
import lab_checks as lc  # noqa: E402

OUT = LAB / "results" / "research_bots" / "round4" / "crypto4h"
CACHE = Path(os.environ.get("R4C_CACHE", "/tmp/claude-0/s/721108676186/scratchpad/r4c"))
RAW = LAB / "vendor_cache" / "binance" / "raw"
CLEAN = LAB / "vendor_cache" / "binance" / "clean"
o_ = dt.date.toordinal
TRAIN_END = o_(dt.date(2023, 1, 1))          # train < this
LAST = o_(D.LAST_DAY) + 1                     # exclusive

# costs: (kind, main, low, stress); kind 0 = index points a round trip, 1 = % a round trip
COST = {"crypto": (1, 0.30, None, 0.40), "nq": (0, 1.12, None, None)}
NQ_PCT = (0.005, 0.02)
STOPS = {8: (1.0, 1.5, 2.0), 9: (1.5, 2.0, 3.0), 10: (1.0, 1.5, 2.0), 11: (2.0, 3.0, 4.0), 12: (1.5, 2.0, 3.0),
         13: (0.0, 2.0, 3.0)}
VIDEO_STOP = {8: 1.5, 9: 2.0, 10: 1.5, 11: 3.0, 12: 2.0, 13: 0.0}
TARGETS = (0.0, 2.0, 3.0)
EXITS = (True, False)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def periods(market):
    first = o_(dt.date(2012, 12, 1)) if market == "nq" else o_(dt.date(2017, 1, 1))
    p = [("train", first, TRAIN_END), ("test", TRAIN_END, LAST)]
    p += [(n, s, min(e, LAST)) for n, s, e in lc.lab_periods()]       # p3 ends 2025-12-31 (addendum 1)
    p += [("p23", o_(dt.date(2021, 10, 1)), LAST), ("all", first, LAST)]
    return p


# ------------------------------------------------------------------ data
def nqbase():
    f = CACHE / "nq_base.parquet"
    if f.exists():
        return pd.read_parquet(f)
    from lab.guard import unlock
    import cache_loader
    with unlock("final_test"):
        m = cache_loader.cached_minutes("USATECHIDXUSD")
    b = D.nq_base(m)
    CACHE.mkdir(parents=True, exist_ok=True)
    b.to_parquet(f)
    return b


def cbase(sym):
    f = CLEAN / f"{sym}_1h.parquet"
    if f.exists():
        return pd.read_parquet(f)
    b = D.crypto_base(D.load_coin(RAW, sym))
    CLEAN.mkdir(parents=True, exist_ok=True)
    b.to_parquet(f)
    return b


def instruments(market, base_override=None):
    """[(name, base frame)] for a market."""
    if base_override is not None:
        return base_override
    if market == "nq":
        return [("NQ", nqbase())]
    return [(s, cbase(s)) for s in D.COINS]


# ------------------------------------------------------------------ one version -> daily pnl and trades
class Inst:
    """One instrument: its base book and its 4h / 8h bars."""

    def __init__(self, name, base):
        self.name = name
        self.base = base
        self.book = M.Book(base)
        self.tf = {k: D.tf_bars(base, k) for k in (4, 8)}
        self.sig = {}

    def signals(self, idea, tf, vol_filter, direction):
        key = (idea, tf, vol_filter, direction)
        if key not in self.sig:
            bars = self.tf[tf]
            if idea == "macd":
                s = S.macd_baseline(bars, 144, long_short=(direction == "ls"))
            else:
                s = S.signals(idea, bars, vol_filter=vol_filter, hours=tf)
                if direction == "long":
                    s = dict(s, es=np.zeros_like(s["es"]))
            self.sig[key] = s
        return self.sig[key]


def thr(market, touch=False):
    if touch:
        return 0.0, 0.0
    return (0.25, 0.0) if market == "nq" else (0.0, 1e-4)


def run_version(insts, market, idea, tf, stop, target, exit_on, vol_filter=True, direction="ls", touch=False):
    """-> list of (inst, trades) ."""
    ta, tr_ = thr(market, touch)
    out = []
    for it in insts:
        s = it.signals(idea, tf, vol_filter, direction)
        out.append((it, it.book.run(it.tf[tf]["last_b"].to_numpy(), s, stop, target, exit_on, ta, tr_)))
    return out


def portfolio(res, market, cost_kind, cost):
    """Daily pnl on a common day grid (crypto: sum / 8 of coins; NQ: the one series) -> (days, pnl)."""
    if market == "nq":
        it, tr = res[0]
        return it.book.days, it.book.daily(tr, cost_kind, cost)
    allday = np.unique(np.concatenate([it.book.days for it, _ in res]))
    tot = np.zeros(len(allday))
    for it, tr in res:
        d = it.book.daily(tr, cost_kind, cost)
        tot[np.searchsorted(allday, it.book.days)] += d / len(D.COINS)
    return allday, tot


def trades_table(res, market, cost_kind, cost):
    rows = []
    for it, tr in res:
        if len(tr) == 0:
            continue
        r = M.trade_R(tr, cost_kind, cost)
        pct = M.trade_pct(tr, cost_kind, cost)
        days = it.book.days[it.book.dayidx[tr[:, 1].astype(int)]]
        rows.append(pd.DataFrame({"inst": it.name, "side": tr[:, 2], "entry": tr[:, 3], "exit": tr[:, 4],
                                  "risk": tr[:, 5], "reason": tr[:, 6].astype(int), "R": r, "pct": pct,
                                  "pts": tr[:, 2] * (tr[:, 4] - tr[:, 3]) - (cost if cost_kind == 0 else 0),
                                  "xday": days,
                                  "eday": it.book.days[it.book.dayidx[tr[:, 0].astype(int)]]}))
    if not rows:
        return pd.DataFrame(columns=["inst", "side", "R", "pct", "pts", "xday", "eday", "reason"])
    return pd.concat(rows, ignore_index=True).sort_values("xday", kind="stable").reset_index(drop=True)


def ann(market):
    return math.sqrt(365) if market == "crypto" else math.sqrt(252)


def sharpe(x, market):
    x = np.asarray(x, float)
    if len(x) < 2 or x.std(ddof=1) == 0:
        return 0.0
    return float(x.mean() / x.std(ddof=1) * ann(market))


def cost_sets(market):
    if market == "crypto":
        return {"main": (1, 0.30), "stress": (1, 0.40)}
    return {"main": (0, 1.12), "lo": (1, NQ_PCT[0]), "stress": (1, NQ_PCT[1])}


def stats(res, market):
    """Per period x cost: Sharpe, sum %, trades, win; plus long/short sums at main cost."""
    row = {}
    P = periods(market)
    for cname, (k, cst) in cost_sets(market).items():
        days, pnl = portfolio(res, market, k, cst)
        for pn, s, e in P:
            m = (days >= s) & (days < e)
            row[f"{pn}_sh_{cname}"] = sharpe(pnl[m], market)
            row[f"{pn}_sum_{cname}"] = float(pnl[m].sum())
        if cname == "main":
            tt = trades_table(res, market, k, cst)
            for pn, s, e in P:
                m = (tt.xday >= s) & (tt.xday < e) if len(tt) else np.zeros(0, bool)
                row[f"{pn}_trades"] = int(m.sum())
                row[f"{pn}_win"] = float((tt.R[m] > 0).mean()) if m.sum() else float("nan")
                row[f"{pn}_long_pct"] = float(tt.pct[m & (tt.side > 0)].sum()) / (len(D.COINS) if market == "crypto" else 1)
                row[f"{pn}_short_pct"] = float(tt.pct[m & (tt.side < 0)].sum()) / (len(D.COINS) if market == "crypto" else 1)
    return row


# ------------------------------------------------------------------ grid
def versions(idea, market):
    """All declared versions of an idea: dict rows (tf, stop, target, exit, direction, vol)."""
    tfs = (S.VIDEO_TF[idea], 12 - S.VIDEO_TF[idea])          # video first, then the other bar size
    dirs = ("ls", "long") if idea in S.LONG_SHORT else ("long",)
    rows = []
    for d in dirs:
        for ti, tf in enumerate(tfs):
            for si, st in enumerate(STOPS[idea]):
                for gi, tg in enumerate(TARGETS):
                    for ei, ex in enumerate(EXITS):
                        valid = not (not ex and tg == 0.0)
                        rows.append(dict(idea=idea, direction=d, tf=tf, stop=st, target=tg, exit=ex, valid=valid,
                                         i_dir=dirs.index(d), i_tf=ti, i_stop=si, i_tgt=gi, i_exit=ei,
                                         video=(d == dirs[0] and ti == 0 and st == VIDEO_STOP[idea] and tg == 0 and ex)))
    return rows


def vname(r):
    t = "none" if r["target"] == 0 else f"{r['target']:g}R"
    s = "none" if r["stop"] == 0 else f"{r['stop']:g}ATR"
    return f"{r['direction']}|{r['tf']}h|stop={s}|target={t}|exit={'video' if r['exit'] else 'off'}"


def run_grid(market, insts=None, vol_main=None, verbose=True):
    if insts is None:
        insts = [Inst(n, b) for n, b in instruments(market)]
    vol = (market == "crypto") if vol_main is None else vol_main
    rows = []
    for idea in S.IDEAS:
        t0 = time.time()
        for v in versions(idea, market):
            if not v["valid"]:
                rows.append(dict(v, name=vname(v)))
                continue
            res = run_version(insts, market, idea, v["tf"], v["stop"], v["target"], v["exit"], vol, v["direction"])
            rows.append(dict(v, name=vname(v), **stats(res, market)))
        if verbose:
            log(market, idea, f"{time.time() - t0:.0f}s")
    return pd.DataFrame(rows)


def robust_pick(g, col, min_trades_col, min_trades=30):
    """Own value averaged with +/-1 neighbours on every grid axis (empty cells skipped) -> index of the best."""
    g = g.copy()
    axes = ["i_dir", "i_tf", "i_stop", "i_tgt", "i_exit"]
    val = {tuple(r[a] for a in axes): r[col] for _, r in g.iterrows() if r["valid"]}
    rob = lc.robust(val)
    g["robust"] = [rob.get(tuple(r[a] for a in axes), np.nan) if r["valid"] else np.nan for _, r in g.iterrows()]
    ok = g["valid"] & (g[min_trades_col] >= min_trades)
    g["few_trades"] = ~ok.any()
    if not ok.any():                      # no version has 30 trades in the pick window: best robust, flagged
        ok = g["valid"]
    return g, g.loc[ok, "robust"].idxmax()


# ------------------------------------------------------------------ baselines
def bh_daily(insts, market):
    allday = np.unique(np.concatenate([it.book.days for it in insts]))
    tot = np.zeros(len(allday))
    for it in insts:
        dc = it.book.c[it.book.day_last_b]
        r = np.r_[0.0, dc[1:] / dc[:-1] - 1.0] * 100.0
        tot[np.searchsorted(allday, it.book.days)] += r / (len(D.COINS) if market == "crypto" else 1)
    return allday, tot


def bh_stats(insts, market):
    days, pnl = bh_daily(insts, market)
    row = {}
    for cname in cost_sets(market):
        for pn, s, e in periods(market):
            m = (days >= s) & (days < e)
            row[f"{pn}_sh_{cname}"] = sharpe(pnl[m], market)
            row[f"{pn}_sum_{cname}"] = float(pnl[m].sum())
    return row


def baselines(market, insts):
    out = {}
    for tf in (4, 8):
        for d in ("long", "ls"):
            res = run_version(insts, market, "macd", tf, 0.0, 0.0, True, True, d)
            out[f"MACD(12,144,9) {tf}h {d}"] = stats(res, market)
    # buy and hold: daily % return of each instrument (crypto: each coin a 1/8 sleeve from its listing)
    out["buy and hold"] = bh_stats(insts, market)
    res = None
    return out, res


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "nqbase":
        b = nqbase(); log("nq base", len(b), b.day.min(), b.day.max())
    elif cmd == "cbase":
        for s in D.COINS:
            b = cbase(s)
            log(s, len(b), dt.date.fromordinal(int(b.day.min())), dt.date.fromordinal(int(b.day.max())))
    elif cmd == "grid":
        mk = sys.argv[2]
        g = run_grid(mk)
        g.to_csv(OUT / f"grid_{mk}.csv", index=False)
        log("saved", len(g))
    elif cmd == "report":
        import r4c_report as RP
        mk = sys.argv[2]
        insts = [Inst(n, b) for n, b in instruments(mk)]
        g = pd.read_csv(OUT / f"grid_{mk}.csv")
        summ, g2 = RP.summarize(mk, insts, g)
        g2.to_csv(OUT / f"grid_{mk}.csv", index=False)
        (OUT / f"summary_{mk}.json").write_text(json.dumps(summ, indent=1, default=float))
        log("report saved")
