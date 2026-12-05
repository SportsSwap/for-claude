"""Strategy search round 2 (see DECLARATION_R2.md). Run from pa_lab with LAB_UNLOCK=final_test."""
import sys, time, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
HERE = Path(__file__).resolve().parent
OUT = Path(__file__).resolve().parents[2] / "results" / "strategy_search"
sys.path.insert(0, str(HERE))
import engine as E      # noqa: E402
import run_search as R  # noqa: E402


def g_dip(d, T, p, x, e):
    sT, sE = E.sma(d.c, T), E.sma(d.c, e)
    r = E.rsi(d.c, p)
    with np.errstate(invalid="ignore"):
        le = (d.c > sT) & (r < x)
        lx = d.c > sE
    le[np.isnan(sT)] = False
    z = np.zeros(len(d.c), bool)
    return E.state_enter_exit(len(d.c), le, lx, z, z), E.nanx(len(d.c))


@njit(cache=True)
def _streak(c, s200, D, filt, H):
    n = len(c); pos = np.zeros(n); p = 0.0; held = 0; st = 0
    for t in range(1, n):
        st = st + 1 if c[t] < c[t - 1] else 0
        if p == 1.0:
            held += 1
            if held >= H or c[t] > c[t - 1]:
                p = 0.0
        if p == 0.0 and st >= D and (not filt or (not np.isnan(s200[t]) and c[t] > s200[t])):
            p = 1.0; held = 0
        pos[t] = p
    return pos


def g_streak(d, D, filt, H):
    return _streak(d.c, E.sma(d.c, 200), D, filt == "on", H), E.nanx(len(d.c))


@njit(cache=True)
def _night(c, k, day, wd, exit_start, cond, monthu):
    n = len(c); pos = np.zeros(n); p = 0.0; last16 = np.nan; eday = -1
    for t in range(n):
        if p == 1.0 and day[t] != eday and k[t] >= exit_start and k[t] < 1305:
            p = 0.0
        if k[t] == 1305:
            ok = True
            if cond == 1:
                ok = not np.isnan(last16) and c[t] < last16
            elif cond == 2:
                ok = not np.isnan(last16) and c[t] > last16
            if monthu and wd[t] == 4:
                ok = False
            if p == 0.0 and ok:
                p = 1.0; eday = day[t]
            last16 = c[t]
        pos[t] = p
    return pos


def g_night(d, exit, cond, days):
    exit_start = {"03:00": 525, "08:00": 825, "09:30": 915}[exit]
    wd = np.array([dt.date.fromordinal(int(x)).weekday() for x in d.day], dtype=np.int64)
    c = {"every": 0, "after_down": 1, "after_up": 2}[cond]
    return _night(d.c, d.k, d.day, wd, exit_start, c, days == "Mon-Thu"), E.nanx(len(d.c))


def g_trend(d, N, mom):
    s = E.sma(d.c, N)
    with np.errstate(invalid="ignore"):
        on = d.c > s
        if mom == "on":
            on &= np.r_[np.zeros(N, bool), d.c[N:] > d.c[:-N]]
    pos = on.astype(float); pos[np.isnan(s)] = 0
    return pos, E.nanx(len(d.c))


def g_rev(d, L, z):
    r = np.r_[np.full(L, np.nan), d.c[L:] / d.c[:-L] - 1]
    sd = pd.Series(r).rolling(100).std().to_numpy()
    with np.errstate(invalid="ignore"):
        pos = np.where(np.abs(r) > z * sd, -np.sign(r), 0.0)
    pos[np.isnan(sd) | np.isnan(r)] = 0
    return pos, E.nanx(len(d.c))


SW = [("fut", "1h"), ("fut", "4h"), ("fut", "1D"), ("stock", "1h"), ("stock", "1D")]
NEW = {
    "G1_dip": (g_dip, {"T": [50, 100, 200], "p": [2, 3, 4], "x": [5, 10, 15, 25], "e": [3, 5, 10]}, SW, True),
    "G2_streak": (g_streak, {"D": [2, 3, 4, 5], "filt": ["off", "on"], "H": [1, 3, 5, 10]}, SW, True),
    "G3_night": (g_night, {"exit": ["03:00", "08:00", "09:30"], "cond": ["every", "after_down", "after_up"], "days": ["Mon-Fri", "Mon-Thu"]}, [("fut", "15m")], True),
    "G4_trend": (g_trend, {"N": [50, 100, 150, 200, 250], "mom": ["off", "on"]}, [("fut", "1D"), ("stock", "1D")], True),
    "G5_rev": (g_rev, {"L": [1, 2, 3, 5, 10], "z": [0.0, 0.5, 1.0]}, SW, False),
}
LONG_ONLY = {f for f, v in NEW.items() if v[3]}
for f, (fn, g, where, lo) in NEW.items():
    E.FAMILIES[f] = (fn, g)
    E.WHERE[f] = where


def main():
    t0 = time.time()
    rows = []
    bhs = {}
    for market in ("NQ", "ES"):
        for fam in NEW:
            for kind, tf in E.WHERE[fam]:
                d = R.make(market, kind, tf)
                key = (market, kind, tf)
                if key not in bhs:
                    bhs[key] = R.bh(d)
                rows += R.rows_for(d, fam, market, {"bh_p1": bhs[key][0], "bh_p2": bhs[key][1], "bh_p3": bhs[key][2]})
                print(f"{time.time()-t0:6.0f}s", market, fam, kind, tf, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "all_versions_r2.csv", index=False)
    lo = df[df.cost == E.COSTS[0]]
    picks = lo.sort_values("robust_p1").groupby(["family", "market", "kind", "tf"]).tail(1).copy()
    picks["holds"] = (picks.p2_sum > 0) & (picks.p3_sum > 0) & (picks.p2_sharpe >= 0.5) & (picks.p3_sharpe >= 0.5)
    picks["long_only"] = picks.family.isin(LONG_ONLY)
    picks["beats_bh"] = ~picks.long_only | ((picks.p2_sharpe > picks.bh_p2) & (picks.p3_sharpe > picks.bh_p3))
    picks["perm_p"] = np.nan
    for i, r in picks[picks.holds & picks.beats_bh].iterrows():
        d = R.make(r.market, r.kind, r.tf)
        picks.loc[i, "perm_p"] = R.perm_test(d, r.family, r.robust_p1, False)
        print("perm", r.family, r.market, r.kind, r.tf, picks.loc[i, "perm_p"], flush=True)
    picks.to_csv(OUT / "picks_r2.csv", index=False)
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
