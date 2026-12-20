"""R6-T3 core: 5-minute bars, session table, prior-day lookups, honest fills in the walker, slot-shuffle copy."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts" / "research_bots" / "round6" / "t3"))
sys.path.insert(0, str(HERE / "scripts"))
import r6t3_bars as B  # noqa: E402
import r6t3_ind as I  # noqa: E402
import r6t3_sim as M  # noqa: E402
import r6t3_luck as L  # noqa: E402

NY = "America/New_York"


def mins(start_ny, end_ny, price=None):
    idx = pd.date_range(start_ny, end_ny, freq="1min", tz=NY, inclusive="left")
    p = np.arange(len(idx)) * 0.25 + 100.0 if price is None else np.full(len(idx), float(price))
    return pd.DataFrame({"ts_event": idx.tz_convert("UTC"), "open": p, "high": p + 0.5, "low": p - 0.5, "close": p,
                         "volume": np.ones(len(idx))})


def test_base_bars_5m_sessions_and_cash_flags():
    m = mins("2024-01-08 18:00", "2024-01-09 17:00")
    b = B.base_bars(m)
    assert len(b) == 276 and b.sess.nunique() == 1
    rth = dict(zip(b.tod_end, b.rth))
    assert rth[575] and not rth[570] and rth[960] and not rth[965]
    assert b.v.iloc[0] == 5
    t = B.tf_bars(b, 60)
    assert t.tod_end.iloc[0] == 19 * 60 and (t.tod_end == 600).any() and (t.tod_end == 960).any()


def test_session_table_opening_range_and_1030_close():
    m = mins("2024-01-08 18:00", "2024-01-09 17:00")
    b = B.base_bars(m)
    st = B.session_table(b)
    # minute bars rise 0.25 a minute; 09:30 is minute 930 after 18:00 (15.5 h)
    o930 = 100.0 + 15.5 * 60 * 0.25
    assert st.rth_o.iloc[0] == o930
    assert st.or_h.iloc[0] == o930 + 14 * 0.25 + 0.5          # high of the 09:44 minute
    assert st.c1030.iloc[0] == o930 + 59 * 0.25
    assert st.rth_c.iloc[0] == o930 + (6.5 * 60 - 1) * 0.25
    assert st.n_first_hour.iloc[0] == 12


def test_prior_index_is_strictly_before():
    d = np.array([10, 11, 12])
    assert list(B.prior_index(d, [10, 11, 12, 13])) == [-1, 0, 1, 2]


def test_daily_splice_scales_yahoo_part():
    st = pd.DataFrame({"sess": [100, 101], "rth_c": [50.0, 51.0], "rth_h": [52.0, 53.0], "rth_l": [49.0, 50.0]})
    y = pd.DataFrame({"date": [pd.Timestamp(dt.date.fromordinal(x)) for x in (98, 99, 100)],
                      "close": [10.0, 20.0, 25.0]})
    dd, dc, dh, dl, off = B.daily_series(st, y)
    assert off == 2 and list(dd) == [98, 99, 100, 101]
    assert np.allclose(dc, [20.0, 40.0, 50.0, 51.0])
    assert np.isnan(dh[0]) and dh[2] == 52.0


# ------------------------------------------------------------------ walker
def book_from(o, h, l, c, rth=None, sess=None, tf_every=1):
    n = len(c)
    base = pd.DataFrame({"o": o, "h": h, "l": l, "c": c, "sess": np.zeros(n, int) if sess is None else sess,
                         "rth": np.ones(n, bool) if rth is None else rth})
    tb = pd.DataFrame({"last_b": np.arange(tf_every - 1, n, tf_every)})
    return M.Book(base, tb)


def sig(j, sd, **kw):
    n = len(j)
    out = {"j": np.array(j), "sd": np.array(sd)}
    for k in ("level", "cancel", "stop", "dist", "tgt"):
        out[k] = np.asarray(kw.get(k, np.full(n, np.nan)), float)
    return out


def ver(n, **kw):
    v = {"kind": 0, "live": 0, "tR": 0.0, "trail": np.zeros(n), "use_trail": False, "xl": np.zeros(n, bool),
         "xs": np.zeros(n, bool), "tcap": 0, "eod": False}
    v.update(kw)
    return v


def test_close_entry_and_stop_on_touch():
    c = np.array([100, 101, 100, 98, 97.0])
    h, l = c + 0.5, c - 0.5
    l[3] = 95.0
    bk = book_from(c, h, l, c)
    tr = M.run(bk, sig([1], [1], dist=[5.0]), ver(5))
    assert tr[0, 3] == 101 and tr[0, 4] == 96.0 and tr[0, 6] == 0     # entry at close; stop at 96 touched


def test_stop_gap_fills_at_open():
    c = np.array([100, 101, 100, 90, 90.0])
    o = c.copy(); o[3] = 91.0
    bk = book_from(o, c + 0.5, c - 0.5, c)
    tr = M.run(bk, sig([1], [1], dist=[5.0]), ver(5))
    assert tr[0, 4] == 91.0 and tr[0, 6] == 0


def test_target_needs_one_tick_through_touch_variant_fills():
    c = np.array([100, 100, 100, 100, 100.0])
    h = c + 0.5; l = c - 0.5
    h[2] = 102.0                                                       # target 102 only touched
    bk = book_from(c, h, l, c)
    s = sig([0], [1], dist=[2.0])
    tr = M.run(bk, s, ver(5, tR=1.0))
    assert tr[0, 6] != 1                                               # not filled on a touch
    trT = M.run(bk, s, ver(5, tR=1.0), through=False)
    assert trT[0, 4] == 102.0 and trT[0, 6] == 1


def test_stop_entry_cancelled_and_filled():
    c = np.array([100, 100, 99, 99, 99.0])
    h = c + 0.5; l = c - 0.5
    bk = book_from(c, h, l, c)
    # buy stop at 101 never reached; low breaks cancel 99.5 at bar 1? cancel 99.4 broken at bar 2 (low 98.5)
    tr = M.run(bk, sig([0], [1], level=[101.0], cancel=[99.4], dist=[2.0]), ver(5, kind=1, live=3))
    assert len(tr) == 0
    h2 = h.copy(); h2[1] = 102.0
    bk2 = book_from(c, h2, l, c)
    tr2 = M.run(bk2, sig([0], [1], level=[101.0], cancel=[99.4], dist=[2.0]), ver(5, kind=1, live=3))
    assert tr2[0, 0] == 1 and tr2[0, 3] == 101.0


def test_signal_exit_time_cap_and_eod():
    n = 6
    c = np.full(n, 100.0)
    bk = book_from(c, c + 0.5, c - 0.5, c)
    xl = np.zeros(n, bool); xl[3] = True
    tr = M.run(bk, sig([0], [1], dist=[5.0]), ver(n, xl=xl))
    assert tr[0, 1] == 3 and tr[0, 6] == 2
    tr = M.run(bk, sig([0], [1], dist=[5.0]), ver(n, tcap=2))
    assert tr[0, 1] == 2 and tr[0, 6] == 3
    rth = np.array([1, 1, 1, 1, 0, 0], bool)
    bk = book_from(c, c + 0.5, c - 0.5, c, rth=rth)
    tr = M.run(bk, sig([0], [1], dist=[5.0]), ver(n, eod=True))
    assert tr[0, 1] == 3 and tr[0, 6] == 4                             # last cash bar of the session


def test_daily_pnl_marks_session_closes_and_costs():
    c = np.array([100, 101, 102, 103.0])
    sess = np.array([0, 0, 1, 1])
    bk = book_from(c, c, c, c, sess=sess)
    tr = np.array([[0, 3, 1, 100.0, 103.0, 1.0, 1, 0]])
    d = M.daily(tr, bk.c, bk.sessidx, bk.sess_last_b, 2, 0, 1.0)
    assert np.allclose(d, [1.0, 2.0 - 1.0])


def test_slot_shuffle_copy_matches_lab_checks():
    import lab_checks as lc
    rng1, rng2 = np.random.default_rng(5), np.random.default_rng(5)
    n = 400
    x = np.cumsum(np.random.default_rng(1).normal(0, 1, n)) + 1000
    o, h, l, c = x, x + 1, x - 1, x + 0.3
    day = np.arange(n) // 20
    k = np.arange(n) % 20
    a = lc.slot_shuffle(o, h, l, c, day, k, 1, rng1)
    b, idx = L.slot_shuffle_idx(o, h, l, c, day, k, 1, rng2)
    for u, w in zip(a, b):
        assert np.allclose(u, w)
    assert idx[0] == 0 and set(k[idx[1:]] == k[1:]) == {True}


def test_rearm_and_indicators():
    import r6t3_ideas as D
    cond = np.array([1, 1, 0, 1, 0, 1], bool)
    rearm = np.array([0, 0, 0, 0, 1, 0], bool)
    out = D.rearm_first(cond, rearm, np.ones(6, bool))
    assert list(out) == [True, False, False, False, False, True]
    x = np.arange(1.0, 41.0)
    pb = I.pctb(x, 20, 2.0)
    assert np.isclose(pb[-1], (40 - (30.5 - 2 * np.std(x[-20:]))) / (4 * np.std(x[-20:]))) and np.isnan(pb[10])
    vw, dev = I.rolling_vwap(np.full(5, 11.0), np.full(5, 9.0), np.full(5, 10.0), np.ones(5), 3)
    assert np.isclose(vw[-1], 10.0) and np.isclose(dev[-1], 0.0)


def test_trade_closed_before_a_hole_in_the_data():
    c = np.array([100, 101, 102, 150, 151.0])
    sess = np.array([735000, 735001, 735001, 735100, 735100])       # 99-day hole after the second session
    bk = book_from(c, c + 0.5, c - 0.5, c, sess=sess)
    tr = M.run(bk, sig([0], [1], dist=[5.0]), ver(5, tR=1.0))
    assert tr[0, 1] == 2 and tr[0, 4] == 102.0 and tr[0, 6] == 5
