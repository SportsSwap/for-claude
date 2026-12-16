"""R3-S1 indicators: EMA, Wilder ATR/ADX/DI, stochastic 7-4-10, CCI, Heikin-Ashi - against plain-python references."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "research_bots" / "round3" / "s1_pullbacks"))
import s1_ind as I  # noqa: E402


def walk(n=400, seed=3):
    rng = np.random.default_rng(seed)
    c = 100 + np.cumsum(rng.normal(0, 1, n))
    o = np.r_[c[0], c[:-1]] + rng.normal(0, 0.2, n)
    h = np.maximum(o, c) + rng.random(n)
    l = np.minimum(o, c) - rng.random(n)
    return o, h, l, c


def rma_ref(x, n):
    out = [np.nan] * len(x)
    out[n - 1] = sum(x[:n]) / n
    for i in range(n, len(x)):
        out[i] = (out[i - 1] * (n - 1) + x[i]) / n
    return np.array(out)


def test_ema_matches_recursion_started_at_first_value():
    _, _, _, c = walk()
    e = I.ema(c, 20)
    ref = [c[0]]
    for x in c[1:]:
        ref.append(ref[-1] + 2 / 21 * (x - ref[-1]))
    assert np.allclose(e, ref)


def test_atr_is_wilder_with_sma_seed():
    o, h, l, c = walk()
    tr = [h[0] - l[0]] + [max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])) for i in range(1, len(c))]
    a = I.atr(h, l, c, 14)
    assert np.isnan(a[12]) and np.allclose(a[13:], rma_ref(tr, 14)[13:])


def test_adx_and_di_match_reference():
    o, h, l, c = walk()
    n = 14
    pdm, mdm, tr = [0.0], [0.0], [h[0] - l[0]]
    for i in range(1, len(c)):
        up, dn = h[i] - h[i - 1], l[i - 1] - l[i]
        pdm.append(up if (up > dn and up > 0) else 0.0)
        mdm.append(dn if (dn > up and dn > 0) else 0.0)
        tr.append(max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])))
    atr = rma_ref(tr, n)
    pdi = 100 * rma_ref(pdm, n) / atr
    mdi = 100 * rma_ref(mdm, n) / atr
    dx = 100 * np.abs(pdi - mdi) / (pdi + mdi)
    adx = np.full(len(c), np.nan)
    adx[n - 1:] = rma_ref(list(dx[n - 1:]), n)
    a, p, m = I.adx(h, l, c, n)
    assert np.allclose(p[13:], pdi[13:]) and np.allclose(m[13:], mdi[13:])
    ok = ~np.isnan(adx)
    assert ok.sum() > 300 and np.allclose(a[ok], adx[ok]) and np.isnan(a[~ok]).all()


def test_stochastic_7_4_10():
    o, h, l, c = walk()
    raw = np.full(len(c), np.nan)
    for i in range(6, len(c)):
        hh, ll = h[i - 6:i + 1].max(), l[i - 6:i + 1].min()
        raw[i] = 100 * (c[i] - ll) / (hh - ll)
    k = np.full(len(c), np.nan)
    for i in range(9, len(c)):
        k[i] = raw[i - 3:i + 1].mean()
    d = np.full(len(c), np.nan)
    for i in range(18, len(c)):
        d[i] = k[i - 9:i + 1].mean()
    K, D = I.stoch(h, l, c, 7, 4, 10)
    assert np.allclose(K[9:], k[9:]) and np.allclose(D[18:], d[18:]) and np.isnan(D[17])


def test_cci_20():
    o, h, l, c = walk()
    tp = (h + l + c) / 3
    ref = np.full(len(c), np.nan)
    for i in range(19, len(c)):
        w = tp[i - 19:i + 1]
        ref[i] = (tp[i] - w.mean()) / (0.015 * np.abs(w - w.mean()).mean())
    assert np.allclose(I.cci(h, l, c, 20)[19:], ref[19:])


def test_heikin_ashi():
    o, h, l, c = walk()
    hc = (o + h + l + c) / 4
    ho = [(o[0] + c[0]) / 2]
    for i in range(1, len(c)):
        ho.append((ho[-1] + hc[i - 1]) / 2)
    a, b = I.heikin(o, h, l, c)
    assert np.allclose(a, ho) and np.allclose(b, hc)
