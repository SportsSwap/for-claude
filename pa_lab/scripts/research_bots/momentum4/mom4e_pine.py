"""Bar-by-bar replicas of what the M03 / M02 / M06 candidate.pine scripts compute (same recursions, same FIFO windows),
checked in tests/test_mom4e_tstat.py against the lab code. No pandas rolling / ewm here on purpose."""
import bisect
import math
from collections import deque

import numpy as np

BASE = {"M02": (20, 40, 80, 160, 320), "M06": (16, 32, 64, 128, 256)}
NA = float("nan")


class Floor:
    """volFloor(): v or its 5% quantile over the last w values once minp values exist (sorted array + FIFO)."""

    def __init__(self, w, minp):
        self.w, self.minp, self.q, self.s = w, minp, deque(), []

    def __call__(self, v):
        if math.isnan(v):
            return NA
        self.q.append(v); bisect.insort(self.s, v)
        if len(self.q) > self.w:
            self.s.pop(bisect.bisect_left(self.s, self.q.popleft()))
        k = len(self.s)
        if k < self.minp:
            return v
        pos = 0.05 * (k - 1); lo = int(math.floor(pos))
        f = self.s[lo] + (pos - lo) * (self.s[min(lo + 1, k - 1)] - self.s[lo])
        return max(v, f)


def ewvol(c, span, bpy):
    a = 2.0 / (span + 1.0)
    fl = Floor(int(2 * bpy), int(bpy / 2))
    out = np.full(len(c), NA); m = NA; cov = 0.0; sw2 = 1.0; k = 0
    for i in range(1, len(c)):
        r = c[i] / c[i - 1] - 1
        k += 1
        if k == 1:
            m = r
        else:
            om = m
            m = (1 - a) * om + a * r
            cov = (1 - a) * (cov + (om - m) ** 2) + a * (r - m) ** 2
            sw2 = sw2 * (1 - a) ** 2 + a * a
        out[i] = fl(math.sqrt(cov / (1 - sw2) * bpy) if k >= span else NA)
    return out


def nw_t(win, n):
    """nwT(): win = ln closes, oldest first."""
    L = int(math.floor(4 * (n / 100) ** (2 / 9)))
    w = [1 - l / (L + 1) if l <= L else 0.0 for l in range(1, 9)]
    xb = (n - 1) / 2; m = sum(win) / n; sxx = n * (n * n - 1) / 12
    b = sum((j - xb) * win[j] for j in range(n)) / sxx
    z = [0.0] * 8; S = 0.0
    for j in range(n):
        d = j - xb
        x = d * (win[j] - m - b * d)
        S += x * x + 2 * x * sum(w[l] * z[l] for l in range(8))
        z = [x] + z[:7]
    return b * sxx / math.sqrt(S) if S > 0 else NA


def m03_exposure(df, scale, bpd, thr=2.0):
    o, h, l, c = (np.log(df[x].to_numpy(float)) for x in ("Open", "High", "Low", "Close"))
    n1, n2 = (int(math.floor(w * scale + 0.5)) for w in (126, 252))
    ny = 63 * bpd; bpy = 252 * bpd
    fl = Floor(int(2 * bpy), int(bpy / 2)); k = 0.34 / (1.34 + (ny + 1) / (ny - 1))
    var = lambda x: float(np.var(x, ddof=1))
    out = np.zeros(len(c))
    for t in range(len(c)):
        v = NA
        if t >= ny:
            i = np.arange(t - ny + 1, t + 1)
            rs = (h[i] - o[i]) * (h[i] - c[i]) + (l[i] - o[i]) * (l[i] - c[i])
            v = fl(math.sqrt((var(o[i] - c[i - 1]) + k * var(c[i] - o[i]) + (1 - k) * rs.mean()) * bpy))
        if t >= n2 - 1 and v > 0:
            s = 0.0
            for n in (n1, n2):
                tt = nw_t(list(c[t - n + 1:t + 1]), n)
                s += 0.5 * (float(tt > thr) - float(tt < -thr))
            out[t] = min(max(s * 0.20 / v, -2.0), 2.0)
    return out


def m02_m06_exposure(rule, c, look, bpd):
    n = len(c); vol = ewvol(c, 35 * bpd, 252 * bpd)
    f = np.full(n, NA)
    if rule == "M02":
        st = [{"ema": NA, "sum": 0.0, "k": 0} for _ in look]
        for t in range(n):
            tot = 0.0; cnt = 0
            for nb, s in zip(look, st):
                if t < nb - 1:
                    continue
                hi, lo = c[t - nb + 1:t + 1].max(), c[t - nb + 1:t + 1].min()
                raw = 40 * (c[t] - (hi + lo) / 2) / (hi - lo)
                a = 2.0 / (max(nb // 4, 1) + 1)
                s["ema"] = raw if s["k"] == 0 else s["ema"] + a * (raw - s["ema"])
                s["sum"] += abs(s["ema"]); s["k"] += 1
                sc = 0.82 if s["k"] < 252 else 10.0 / (s["sum"] / s["k"])
                tot += min(max(s["ema"] * sc, -20), 20); cnt += 1
            if cnt:
                f[t] = min(max(tot / cnt * 1.19, -20), 20)
    else:
        psi = [0.0] * len(look); phi = [0.0] * len(look); win = deque(maxlen=252); S = 0.0; k = 0
        for t in range(n):
            r = math.log(c[t] / c[t - 1]) if t else 0.0
            win.append(r)
            sd = float(np.std(win, ddof=1)) if len(win) >= 60 else NA
            x = 0.0 if math.isnan(sd) else min(max(r / sd, -6), 6)
            tot = 0.0
            for j, T in enumerate(look):
                Mt = math.sqrt(1 - math.exp(-4 / T)); Nt = (1 - math.exp(-4 / T)) ** 2 / math.sqrt(1 - math.exp(-8 / T))
                psi[j] = math.exp(-2 / T) * psi[j] + Mt * x
                phi[j] = math.exp(-2 / T) * phi[j] + Nt / Mt * psi[j]
                p = min(max(phi[j], -2.5), 2.5)
                tot += 0.0 if abs(p) > 1.78 else p - p ** 3 / 1.78 ** 2
            if not math.isnan(sd):
                raw = tot / len(look); S += abs(raw); k += 1
                if k >= 20:
                    f[t] = min(max(raw * 10.0 / (S / k), -20), 20)
    e = f / 10 * 0.20 / vol
    return np.where(np.isnan(e), 0.0, np.clip(e, -2, 2))
