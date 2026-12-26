"""Part 6: bar-by-bar Python port of the two candidate.pine files (written from the Pine text), run on the
tester's daily closes and compared with the tester's contracts; plus facts quoted in the script headers."""
import math, re, sys
from pathlib import Path
from mom4v_data import *
from mom4v_rules import *
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mom4_core as K
import mom4_four as F
nan = float("nan"); isna = lambda x: x != x

def ew_m07(r, span):
    al = 2 / (span + 1); mean = nan; cov = 0.; sw = sw2 = ow = 1.; nobs = 0; out = []
    for x in r:
        obs = not isna(x); nobs += obs
        if not isna(mean):
            sw *= 1 - al; sw2 = sw2 * (1 - al) * (1 - al); ow *= 1 - al
            if obs:
                om = mean
                if mean != x: mean = (ow * om + al * x) / (ow + al)
                cov = (ow * (cov + (om - mean) ** 2) + al * (x - mean) ** 2) / (ow + al)
                sw = (sw + al) / (ow + al); sw2 = (sw2 + al * al) / ((ow + al) * (ow + al)); ow = 1.
        elif obs: mean = x
        res = nan
        if nobs >= span:
            num = sw * sw; den = num - sw2
            if den > 0 and cov >= 0: res = math.sqrt(num / den * cov)
        out.append(res)
    return out

def ew_m06(r, span):
    m = nan; cov = 0.; sw2 = 1.; k = 0; a = 2 / (span + 1); out = []
    for x in r:
        if not isna(x):
            k += 1
            if k == 1: m = x
            else:
                om = m; m = (1 - a) * om + a * x
                cov = (1 - a) * (cov + (om - m) ** 2) + a * (x - m) ** 2
                sw2 = sw2 * (1 - a) ** 2 + a * a
        out.append(math.sqrt(cov / (1 - sw2)) if k >= span and sw2 < 1 else nan)
    return out

def floor_q(v, w, minp):
    win = []; out = []
    for x in v:
        win.append(x); win = win[-w:]; s = sorted(z for z in win if not isna(z)); k = len(s)
        if k >= minp and not isna(x):
            pos = .05 * (k - 1); lo = math.floor(pos); out.append(max(x, s[lo] + (pos - lo) * (s[min(lo + 1, k - 1)] - s[lo])))
        else: out.append(x)
    return out

def rollstd(x, n, minp):                      # running sums, as rollStd in the M07 script
    q = []; s = s2 = 0.; k = 0; out = []
    for v in x:
        q.append(v)
        if not isna(v): s += v; s2 += v * v; k += 1
        if len(q) > n:
            o = q.pop(0)
            if not isna(o): s -= o; s2 -= o * o; k -= 1
        out.append(math.sqrt(max((s2 - s * s / k) / (k - 1), 0.)) if k >= max(minp, 2) else nan)
    return out

def port(rule, c):
    r = [nan] + [c[i] / c[i - 1] - 1 for i in range(1, len(c))]
    raw = [v * math.sqrt(252) for v in (ew_m07 if rule == "M07" else ew_m06)(r, 35)]
    vol = floor_q(raw, 504, 126); n = len(c)
    if rule == "M07":
        sd = pd.Series(c).rolling(63).std().tolist(); U = []
        for f, s in ((16, 48), (32, 96), (64, 192)):
            a = b = c[0]; y = []
            for i, v in enumerate(c):
                if i: a += (v - a) / f; b += (v - b) / s
                y.append((a - b) / sd[i] if not isna(sd[i]) else nan)
            sy = rollstd(y, 252, 126)
            U.append([y[i] / sy[i] * math.exp(-(y[i] / sy[i]) ** 2 / 4) / .89 if not isna(sy[i]) and not isna(y[i]) else nan for i in range(n)])
        fc = []
        for u in zip(*U):
            g = [x for x in u if not isna(x)]; fc.append(max(-20., min(20., 20 * sum(g) / len(g))) if g else nan)
    else:
        win = []; st = [[0., 0.] for _ in range(5)]; S = 0.; k = 0; fc = []
        for i, v in enumerate(c):
            lr = 0. if i == 0 else math.log(v / c[i - 1]); win.append(lr); win = win[-252:]
            sd = float(np.std(win, ddof=1)) if len(win) >= 60 else nan
            x = 0. if isna(sd) or sd == 0 else max(-6., min(6., lr / sd)); t = 0.
            for z, T in zip(st, (32, 64, 128, 256, 512)):
                a = math.exp(-2 / T); M = math.sqrt(1 - math.exp(-4 / T)); N = (1 - math.exp(-4 / T)) ** 2 / math.sqrt(1 - math.exp(-8 / T))
                z[0] = a * z[0] + M * x; z[1] = a * z[1] + N / M * z[0]
                p = max(-2.5, min(2.5, z[1])); t += 0. if abs(p) > 1.78 else p - p ** 3 / 1.78 ** 2
            if isna(sd): fc.append(nan); continue
            S += abs(t / 5); k += 1
            fc.append(max(-20., min(20., t / 5 * 10 / (S / k))) if k >= 20 and S > 0 else nan)
    e = [0. if isna(f) or isna(v) else max(-2., min(2., f / 10 * .2 / v)) for f, v in zip(fc, vol)]
    return np.array([math.floor(max(x, 0.) + .5) for x in e]), np.array(e)

ndx = K.read_ndx_daily(); mk = K.market("1D", K.load_bars(), ndx); W = mk["W"]; nw = mk["n_warm"]
wd = pd.to_datetime([dt.date.fromordinal(int(x)) for x in W["day"]]); td = wd[nw:]
for r in ("M07", "M06"):
    par = F.as_params(r, 2.0); e = F.exposure(r, W, par, long_only=False); q = K.to_contracts(e[nw:])
    pq, pe = port(r, W["Close"].tolist())
    print(r, "Pine port vs tester: days", len(q), "contracts differ", int((pq[nw:] != q).sum()), "largest exposure gap", float(np.abs(pe[nw:] - e[nw:]).max()))
    late = td >= "2021-10-01"
    for st in ("1999-06-21", "2019-05-06"):
        i = int((wd >= st).argmax()); p2, _ = port(r, W["Close"].tolist()[i:]); al = np.r_[np.zeros(i), p2][nw:]
        print("  history from", st, "same contracts since Oct 2021:", round(float((al[late] == q[late]).mean()), 3), "; since Dec 2012:", round(float((al == q).mean()), 3))
    res = K.run(mk, e[nw:]); D = K.dollars(mk, res); L = K.run(mk, e[nw:], long_only=False); DL = K.dollars(mk, L)
    print("  tester $:", {k: round(v, 2) for k, v in D.items() if isinstance(v, (int, float)) and k != "usd_total"})
    print("  per year", {y: round(v["usd"]) for y, v in D["per_year"].items()}, "shorts $", round(DL["short_usd"]), {k: round(v, 2) for k, v in K.period_sharpes(mk["days"], L["pct"]).items()})
    txt = (K.OUT / r / "candidate.pine").read_text(); t = re.search(r'strategy\("([^"]+)"', txt).group(1)
    print("  title length", len(t), "| '!= na' or '== na' uses:", len(re.findall(r"[!=]= *na\b", txt)), "| version", re.search(r"//@version=\d", txt).group(0), "| lookahead_on" , "lookahead_on" in txt, "| non-ASCII", sum(ord(z) > 127 for z in txt), "| tabs", txt.count("\t"),
          "| brackets", [txt.count(a) - txt.count(b) for a, b in ("()", "[]")])
    code = txt[txt.index("//@version"):].splitlines()
    print("  continuation lines on a multiple of 4 spaces inside open brackets:", sum(1 for i, l in enumerate(code[1:], 1) if code[i-1].rstrip().endswith(",") and (len(l) - len(l.lstrip())) % 4 == 0))
b = daily(minutes()); c = close_series(b); v = ewvol(c)
for nm, w in (("M07", contracts(exposure(m07(c), v))), ("M06", contracts(exposure(m06(c), v))), ("hold", pd.Series(1., b.index))):
    s = simulate(b, w.loc[b.index[0]:])
    for col in ("usd", "pct"):
        q = s[col].cumsum(); d = q.cummax().clip(lower=0) - q; e1 = d.idxmax(); print(nm, col, "worst drop", round(d.max(), 1), "from", q.loc[:e1].idxmax().date(), "to", e1.date())
    print(nm, "Sharpe without 2022 (3 dp)", round(sharpe(s.pct[s.index.year != 2022]), 3), "avg contracts by period", [round(s.held.loc[a:z].mean(), 2) for a, z in PER.values()])
