r"""Nison candlestick patterns, book version - rules from the chapter extracts (Dashboard V.01 ...\references\source_chapters,
chapters 4-8). Recorded as CONTEXT only (owner 21 Nov: record all, test them with location / trend / volume in Layer 4).
Where the book gives no number, an OPERATIONAL default is used and marked [op]:
  long body  [op] body >= 1.3 x median body of the previous 20 candles;  small body [op] body <= 0.6 x that median
  doji       [op] |close - open| <= 0.1 x ATR(14)  (ch. 8: "a small percentage of the ATR")
  near/equal [op] within 0.1 x ATR(14)              near high/low of the candle [op] within 20% of its range
  trend      = frozen Layer 1 state of the same timeframe at the pattern's FIRST candle (single candles: the candle before)
Every pattern is flagged on the bar where it is COMPLETE (its last candle), so nothing looks ahead.
"""
import numpy as np
import pandas as pd

CODES = {  # code: (name, chapter, expected direction +1 up / -1 down / 0 none)
    "HAM": ("hammer", 4, 1), "HM": ("hanging man", 4, -1), "HM+": ("hanging man confirmed (next candle closes below its body)", 4, -1),
    "BE": ("bullish engulfing", 4, 1), "SE": ("bearish engulfing", 4, -1),
    "DCC": ("dark-cloud cover", 4, -1), "PRC": ("piercing pattern", 4, 1),
    "MS": ("morning star", 5, 1), "ES": ("evening star", 5, -1), "DJS_T": ("doji star after a rise", 5, -1), "DJS_B": ("doji star after a fall", 5, 1),
    "SS": ("shooting star", 5, -1), "IH": ("inverted hammer", 5, 1), "IH+": ("inverted hammer confirmed (next candle opens/closes above body)", 5, 1),
    "HAR_B": ("bullish harami", 6, 1), "HAR_S": ("bearish harami", 6, -1), "HX_B": ("bullish harami cross", 6, 1), "HX_S": ("bearish harami cross", 6, -1),
    "TWT": ("tweezers top", 6, -1), "TWB": ("tweezers bottom", 6, 1),
    "BH_B": ("bullish belt-hold", 6, 1), "BH_S": ("bearish belt-hold", 6, -1),
    "UG2C": ("upside-gap two crows", 6, -1), "3BC": ("three black crows", 6, -1), "3WS": ("three advancing white soldiers", 6, 1),
    "CA_B": ("bullish counterattack", 6, 1), "CA_S": ("bearish counterattack", 6, -1),
    "RW": ("rising window (gap up)", 7, 1), "FW": ("falling window (gap down)", 7, -1),
    "R3M": ("rising three methods", 7, 1), "F3M": ("falling three methods", 7, -1),
    "SL_B": ("bullish separating line", 7, 1), "SL_S": ("bearish separating line", 7, -1),
    "DJ_N": ("northern doji (doji after a rise)", 8, -1), "DJ_S": ("southern doji (doji after a fall)", 8, 1),
    "LLD": ("long-legged doji", 8, 0), "GD": ("gravestone doji", 8, -1), "DD": ("dragonfly doji", 8, 1),
    "TS_T": ("tri-star top", 8, -1), "TS_B": ("tri-star bottom", 8, 1),
}


def sh(x, k, fill=np.nan):
    """value k bars ago (k > 0)"""
    out = np.empty_like(x, dtype=float); out[:k] = fill; out[k:] = x[:-k]
    return out


def detect(o, h, l, c, state):
    """o, h, l, c, state: 1-D arrays of one continuous bar series. Returns dict code -> bool array (flag on completion bar)."""
    n = len(c)
    B, R = np.abs(c - o), h - l
    U, Lw = h - np.maximum(o, c), np.minimum(o, c) - l
    bh, bl = np.maximum(o, c), np.minimum(o, c)
    pc = sh(c, 1)
    tr = np.maximum(R, np.maximum(np.abs(h - pc), np.abs(l - pc))); tr[0] = R[0]
    atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().values
    typB = pd.Series(B).rolling(20).median().shift(1).values
    typR = pd.Series(R).rolling(20).median().shift(1).values
    tol = 0.1 * atr
    Rs = np.where(R > 0, R, np.nan)
    long_, small = B >= 1.3 * typB, B <= 0.6 * typB
    doji = B <= 0.1 * atr
    bull, bear = c > o, c < o
    tr1 = sh(state.astype(float), 1, 0)          # trend before a single candle
    up1, dn1 = tr1 > 0, tr1 < 0
    S = lambda x, k: sh(x.astype(float), k, 0).astype(bool)
    V = lambda x, k: sh(x, k)
    F = {}
    # ---- chapter 4
    umb = (B <= 0.3 * Rs) & (Lw >= 2 * B) & (U <= 0.1 * Rs) & ~doji
    F["HAM"] = umb & dn1; F["HM"] = umb & up1
    F["HM+"] = S(F["HM"], 1) & (c < V(bl, 1))
    t2 = sh(state.astype(float), 2, 0)            # trend at / before the first of two candles (state of candle t-1)
    st1 = sh(state.astype(float), 1, 0)
    covers = (bh > V(bh, 1)) & (bl < V(bl, 1))
    F["BE"] = S(bear, 1) & bull & covers & (st1 < 0); F["SE"] = S(bull, 1) & bear & covers & (st1 > 0)
    mid1 = (V(o, 1) + V(c, 1)) / 2
    F["DCC"] = S(bull & long_, 1) & bear & (o > V(c, 1)) & (c < mid1) & (c > V(o, 1)) & (st1 > 0)
    F["PRC"] = S(bear & long_, 1) & bull & (o < V(c, 1)) & (c > mid1) & (c < V(o, 1)) & (st1 < 0)
    # ---- chapter 5
    gap_up = bl > V(bh, 1); gap_dn = bh < V(bl, 1)            # real-body gaps vs previous candle
    st2 = sh(state.astype(float), 2, 0)
    mid2 = (V(o, 2) + V(c, 2)) / 2
    F["MS"] = S(bear & long_, 2) & S(small & gap_dn, 1) & bull & (c > mid2) & (st2 < 0)
    F["ES"] = S(bull & long_, 2) & S(small & gap_up, 1) & bear & (c < mid2) & (st2 > 0)
    F["DJS_T"] = S(bull & long_, 1) & doji & gap_up & (st1 > 0)
    F["DJS_B"] = S(bear & long_, 1) & doji & gap_dn & (st1 < 0)
    inv = (B <= 0.3 * Rs) & (U >= 2 * B) & (Lw <= 0.1 * Rs) & ~doji
    F["SS"] = inv & up1; F["IH"] = inv & dn1
    F["IH+"] = S(F["IH"], 1) & ((o > V(bh, 1)) | (c > V(bh, 1)))
    # ---- chapter 6
    inside = (np.maximum(o, c) < V(bh, 1)) & (np.minimum(o, c) > V(bl, 1))
    F["HAR_S"] = S(bull & long_, 1) & small & inside & ~doji & (st1 > 0)
    F["HAR_B"] = S(bear & long_, 1) & small & inside & ~doji & (st1 < 0)
    F["HX_S"] = S(bull & long_, 1) & doji & inside & (st1 > 0)
    F["HX_B"] = S(bear & long_, 1) & doji & inside & (st1 < 0)
    F["TWT"] = (np.abs(h - V(h, 1)) <= tol) & (st1 > 0); F["TWB"] = (np.abs(l - V(l, 1)) <= tol) & (st1 < 0)
    F["BH_B"] = bull & long_ & (o - l <= tol) & (h - c <= 0.2 * Rs) & dn1
    F["BH_S"] = bear & long_ & (h - o <= tol) & (c - l <= 0.2 * Rs) & up1
    F["UG2C"] = S(bull & long_, 2) & S(bear, 1) & (V(c, 1) > V(c, 2)) & bear & (o > V(o, 1)) & (c < V(c, 1)) & (st2 > 0)
    near_low, near_high = (c - l) <= 0.2 * Rs, (h - c) <= 0.2 * Rs
    in_prev = lambda k: (V(o, k) < V(bh, k + 1)) & (V(o, k) > V(bl, k + 1))
    blk = bear & long_ & near_low; wht = bull & long_ & near_high
    F["3BC"] = S(blk, 2) & S(blk, 1) & blk & in_prev(1) & (o < V(bh, 1)) & (o > V(bl, 1)) & (V(c, 1) < V(c, 2)) & (c < V(c, 1)) & (st2 > 0)
    F["3WS"] = S(wht, 2) & S(wht, 1) & wht & in_prev(1) & (o < V(bh, 1)) & (o > V(bl, 1)) & (V(c, 1) > V(c, 2)) & (c > V(c, 1)) & (st2 <= 0)
    F["CA_B"] = S(bear & long_, 1) & bull & (o < V(c, 1)) & (np.abs(c - V(c, 1)) <= tol) & (st1 < 0)
    F["CA_S"] = S(bull & long_, 1) & bear & (o > V(c, 1)) & (np.abs(c - V(c, 1)) <= tol) & (st1 > 0)
    # ---- chapter 7
    F["RW"] = l > V(h, 1); F["FW"] = h < V(l, 1)
    r3, f3 = np.zeros(n, bool), np.zeros(n, bool)
    for N in range(2, 6):                                   # 2-5 small candles inside the first long candle's range
        k0 = N + 1                                          # first candle is k0 bars ago
        okr = S(bull & long_, k0) & (sh(state.astype(float), k0, 0) > 0) & bull & long_ & (c > V(c, k0))
        okf = S(bear & long_, k0) & (sh(state.astype(float), k0, 0) < 0) & bear & long_ & (c < V(c, k0))
        for j in range(1, N + 1):
            inr = S(small, j) & (V(h, j) <= V(h, k0)) & (V(l, j) >= V(l, k0))
            okr &= inr; okf &= inr
        r3 |= okr; f3 |= okf
    F["R3M"], F["F3M"] = r3, f3
    F["SL_B"] = S(bear, 1) & bull & (np.abs(o - V(o, 1)) <= tol) & (st1 > 0)
    F["SL_S"] = S(bull, 1) & bear & (np.abs(o - V(o, 1)) <= tol) & (st1 < 0)
    # ---- chapter 8
    F["DJ_N"] = doji & up1; F["DJ_S"] = doji & dn1
    F["LLD"] = doji & (U >= 0.35 * Rs) & (Lw >= 0.35 * Rs) & (R >= 1.3 * typR)
    F["GD"] = doji & (Lw <= 0.1 * Rs) & (U >= 0.6 * Rs); F["DD"] = doji & (U <= 0.1 * Rs) & (Lw >= 0.6 * Rs)
    d3 = S(doji, 2) & S(doji, 1) & doji
    midb_lo, midb_hi = V(bl, 1), V(bh, 1)
    F["TS_T"] = d3 & (midb_lo > V(bh, 2)) & (midb_lo > bh) & (st2 > 0)
    F["TS_B"] = d3 & (midb_hi < V(bl, 2)) & (midb_hi < bl) & (st2 < 0)
    valid = np.isfinite(typB)
    return {k: np.nan_to_num(v.astype(float)).astype(bool) & valid for k, v in F.items()}
