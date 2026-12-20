"""R6-T3 ideas 20-25 (results/research_bots/round6/t3/*/DECLARATION.md): Market (bars, features, daily values) and
the declared grid of every idea as a list of versions (signal table + exit settings).
"""
import itertools

import numpy as np
import pandas as pd
from numba import njit

import r6t3_bars as B
import r6t3_ind as I
import r6t3_sim as M

TICK = 0.25
WARMUP = 300
IDEAS = ("compass_irb", "trendday_pullback", "ribbon_3455", "vzone_macd", "pctb_rsi2_1h", "chew_daytype")
NICE = {"compass_irb": "Idea 20 - Compass IRB (30m)", "trendday_pullback": "Idea 21 - Trend-day pullback (5m/15m)",
        "ribbon_3455": "Idea 22 - EMA 34/55/200 ribbon pullback (1h/30m)",
        "vzone_macd": "Idea 23 - Value-zone MACD turn below rolling VWAP (1h, volume proxy)",
        "pctb_rsi2_1h": "Idea 24 - 1h %b / RSI(2) pullback in a daily uptrend (VXN gate)",
        "chew_daytype": "Idea 25 - Chew 50 EMA on 5-15m with a day-type filter"}
AXES = {
    "compass_irb": (("c", (1 / 3, 1.0)), ("shorts", ("off", "vxn", "plain")), ("T", (1.0, 1.5, 2.0)),
                    ("trail", ("ema20", "none")), ("s", (1.5, 2.0))),
    "trendday_pullback": (("daydef", ("OR", "noise")), ("trigger", ("irb", "chew")), ("tf", (5, 15)),
                          ("stop", ("2ATR", "structure")), ("exit", ("1R", "2R", "trail"))),
    "ribbon_3455": (("q", (0.6, 0.7)), ("j", (0.5, 1.0)), ("R", (1.5, 2.0, 3.0, 0.0)), ("sides", ("long", "both")),
                    ("tf", (60, 30))),
    "vzone_macd": (("v", (1.0, 1.3)), ("d", (0.0, 1.0)), ("k", (1.5, 2.5)), ("sides", ("long", "both")),
                   ("W", (3, 5))),
    "pctb_rsi2_1h": (("trigger", ("pctb", "rsi2")), ("streak", (1, 2)), ("gate", ("off", "vxn")),
                     ("exit", ("mid", "phigh")), ("N", (8, 16, 24)), ("m", (3.0, 6.0))),
    "chew_daytype": (("daytype", ("none", "busy", "stress", "nr4")), ("tf", (5, 10, 15)), ("T", (1.5, 2.0, 3.0)),
                     ("s", (1.5, 2.0))),
}
TFS = (5, 10, 15, 30, 60)


def sizes(idea):
    return tuple(len(v) for _, v in AXES[idea])


def vname(idea, vals):
    return "|".join(f"{k}={v:g}" if isinstance(v, float) else f"{k}={v}" for (k, _), v in zip(AXES[idea], vals))


# ------------------------------------------------------------------ helpers
def _sma_valid(x, n):
    return pd.Series(np.asarray(x, float)).rolling(n, min_periods=n).mean().to_numpy()


def irb_raw(F):
    o, h, l, c, e, a = F["o"], F["h"], F["l"], F["c"], F["e20"], F["atr"]
    rng = h - l
    with np.errstate(invalid="ignore"):
        lg = (rng > 0) & (h - np.maximum(o, c) >= 0.45 * rng) & (e - I.lag(e, 5) >= 0.5 * a)
        sh = (rng > 0) & (np.minimum(o, c) - l >= 0.45 * rng) & (I.lag(e, 5) - e >= 0.5 * a)
    return lg, sh


def chew_raw(F):
    """Round-3 Chew A rule: >= 2 touches of EMA50 in the last 5 bars + engulfing, close beyond EMA50."""
    o, h, l, c, e = F["o"], F["h"], F["l"], F["c"], F["e50"]
    po, pc = I.lag(o, 1), I.lag(c, 1)
    body, pbody = np.abs(c - o), np.abs(pc - po)
    with np.errstate(invalid="ignore"):
        lg = (c > o) & (pc < po) & (c >= po) & (o <= pc) & (body > pbody) & (c > e)
        sh = (c < o) & (pc > po) & (c <= po) & (o >= pc) & (body > pbody) & (c < e)
        lg &= I.count_recent(l <= e, 5) >= 2
        sh &= I.count_recent(h >= e, 5) >= 2
    return lg, sh


@njit(cache=True)
def rearm_first(cond, rearm, ok):
    """Keep cond[i] only if armed; a kept trigger disarms; a bar with rearm[i] arms again. ok = allowed bars."""
    out = np.zeros(len(cond), np.bool_)
    armed = True
    for i in range(len(cond)):
        if cond[i] and ok[i]:
            if armed:
                out[i] = True
                armed = False
        elif rearm[i]:
            armed = True
    return out


def _sig(j, sd, F, level=None, cancel=None, stop=None, dist=None, tgt=None):
    n = len(j)
    nan = np.full(n, np.nan)
    return {"j": np.asarray(j, np.int64), "sd": np.asarray(sd, np.int64),
            "level": nan if level is None else level, "cancel": nan if cancel is None else cancel,
            "stop": nan if stop is None else stop, "dist": nan if dist is None else dist,
            "tgt": nan if tgt is None else tgt}


def _merge(lg, sh):
    """Signal bars and sides from long / short boolean arrays (warm-up removed)."""
    s = lg.astype(np.int8) - sh.astype(np.int8)
    s[:WARMUP] = 0
    j = np.flatnonzero(s)
    return j, s[j].astype(np.int64)


# ------------------------------------------------------------------ market
class Market:
    def __init__(self, base, yahoo, vol, tfs=TFS, tick=TICK):
        """base: r6t3_bars.base_bars frame; yahoo: daily index frame (date, close) for the splice;
        vol: VXN / VIX daily frame (date, close)."""
        self.base = base
        self.tick = tick
        st = B.session_table(base)
        self.st = st
        sd = st["sess"].to_numpy()
        dd, dc, dh, dl, off = B.daily_series(st, yahoo)
        pi = B.prior_index(dd, sd)
        val = lambda a: np.where(pi >= 0, a[np.maximum(pi, 0)], np.nan)
        sma50, sma200 = _sma_valid(dc, 50), _sma_valid(dc, 200)
        self.d_close, self.d_sma50, self.d_sma200 = val(dc), val(sma50), val(sma200)

        def ret(n):
            r = np.full(len(dc), np.nan)
            r[n:] = dc[n:] / dc[:-n] - 1
            return val(r)
        with np.errstate(invalid="ignore"):
            self.score = (np.sign(ret(21)) + np.sign(ret(63)) + np.sign(ret(252))) / 3.0
            rng = dh - dl
            self.busy = val(rng) > val(_sma_valid(rng, 20))
            mn4 = pd.Series(rng).rolling(4, min_periods=4).min().to_numpy()
            self.nr4 = val(rng) <= val(mn4)
        vd = np.array([pd.Timestamp(x).toordinal() for x in vol["date"]])
        vc = vol["close"].to_numpy(float)
        vi = np.searchsorted(vd, sd, side="left") - 1
        vs = _sma_valid(vc, 10)
        self.vx = np.where(vi >= 0, vc[np.maximum(vi, 0)], np.nan)
        self.vx_sma10 = np.where(vi >= 0, vs[np.maximum(vi, 0)], np.nan)
        self.daydir = self._daydir(st)
        self.tf = {}
        for t in tfs:
            tb = B.tf_bars(base, t)
            F = self._features(tb)
            book = M.Book(base, tb)
            F["sessidx"] = book.sessidx[tb["first_b"].to_numpy()]
            F["tod"] = tb["tod_end"].to_numpy()
            self.tf[t] = {"bars": tb, "F": F, "book": book}
        self._cache = {}
        self.nofilt = False          # True: the idea's added filter is switched off (filter-split check)

    @staticmethod
    def _daydir(st):
        c, oh, ol, tw, o = (st[k].to_numpy(float) for k in ("c1030", "or_h", "or_l", "twap1030", "rth_o"))
        full = st["n_first_hour"].to_numpy(float) == 12
        with np.errstate(invalid="ignore"):
            d_or = np.where(full & (c > oh) & (c > tw), 1, np.where(full & (c < ol) & (c < tw), -1, 0))
            mv = c / o - 1
            avg = pd.Series(np.where(full, np.abs(mv), np.nan)).shift(1).rolling(14, min_periods=10).mean().to_numpy()
            big = np.abs(mv) > avg
            d_no = np.where(full & big & (mv > 0) & (c > tw), 1, np.where(full & big & (mv < 0) & (c < tw), -1, 0))
        return {"OR": d_or.astype(np.int64), "noise": d_no.astype(np.int64)}

    @staticmethod
    def _features(tb):
        o, h, l, c, v = (tb[x].to_numpy(float) for x in ("o", "h", "l", "c", "v"))
        F = {"o": o, "h": h, "l": l, "c": c, "v": v, "atr": I.atr(h, l, c, 14)}
        for n in (20, 34, 50, 55, 200):
            F[f"e{n}"] = I.ema(c, n)
        return F

    # -------------------------------------------------------------- per-idea versions
    def versions(self, idea):
        """List of (vals tuple, tf, signal dict, version dict) in declared grid order."""
        return getattr(self, "_v_" + idea)()

    def _base_v(self, n, kind=0, live=0, tR=0.0, trail=None, use_trail=False, xl=None, xs=None, tcap=0, eod=False):
        z = np.zeros(n, bool)
        return {"kind": kind, "live": live, "tR": tR, "trail": np.zeros(n) if trail is None else trail,
                "use_trail": use_trail, "xl": z if xl is None else xl, "xs": z if xs is None else xs,
                "tcap": tcap, "eod": eod}

    def _v_compass_irb(self, tf=30, only=None):
        d = self.tf[tf]; F = d["F"]; n = len(F["c"])
        lg0, sh0 = irb_raw(F)
        win = (F["tod"] >= 600) & (F["tod"] <= 900)
        sc = self.score[F["sessidx"]]
        stress = (self.vx >= self.vx_sma10)[F["sessidx"]]
        out = []
        sigs = {}
        for vals in itertools.product(*[v for _, v in AXES["compass_irb"]]):
            if only is not None and vals != only:
                continue
            c, shorts, T, trail, s = vals
            key = (c, shorts, s)
            if key not in sigs:
                with np.errstate(invalid="ignore"):
                    nf = self.nofilt
                    lg = lg0 & win & ((sc >= c - 1e-9) | nf)
                    sh = sh0 & win & ((sc <= -c + 1e-9) | nf)
                    if shorts == "off":
                        sh = np.zeros(n, bool)
                    elif shorts == "vxn":
                        sh &= stress
                j, sd = _merge(lg, sh)
                t = self.tick
                hj, lj = F["h"][j], F["l"][j]
                sigs[key] = _sig(j, sd, F, level=np.where(sd > 0, hj + t, lj - t),
                                 cancel=np.where(sd > 0, lj - t, hj + t), dist=s * F["atr"][j])
            v = self._base_v(n, kind=1, live=3, tR=T, trail=F["e20"], use_trail=(trail == "ema20"))
            out.append((vals, tf, sigs[key], v))
        return out

    def _v_trendday_pullback(self):
        out = []
        cache = {}
        for vals in itertools.product(*[v for _, v in AXES["trendday_pullback"]]):
            daydef, trig, tf, stop, ex = vals
            d = self.tf[tf]; F = d["F"]; n = len(F["c"])
            key = (daydef, trig, tf, stop)
            if key not in cache:
                dirn = self.daydir[daydef][F["sessidx"]]
                win = (F["tod"] > 630) & (F["tod"] <= 870)
                lg0, sh0 = irb_raw(F) if trig == "irb" else chew_raw(F)
                nf = self.nofilt
                j, sd = _merge(lg0 & win & ((dirn > 0) | nf), sh0 & win & ((dirn < 0) | nf))
                t = self.tick
                hj, lj = F["h"][j], F["l"][j]
                if trig == "irb":
                    kw = {"level": np.where(sd > 0, hj + t, lj - t), "cancel": np.where(sd > 0, lj - t, hj + t)}
                    struct = np.where(sd > 0, lj - t, hj + t)
                else:
                    kw = {}
                    lo5 = pd.Series(F["l"]).rolling(5, min_periods=1).min().to_numpy()[j]
                    hi5 = pd.Series(F["h"]).rolling(5, min_periods=1).max().to_numpy()[j]
                    struct = np.where(sd > 0, lo5 - t, hi5 + t)
                if stop == "2ATR":
                    kw["dist"] = 2.0 * F["atr"][j]
                else:
                    kw["stop"] = struct
                cache[key] = _sig(j, sd, F, **kw)
            kind, live = (1, 3) if trig == "irb" else (0, 0)
            tR = {"1R": 1.0, "2R": 2.0, "trail": 0.0}[ex]
            v = self._base_v(n, kind=kind, live=live, tR=tR, trail=F["e20"], use_trail=(ex == "trail"), eod=True)
            out.append((vals, tf, cache[key], v))
        return out

    def _v_ribbon_3455(self):
        out = []
        cache = {}
        for vals in itertools.product(*[v for _, v in AXES["ribbon_3455"]]):
            q, jj, R, sides, tf = vals
            d = self.tf[tf]; F = d["F"]; n = len(F["c"])
            key = (q, jj, sides, tf)
            if key not in cache:
                o, h, l, c = F["o"], F["h"], F["l"], F["c"]
                e34, e55, e200, a = F["e34"], F["e55"], F["e200"], F["atr"]
                si = F["sessidx"]
                with np.errstate(invalid="ignore", divide="ignore"):
                    up50 = (self.d_close > self.d_sma50)[si] | self.nofilt
                    dn50 = (self.d_close < self.d_sma50)[si] | self.nofilt
                    rng = h - l
                    clv = np.where(rng > 0, (c - l) / rng, 0.5)
                    tl = (e34 > e55) & (e55 > e200) & (e55 > I.lag(e55, 5)) & up50
                    ts = (e34 < e55) & (e55 < e200) & (e55 < I.lag(e55, 5)) & dn50
                    cl = tl & (l <= e34) & (c > e55) & (clv >= q)
                    cs = ts & (h >= e34) & (c < e55) & (clv <= 1 - q)
                win = (F["tod"] >= 600) & (F["tod"] <= 960)
                ok = win.copy(); ok[:WARMUP] = False
                lg = rearm_first(cl, l > e34, ok)
                sh = rearm_first(cs, h < e34, ok) if sides == "both" else np.zeros(n, bool)
                j, sd = _merge(lg, sh)
                stp = np.where(sd > 0, np.minimum(l[j], e55[j]) - jj * a[j], np.maximum(h[j], e55[j]) + jj * a[j])
                cache[key] = _sig(j, sd, F, stop=stp)
            with np.errstate(invalid="ignore"):
                xl = F["c"] < F["e55"]; xs = F["c"] > F["e55"]
            v = self._base_v(n, tR=R, xl=xl, xs=xs, tcap=20)
            out.append((vals, tf, cache[key], v))
        return out

    def _v_vzone_macd(self, tf=60):
        d = self.tf[tf]; F = d["F"]; n = len(F["c"])
        h, l, c, v = F["h"], F["l"], F["c"], F["v"]
        m, s, hist = I.macd(c)
        h1, h2 = I.lag(hist, 1), I.lag(hist, 2)
        si = F["sessidx"]
        vs20 = _sma_valid(v, 20)
        win = (F["tod"] >= 600) & (F["tod"] <= 960)
        with np.errstate(invalid="ignore"):
            up50 = (self.d_close > self.d_sma50)[si]
            dn50 = (self.d_close < self.d_sma50)[si]
            turn_up = (hist > h1) & (h1 <= h2) & (hist < 0)
            turn_dn = (hist < h1) & (h1 >= h2) & (hist > 0)
            xl = (m < s) & (I.lag(m, 1) >= I.lag(s, 1))
            xs = (m > s) & (I.lag(m, 1) <= I.lag(s, 1))
        bars_per_sess = int(round(1380 / tf))
        vw = {}
        out = []
        cache = {}
        for vals in itertools.product(*[v_ for _, v_ in AXES["vzone_macd"]]):
            vm, dd, k, sides, W = vals
            if W not in vw:
                vw[W] = I.rolling_vwap(h, l, c, v, W * bars_per_sess)
            vwap, dev = vw[W]
            key = (vm, dd, k, sides, W)
            if key not in cache:
                with np.errstate(invalid="ignore"):
                    vok = ((vs20 > 0) & (v >= vm * vs20)) | self.nofilt
                    lg = win & up50 & (c < vwap) & turn_up & vok
                    sh = (win & dn50 & (c > vwap) & turn_dn & vok) if sides == "both" else np.zeros(n, bool)
                j, sd = _merge(lg, sh)
                tgt = np.where(sd > 0, vwap[j] + dd * dev[j], vwap[j] - dd * dev[j])
                cache[key] = _sig(j, sd, F, dist=k * F["atr"][j], tgt=tgt)
            vv = self._base_v(n, xl=xl, xs=xs, tcap=15)
            out.append((vals, tf, cache[key], vv))
        return out

    def _v_pctb_rsi2_1h(self, tf=60):
        d = self.tf[tf]; F = d["F"]; n = len(F["c"])
        h, c = F["h"], F["c"]
        pb = I.pctb(c, 20, 2.0)
        r2 = I.rsi(c, 2)
        si = F["sessidx"]
        win = (F["tod"] >= 600) & (F["tod"] <= 960)
        with np.errstate(invalid="ignore"):
            upd = ((self.d_close > self.d_sma200) & (self.d_close > self.d_sma50))[si]
            gate = (self.vx > 1.05 * self.vx_sma10)[si]
            trig = {"pctb": pb < 0, "rsi2": r2 < 10}
            xmid = pb > 0.5
            xph = c > I.lag(h, 1)
        out = []
        cache = {}
        for vals in itertools.product(*[v_ for _, v_ in AXES["pctb_rsi2_1h"]]):
            tg, streak, gt, ex, N, mm = vals
            key = (tg, streak, gt, mm)
            if key not in cache:
                t = trig[tg]
                if streak == 2:
                    t = t & np.r_[False, t[:-1]]
                lg = t & win & (upd | self.nofilt)
                if gt == "vxn" and not self.nofilt:
                    lg = lg & gate
                j, sd = _merge(lg, np.zeros(n, bool))
                cache[key] = _sig(j, sd, F, dist=mm * F["atr"][j])
            xl = xmid if ex == "mid" else xph
            v = self._base_v(n, xl=xl, tcap=N)
            out.append((vals, tf, cache[key], v))
        return out

    def _v_chew_daytype(self):
        out = []
        cache = {}
        for vals in itertools.product(*[v_ for _, v_ in AXES["chew_daytype"]]):
            dt_, tf, T, s = vals
            d = self.tf[tf]; F = d["F"]; n = len(F["c"])
            key = (dt_, tf, s)
            if key not in cache:
                lg0, sh0 = chew_raw(F)
                si = F["sessidx"]
                win = (F["tod"] >= 585) & (F["tod"] <= 930)
                with np.errstate(invalid="ignore"):
                    day = {"none": np.ones(len(self.busy), bool), "busy": self.busy, "nr4": self.nr4,
                           "stress": self.vx > self.vx_sma10}[dt_][si]
                day = day | self.nofilt
                j, sd = _merge(lg0 & win & day, sh0 & win & day)
                cache[key] = _sig(j, sd, F, dist=s * F["atr"][j])
            v = self._base_v(n, tR=T, tcap=20, eod=True)
            out.append((vals, tf, cache[key], v))
        return out

    def run_all(self, per, cost_pts, ideas=IDEAS, full=False):
        """Every version of every idea -> DataFrame (idea, version, axis values, stats)."""
        rows = []
        for idea in ideas:
            for vals, tf, s, v in self.versions(idea):
                book = self.tf[tf]["book"]
                tr = M.run(book, s, v)
                st, _ = (M.full_stats if full else M.quick_stats)(book, tr, per, cost_pts)
                rows.append({"idea": idea, "version": vname(idea, vals), **{f"ax{i}": str(x) for i, x in enumerate(vals)},
                             "signals": len(s["j"]), **st})
        return pd.DataFrame(rows)

    def find(self, idea, vals):
        for vv, tf, s, v in self.versions(idea):
            if tuple(vv) == tuple(vals):
                return tf, s, v
        raise KeyError(vals)


FILTER_NAME = {"compass_irb": "daily 1/3/12-month trend compass", "trendday_pullback": "trend-day direction at 10:30",
               "ribbon_3455": "prior daily close vs SMA50", "vzone_macd": "volume check (Dukascopy volume proxy)",
               "pctb_rsi2_1h": "daily uptrend (SMA50/200) and VXN gate", "chew_daytype": "day-type filter"}


def filter_split(mk, idea, vals):
    """CLAUDE.md item 6: run the pick with its added filter off; split those trades into kept (the filtered version
    also takes that signal bar and side) and removed."""
    tf, s1, _ = mk.find(idea, vals)
    mk.nofilt = True
    try:
        tf0, s0, v0 = mk.find(idea, vals)
    finally:
        mk.nofilt = False
    book = mk.tf[tf0]["book"]
    tr = M.to_frame(M.run(book, s0, v0))
    keep = set(zip(s1["j"].tolist(), s1["sd"].tolist()))
    tr["kept"] = [(int(a), int(b)) in keep for a, b in zip(tr.j, tr.side)]
    return tr, book
