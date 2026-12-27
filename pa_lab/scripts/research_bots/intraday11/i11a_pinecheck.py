"""Bar-by-bar Python port of the four candidate.pine files (written from the Pine text) with a small TradingView-style
broker, run on 5-minute candles and compared with the lab's functions on the same candles (step: run it, prints)."""
import datetime as dt
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import i11a_core as K  # noqa: E402
import i11a_rules as R  # noqa: E402
import i11a_run as M  # noqa: E402

TK = 0.25


def five(g):
    """The same grid as 5-minute candles: the whole candle in its first minute, the other four flat at its close."""
    n, nc = g.c.shape
    f = lambda a: a.reshape(n, nc // 5, 5)  # noqa: E731
    o, h, l, c = f(g.o)[:, :, 0], f(g.h).max(2), f(g.l).min(2), f(g.c)[:, :, 4]
    O = np.repeat(c, 5, 1); H, L, C = O.copy(), O.copy(), O.copy()
    O[:, ::5], H[:, ::5], L[:, ::5] = o, h, l
    return K.Grid(g.days, O, H, L, C, g.present, g.end)


class Broker:
    """Market / stop entries (with cancel-the-other), stop + limit or loss exits; path O-H-L-C or O-L-H-C."""

    def __init__(self):
        self.pos = 0; self.fp = None; self.ent = {}; self.ex = {}; self.done = []; self.t0 = None

    def fill_in(self, s, px, t):
        self.pos, self.fp, self.t0 = s, px, t; self.ent = {}

    def out(self, px, t):
        self.done.append((self.t0[0], self.pos, self.fp, px)); self.pos = 0; self.ex = {}

    def levels(self):
        e = self.ex.get(self.pos)
        if e is None:
            return None, None
        if "loss" in e:
            return self.fp - self.pos * e["loss"] * TK, None
        return e["stop"], e["limit"]

    def bar(self, t, o, h, l, c):
        path = [o, h, l, c] if abs(h - o) < abs(o - l) else [o, l, h, c]
        for s, e in list(self.ent.items()):              # the open
            if self.pos == 0 and (e is None or (o - e) * s >= 0):
                self.fill_in(s, o, t)
        if self.pos:
            st, tg = self.levels()
            if st is not None and (o - st) * self.pos <= 0:
                self.out(o, t)
            elif tg is not None and (o - tg) * self.pos >= 0:
                self.out(o, t)
        a = o
        for z in path[1:]:
            cur = a
            for _ in range(3):
                ev = []
                if self.pos == 0:
                    ev = [(abs(e - cur), "in", s, e) for s, e in self.ent.items() if e is not None and min(cur, z) <= e <= max(cur, z)]
                else:
                    ev = [(abs(p - cur), "out", 0, p) for p in self.levels() if p is not None and min(cur, z) <= p <= max(cur, z)]
                if not ev:
                    break
                _, k, s, p = min(ev)
                self.fill_in(s, p, t) if k == "in" else self.out(p, t)
                cur = p
            a = z


def script(rule, g, cfg, sma):
    """One pass over all 5-minute candles 08:55-16:00 as the script sees them."""
    b = Broker()
    n, nc = g.c.shape
    for i in range(n):
        endM = int(g.end[i]) + K.T0; wd = R.dow(g.days[i])
        agO = agC = boxH = boxL = fbO = fbH = fbL = rH = rL = stop = None; agN = boxN = 0; done = False
        for j in range(0, nc, 5):
            oM = K.T0 + j; cM = oM + 5; p = int(g.present[i, j:j + 5].sum())
            if p == 0 and oM < 570:
                continue
            q = slice(j, j + 5); o, h, l, c = g.o[i, j], g.h[i, q].max(), g.l[i, q].min(), g.c[i, j + 4]
            b.bar((i, oM), o, h, l, c)
            ins = 570 <= oM < endM
            if 565 <= oM < 570:
                agO, agC, agN = o, c, p
            ag = 0 if agN < 3 else int(np.sign(agC - agO))
            if rule in ("I16", "M01"):
                if 540 <= oM < 570:
                    boxH = h if boxH is None else max(boxH, h); boxL = l if boxL is None else min(boxL, l); boxN += p
                if ins and cM > 570 and (cM - 570) % cfg["bar"] == 0 and cM < endM - 5 and not done and boxN >= 20:
                    s = 1 if c > boxH else -1 if c < boxL else 0
                    if s:
                        done = True
                        if (rule == "I16" or ag == s) and b.pos == 0:
                            stop = boxL if s > 0 else boxH
                            b.ent = {s: None}; b.ex = {s: {"stop": stop, "limit": c + cfg["tgt"] * (c - stop)}}
            elif rule == "I17":
                if ins and oM == 570:
                    fbO, fbH, fbL = o, h, l
                elif ins and oM < 570 + cfg["bar"]:
                    fbH, fbL = max(fbH, h), min(fbL, l)
                if ins and cM == 570 + cfg["bar"] and b.pos == 0:
                    s = int(np.sign(c - fbO))
                    if s and ag == s and (not cfg["sma"] or sma[i] == s):
                        stop = fbL - TK if s > 0 else fbH + TK
                        b.ent = {s: None}; b.ex = {s: {"stop": stop, "limit": c + cfg["tgt"] * (c - stop)}}
            else:
                if ins and oM == 570:
                    rH, rL = h, l
                elif ins and oM < 570 + cfg["rng"]:
                    rH, rL = max(rH, h), min(rL, l)
                if ins and wd == 4 and cM == 570 + cfg["rng"] and rH > rL and b.pos == 0:
                    lt = max(1, math.floor(cfg["stop"] * (rH - rL) / TK + 0.5))
                    b.ent = {1: rH + TK, -1: rL - TK}; b.ex = {1: {"loss": lt}, -1: {"loss": lt}}
                if cM >= min(900, endM - 5) or not ins:
                    b.ent = {}
            if rule != "I01" and b.pos and ins:
                b.ex = {b.pos: {"stop": stop, "limit": b.fp + cfg["tgt"] * (b.fp - stop)}}
            if b.pos and (cM == endM or not ins):
                b.out(c, (i, oM))
    return b.done


if __name__ == "__main__":
    g = five(K.load_grid()); sma = M.sma_of(g); out = {}
    for r in M.RULES:
        rep = json.load(open(K.SCR / f"real_{r}.json"))
        for who in ("as_sent", "pick"):
            ix = tuple(rep["_ix"][who]); lab = M.run(g, sma, r, ix, tv=True)
            a = script(r, g, M.vals(r, ix), sma)
            day = np.array([g.days[x[0]] for x in a]); pts = np.array([x[1] * (x[3] - x[2]) for x in a])
            same = len(a) == len(lab) and (day == lab["day"].to_numpy()).all()
            lp = K.core.gross_pts(lab)
            t = M.table(lab, g.days)
            out[f"{r} {who}"] = {"script_trades": len(a), "lab_trades": len(lab), "same_days": bool(same),
                                 "trades_differing": int((np.abs(pts - lp) > 0.3).sum()) if same else None,
                                 "script_points": round(float(pts.sum()), 1), "lab_points": round(float(lp.sum()), 1),
                                 "on_5min_candles": {p: [t[p]["sharpe"], t[p]["usd_year"]] for p in M.PER}}
            print(r, who, out[f"{r} {who}"], flush=True)
    json.dump(out, open(K.SCR / "pinecheck.json", "w"), indent=1)
