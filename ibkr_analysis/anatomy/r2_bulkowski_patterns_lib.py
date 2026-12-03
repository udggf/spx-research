#!/usr/bin/env python3
"""Reversal scorecard R2, part 1 (`r2_bulkowski_patterns_lib.py`): Bulkowski's five best-ranked reversal candles, coded on 1-, 5- and
15-minute SPY bars, each read from bars that are complete at the decision minute. Owner, 3 Dec 2026: "Yep" to adding them as votes.
Run as a script it COUNTS how often each pattern is present at the push extremes of plan R1 (no outcome is read): whether they are
frequent enough to be votes. Definitions (fixed; "long" = body above the average body of the 20 bars before, "small" = below half of it):
  three-line strike  three candles one colour with closes moving one way, then one candle of the other colour that opens beyond the
                     third close and closes beyond the first open (Bulkowski: reverses, whichever way theory says)
  three crows        three long candles against the push, each opening inside the body before and closing in the outer quarter of its range
  evening / morning  long candle with the push, small candle whose body sits beyond the first body, long candle against the push
  star               that closes beyond the middle of the first body
  abandoned baby     the same with a doji (body at most a tenth of the range) whose whole range sits beyond the first and third candles
Every pattern is taken in the direction that opposes the push (for an up push: the bearish form)."""
import os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import n6_inputs_lib as L

NAMES = ["three-line strike", "three crows", "evening/morning star", "abandoned baby"]


def frame_bars(rth, k):
    """Bars of k minutes inside each day, labelled by the minute their last 1-minute bar ends (complete bars only)."""
    g = (rth["m"] - 571) // k; b = rth.assign(g=g).groupby(["date", "g"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m=("m", "last"), n=("m", "size")).reset_index()
    return b[b["n"] == k].reset_index(drop=True)


def detect(b):
    """For every bar, two arrays (n, 4): pattern ending on this bar in its bearish form (a reversal of an up push) and bullish form."""
    o, h, l, c = (b[x].to_numpy(float) for x in ("o", "h", "l", "c")); body = np.abs(c - o); rg = np.maximum(h - l, 1e-6)
    avg = pd.Series(body).groupby(b["date"].to_numpy()).transform(lambda x: x.rolling(20, min_periods=10).mean().shift(1)).to_numpy()
    same_day = lambda j: (b["date"].shift(j) == b["date"]).to_numpy()  # noqa: E731
    S = lambda a, j: np.roll(a, j)  # noqa: E731
    w = c > o; k = ~w & (c < o); lng = body > avg; sml = body < 0.5 * avg; doji = body <= 0.1 * rg
    ok3 = same_day(3); ok2 = same_day(2)
    bear = np.zeros((len(b), 4), bool); bull = np.zeros((len(b), 4), bool)
    # three-line strike: 3 white rising then a black candle opening at or above the third close and closing at or below the first open (bearish outcome)
    bear[:, 0] = ok3 & S(w, 3) & S(w, 2) & S(w, 1) & (S(c, 2) > S(c, 3)) & (S(c, 1) > S(c, 2)) & k & (o >= S(c, 1)) & (c <= S(o, 3))
    bull[:, 0] = ok3 & S(k, 3) & S(k, 2) & S(k, 1) & (S(c, 2) < S(c, 3)) & (S(c, 1) < S(c, 2)) & w & (o <= S(c, 1)) & (c >= S(o, 3))
    # three crows against an up push (three black, long, each opening inside the prior body, closing in the lower quarter); mirror for a down push
    crow = lambda col, ln, op_in, cl_out: ok2 & col & S(col, 1) & S(col, 2) & ln & S(ln, 1) & S(ln, 2) & op_in & S(op_in, 1) & cl_out & S(cl_out, 1) & S(cl_out, 2)  # noqa: E731
    inb = lambda: (o <= np.maximum(S(o, 1), S(c, 1))) & (o >= np.minimum(S(o, 1), S(c, 1)))  # noqa: E731
    bear[:, 1] = crow(k, lng, inb(), (c - l) / rg <= 0.25) & (c < S(c, 1)) & (S(c, 1) < S(c, 2))
    bull[:, 1] = crow(w, lng, inb(), (h - c) / rg <= 0.25) & (c > S(c, 1)) & (S(c, 1) > S(c, 2))
    # evening star (bearish) / morning star (bullish)
    mid1 = (S(o, 2) + S(c, 2)) / 2.0
    bear[:, 2] = ok2 & S(w, 2) & S(lng, 2) & S(sml, 1) & (np.minimum(S(o, 1), S(c, 1)) > S(c, 2)) & k & lng & (c < mid1)
    bull[:, 2] = ok2 & S(k, 2) & S(lng, 2) & S(sml, 1) & (np.maximum(S(o, 1), S(c, 1)) < S(c, 2)) & w & lng & (c > mid1)
    # abandoned baby: doji whose whole range is beyond the first and third candles
    bear[:, 3] = ok2 & S(w, 2) & S(doji, 1) & (S(l, 1) > S(h, 2)) & (S(l, 1) > h) & k
    bull[:, 3] = ok2 & S(k, 2) & S(doji, 1) & (S(h, 1) < S(l, 2)) & (S(h, 1) < l) & w
    return bear, bull


def at_decisions(dt, tm, s, rth):
    """(n, 3 frames, 4 patterns): the pattern against the push, on the last complete 1-, 5- and 15-minute bar at each decision."""
    out = np.zeros((len(dt), 3, 4), bool); di = L.date_int(rth["date"])
    for fi, k in enumerate((1, 5, 15)):
        b = frame_bars(rth, k); bear, bull = detect(b); bk = L.date_int(b["date"]) * 1000 + b["m"].to_numpy(np.int64)
        j = np.searchsorted(bk, dt * 1000 + tm, side="right") - 1; ok = (j >= 0) & (bk[np.maximum(j, 0)] // 1000 == dt)
        out[ok, fi] = np.where((s[ok] > 0)[:, None], bear[j[ok]], bull[j[ok]])
    return out


if __name__ == "__main__":
    D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); Z = np.load(os.path.join(HERE, "ag_n6_inputs.npz"))
    dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); X = Z["X1"].astype(np.float64)
    N = {n: i for i, n in enumerate(str(x) for x in Z["stage1_names"])}; b5 = X[:, N["m_b5_pos"]]; s = np.sign(b5)
    push = (sym == 0) & (np.abs(b5) >= 1.0) & (s * X[:, N["m_rsi6_5m"]] >= 0.8) & (s * X[:, N["c_body5m"]] > 0)
    rows = np.where(push)[0]; P = at_decisions(dt[rows], tm[rows], s[rows], L.load_rth("SPY"))
    allr = np.where(sym == 0)[0]; Pa = at_decisions(dt[allr], tm[allr], s[allr], L.load_rth("SPY"))
    print("SPY push extremes: %d (all SPY decisions %d). Counts only, no outcome read." % (len(rows), len(allr)))
    for fi, k in enumerate((1, 5, 15)):
        print("  %2d-minute bars: %s" % (k, ", ".join("%s %d (%.2f%% of all decisions)" % (NAMES[p], P[:, fi, p].sum(), 100 * Pa[:, fi, p].mean()) for p in range(4))))
    print("  any pattern on any frame at a push extreme: %d of %d" % (P.any(axis=(1, 2)).sum(), len(rows)))
