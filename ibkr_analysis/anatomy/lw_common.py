"""Shared pieces for the LW / PX scripts (PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md).
push_moments(): the wick map's registered SPY 5m push moments, re-derived with the audited code (z = 1.25), asserted = 27,070 for SPY.
Px / outcome_y(): the wick map's u and label machinery (H = 15) for every row. Nothing here is run on import."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault("WM_Z", "1.25")
import wm_lib as W
assert W.Z == 1.25
_DATA = {}


def data(sym):
    if sym not in _DATA: _DATA[sym] = W.load(sym)[0]
    return _DATA[sym]


class Px:
    def __init__(self, r):
        r = r.reset_index(drop=True)
        pv = r.pivot_table(index="di", columns="m", values="close").reindex(columns=range(571, 961))
        self.days = pv.index.to_numpy(); self.row = {d: i for i, d in enumerate(self.days)}; self.CM = pv.to_numpy(float)
        self.HM = r.pivot_table(index="di", columns="m", values="high").reindex(index=pv.index, columns=range(571, 961)).to_numpy(float)
        self.LM = r.pivot_table(index="di", columns="m", values="low").reindex(index=pv.index, columns=range(571, 961)).to_numpy(float)
        self.cs = np.isfinite(self.CM).cumsum(1); self.era = np.where(self.days <= 20201222, 1, 2); self._u = {}

    def U(self, H):
        if H in self._u: return self._u[H]
        D = np.full_like(self.CM, np.nan); n = self.CM.shape[1]
        for j in range(n):
            if j + 1 + H < n: D[:, j] = self.CM[:, j + 1 + H] - self.CM[:, j + 1]
        out = np.full_like(D, np.nan); sq = pd.DataFrame(D ** 2)
        for e in (1, 2):
            ix = np.where(self.era == e)[0]
            if len(ix): out[ix] = np.sqrt(sq.iloc[ix].rolling(20, min_periods=20).mean().shift(1).to_numpy())
        self._u[H] = out; return out


def push_moments(sym):
    """the wick map's 5m push moments (moments() of wm_run_train2_v1.py, z = 1.25, 5m, off 0, real highs / lows)"""
    r = data(sym); a = W.features(W.bars(r, 5), same_session=True, floor=0.0); lo, hi = W.WIN["5m"]
    m = a[a["push"] & a["atr"].notna() & (a["atr"] > 0) & np.isfinite(a["dist"]) & (a["m"] >= lo) & (a["m"] <= hi)].copy()
    sess = a.groupby("era")["di"].transform(lambda x: x.rank(method="dense")); m = m[sess.loc[m.index] >= 23]
    px = Px(r); k = 5; E = np.minimum(960, 570 + k * (m["b"].to_numpy() + 1)); lo_ = np.maximum(570, E - 4 * k)
    dr = m["di"].map(px.row).to_numpy(); got = px.cs[dr, E - 571] - np.where(lo_ > 570, px.cs[dr, np.maximum(lo_, 571) - 571], 0)
    m = m[(E - lo_) - got <= 2]; v = W.vol_regime(r); m = W.regime_at(m, v); m = m[m["v"].notna()].copy()
    return m[["di", "m", "s", "era", "cls", "dist", "v"]].reset_index(drop=True)


def outcome_y(rows, sym, H=15):
    """y = (close of t+1+H - close of t+1) / uH, clipped +-4, for rows with di, m; NaN where a minute or u is missing"""
    px = Px(data(sym)); U = px.U(H); y = np.full(len(rows), np.nan); raw = np.full(len(rows), np.nan)
    for i, (d, mm) in enumerate(zip(rows["di"].to_numpy(), rows["m"].to_numpy())):
        dr = px.row.get(d)
        if dr is None: continue
        j1 = mm + 1 - 571; jE = mm + 1 + H - 571
        if jE > 389: continue
        c1, cE, u = px.CM[dr, j1], px.CM[dr, jE], U[dr, mm - 571]
        if np.isfinite(c1) and np.isfinite(cE) and np.isfinite(u) and u > 0: raw[i] = (cE - c1) / u
    y = np.clip(raw, -4, 4); return y, raw
