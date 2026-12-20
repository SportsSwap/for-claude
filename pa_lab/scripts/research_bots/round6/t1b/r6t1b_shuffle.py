"""R6-T1b day-shuffle helpers (round 3 D1's null for daily bars): from `start` on, every day takes the moves of the
source day idx[t] (gap from its prior close and high/low/close against its open); prices are rebuilt from the last
real close. Side series without opens (ETF closes) take the source day's close-to-close return and high/low ratios."""
import numpy as np


def shuffle_days(o, h, l, c, start, idx):
    o, h, l, c = (np.asarray(a, float) for a in (o, h, l, c))
    g = np.r_[0.0, np.log(o[1:] / c[:-1])]
    hh, ll, cc = np.log(h / o), np.log(l / o), np.log(c / o)
    seg = np.arange(start, len(c)); s = np.asarray(idx)[seg]
    o2, h2, l2, c2 = o.copy(), h.copy(), l.copy(), c.copy()
    logc = np.log(c[start - 1]) + np.cumsum(g[s] + cc[s])
    logo = logc - cc[s]
    o2[seg] = np.exp(logo); c2[seg] = np.exp(logc); h2[seg] = np.exp(logo + hh[s]); l2[seg] = np.exp(logo + ll[s])
    return o2, h2, l2, c2


def shuffle_closes(c, h, l, start, idx):
    c, h, l = (np.asarray(a, float) for a in (c, h, l))
    r = np.r_[0.0, np.log(c[1:] / c[:-1])]
    seg = np.arange(start, len(c)); s = np.asarray(idx)[seg]
    c2, h2, l2 = c.copy(), h.copy(), l.copy()
    c2[seg] = np.exp(np.log(c[start - 1]) + np.cumsum(r[s]))
    h2[seg] = c2[seg] * h[s] / c[s]; l2[seg] = c2[seg] * l[s] / c[s]
    return c2, h2, l2
