"""Shared option helpers for v3 (same-day option minute bars cached by v3_data_train2_v1.py). Amendment 3 (code audits by Qwen and Kimi).
Minute index mi = minutes after 09:30 (option bars carry the START minute); the option bar right after the SPY decision at SPY index j is mi = j + 1."""
import os
import numpy as np
OD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "su_out", "opt"); CACHE = {}; FEE = 0.015
def day(d):
    if d not in CACHE:
        f = os.path.join(OD, f"{d}.npz"); CACHE.clear(); CACHE[d] = dict(np.load(f)) if os.path.exists(f) else None
    return CACHE[d]


def last_print(Z, i, mi, back=15):                                                               # last traded price (bar high as a cautious proxy of its close is not stored: use the bar's open/high/low mid) strictly BEFORE minute mi
    for x in range(mi - 1, max(mi - 1 - back, -1), -1):
        b = Z["bars"][i, x]
        if np.isfinite(b[1]): return float((b[1] + b[2]) / 2)
    return None


def pick(Z, S, side, mi, itm=0.0):
    """Strike chosen from contracts that traded in the 15 minutes BEFORE the decision (known then): calls at or just below S (0-0.3% in the money), puts at or just above;
    if none inside the band, the nearest such contract (logged by the caller as 'outside band'). Returns (index, inside_band) or None."""
    r = "C" if side > 0 else "P"; seen = np.isfinite(Z["bars"][:, max(mi - 15, 0):mi, 1]).any(1) if mi > 0 else np.zeros(len(Z["strike"]), bool)
    idx = np.flatnonzero((Z["right"] == r) & seen)
    if not len(idx): return None
    K = Z["strike"][idx]; tgt = S * (1 - side * itm)
    good = idx[(side * (tgt - K) >= 0) & (side * (tgt - K) <= 0.003 * S)] if itm == 0 else idx
    cand = good if len(good) else idx; return int(cand[np.argmin(np.abs(Z["strike"][cand] - tgt))]), bool(len(good)) or itm > 0


def entry(Z, i, mi):                                                                             # entry only in the minute after the signal (no lag): (pessimistic = high, optimistic = open) or None
    b = Z["bars"][i, mi] if mi < 390 else None
    return (float(b[1]), float(b[0])) if b is not None and np.isfinite(b[1]) else None


def exit_(Z, i, mi, K, side, spy_close):                                                         # first print from minute mi on (pessimistic = low, optimistic = open); none left that day: worth exercised at the close
    for x in range(mi, 390):
        b = Z["bars"][i, x]
        if np.isfinite(b[1]): return float(b[2]), float(b[0]), x, "print"
    v = max(side * (spy_close - K), 0.0); return v, v, 390, "expiry_value"


def run_legs(Z, i, K, side, legs, spy_close):
    """legs: list of (entry_mi, exit_mi) in order; a later leg is taken only if its entry minute is after the previous leg's actual exit minute.
    Returns dict: total pnl (pessimistic / optimistic), first entry prices, actual last exit minute, flags."""
    pp = po = 0.0; first = None; end = -1; flags = []
    for n, (a, b) in enumerate(legs):
        if a <= end: flags.append(f"leg{n}_overlap_skipped"); continue
        e = entry(Z, i, a)
        if e is None: flags.append(f"leg{n}_no_entry_print"); continue
        x = exit_(Z, i, max(b, a + 1), K, side, spy_close)
        if x[3] != "print": flags.append(f"leg{n}_{x[3]}")
        pp += x[0] - e[0] - FEE; po += x[1] - e[1] - FEE; end = x[2]
        if first is None: first = e
    return dict(pnl_p=pp, pnl_o=po, first=first, end=end, flags=flags)
