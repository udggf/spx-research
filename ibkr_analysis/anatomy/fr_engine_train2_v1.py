#!/usr/bin/env python3
"""PREREG_2026-12-05_owner-full-read_v1.md: the owner's full read as one rule set. Arm A (his weights, level 1.5) and arm B (ridge-learned weights).
SPY 1-minute bars END-labelled: bar m covers clock m-1..m; index j = m - 571 (0..389). A decision at the close of bar m (clock m) enters at the
open of bar m+1 (index j+1). 5m candle q of a day ends at m = 575 + 5q (bars j = 5q..5q+4); 15m candle ends at 585 + 15q.
Modes (FR_MODE): fidelity | checks | calib | plant | real.  FR_PLANT=+1/-1 with mode plant.  Writes fr_out/."""
import os, sys, json, math
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import lw_common as LC
OUT = os.path.join(HERE, "fr_out"); os.makedirs(OUT, exist_ok=True)
MODE = os.environ.get("FR_MODE", "fidelity"); PSIGN = float(os.environ.get("FR_PLANT", "1"))
FIRST_DEC, LAST_DEC, HOLD, W = 575, 944, 15, (1.5, 1, 1, 1, 1, 1, 1)
TRAIN = lambda d: 20190101 <= d <= 20201231
JUDGE = lambda d: 20220110 <= d <= 20251119

# ---------------------------------------------------------------- data
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True)
r = r[HO.keep(r["di"].to_numpy()) & (r["di"] <= 20251119)]
if r.duplicated(["di", "m"]).any(): raise RuntimeError("duplicate bars")
DAYS_ALL = np.array(sorted(r["di"].unique()))
def mat(col): return r.pivot(index="di", columns="m", values=col).reindex(index=DAYS_ALL, columns=range(571, 961)).to_numpy(float)
O0, H0, L0, C0, V0 = mat("open"), mat("high"), mat("low"), mat("close"), mat("volume")
ROW = {int(d): i for i, d in enumerate(DAYS_ALL)}


def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


class World:
    """All causal arrays for one version of the prices (real, planted or mirrored)."""
    def __init__(self, O, H, L, C, V):
        self.O, self.H, self.L, self.C, self.V = O, H, L, C, V
        nd = len(DAYS_ALL); flat_c = C.reshape(-1); ok = np.isfinite(flat_c)
        fc = pd.Series(flat_c).ffill().to_numpy()                                    # indicators run over the continuous series (prior sessions seed the open)
        self.e9, self.e20 = ema(fc, 9).reshape(nd, 390), ema(fc, 20).reshape(nd, 390)
        mid = pd.Series(fc).rolling(20, min_periods=20).mean().to_numpy(); self.bb1 = mid.reshape(nd, 390)
        tp = (H + L + C) / 3.0; vv = np.nan_to_num(V); self.vwap = np.cumsum(np.nan_to_num(tp) * vv, 1) / np.maximum(np.cumsum(vv, 1), 1)
        # 5m candles
        o5 = O[:, 0::5].copy(); h5 = np.maximum.reduceat(np.nan_to_num(H, nan=-1e9), np.arange(0, 390, 5), axis=1); l5 = np.minimum.reduceat(np.nan_to_num(L, nan=1e9), np.arange(0, 390, 5), axis=1)
        c5 = C[:, 4::5].copy(); v5 = np.add.reduceat(np.nan_to_num(V), np.arange(0, 390, 5), axis=1)
        comp = np.isfinite(C).reshape(nd, 78, 5).all(2) & np.isfinite(O).reshape(nd, 78, 5).all(2)
        for z in (o5, h5, l5, c5): z[~comp] = np.nan
        self.o5, self.h5, self.l5, self.c5, self.v5, self.comp5 = o5, h5, l5, c5, v5, comp
        f5 = pd.Series(c5.reshape(-1)).ffill().to_numpy()
        self.e9_5, self.e20_5, self.e50_5 = ema(f5, 9).reshape(nd, 78), ema(f5, 20).reshape(nd, 78), ema(f5, 50).reshape(nd, 78)
        self.bb5 = pd.Series(f5).rolling(20, min_periods=20).mean().to_numpy().reshape(nd, 78)
        # same-minute / same-candle volume medians of the previous 20 sessions (within an era)
        era = np.where(DAYS_ALL <= 20201231, 1, 2)
        def prev_med(X):
            out = np.full_like(X, np.nan)
            for i in range(nd):
                ix = [k for k in range(max(0, i - 20), i) if era[k] == era[i]]
                if len(ix) >= 5: out[i] = np.nanmedian(X[ix], 0)
            return out
        self.vmed1, self.vmed5 = prev_med(V), prev_med(v5)
        # 15m candles
        self.h15 = np.maximum.reduceat(np.nan_to_num(H, nan=-1e9), np.arange(0, 390, 15), axis=1); self.l15 = np.minimum.reduceat(np.nan_to_num(L, nan=1e9), np.arange(0, 390, 15), axis=1)
        self.c15 = C[:, 14::15]


def clip01(x): return float(min(1.0, max(0.0, x)))


# ---------------------------------------------------------------- per-day engine
class Day:
    def __init__(self, Wd, d):
        self.w = Wd; self.d = d; i = ROW[d]; self.i = i
        self.o, self.h, self.l, self.c, self.v = Wd.O[i], Wd.H[i], Wd.L[i], Wd.C[i], Wd.V[i]
        prev_u = None
        if i > 0:
            rr = Wd.h5[i - 1] - Wd.l5[i - 1]; rr = rr[np.isfinite(rr) & (rr > 0) & (rr < 1e8)]
            prev_u = float(rr.mean()) if len(rr) else None
        rng5 = Wd.h5[i] - Wd.l5[i]
        self.U5 = np.full(78, np.nan)                                                    # U usable at the end of 5m candle q (mean of candles 0..q)
        acc = []
        for q in range(78):
            if Wd.comp5[i, q]: acc.append(rng5[q])
            self.U5[q] = float(np.mean(acc)) if len(acc) >= 3 else (prev_u if prev_u else (float(np.mean(acc)) if acc else np.nan))
        self.K = {tf: self.candles(tf) for tf in (1, 5, 15)}; self.Kend = {tf: [k[0] for k in self.K[tf]] for tf in (1, 5, 15)}
        self.swings = {tf: self.zigzag(tf) for tf in (1, 5, 15)}
        self.lv5 = self.levels(5); self.lv1 = self.levels(1)

    def U(self, m):                                                                     # volatility unit known at clock m
        q = (m - 575) // 5
        if q < 0: q = -1
        return float(self.U5[q]) if q >= 0 and np.isfinite(self.U5[q]) else float(np.nanmean(self.U5[:3])) if q < 0 else float(self.U5[q])

    def candles(self, tf):
        """List of (end_minute, o, h, l, c, v) complete candles of the day for tf in {1, 5, 15}."""
        w, i, out = self.w, self.i, []
        if tf == 1:
            for j in range(390):
                if np.isfinite(self.c[j]) and np.isfinite(self.o[j]): out.append((571 + j, self.o[j], self.h[j], self.l[j], self.c[j], self.v[j]))
        elif tf == 5:
            for q in range(78):
                if w.comp5[i, q]: out.append((575 + 5 * q, w.o5[i, q], w.h5[i, q], w.l5[i, q], w.c5[i, q], w.v5[i, q]))
        else:
            for q in range(26):
                c = w.c15[i, q]
                if np.isfinite(c) and w.h15[i, q] > -1e8: out.append((585 + 15 * q, self.o[15 * q], w.h15[i, q], w.l15[i, q], c, 0.0))
        return out

    def zigzag(self, tf):
        """Confirmed swings [(confirm_minute, 'H'/'L', price)] with a minimum reversal of U (causal)."""
        K = self.K[tf]; sw = []; dirn = 0; ext_h = ext_l = None
        for k in K:
            e, o, h, l, c, v = k; u = self.U(e)
            if not np.isfinite(u) or u <= 0: continue
            if dirn == 0:
                ext_h = max(ext_h, h) if ext_h is not None else h; ext_l = min(ext_l, l) if ext_l is not None else l
                if ext_h - l >= u and ext_h > ext_l: sw.append((e, "H", ext_h)); dirn, ext_l = -1, l
                elif h - ext_l >= u: sw.append((e, "L", ext_l)); dirn, ext_h = 1, h
            elif dirn == 1:
                if h > ext_h: ext_h = h
                elif ext_h - l >= u: sw.append((e, "H", ext_h)); dirn, ext_l = -1, l
            else:
                if l < ext_l: ext_l = l
                elif h - ext_l >= u: sw.append((e, "L", ext_l)); dirn, ext_h = 1, h
        return sw

    def trend(self, tf, m):
        u = self.U(m); s = [x for x in self.swings[tf] if x[0] <= m]
        lows = [x[2] for x in s if x[1] == "L"][-2:]; highs = [x[2] for x in s if x[1] == "H"][-2:]
        if len(lows) < 2 or len(highs) < 2: return 0
        L1, L2 = lows; H1, H2 = highs; t = 0.5 * u
        up = (L2 >= L1 - t and H2 > H1 + t) or (L2 > L1 + t); dn = (H2 <= H1 + t and L2 < L1 - t) or (H2 < H1 - t)
        return 0 if up == dn else (1 if up else -1)

    def levels(self, tf):
        """Floor zones (side +1) and ceiling zones (side -1): list of dict(side, states=[(t, lo, hi, n)], tol, broken_at)."""
        K = self.K[tf]; out = []
        for side in (1, -1):
            tests, cands, floors = [], [], []
            for qi, k in enumerate(K):
                e, o, h, l, c, v = k
                lo_, cl_ = (l, c) if side > 0 else (-h, -c)
                if tf == 1:
                    past = [x for x in K[max(0, qi - 60):qi + 1]]; tol = 0.5 * float(np.mean([x[2] - x[3] for x in past])) if len(past) >= 10 else None
                    tests = [t_ for t_ in tests if e - t_[3] <= 120]
                else:
                    tol = 0.5 * self.U(e)
                for cd in list(cands):
                    cq, clow, cclose, ce = cd
                    if qi - cq > 2: cands.remove(cd); continue
                    if cl_ <= cclose: continue
                    cands.remove(cd)
                    if tol is None or not np.isfinite(tol): tests.append((clow, cq, cclose, e)); continue
                    hit = [f for f in floors if f["broken_at"] is None and abs(clow - f["anchor"]) <= f["tol"]]           # Amendment 1: join only within tol of the anchor (no creeping zones)
                    if hit:
                        f = hit[0]; t0, lo0, hi0, n0 = f["states"][-1]
                        if cq - f["last_q"] >= 3 and cclose > lo0 - f["tol"]: f["states"].append((e, min(lo0, clow), max(hi0, clow), n0 + 1)); f["last_q"] = cq
                    else:
                        mates = [u_ for u_ in tests if abs(u_[0] - clow) <= tol and cq - u_[1] >= 3]
                        if mates:
                            prior = min(u_[0] for u_ in mates)
                            if cclose > prior - tol:
                                lows = [clow] + [u_[0] for u_ in mates]; floors.append(dict(side=side, tol=tol, anchor=min(lows), states=[(e, min(lows), max(lows), 1 + len(mates))], broken_at=None, last_q=cq))
                    tests.append((clow, cq, cclose, e))
                for f in floors:                                                       # a 5m (or 1m) close beyond the zone by more than tol breaks it
                    if f["broken_at"] is None and f["states"][0][0] < e and cl_ < f["states"][-1][1] - f["tol"]: f["broken_at"] = e
                cands.append((qi, lo_, cl_, e))
            for f in floors:
                f["states"] = [(t_, lo, hi, n) if side > 0 else (t_, -hi, -lo, n) for (t_, lo, hi, n) in f["states"]]
                out.append(f)
        return out

    def zones_at(self, m, side):
        """Supporting zones for a trade of `side` at clock m: list of (lo, hi, tol, factor)."""
        z = []; u = self.U(m)
        for lv, tf in ((self.lv5, 5), (self.lv1, 1)):
            for f in lv:
                if f["side"] != side: continue
                st = [s for s in f["states"] if s[0] <= m]
                if not st or (f["broken_at"] is not None and f["broken_at"] <= m): continue
                if tf == 1 and m - st[-1][0] > 120: continue
                t_, lo, hi, n = st[-1]; z.append((lo, hi, f["tol"], min(1.0, 0.5 + 0.25 * (n - 1))))
        s5 = [x for x in self.swings[5] if x[0] <= m and x[1] == ("L" if side > 0 else "H")]
        if s5: z.append((s5[-1][2], s5[-1][2], 0.5 * u, 1.0))
        j = m - 571
        if j >= 0:
            ext = np.nanmin(self.l[:j + 1]) if side > 0 else np.nanmax(self.h[:j + 1])
            if np.isfinite(ext): z.append((ext, ext, 0.5 * u, 1.0))
        return z

    def level_score(self, m, side, price):
        best, stop = 0.0, None
        for lo, hi, tol, fac in self.zones_at(m, side):
            dist = 0.0 if lo <= price <= hi else (lo - price if price < lo else price - hi)
            sc = clip01(1 - dist / tol) * fac if tol > 0 else 0.0
            if sc > best: best = sc; stop = (lo - tol) if side > 0 else (hi + tol)
        return best, stop

    def ceilings_for(self, m, side):
        """Opposing zones (ceilings for a call): list of (lo, hi) in raw price."""
        return [(lo, hi) for lo, hi, tol, fac in self.zones_at(m, -side)]


import bisect
def candle_list_up_to(day, tf, m): return day.K[tf][:bisect.bisect_right(day.Kend[tf], m)]


def tf_series(day, tf):
    w, i = day.w, day.i
    if tf == 1: return dict(bb=w.bb1[i], e9=w.e9[i], e20=w.e20[i], e50=None, vwap=w.vwap[i], vmed=w.vmed1[i])
    return dict(bb=w.bb5[i], e9=w.e9_5[i], e20=w.e20_5[i], e50=w.e50_5[i], vwap=w.vwap[i][4::5], vmed=w.vmed5[i])


def idx_of(tf, end): return end - 571 if tf == 1 else (end - 575) // 5


def scores_for(day, tf, K, p, side, m):
    """Seven scores for pattern candle K[p] (the last complete candle or the one before it) for `side` at clock m."""
    e, o, h, l, c, v = K[p]; u = day.U(m); S = tf_series(day, tf); ip = idx_of(tf, e)
    body = abs(c - o); den = max(body, 0.1 * u)
    wick = (min(o, c) - l) if side > 0 else (h - max(o, c))
    s_wick = clip01(wick / den - 1)
    rng20 = [x[2] - x[3] for x in K[max(0, p - 20):p]] or [u]; mr = float(np.mean(rng20)) or u
    s_ft = clip01(side * (K[p + 1][4] - c) / mr) if p + 1 < len(K) and K[p + 1][0] <= m else 0.0
    s_eng = 0.0
    if side * (c - o) > 0 and p >= 1:
        pb = K[p - 1]; cov1 = max(o, c) >= max(pb[1], pb[4]) and min(o, c) <= min(pb[1], pb[4])
        if cov1:
            s_eng = 0.5
            if p >= 2:
                pb2 = K[p - 2]; s_eng = 1.0 if (max(o, c) >= max(pb2[1], pb2[4]) and min(o, c) <= min(pb2[1], pb2[4])) else 0.5
    bb = S["bb"]; k_ = 0; q = p
    while q >= 0 and np.isfinite(bb[idx_of(tf, K[q][0])]) and side * (K[q][4] - bb[idx_of(tf, K[q][0])]) > 0: k_ += 1; q -= 1
    s_bb = 0.0 if k_ == 0 or q < 0 else (0.5 if k_ == 1 else 1.0)
    s_key = 0.0
    if p >= 1:
        ip0 = idx_of(tf, K[p - 1][0])
        for ln in ("e9", "e20", "e50", "vwap"):
            arr = S[ln]
            if arr is None: continue
            a1, a0 = arr[ip], arr[ip0]
            if np.isfinite(a1) and np.isfinite(a0) and side * (c - a1) > 0 and side * (K[p - 1][4] - a0) < 0: s_key = 1.0; break
    bodies = [abs(x[4] - x[1]) for x in K[max(0, p - 20):p]]; mb = float(np.mean(bodies)) if bodies else 0
    vm = S["vmed"][ip] if np.isfinite(S["vmed"][ip]) else np.nan
    s_big = clip01(body / mb - 1) * clip01((v / vm - 1.5) / 0.5) if mb > 0 and np.isfinite(vm) and vm > 0 else 0.0
    return s_wick, s_ft, s_eng, s_bb, s_key, s_big


def candidates_at(day, m):
    """All candidates at clock m: list of dict(side, tf, verdict, scores[7], clarity, stop)."""
    out = []; u = day.U(m); j = m - 571; price = day.c[j]
    if not np.isfinite(price) or not np.isfinite(u) or u <= 0: return out
    tr5 = day.trend(5, m)
    for tf in (1, 5):
        K = candle_list_up_to(day, tf, m)
        if len(K) < 4 or K[-1][0] != m and tf == 1: continue
        if tf == 5 and (not K or m - K[-1][0] >= 5): continue
        sw = [x for x in day.swings[tf] if x[0] <= m]
        for side in (1, -1):
            verdict, p_use = None, None
            for p in (len(K) - 1, len(K) - 2):                                            # pattern = last candle (no confirmation) or the one before (confirmation = last)
                if p < 2: continue
                e, o, h, l, c, v = K[p]
                lows3 = [x[3] for x in K[p - 2:p + 1]] if side > 0 else [-x[2] for x in K[p - 2:p + 1]]
                at_lvl = day.level_score(e, side, l if side > 0 else h)[0] >= 0.5          # Amendment 1: the pattern extreme sits on a supporting zone
                ext_ok = (l if side > 0 else -h) <= min(lows3) or at_lvl
                half = (c - l) / (h - l) >= 0.5 if side > 0 and h > l else ((h - c) / (h - l) >= 0.5 if h > l else False)
                body = abs(c - o); wick = (min(o, c) - l) if side > 0 else (h - max(o, c))
                ft = p + 1 < len(K) and side * (K[p + 1][4] - c) > 0
                eng = side * (c - o) > 0 and max(o, c) >= max(K[p - 1][1], K[p - 1][4]) and min(o, c) <= min(K[p - 1][1], K[p - 1][4])
                if ext_ok and (ft or (half and (wick >= body or eng))): verdict, p_use = "recovery" if side > 0 else "rejection", p; break   # Amendment 1: "holds and rebounds next candle" = ft alone
            if verdict is None and tr5 == side and len(K) >= 3:                           # Amendment 1: trend pullback that held above the previous swing low (case 5)
                sl = [x[2] for x in day.swings[5] if x[0] <= m and x[1] == ("L" if side > 0 else "H")]
                last3 = K[-3:]; pull = any(side * (x[4] - x[1]) < 0 for x in last3)
                held = side * ((K[-1][3] if side > 0 else K[-1][2]) - (K[-2][3] if side > 0 else K[-2][2])) >= 0
                above = sl and all(side * ((x[3] if side > 0 else x[2]) - sl[-1]) > 0 for x in last3)
                if pull and held and above: verdict, p_use = "pullback-hold", len(K) - 1
            if verdict is None:                                                          # continuation: the last candle closes beyond the last confirmed swing extreme or a zone edge by > tol, first close beyond
                e, o, h, l, c, v = K[-1]; pc = K[-2][4]
                refs = [x[2] for x in sw if x[1] == ("H" if side > 0 else "L")][-1:]
                for lo, hi in day.ceilings_for(m, side): refs.append(hi if side > 0 else lo)
                for ref in refs:
                    if side * (c - ref) > 0.5 * u and side * (pc - ref) <= 0.5 * u and (tr5 == side or tr5 == 0): verdict, p_use = "continuation", len(K) - 1; break
            if verdict is None: continue
            e, o, h, l, c, v = K[p_use]
            lvl, stop = day.level_score(m, side, l if side > 0 else h)                   # Amendment 1: the level is where the story happened (the pattern candle's low for a call)
            if stop is None: stop = (l - 0.5 * u) if side > 0 else (h + 0.5 * u)
            s = (lvl,) + scores_for(day, tf, K, p_use, side, m)
            clar = float(np.dot(W, s) / sum(W))
            out.append(dict(m=m, side=side, tf=tf, verdict=verdict, s=s, clarity=clar, stop=stop, t1=day.trend(1, m), t5=tr5, t15=day.trend(15, m)))
    return out


def all_candidates(day):
    last = LAST_DEC
    nb = np.flatnonzero(np.isfinite(day.c));
    if len(nb) == 0: return []
    last = min(LAST_DEC, 571 + int(nb[-1]) - HOLD - 1)
    return [cd for m in range(FIRST_DEC, last + 1) for cd in candidates_at(day, m)]


# ---------------------------------------------------------------- trade management
def manage(day, entry_m, side, stop, cut, score_fn=None, cands_by_m=None):
    """Enter at the open of bar entry_m+1 (clock entry_m). Exit rules: 5m close beyond the stop, 15 minutes, opposite candidate >= cut,
    a ceiling (floor for a put) touched then a 5m close back through it. Returns (exit_clock, bp)."""
    o, c, h, l = day.o, day.c, day.h, day.l; je = entry_m - 571 + 1
    if je >= 390 or not np.isfinite(o[je]): return None, None
    px_in = o[je]; last_bar = 571 + int(np.flatnonzero(np.isfinite(c))[-1]); touched = []
    ceil = day.ceilings_for(entry_m, side)
    for m in range(entry_m + 1, last_bar + 1):
        j = m - 571
        if not np.isfinite(c[j]): continue
        for lo, hi in ceil:
            edge = lo if side > 0 else hi
            if (side > 0 and h[j] >= edge) or (side < 0 and l[j] <= edge): touched.append(edge)
        reason = None
        if m % 5 == 0:
            q = (m - 575) // 5; c5 = day.w.c5[day.i, q]
            if np.isfinite(c5) and side * (c5 - stop) < 0: reason = "stop"
            elif touched and np.isfinite(c5) and any(side * (c5 - ed) < 0 for ed in touched): reason = "ceiling"
        if reason is None and m >= entry_m + HOLD: reason = "time"
        if reason is None and cands_by_m is not None and score_fn is not None:
            opp = [cd for cd in cands_by_m.get(m, []) if cd["side"] == -side and score_fn(cd) >= cut]
            if opp: reason = "opposite"
        if reason is None and m == last_bar: reason = "close"
        if reason:
            jx = j + 1
            px_out = o[jx] if jx < 390 and np.isfinite(o[jx]) else c[j]
            return m, side * (px_out / px_in - 1.0) * 1e4
    return None, None


def run_book(day, cands, score_fn, cut):
    by_m = {}
    for cd in cands: by_m.setdefault(cd["m"], []).append(cd)
    trades, free_at, attempt = [], -1, {1: 0, -1: 0}
    for m in sorted(by_m):
        if m < free_at: continue
        cs = [cd for cd in by_m[m] if score_fn(cd) >= cut]
        if not cs: continue
        best = max(cs, key=score_fn); other = [cd for cd in cs if cd["side"] == -best["side"]]
        if other and score_fn(best) - max(score_fn(x) for x in other) <= 0.05: continue
        xm, bp = manage(day, m, best["side"], best["stop"], cut, score_fn, by_m)
        if xm is None: continue
        attempt[best["side"]] += 1
        trades.append(dict(di=day.d, m=m, exit_m=xm, side=best["side"], tf=best["tf"], verdict=best["verdict"], score=score_fn(best), bp=bp, attempt=attempt[best["side"]],
                           t1=best["t1"], t5=best["t5"], t15=best["t15"], **{f"s{k}": best["s"][k] for k in range(7)}))
        free_at = xm + 1
    return trades


def clarity(cd): return cd["clarity"]


# ---------------------------------------------------------------- driver
def build_world(O, H, L, C, V): return World(O, H, L, C, V)


def day_job(args):
    d, = args
    day = Day(WORLD, d); return all_candidates(day)


def cases():
    return [(20250513, 885, "put", "wrong"), (20221025, 895, "call", "right"), (20220919, 680, "put", "right"), (20221216, 885, "call", "right"),
            (20220201, 890, "call", "right"), (20240109, 855, "put", "right"), (20250114, 890, "put", "right")]


if __name__ == "__main__":
    import time
    t0 = time.time(); WORLD = World(O0, H0, L0, C0, V0); print(f"world built {time.time() - t0:.0f}s", flush=True)
    if MODE == "fidelity":
        out = []
        for n, (d, em, pick, ok) in enumerate(cases(), 1):
            day = Day(WORLD, d); u = day.U(em)
            sup = [(round(a, 2), round(b, 2), round(f, 2)) for a, b, t, f in day.zones_at(em, 1)]; res = [(round(a, 2), round(b, 2), round(f, 2)) for a, b, t, f in day.zones_at(em, -1)]
            cs = [cd for m in range(em - 4, em + 1) for cd in candidates_at(day, m)]
            rec = dict(case=n, date=d, minute=em, his_pick=pick, his_result=ok, U=round(u, 3), trend_1m=day.trend(1, em), trend_5m=day.trend(5, em), trend_15m=day.trend(15, em),
                       support_zones=sup, resistance_zones=res,
                       candidates=[dict(m=cd["m"], side="call" if cd["side"] > 0 else "put", tf=cd["tf"], verdict=cd["verdict"], clarity=round(cd["clarity"], 3), scores=[round(x, 2) for x in cd["s"]]) for cd in cs])
            out.append(rec); print(json.dumps(rec)[:1500], flush=True)
        json.dump(out, open(os.path.join(OUT, "fidelity_cases.json"), "w"), indent=1)
        print(f"done {time.time() - t0:.0f}s")
