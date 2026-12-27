"""Hand-made days with known answers for i11v_core (no market data)."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import i11v_core as V


def day(px=100.0):
    o = np.full((1, V.NC), px)
    return {"o": o.copy(), "h": o + .5, "l": o - .5, "c": o.copy(), "days": np.array([dt.date(2020, 1, 2).toordinal()]),
            "end": np.array([V.NC])}


def setbar(g, j, o, h, l, c):
    for k, v in zip("ohlc", (o, h, l, c)):
        g[k][0, j] = v


def t_m01():
    g = day(); setbar(g, 85, 99.8, 100.5, 99.5, 100); setbar(g, 97, 100, 102, 100, 100)       # wick only: no signal
    setbar(g, 104, 100, 102, 100, 101); setbar(g, 105, 101.5, 102, 101, 101.5)                  # 5m close 09:44 = 101
    for j in range(106, V.NC): setbar(g, j, 101.5, 102, 101, 101.5)
    setbar(g, 200, 101.5, 107.5, 101, 101.5)                                                 # target exactly: 101.5+3*2
    a, _ = V.m01(g); b, _ = V.m01(g, "tv")
    assert (a.ecol[0], a.entry[0], a.side[0], a.risk[0], a.why[0], a.exit[0]) == (105, 101.5, 1, 2.0, "close", 101.5)
    assert (b.why[0], b.exit[0], b.xcol[0]) == ("target", 107.5, 200)
    setbar(g, 85, 100.2, 100.5, 99.5, 100); a, s = V.m01(g); assert len(a) == 0 and s["disagree"] == 1


def t_i17():
    g = day(); setbar(g, 85, 100.2, 100.5, 99.5, 100); setbar(g, 90, 100, 101, 99, 100); setbar(g, 94, 100, 100, 98, 98.5)
    for j in range(95, V.NC): setbar(g, j, 98, 98.5, 97.5, 98)
    setbar(g, 150, 98, 103, 40, 98)                                                         # both levels in one minute
    a, _ = V.i17(g); b, _ = V.i17(g, "tv")
    assert (a.side[0], a.entry[0], a.risk[0], a.why[0], a.exit[0]) == (-1, 98, 3.25, "stop", 101.25)
    assert b.why[0] == "stop"                                                            # open nearer the high -> high first
    setbar(g, 150, 98, 160, 60, 98); assert V.i17(g, "tv")[0].why[0] == "target"
    setbar(g, 150, 105, 106, 104, 105); assert V.i17(g)[0].exit[0] == 105                 # gap through the stop


t_m01(); t_i17(); print("tests pass")
