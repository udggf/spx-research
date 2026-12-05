"""Shared option helpers for v3 (same-day option minute bars cached by v3_data_train2_v1.py)."""
import os
import numpy as np
OD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "su_out", "opt"); CACHE = {}
def day(d):
    if d not in CACHE:
        f = os.path.join(OD, f"{d}.npz"); CACHE.clear(); CACHE[d] = dict(np.load(f)) if os.path.exists(f) else None
    return CACHE[d]


def pick(Z, S, side, mi, itm=0.0):                                                               # calls at or just below S (0-0.3% in the money), puts at or just above; must have traded in the entry minute
    r = "C" if side > 0 else "P"; idx = np.flatnonzero((Z["right"] == r) & np.isfinite(Z["bars"][:, mi, 1]))
    if not len(idx): return None
    K = Z["strike"][idx]; tgt = S * (1 - side * itm)
    good = idx[(side * (tgt - K) >= 0) & (side * (tgt - K) <= 0.003 * S)] if itm == 0 else idx
    cand = good if len(good) else idx; return int(cand[np.argmin(np.abs(Z["strike"][cand] - tgt))])


def fill(Z, i, mi, buy, lag=3):                                                                  # first minute from mi (up to lag later) with a print: (pessimistic, optimistic, minute)
    for x in range(mi, min(mi + lag + 1, 390)):
        b = Z["bars"][i, x]
        if np.isfinite(b[1]): return (float(b[1]) if buy else float(b[2])), float(b[0]), x
    return None
