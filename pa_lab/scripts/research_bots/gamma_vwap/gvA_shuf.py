"""Slot shuffle for gvA: a minute's price move and its activity are swapped together within the same clock minute and
calendar year (intraday11's Shuffler, on the regular-hours grid, plus the activity). Each day keeps its own open gap."""
import numpy as np

import gvA_core as G


class Shuf(G.K.Shuffler):
    def __init__(self, g):
        super().__init__(g)
        self.half = g["half"]
        self.v = g["v"].ravel()

    def draw(self, seed):
        rng = np.random.default_rng(seed)
        idx = np.empty(len(self.order), np.int64)
        idx[self.order] = self.order[self.base + (rng.random(len(self.order)) * self.size).astype(np.int64)]
        out = super().draw(np.random.default_rng(seed))             # same seed -> the same idx inside
        out["v"] = self.v[idx].reshape(self.shape)
        out["half"] = self.half
        out["idx"] = idx
        return out
