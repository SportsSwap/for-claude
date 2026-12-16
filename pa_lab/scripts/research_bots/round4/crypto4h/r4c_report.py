"""R4-C reports: picks, detail of one version (per year, worst month, worst drop, losing streak, without the best 1%,
buys vs sells, $ per MNQ), baselines, and the summary JSON used for RESULTS.md / RANKING.md."""
import datetime as dt

import numpy as np
import pandas as pd

import r4c_run as R
import r4c_sig as S


def ymd(x):
    return dt.date.fromordinal(int(x))


def longest_losing(r):
    best = cur = 0
    for x in r:
        cur = cur + 1 if x <= 0 else 0
        best = max(best, cur)
    return best


def max_dd(x):
    eq = np.cumsum(x)
    return float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()) if len(x) else 0.0


def detail(insts, market, v, vol=None, touch=False):
    """One version -> dict of headline numbers + per-year table."""
    vol = (market == "crypto") if vol is None else vol
    res = R.run_version(insts, market, v["idea"], int(v["tf"]), float(v["stop"]), float(v["target"]), bool(v["exit"]),
                        vol, v["direction"], touch=touch)
    st = R.stats(res, market)
    k, c = R.cost_sets(market)["main"]
    days, pnl = R.portfolio(res, market, k, c)
    tt = R.trades_table(res, market, k, c)
    out = {"stats": st, "trades": int(len(tt))}
    yrs = np.array([ymd(d).year for d in days])
    mon = np.array([ymd(d).year * 100 + ymd(d).month for d in days])
    py = []
    for y in sorted(set(yrs)):
        m = yrs == y
        row = {"year": int(y), "sum_pct": float(pnl[m].sum()), "sharpe": R.sharpe(pnl[m], market),
               "trades": int(((tt.xday >= dt.date(y, 1, 1).toordinal()) & (tt.xday < dt.date(y + 1, 1, 1).toordinal())).sum())}
        py.append(row)
    msum = pd.Series(pnl).groupby(mon).sum()
    out.update(worst_month_pct=float(msum.min()), worst_month=str(int(msum.idxmin())), max_dd_pct=max_dd(pnl),
               longest_losing=longest_losing(tt.R.to_numpy()) if len(tt) else 0)
    if len(tt):
        n1 = max(1, int(round(len(tt) * 0.01)))
        scale = len(S.IDEAS) and (8 if market == "crypto" else 1)
        srt = np.sort(tt.pct.to_numpy())
        out["sum_pct_without_best1pct"] = float(srt[:-n1].sum() / scale)
        out["sum_pct"] = float(srt.sum() / scale)
        out["long_pct"] = float(tt.pct[tt.side > 0].sum() / scale)
        out["short_pct"] = float(tt.pct[tt.side < 0].sum() / scale)
        out["win"] = float((tt.R > 0).mean())
        out["avg_R"] = float(tt.R.mean())
        out["by_reason"] = {str(R.M.REASONS[int(r)]): int(n) for r, n in tt.reason.value_counts().items()}
    if market == "nq":
        it, tr = res[0]
        dp = it.book.daily_pts(tr, 1.12) * 2.0                 # $ per 1 MNQ
        ms = pd.Series(dp).groupby(mon).sum()
        out["usd_total"] = float(dp.sum())
        out["usd_per_year"] = {int(y): float(dp[yrs == y].sum()) for y in sorted(set(yrs))}
        for pn, s, e in R.periods("nq"):
            m = (days >= s) & (days < e)
            out[f"usd_{pn}_per_year"] = float(dp[m].sum() / max(m.sum(), 1) * 252)
        out["usd_worst_month"] = float(ms.min())
        out["usd_worst_drop"] = max_dd(dp)
        usd_tr = (tt.pts * 2.0).to_numpy()
        n1 = max(1, int(round(len(usd_tr) * 0.01))) if len(usd_tr) else 0
        out["usd_without_best1pct"] = float(np.sort(usd_tr)[:-n1].sum()) if len(usd_tr) else 0.0
        out["usd_buys"] = float(usd_tr[tt.side.to_numpy() > 0].sum()) if len(usd_tr) else 0.0
        out["usd_sells"] = float(usd_tr[tt.side.to_numpy() < 0].sum()) if len(usd_tr) else 0.0
    out["per_year"] = py
    out["_res"] = res
    return out


def pick(g, market):
    """Robust pick: crypto on TRAIN, NQ on p1, main cost, >= 30 trades in the pick window."""
    col, tcol = ("train_sh_main", "train_trades") if market == "crypto" else ("p1_sh_main", "p1_trades")
    return R.robust_pick(g, col, tcol)


def summarize(market, insts, g):
    """All six ideas on one market -> JSON-able summary (video, pick, baselines, beats-both flags)."""
    base, _ = R.baselines(market, insts)
    tcol = "test_sh_main" if market == "crypto" else "p23_sh_main"
    bh = base["buy and hold"]
    out = {"market": market, "baselines": {k: {kk: vv for kk, vv in v.items() if "_sh_" in kk or "_sum_" in kk}
                                           for k, v in base.items()}, "ideas": {}}
    gg = []
    for idea in S.IDEAS:
        d = g[g.idea == idea].reset_index(drop=True)
        d, ip = pick(d, market)
        gg.append(d)
        vrow = d[d.video].iloc[0]
        prow = d.loc[ip]
        valid = d[d.valid]
        info = {"name": S.NAMES[idea], "versions": int(len(valid)), "few_trades": bool(d["few_trades"].iloc[0]),
                "pos_train": int((valid.train_sh_main > 0).sum()), "pos_test": int((valid.test_sh_main > 0).sum()),
                "pos_p1": int((valid.p1_sh_main > 0).sum()), "pos_p23": int((valid.p23_sh_main > 0).sum())}
        for tag, row in (("video", vrow), ("pick", prow)):
            v = row.to_dict()
            det = detail(insts, market, v)
            touch = detail(insts, market, v, touch=True)["stats"] if float(v["target"]) > 0 else None
            mac = base[f"MACD(12,144,9) {int(v['tf'])}h {'ls' if v['direction'] == 'ls' else 'long'}"]
            det.pop("_res")
            info[tag] = {"version": v["name"], "robust": float(v.get("robust", np.nan)), **det,
                         "touch_test_sh": None if touch is None else touch["test_sh_main"],
                         "touch_all_sh": None if touch is None else touch["all_sh_main"],
                         "macd_name": f"MACD(12,144,9) {int(v['tf'])}h {v['direction']}",
                         "macd_test_sh": mac[tcol], "bh_test_sh": bh[tcol],
                         "beats_both": bool(det["stats"][tcol] > max(mac[tcol], bh[tcol]))}
            if market == "nq" and idea in (8, 11) and tag == "pick":
                info["pick_volume_filter_on"] = detail(insts, market, v, vol=True)["stats"]
                info["pick_volume_filter_on"] = {k: x for k, x in info["pick_volume_filter_on"].items() if "_sh_main" in k}
        out["ideas"][idea] = info
    return out, pd.concat(gg, ignore_index=True)
