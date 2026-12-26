"""Hand-made cases for the verifier's engine. Run: .venv/bin/python -I <this file>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import momiv_data as D, momiv_sim as S


def mins(start, n, price=100.0, seed=None):
    t = pd.date_range(start, periods=n, freq="1min", tz=D.NY).tz_convert("UTC")
    c = np.full(n, price) if seed is None else price * np.exp(np.cumsum(np.random.default_rng(seed).normal(0, 2e-4, n)))
    return pd.DataFrame({"ts_event": t, "open": c, "high": c, "low": c, "close": c})


def test_bars():
    m = mins("2024-03-05 16:50", 90)                       # 16:50 -> 18:19, the 17:00 hour must vanish
    b = D.make_bars(m, 15)
    assert list(b["mod"]) == [1005, 1080, 1095], b["mod"]
    assert b["sday"][1] == b["sday"][0] + 1
    b5 = D.make_bars(mins("2024-03-05 09:30", 10), 5)
    assert list(b5["mod"]) == [570, 575] and list(b5["ue"] - b5["ut"]) == [5, 5]


def test_threshold_uses_past_only():
    c = 100 * np.exp(np.cumsum(np.random.default_rng(1).normal(0, 1e-3, 600)))
    _, M, th = S.crosses(c, 10, 1.0)
    c2 = c.copy(); c2[500] *= 1.2; c2[501:] *= 0.7
    _, M2, th2 = S.crosses(c2, 10, 1.0)
    assert th2[500] == th[500] and M2[500] != M[500] and abs(th2[501] - th[501]) > 1e-6
    assert abs(th[500] - np.std(M[300:500])) < 1e-12        # exactly the 200 bars ending at t-1


def test_cross_by_hand():
    rng = np.random.default_rng(3); c = 100 * np.exp(np.cumsum(rng.normal(0, 1e-3, 900)))
    sig, M, th = S.crosses(c, 20, 1.5)
    want = [0] * 900
    for t in range(222, 900):
        a = lambda x: 1.5 * np.std([c[j] / c[j - 20] - 1 for j in range(x - 200, x)])
        mt, mp = c[t] / c[t - 20] - 1, c[t - 1] / c[t - 21] - 1
        want[t] = int(mp <= a(t - 1) and mt > a(t)) - int(mp >= -a(t - 1) and mt < -a(t))
    assert list(sig[222:]) == want[222:] and np.abs(sig).sum() > 5


def test_run_rules():
    T, F = True, False
    r = lambda sig, en, fl, l, s: [tuple(map(int, x)) for x in zip(*S._run(np.array(sig, np.int8), np.array(en), np.array(fl), np.array(l), np.array(s))[1:])]
    n = 6; on, off = [T] * n, [F] * n
    assert r([0, 1, 0, -1, 0, 0], on, off, on, off) == [(1, 3, 1)]                # long only, sell to flat
    assert r([0, 1, 0, -1, 0, 1], on, off, on, on) == [(1, 3, 1), (3, 5, -1)]     # reversal
    assert r([0, 1, 0, 0, 1, 0], on, [F, F, F, T, F, T], on, off) == [(1, 3, 1), (4, 5, 1)]
    assert r([0, 1, 0, -1, 0, 0], on, off, off, off) == []                        # filter blocks the entry
    assert r([0, 1, 0, -1, 0, 0], on, off, [T, T, F, F, F, F], off) == [(1, 3, 1)]  # exit never filtered
    assert r([0, 1, 0, -1, 0, 0], off, off, on, off) == []                        # outside the window
    assert r([0, 1, 0, 0, 0, 0], on, [F, T, F, F, F, T], on, off) == []           # no entry on a must-be-flat bar


def test_session_flat():
    m = pd.concat([mins("2024-03-05 08:00", 540, seed=5), mins("2024-07-03 08:00", 315, seed=6)], ignore_index=True)
    for tf in (1, 5, 15):
        b = D.make_bars(m, tf); en, fl = S.windows(b, "S1")
        d1 = b["cal"] == b["cal"][0]
        assert b["mod"][fl & d1 & (b["mod"] < 960)].tolist() == [960 - tf]
        assert b["mod"][en].min() == 570 and b["mod"][en].max() == (955 - tf if tf < 15 else 930)
        i = np.flatnonzero(fl & ~d1)[0]
        assert b["mod"][i] == 795 - tf                       # data ends 13:15 -> flat at its last bar
        for z in (0.5, 1.0):
            pos, ei, xi, sd = S.simulate(b, 10, z, "S1", "F0", "L", w=20)
            assert (b["cal"][ei] == b["cal"][xi]).all() and (b["mod"][xi] + tf <= 960).all()
            assert (b["mod"][ei] >= 570).all()


def test_daily_filter_prev_day_only():
    ms = [mins(f"{d.date()} 10:00", 3, 100.0 + i) for i, d in enumerate(pd.bdate_range("2024-01-02", periods=30))]
    m = pd.concat(ms, ignore_index=True); b = D.make_bars(m, 1)
    tr = D.day_trend(b)
    assert (tr[:21 * 3] == 0).all() and (tr[21 * 3:] == 1).all()
    m2 = m.copy(); m2.loc[25 * 3:25 * 3 + 2, ["open", "high", "low", "close"]] = 1.0
    t2 = D.day_trend(D.make_bars(m2, 1))
    assert (t2[25 * 3:26 * 3] == 1).all() and (t2[26 * 3:27 * 3] == -1).all()   # own day unaffected, next day is


def test_book():
    m = mins("2024-03-05 10:00", 5); c = np.array([100., 101., 103., 102., 105.])
    b = D.make_bars(m, 1); b["c"] = c
    d, dp, dpc, _ = S.book(b, np.array([1]), np.array([3]), np.array([1], np.int8), 1.0)
    assert abs(dp.sum() - (102 - 101 - 1.0)) < 1e-9            # filled at the signal bar's close
    d, dp, _, _ = S.book(b, np.array([1]), np.array([3]), np.array([-1], np.int8), 0.0)
    assert abs(dp.sum() + 1) < 1e-9


def test_hole():
    m = pd.concat([mins("2024-03-05 10:00", 5), mins("2024-03-15 10:00", 5)], ignore_index=True)
    b = D.make_bars(m, 1)
    assert np.flatnonzero(S.windows(b, "S2")[1]).tolist() == [4, 9]


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok", n)
