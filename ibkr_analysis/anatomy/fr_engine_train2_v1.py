#!/usr/bin/env python3
"""PREREG_2026-12-05_owner-full-read_v1.md (+ Amendments 1-3): the owner's full read as one rule set. Arm A (his weights, level 1.5),
arm B (ridge-learned weights). Rewritten 6 Dec 2026 after the Qwen / Kimi code audits (qwen_out/fr_audit_qwen.md, fr_audit_kimi.md).
SPY 1-minute bars END-labelled: bar m covers clock m-1..m; index j = m - 571 (0..389). A decision at the close of bar m (clock m) enters at
the open of bar m+1 (index j+1). 5m candle q ends at m = 575 + 5q (bars 5q..5q+4); 15m candle q ends at 585 + 15q.
Run order (FR_MODE): fidelity -> cands -> calib -> fitB -> calibB -> checks -> plant (FR_PLANT=+1, then -1) -> real.  Writes fr_out/."""
import os, sys, json, bisect, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import lw_common as LC
OUT = os.path.join(HERE, "fr_out"); os.makedirs(OUT, exist_ok=True)
MODE = os.environ.get("FR_MODE", "fidelity"); PSIGN = float(os.environ.get("FR_PLANT", "1")); NPROC = int(os.environ.get("FR_NPROC", "6"))
FIRST_DEC, LAST_DEC, W = 575, 944, (1.5, 1, 1, 1, 1, 1, 1)
HOLD = int(os.environ.get("FR_HOLD", "15"))
TRAIN = lambda d: 20190101 <= d <= 20201231
JUDGE = lambda d: 20220110 <= d <= 20251119
ERA = lambda d: 1 if d <= 20201231 else 2

# ---------------------------------------------------------------- data
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True)
r = r[HO.keep(r["di"].to_numpy()) & (r["di"] <= 20251119)]
if r.duplicated(["di", "m"]).any(): raise RuntimeError("duplicate bars")
DAYS_ALL = np.array(sorted(r["di"].unique()))
def mat(col): return r.pivot(index="di", columns="m", values=col).reindex(index=DAYS_ALL, columns=range(571, 961)).to_numpy(float)
O0, H0, L0, C0, V0 = mat("open"), mat("high"), mat("low"), mat("close"), mat("volume")
O0, H0, L0, C0 = [np.round(Z * 1e4) for Z in (O0, H0, L0, C0)]                              # audit 3 (Fable): integer price ticks (1/10,000 $), so ties are exact and reflection is exact; all thresholds are relative
ROW = {int(d): i for i, d in enumerate(DAYS_ALL)}
ALLD = [int(d) for d in DAYS_ALL if TRAIN(int(d)) or JUDGE(int(d))]


def ema(x, n): return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()
def clip01(x): return float(min(1.0, max(0.0, x)))


class World:
    """All causal arrays for one version of the prices (real, planted, mirrored or spoiled). Rows = DAYS_ALL[:nd]."""
    def __init__(self, O, H, L, C, V):
        self.O, self.H, self.L, self.C, self.V = O, H, L, C, V; nd = O.shape[0]
        def obs_ind(X, fn):                                                             # audit 2 (Kimi): indicators over OBSERVED bars only, mapped back (no phantom bars after early closes)
            flat = X.reshape(-1); ok = np.isfinite(flat); out = np.full(flat.shape, np.nan)
            out[ok] = fn(flat[ok]); return out.reshape(X.shape)
        self.e9, self.e20 = obs_ind(C, lambda s: ema(s, 9)), obs_ind(C, lambda s: ema(s, 20))
        self.bb1 = obs_ind(C, lambda s: pd.Series(s).rolling(20, min_periods=20).mean().to_numpy())
        tp = (H + L + C) / 3.0; vv = np.nan_to_num(V); self.vwap = np.cumsum(np.nan_to_num(tp) * vv, 1) / np.maximum(np.cumsum(vv, 1), 1)
        comp = (np.isfinite(C) & np.isfinite(O) & np.isfinite(H) & np.isfinite(L)).reshape(nd, 78, 5).all(2)
        o5 = O[:, 0::5].copy(); c5 = C[:, 4::5].copy()
        with np.errstate(all="ignore"):
            import warnings; warnings.simplefilter("ignore")
            h5 = np.nanmax(H.reshape(nd, 78, 5), 2); l5 = np.nanmin(L.reshape(nd, 78, 5), 2); v5 = np.nansum(V.reshape(nd, 78, 5), 2)
            comp15 = comp.reshape(nd, 26, 3).all(2)
            self.h15 = np.nanmax(H.reshape(nd, 26, 15), 2); self.l15 = np.nanmin(L.reshape(nd, 26, 15), 2)
        for z in (o5, h5, l5, c5, v5): z[~comp] = np.nan
        self.o5, self.h5, self.l5, self.c5, self.v5, self.comp5 = o5, h5, l5, c5, v5, comp
        self.e9_5, self.e20_5, self.e50_5 = obs_ind(c5, lambda s: ema(s, 9)), obs_ind(c5, lambda s: ema(s, 20)), obs_ind(c5, lambda s: ema(s, 50))
        self.bb5 = obs_ind(c5, lambda s: pd.Series(s).rolling(20, min_periods=20).mean().to_numpy())
        self.o15 = O[:, 0::15].copy(); self.c15 = C[:, 14::15].copy()
        for z in (self.o15, self.c15, self.h15, self.l15): z[~comp15] = np.nan
        eras = np.array([ERA(int(d)) for d in DAYS_ALL[:nd]])
        def prev_med(X):
            out = np.full_like(X, np.nan)
            with np.errstate(all="ignore"):
                for i in range(nd):
                    ix = [k for k in range(max(0, i - 20), i) if eras[k] == eras[i]]
                    if len(ix) >= 5: out[i] = np.nanmedian(X[ix], 0)
            return out
        self.vmed1, self.vmed5 = prev_med(V), prev_med(v5)
        with np.errstate(all="ignore"): self.du = np.nanmean(h5 - l5, 1)                # each day's full mean 5m range (used only for LATER days)


# ---------------------------------------------------------------- per-day engine
class Day:
    def __init__(self, Wd, d):
        self.w, self.d, self.i = Wd, d, ROW[d]; i = self.i
        self.o, self.h, self.l, self.c, self.v = Wd.O[i], Wd.H[i], Wd.L[i], Wd.C[i], Wd.V[i]
        self.prev_u = float(Wd.du[i - 1]) if i > 0 and ERA(int(DAYS_ALL[i - 1])) == ERA(d) and np.isfinite(Wd.du[i - 1]) else np.nan
        rng5 = Wd.h5[i] - Wd.l5[i]; self.U5 = np.full(78, np.nan); acc = []
        for q in range(78):
            if Wd.comp5[i, q]: acc.append(rng5[q])
            self.U5[q] = float(np.mean(acc)) if len(acc) >= 3 else self.prev_u               # audit B1: never a future candle
        self.K = {tf: self.candles(tf) for tf in (1, 5, 15)}; self.Kend = {tf: [k[0] for k in self.K[tf]] for tf in (1, 5, 15)}
        self.swings = {tf: self.zigzag(tf) for tf in (1, 5, 15)}
        self.lv = {5: self.levels(5), 1: self.levels(1)}

    def U(self, m):
        q = (m - 575) // 5
        return float(self.U5[min(q, 77)]) if q >= 0 else self.prev_u

    def candles(self, tf):
        w, i, out = self.w, self.i, []
        if tf == 1:
            for j in range(390):
                if np.isfinite(self.c[j]) and np.isfinite(self.o[j]) and np.isfinite(self.h[j]) and np.isfinite(self.l[j]): out.append((571 + j, self.o[j], self.h[j], self.l[j], self.c[j], self.v[j]))
        elif tf == 5:
            for q in range(78):
                if w.comp5[i, q]: out.append((575 + 5 * q, w.o5[i, q], w.h5[i, q], w.l5[i, q], w.c5[i, q], w.v5[i, q]))
        else:
            for q in range(26):
                if np.isfinite(w.c15[i, q]): out.append((585 + 15 * q, w.o15[i, q], w.h15[i, q], w.l15[i, q], w.c15[i, q], 0.0))
        return out

    def zigzag(self, tf):
        """Confirmed swings [(confirm_minute, 'H'/'L', price)], minimum reversal U (causal; symmetric under price reflection)."""
        sw, dirn, eh, el = [], 0, None, None
        for e, o, h, l, c, v in self.K[tf]:
            u = self.U(e)
            if not np.isfinite(u) or u <= 0: continue
            if dirn == 0:
                eh = h if eh is None else max(eh, h); el = l if el is None else min(el, l)
                dn, up = eh - l >= u, h - el >= u
                if dn and up: dn, up = (c < o), (c > o)                                       # audit 2: symmetric tie-break; a doji books no swing
                if dn: sw.append((e, "H", eh)); dirn, el = -1, l
                elif up: sw.append((e, "L", el)); dirn, eh = 1, h
            elif dirn == 1:
                if h > eh: eh = h
                elif eh - l >= u: sw.append((e, "H", eh)); dirn, el = -1, l
            else:
                if l < el: el = l
                elif h - el >= u: sw.append((e, "L", el)); dirn, eh = 1, h
        return sw

    def trend(self, tf, m):
        u = self.U(m); s = [x for x in self.swings[tf] if x[0] <= m]
        lows = [x[2] for x in s if x[1] == "L"][-2:]; highs = [x[2] for x in s if x[1] == "H"][-2:]
        if len(lows) < 2 or len(highs) < 2 or not np.isfinite(u): return 0
        L1, L2 = lows; H1, H2 = highs; t = 0.5 * u
        up = (L2 >= L1 - t and H2 > H1 + t) or (L2 > L1 + t); dn = (H2 <= H1 + t and L2 < L1 - t) or (H2 < H1 - t)
        return 0 if up == dn else (1 if up else -1)

    def levels(self, tf):
        """Floor zones (side +1) and ceiling zones (side -1): dict(side, tol, anchor, states=[(t, lo, hi, n)], broken_at) in raw prices."""
        K = self.K[tf]; out = []
        for side in (1, -1):
            tests, cands, floors = [], [], []
            for qi, (e, o, h, l, c, v) in enumerate(K):
                lo_, cl_ = (l, c) if side > 0 else (-h, -c)
                if tf == 1:
                    past = K[max(0, qi - 60):qi]; tol = 0.5 * float(np.mean([x[2] - x[3] for x in past])) if len(past) >= 10 else None   # audit: previous 60 candles
                    tests = [t_ for t_ in tests if e - t_[3] <= 120]
                else:
                    u = self.U(e); tol = 0.5 * u if np.isfinite(u) else None
                for cd in list(cands):
                    cq, clow, cclose, ce = cd
                    if qi - cq > 2: cands.remove(cd); continue
                    if cl_ <= cclose: continue
                    cands.remove(cd)
                    if tol is None: tests.append((clow, cq, cclose, e)); continue
                    hit = [f for f in floors if f["broken_at"] is None and abs(clow - f["anchor"]) <= f["tol"]]
                    if hit:
                        f = hit[0]; t0, lo0, hi0, n0 = f["states"][-1]
                        nlo, nhi = min(lo0, clow), max(hi0, clow)
                        if cq - f["last_q"] >= 3 and cclose > lo0 - f["tol"] and nhi - nlo <= 2 * f["tol"]:   # audit 2 (Kimi): width cap 2 x tol on every join
                            f["states"].append((e, nlo, nhi, n0 + 1)); f["last_q"] = cq
                    else:
                        mates = sorted([u_ for u_ in tests if abs(u_[0] - clow) <= tol and cq - u_[1] >= 3], key=lambda u_: u_[1])
                        spaced = []                                                            # audit 2 (Kimi): count only tests spaced >= 3 candles from each other
                        for u_ in mates:
                            if not spaced or u_[1] - spaced[-1][1] >= 3: spaced.append(u_)
                        if spaced:
                            prior = min(u_[0] for u_ in spaced); lows = [clow] + [u_[0] for u_ in spaced]
                            if cclose > prior - tol and max(lows) - min(lows) <= 2 * tol:
                                floors.append(dict(side=side, tol=tol, anchor=min(lows), states=[(e, min(lows), max(lows), 1 + len(spaced))], broken_at=None, last_q=cq))
                    tests.append((clow, cq, cclose, e))
                for f in floors:
                    if f["broken_at"] is None and f["states"][0][0] < e and cl_ < f["states"][-1][1] - f["tol"]: f["broken_at"] = e
                cands.append((qi, lo_, cl_, e))
            for f in floors:
                f["states"] = [(t_, lo, hi, n) if side > 0 else (t_, -hi, -lo, n) for (t_, lo, hi, n) in f["states"]]
                if side < 0: f["anchor"] = -f["anchor"]
                out.append(f)
        return out

    def zones_at(self, m, side, kinds=("zone5", "zone1", "swing", "dayext"), ext_before=None):
        """Zones on `side`'s supporting side at clock m (floor-type for side +1): list of dict(kind, lo, hi, tol, fac, n).
        ext_before: the day extreme uses only bars ending before this minute (audit 2, Fable 3: a candle cannot be its own level)."""
        z = []; u = self.U(m)
        for kind, tf in (("zone5", 5), ("zone1", 1)):
            if kind not in kinds: continue
            for f in self.lv[tf]:
                if f["side"] != side: continue
                st = [s for s in f["states"] if s[0] <= m]
                if not st or (f["broken_at"] is not None and f["broken_at"] <= m): continue
                if tf == 1 and m - st[-1][0] > 120: continue
                t_, lo, hi, n = st[-1]; z.append(dict(kind=kind, lo=lo, hi=hi, tol=f["tol"], fac=min(1.0, 0.5 + 0.25 * (n - 1)), n=n))
        if np.isfinite(u):
            if "swing" in kinds:
                s5 = [x for x in self.swings[5] if x[0] <= m and x[1] == ("L" if side > 0 else "H")]
                if s5: z.append(dict(kind="swing", lo=s5[-1][2], hi=s5[-1][2], tol=0.5 * u, fac=1.0, n=0))
            if "dayext" in kinds and m >= 571:
                j = (m - 571) if ext_before is None else (ext_before - 571 - 1); seg = self.l[:j + 1] if side > 0 else self.h[:j + 1]
                if np.isfinite(seg).any():
                    ext = np.nanmin(seg) if side > 0 else np.nanmax(seg); z.append(dict(kind="dayext", lo=ext, hi=ext, tol=0.5 * u, fac=1.0, n=0))
        return z

    def level_score(self, t, side, price, ext_before=None):
        """Best supporting-zone score at clock t for a story whose extreme is `price`; returns (score, stop, tests)."""
        best, stop, nt = 0.0, None, 0
        for zz in self.zones_at(t, side, ext_before=ext_before):
            lo, hi, tol = zz["lo"], zz["hi"], zz["tol"]
            dist = 0.0 if lo <= price <= hi else (lo - price if price < lo else price - hi)
            sc = clip01(1 - dist / tol) * zz["fac"] if tol > 0 else 0.0
            if sc > best: best, stop, nt = sc, ((lo - tol) if side > 0 else (hi + tol)), zz["n"]
        return best, stop, nt

    def day_drift(self):
        c = self.c; mv = [(c[j + 15] / c[j] - 1) * 1e4 for j in range(390 - 15) if np.isfinite(c[j]) and np.isfinite(c[j + 15])]
        return float(np.mean(mv)) if mv else 0.0


def candle_list_up_to(day, tf, m): return day.K[tf][:bisect.bisect_right(day.Kend[tf], m)]


def tf_series(day, tf):
    w, i = day.w, day.i
    if tf == 1: return dict(bb=w.bb1[i], e9=w.e9[i], e20=w.e20[i], e50=None, vwap=w.vwap[i], vmed=w.vmed1[i])
    return dict(bb=w.bb5[i], e9=w.e9_5[i], e20=w.e20_5[i], e50=w.e50_5[i], vwap=w.vwap[i][4::5], vmed=w.vmed5[i])


def idx_of(tf, end): return end - 571 if tf == 1 else (end - 575) // 5


def scores_for(day, tf, K, p, side, m):
    """Six candle scores (wick, follow-through, engulfing, Bollinger, key line, big candle on volume) for pattern candle K[p], at clock m."""
    e, o, h, l, c, v = K[p]; u = day.U(m); S = tf_series(day, tf); ip = idx_of(tf, e)
    body = abs(c - o); den = max(body, 0.1 * u)
    wick = (min(o, c) - l) if side > 0 else (h - max(o, c))
    s_wick = clip01(wick / den - 1)
    rng20 = [x[2] - x[3] for x in K[max(0, p - 20):p]] or [u]; mr = float(np.mean(rng20)) or u
    s_ft = clip01(side * (K[p + 1][4] - c) / mr) if p + 1 < len(K) and K[p + 1][0] <= m else 0.0
    s_eng = 0.0
    if side * (c - o) > 0 and p >= 1:                                                     # a bullish (bearish) engulfing for a call (put)
        pb = K[p - 1]
        if max(o, c) >= max(pb[1], pb[4]) and min(o, c) <= min(pb[1], pb[4]):
            s_eng = 0.5
            if p >= 2:
                pb2 = K[p - 2]
                if max(o, c) >= max(pb2[1], pb2[4]) and min(o, c) <= min(pb2[1], pb2[4]): s_eng = 1.0
    bb = S["bb"]; last_other = None                                                       # audit B4: closes BACK ACROSS the middle band
    for q in range(p, -1, -1):
        b_ = bb[idx_of(tf, K[q][0])]
        if not np.isfinite(b_): break
        if side * (K[q][4] - b_) <= 0: last_other = q; break
    k_ = (p - last_other) if last_other is not None else 0
    s_bb = 0.0 if k_ == 0 else (0.5 if k_ == 1 else 1.0)
    s_key = 0.0
    if p >= 1:
        ip0 = idx_of(tf, K[p - 1][0])
        for ln in ("e9", "e20", "e50", "vwap"):
            arr = S[ln]
            if arr is None: continue
            a1, a0 = arr[ip], arr[ip0]
            if np.isfinite(a1) and np.isfinite(a0) and side * (c - a1) > 0 and side * (K[p - 1][4] - a0) < 0: s_key = 1.0; break
    bodies = [abs(x[4] - x[1]) for x in K[max(0, p - 20):p]]; mb = float(np.mean(bodies)) if bodies else 0
    vm = S["vmed"][ip]
    s_big = clip01(body / mb - 1) * clip01((v / vm - 1.5) / 0.5) if mb > 0 and np.isfinite(vm) and vm > 0 else 0.0
    return s_wick, s_ft, s_eng, s_bb, s_key, s_big


def candidates_at(day, m):
    """All candidates at clock m: list of dict(m, side, tf, verdict, s (7), clarity, stop, tests, u, t1, t5, t15)."""
    out = []; u = day.U(m); j = m - 571
    if j < 0 or not np.isfinite(day.c[j]) or not np.isfinite(u) or u <= 0: return out
    tr5 = day.trend(5, m)
    for tf in (1, 5):
        K = candle_list_up_to(day, tf, m)
        if len(K) < 3: continue
        if tf == 1 and K[-1][0] != m: continue
        if tf == 5 and m - K[-1][0] >= 5: continue
        sw = [x for x in day.swings[tf] if x[0] <= m]
        for side in (1, -1):
            verdict, p_use = None, None
            for p in (len(K) - 1, len(K) - 2):
                if p < 2: continue
                e, o, h, l, c, v = K[p]
                ext = l if side > 0 else h
                lows3 = [x[3] for x in K[p - 2:p + 1]] if side > 0 else [-x[2] for x in K[p - 2:p + 1]]
                at_lvl = day.level_score(e, side, ext, ext_before=e - (tf - 1))[0] >= 0.5   # day extreme from bars before this candle's first bar
                ext_ok = (l if side > 0 else -h) <= min(lows3) or at_lvl
                half = ((c - l) / (h - l) >= 0.5) if (side > 0 and h > l) else (((h - c) / (h - l) >= 0.5) if h > l else False)
                body = abs(c - o); wick = (min(o, c) - l) if side > 0 else (h - max(o, c))
                ft = p + 1 < len(K) and side * (K[p + 1][4] - c) > 0
                eng = side * (c - o) > 0 and max(o, c) >= max(K[p - 1][1], K[p - 1][4]) and min(o, c) <= min(K[p - 1][1], K[p - 1][4])
                if ext_ok and (ft or (half and (wick >= body or eng))): verdict, p_use = ("recovery" if side > 0 else "rejection"), p; break
            if verdict is None and tr5 == side:
                sl = [x[2] for x in day.swings[5] if x[0] <= m and x[1] == ("L" if side > 0 else "H")]
                last3 = K[-3:]; pull = any(side * (x[4] - x[1]) < 0 for x in last3)
                held = side * ((K[-1][3] - K[-2][3]) if side > 0 else (K[-1][2] - K[-2][2])) >= 0
                above = bool(sl) and all(side * ((x[3] if side > 0 else x[2]) - sl[-1]) > 0 for x in last3)
                if pull and held and above: verdict, p_use = "pullback-hold", len(K) - 1
            if verdict is None and (tr5 == side or tr5 == 0):                               # continuation: beyond the last swing extreme or an opposing zone edge by more than its own tol
                c = K[-1][4]; refs = []
                sx = [x[2] for x in sw if x[1] == ("H" if side > 0 else "L")]
                if sx: refs.append((sx[-1], 0.5 * u))
                for zz in day.zones_at(K[-1][0] - 1, -side, kinds=("zone5", "zone1")): refs.append(((zz["hi"] if side > 0 else zz["lo"]), zz["tol"]))   # audit 2 (Fable 2): zones known before the breaking candle closed
                for ref, tol_ in refs:
                    if side * (c - ref) > tol_: verdict, p_use = "continuation", len(K) - 1; break
            if verdict is None: continue
            e, o, h, l, c, v = K[p_use]
            lvl, stop, ntest = day.level_score(e, side, l if side > 0 else h, ext_before=e - (tf - 1))   # audit B3: level and stop both at the pattern candle's end
            ue = day.U(e)
            if stop is None: stop = (l - 0.5 * ue) if side > 0 else (h + 0.5 * ue)            # audit 2 (Kimi): fallback stop with U known at the pattern end
            s = (lvl,) + scores_for(day, tf, K, p_use, side, m)
            out.append(dict(m=m, side=side, tf=tf, verdict=verdict, s=s, clarity=float(np.dot(W, s) / sum(W)), stop=float(stop), tests=int(ntest), u=float(u),
                            t1=day.trend(1, m), t5=tr5, t15=day.trend(15, m)))
    return out


def last_dec(day):
    nb = np.flatnonzero(np.isfinite(day.c))
    return min(LAST_DEC, 571 + int(nb[-1]) - HOLD - 1) if len(nb) else FIRST_DEC - 1


def all_candidates(day): return [cd for m in range(FIRST_DEC, last_dec(day) + 1) for cd in candidates_at(day, m)]


# ---------------------------------------------------------------- trade management
def manage(day, entry_m, side, stop, cut, score_fn=None, by_m=None):
    """Enter at the open of bar entry_m+1. Exits (decided at a bar close, filled at the next open): a 5m close beyond the stop; HOLD minutes;
    an opposite candidate scoring >= cut; an opposing floor / ceiling ZONE touched and then a 5m close back through its near edge."""
    o, c, h, l = day.o, day.c, day.h, day.l; je = entry_m - 571 + 1
    if je >= 390 or not np.isfinite(o[je]): return None, None
    px_in = o[je]; nb = np.flatnonzero(np.isfinite(c)); last_bar = 571 + int(nb[-1]); touched = set()
    for m in range(entry_m + 1, last_bar + 1):
        j = m - 571
        if not np.isfinite(c[j]): continue
        for zz in day.zones_at(m - 1, -side, kinds=("zone5", "zone1")):                      # audit: only real opposing zones, known before this bar
            edge = zz["lo"] if side > 0 else zz["hi"]
            if (side > 0 and h[j] >= edge) or (side < 0 and l[j] <= edge): touched.add(round(edge, 6))
        reason = None
        if m % 5 == 0:
            c5 = day.w.c5[day.i, (m - 575) // 5]
            if np.isfinite(c5) and side * (c5 - stop) < 0: reason = "stop"
            elif touched and np.isfinite(c5) and any(side * (c5 - ed) < 0 for ed in touched): reason = "ceiling"
        if reason is None and m >= entry_m + HOLD: reason = "time"
        if reason is None and by_m is not None and score_fn is not None and any(cd["side"] == -side and score_fn(cd) >= cut for cd in by_m.get(m, [])): reason = "opposite"
        if reason is None and m == last_bar: reason = "close"
        if reason:
            jx = j + 1; px_out = o[jx] if jx < 390 and np.isfinite(o[jx]) else c[j]
            return m, side * (px_out / px_in - 1.0) * 1e4
    return None, None


def run_book(day, cands, score_fn, cut, tie):
    """One position at a time. Audit (Kimi 7): the wait rule is applied on the candidate stream before the cut: if an opposite-side candidate on a
    DIFFERENT timeframe scores within `tie` of the best candidate, wait; otherwise enter the best candidate if it scores >= cut."""
    by_m = {}
    for cd in cands: by_m.setdefault(cd["m"], []).append(cd)
    trades, free_at, attempt = [], -1, {1: 0, -1: 0}
    for m in sorted(by_m):
        if m < free_at: continue
        cs = by_m[m]; best = max(cs, key=score_fn)
        if any(cd["side"] == -best["side"] and cd["tf"] != best["tf"] and score_fn(best) - score_fn(cd) <= tie for cd in cs): continue
        if score_fn(best) < cut: continue
        xm, bp = manage(day, m, best["side"], best["stop"], cut, score_fn, by_m)
        if xm is None: continue
        attempt[best["side"]] += 1
        trades.append(dict(di=day.d, m=m, exit_m=xm, side=best["side"], tf=best["tf"], verdict=best["verdict"], score=float(score_fn(best)), bp=bp, attempt=attempt[best["side"]],
                           t1=best["t1"], t5=best["t5"], t15=best["t15"], tests=best["tests"], **{f"s{k}": best["s"][k] for k in range(7)}))
        free_at = xm + 1
    return trades


def clarity(cd): return cd["clarity"]


# ---------------------------------------------------------------- background trend (start of day; context and splits only)
def background(d):
    i = ROW[d]; out = {}
    for name, per_day, nback in (("daily", 1, 25), ("h4", 2, 20), ("h1", 7, 6)):
        bars = []
        for k in range(max(0, i - nback), i):
            if ERA(int(DAYS_ALL[k])) != ERA(d): continue
            edges = [0, 390] if per_day == 1 else ([0, 240, 390] if per_day == 2 else [0, 60, 120, 180, 240, 300, 360, 390])
            for a, b in zip(edges[:-1], edges[1:]):
                cc = C0[k, a:b]; ok = np.isfinite(cc)
                if ok.sum() < (b - a) * 0.8: continue
                bars.append((np.nanmax(H0[k, a:b]), np.nanmin(L0[k, a:b]), cc[ok][-1], O0[k, a]))
        if len(bars) < 10: out[name] = 0; continue
        thr = float(np.mean([b[0] - b[1] for b in bars[-20:]])); sw, dirn, eh, el = [], 0, None, None
        for h, l, c, o in bars:
            if dirn == 0:
                eh = h if eh is None else max(eh, h); el = l if el is None else min(el, l)
                if eh - l >= thr: sw.append(("H", eh)); dirn, el = -1, l
                elif h - el >= thr: sw.append(("L", el)); dirn, eh = 1, h
            elif dirn == 1:
                if h > eh: eh = h
                elif eh - l >= thr: sw.append(("H", eh)); dirn, el = -1, l
            else:
                if l < el: el = l
                elif h - el >= thr: sw.append(("L", el)); dirn, eh = 1, h
        lows = [p for k_, p in sw if k_ == "L"][-2:]; highs = [p for k_, p in sw if k_ == "H"][-2:]
        if len(lows) < 2 or len(highs) < 2: out[name] = 0; continue
        t = 0.5 * thr; up = (lows[1] >= lows[0] - t and highs[1] > highs[0] + t) or (lows[1] > lows[0] + t); dn = (highs[1] <= highs[0] + t and lows[1] < lows[0] - t) or (highs[1] < highs[0] - t)
        out[name] = 0 if up == dn else (1 if up else -1)
    return out


# ---------------------------------------------------------------- driver helpers (module level so worker processes can use them)
WORLD = None
HB = lambda m: 0 if m <= 630 else (1 if m <= 690 else (2 if m <= 840 else 3))


def day_job(args):
    d, = args
    return all_candidates(Day(WORLD, d))


def to_rows(d, cs): return [dict(di=d, **{k: v for k, v in cd.items() if k != "s"}, **{f"s{k}": cd["s"][k] for k in range(7)}) for cd in cs]
def from_rows(rows): return [dict(**{k: r_[k] for k in ("m", "side", "tf", "verdict", "clarity", "stop", "tests", "u", "t1", "t5", "t15")}, s=tuple(r_[f"s{k}"] for k in range(7)), u_rel=r_.get("u_rel", 1.0)) for r_ in rows]


def u_base_map():
    """Audit (Kimi 1): u_rel = the candidate's own causal U / the mean of the previous 20 sessions' full-day U, same era."""
    du = WORLD.du; base = {}
    for k in range(len(du)):
        d = int(DAYS_ALL[k]); prev = [du[x] for x in range(max(0, k - 20), k) if ERA(int(DAYS_ALL[x])) == ERA(d) and np.isfinite(du[x])]
        base[d] = float(np.mean(prev)) if len(prev) >= 5 else np.nan
    return base


def add_urel(df):
    base = u_base_map(); b = df["di"].map(base).to_numpy(float); df["u_rel"] = np.where(np.isfinite(b) & (b > 0), df["u"].to_numpy(float) / b, 1.0); return df


def feats(df):
    X = [df[f"s{k}"].to_numpy(float) for k in range(7)]
    for t in ("t1", "t5", "t15"): X += [(df[t] == df["side"]).astype(float).to_numpy(), (df[t] == -df["side"]).astype(float).to_numpy()]
    X += [(df["tf"] == 5).astype(float).to_numpy()]
    hb = df["m"].map(HB).to_numpy(); X += [(hb == k).astype(float) for k in (1, 2, 3)]
    X += [df["u_rel"].to_numpy(float), np.minimum(df["tests"].to_numpy(float), 5) / 5.0]      # audit B5: test count included
    return np.column_stack(X + [np.ones(len(df))])
FEAT_NAMES = [f"s{k}" for k in range(7)] + ["t1_al", "t1_op", "t5_al", "t5_op", "t15_al", "t15_op", "tf5", "h1", "h2", "h3", "u_rel", "tests", "intercept"]


def book_job(args):
    d, rows, cuts, kind, beta, tie = args
    day = Day(WORLD, d); cs = from_rows(rows) if rows else []
    if kind == "A": fn = clarity
    else:
        df_ = pd.DataFrame(rows) if rows else None
        if df_ is not None and "u_rel" not in df_.columns: df_ = add_urel(df_)                 # audit 3 (Qwen): same feature contract as the fit, defensively
        pr = feats(df_) @ np.asarray(beta) if rows else []
        for cd, p_ in zip(cs, pr): cd["pred"] = float(p_)
        fn = lambda cd: cd["pred"]
    return [dict(cut=c_, **x) for c_ in (cuts if isinstance(cuts, list) else [cuts]) for x in run_book(day, cs, fn, c_, tie)]


def label_job(args):
    d, rows = args; day = Day(WORLD, d)
    return [manage(day, int(r_["m"]), int(r_["side"]), float(r_["stop"]), np.inf)[1] for r_ in rows]


def by_day(df): return {int(d): g.to_dict("records") for d, g in df.groupby("di")}
def all_day_jobs(df, days, *rest):
    m = by_day(df); return [(d, m.get(d, []), *rest) for d in days]


def stats(tr, n_sessions):
    if tr is None or not len(tr): return {"n": 0}
    g = tr.groupby("di")["bp"]; sm, cn = g.sum().to_numpy(), g.count().to_numpy(); i = np.random.default_rng(len(tr)).integers(0, len(sm), (5000, len(sm)))
    bt = sm[i].sum(1) / cn[i].sum(1); yrs = tr.assign(y=tr["di"] // 10000).groupby("y")["bp"].mean()
    return {"n": int(len(tr)), "days": int(tr["di"].nunique()), "mean_bp": float(tr["bp"].mean()), "lb2_5": float(np.percentile(bt, 2.5)),
            "win": float((tr["bp"] > 0).mean()), "per_session": float(len(tr) / max(1, n_sessions)), "by_year": {int(k): float(v) for k, v in yrs.items()}}


def cases():
    return [(20250513, 885, "put", "wrong"), (20221025, 895, "call", "right"), (20220919, 680, "put", "right"), (20221216, 885, "call", "right"),
            (20220201, 890, "call", "right"), (20240109, 855, "put", "right"), (20250114, 890, "put", "right")]


def run_pool(fn, jobs):
    import multiprocessing as mp
    with mp.get_context("fork").Pool(NPROC) as P: return P.map(fn, jobs, chunksize=4)


def engine_hash():
    import hashlib
    return hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:16]


# ---------------------------------------------------------------- modes
def m_fidelity():
    out, agree = [], 0
    for n, (d, em, pick, ok) in enumerate(cases(), 1):
        day = Day(WORLD, d); cs = candidates_at(day, em)
        best = max(cs, key=clarity) if cs else None; code = ("call" if best["side"] > 0 else "put") if best else "none"; agree += code == pick
        out.append(dict(case=n, date=d, minute=em, his_pick=pick, his_result=ok, code_pick=code, trend=(day.trend(1, em), day.trend(5, em), day.trend(15, em)),
                        candidates=[dict(side="call" if c["side"] > 0 else "put", tf=c["tf"], verdict=c["verdict"], clarity=round(c["clarity"], 3), scores=[round(x, 2) for x in c["s"]]) for c in cs]))
        print(n, d, em, "his", pick, "code", code, round(best["clarity"], 3) if best else "", flush=True)
    json.dump(dict(agree=agree, cases=out), open(os.path.join(OUT, "fidelity_cases.json"), "w"), indent=1); print("agree", agree, "of 7")


def m_cands():
    res = run_pool(day_job, [(d,) for d in ALLD])
    rows = [x for d, cs in zip(ALLD, res) for x in to_rows(d, cs)]
    pd.DataFrame(rows).to_parquet(os.path.join(OUT, "cands.parquet")); print("candidates", len(rows), "days", len(ALLD), flush=True)


def load_cands(): return add_urel(pd.read_parquet(os.path.join(OUT, "cands.parquet")))


def m_calib():
    Cd = load_cands(); tdays = [d for d in ALLD if TRAIN(d)]; grid = [round(x, 2) for x in np.arange(0.20, 0.81, 0.01)]
    tr = pd.DataFrame([t for r_ in run_pool(book_job, all_day_jobs(Cd[Cd["di"].map(TRAIN)], tdays, grid, "A", None, 0.05)) for t in r_])
    rate = tr.groupby("cut").size().reindex(grid, fill_value=0) / len(tdays)                  # audit: every training session in the denominator
    cA = float(rate.index[np.argmin(np.abs(rate.to_numpy() - 3.0))]); sd = float(tr.loc[tr["cut"] == cA, "bp"].std())
    json.dump({"c_A": cA, "rate_at_cA": float(rate[cA]), "trades_per_session_by_cut": {str(k): float(v) for k, v in rate.items()}, "train_sd_bp_at_cA": sd, "train_sessions": len(tdays)},
              open(os.path.join(OUT, "calib.json"), "w"), indent=1)
    print("c_A", cA, "trades/session", round(float(rate[cA]), 2), "train sd", round(sd, 1), flush=True)


def m_fitB():
    from scipy.optimize import lsq_linear
    Cd = load_cands(); Tn = Cd[Cd["di"].map(TRAIN)].reset_index(drop=True); jobs = [(d, rows) for d, rows in by_day(Tn).items()]
    lab = {}
    for (d, rows), ys in zip(jobs, run_pool(label_job, jobs)):
        for r_, y in zip(rows, ys): lab[(d, int(r_["m"]), int(r_["side"]), int(r_["tf"]))] = y
    Tn["y"] = [lab.get((int(a), int(b), int(c), int(e))) for a, b, c, e in zip(Tn["di"], Tn["m"], Tn["side"], Tn["tf"])]
    Tn = Tn.dropna(subset=["y"]).reset_index(drop=True); X = feats(Tn); y = Tn["y"].to_numpy(float); k = X.shape[1]
    w = 1.0 / Tn.groupby("di")["di"].transform("size").to_numpy(float)
    lb = np.r_[np.zeros(7), np.full(k - 7, -np.inf)]; ub = np.full(k, np.inf)
    def fit(ix, lam):
        sw = np.sqrt(w[ix]); A = np.vstack([X[ix] * sw[:, None], np.sqrt(lam) * np.eye(k)[:-1]]); b = np.r_[y[ix] * sw, np.zeros(k - 1)]
        return lsq_linear(A, b, bounds=(lb, ub)).x
    days = sorted(Tn["di"].unique()); pos = Tn["di"].map({d: i for i, d in enumerate(days)}).to_numpy()
    qd = np.array([(d // 10000 - 2019) * 4 + ((d // 100) % 100 - 1) // 3 for d in days]); q = qd[pos]
    err = {}
    for lam in (0.01, 0.1, 1.0, 10.0, 100.0, 1000.0):
        e_ = []
        for kq in range(4, 8):
            tr_ = np.flatnonzero(q < kq)
            if not len(tr_): continue
            first_val = pos[tr_].max() + 2                                                     # audit B5: one-day embargo by trading-day position
            va = np.flatnonzero((q == kq) & (pos >= first_val))
            if not len(va): continue
            b_ = fit(tr_, lam); e_.append(float(np.sum(w[va] * (X[va] @ b_ - y[va]) ** 2) / np.sum(w[va])))
        err[str(lam)] = float(np.mean(e_))
    lam = float(min(err, key=err.get)); beta = fit(np.arange(len(y)), lam); pr = X @ beta
    json.dump({"lambda": lam, "cv_err": err, "beta": dict(zip(FEAT_NAMES, map(float, beta))), "train_rows": int(len(y)), "train_days": int(Tn["di"].nunique()),
               "pred_sd": float(pr.std())}, open(os.path.join(OUT, "armB.json"), "w"), indent=1)
    print("arm B lambda", lam, "rows", len(y), "pred sd", round(float(pr.std()), 3), "beta", {k_: round(v, 3) for k_, v in zip(FEAT_NAMES, beta)}, flush=True)


def m_calibB():
    cal = json.load(open(os.path.join(OUT, "calib.json"))); target = cal["rate_at_cA"]
    B = json.load(open(os.path.join(OUT, "armB.json"))); beta = list(B["beta"].values()); tieB = 0.05 * B["pred_sd"]
    Cd = load_cands(); tdays = [d for d in ALLD if TRAIN(d)]; Tn = Cd[Cd["di"].map(TRAIN)]; pr = feats(Tn) @ np.asarray(beta)
    grid = sorted(set(float(x) for x in np.quantile(pr, np.linspace(0.90, 0.99995, 60))))
    tr = pd.DataFrame([t for r_ in run_pool(book_job, all_day_jobs(Tn, tdays, grid, "B", beta, tieB)) for t in r_])
    rate = tr.groupby("cut").size().reindex(grid, fill_value=0) / len(tdays); cB = float(rate.index[np.argmin(np.abs(rate.to_numpy() - target))])
    if abs(rate[cB] / target - 1) > 0.10: raise SystemExit(f"arm B cannot match the trade rate: {rate[cB]:.2f} vs {target:.2f}")   # audit 2 (Fable): rate guard
    B.update(cut_B=cB, rate_at_cB=float(rate[cB]), target_rate=target, tie_B=tieB, note="with sign weights near 0 this arm is mainly an hour / trend context model")
    json.dump(B, open(os.path.join(OUT, "armB.json"), "w"), indent=1); print("cut_B", cB, "trades/session", round(float(rate[cB]), 2), "target", target, flush=True)


def m_checks():
    rng = np.random.default_rng(20261206); res = {}
    cal = json.load(open(os.path.join(OUT, "calib.json"))); cA = cal["c_A"]
    def snap(day, m):
        sw = {tf: [x for x in day.swings[tf] if x[0] <= m] for tf in (1, 5, 15)}
        zs = sorted((s_, tuple(round(v, 9) for v in (zz["lo"], zz["hi"], zz["tol"])), zz["n"]) for s_ in (1, -1) for zz in day.zones_at(m, s_))
        tr = tuple(day.trend(tf, m) for tf in (1, 5, 15))
        cl = [c for mm in range(FIRST_DEC, m + 1) for c in candidates_at(day, mm)]
        cs = [(c["m"], c["side"], c["tf"], c["verdict"], tuple(round(x, 9) for x in c["s"]), round(c["stop"], 9), c["tests"], round(c["u"], 9), c["t1"], c["t5"], c["t15"]) for c in cl]
        bt = run_book(day, cl, clarity, cA, 0.05)                                           # audit 2 (Fable 1 / Kimi): entries before m; exits only when they happened before m
        bk = [(t["m"], t["side"]) for t in bt if t["m"] < m] + [(t["exit_m"], round(t["bp"], 9)) for t in bt if t["exit_m"] < m]
        return sw, zs, tr, cs, bk
    bad, n, where = 0, 0, []
    for _ in range(300):
        d = int(rng.choice(ALLD)); m = int(rng.integers(FIRST_DEC, LAST_DEC + 1)); i = ROW[d]
        arrs = [Z[:i + 1].copy() for Z in (O0, H0, L0, C0, V0)]
        for Z in arrs: Z[i, m - 571 + 1:] = np.nan
        W2 = World(*arrs)                                                                    # truncated panel: nothing after day i, nothing after m on day i
        a, b = snap(Day(WORLD, d), m), snap(Day(W2, d), m)
        n += 1
        if a != b: bad += 1; where.append([d, m, [k for k, (x, y) in enumerate(zip(a, b)) if x != y]])
    res["lookahead"] = [bad, n, where[:10]]
    P0 = 1e7; Wm = World(2 * P0 - O0, 2 * P0 - L0, 2 * P0 - H0, 2 * P0 - C0, V0); flip = {"recovery": "rejection", "rejection": "recovery"}
    mb, mn, mwhere = 0, 0, []
    for d in rng.choice(ALLD, 25, replace=False):
        d = int(d); a, b = Day(WORLD, d), Day(Wm, d)
        for mm in range(FIRST_DEC, LAST_DEC + 1, 7):
            ca = sorted((c["tf"], c["side"], flip.get(c["verdict"], c["verdict"]), tuple(round(x, 6) for x in c["s"])) for c in candidates_at(a, mm))
            cb = sorted((c["tf"], -c["side"], c["verdict"], tuple(round(x, 6) for x in c["s"])) for c in candidates_at(b, mm))
            mn += 1
            if ca != cb: mb += 1; mwhere.append([d, mm])
    res["mirror"] = [mb, mn, mwhere[:10]]; res["engine"] = engine_hash()
    json.dump(res, open(os.path.join(OUT, "checks.json"), "w"), indent=1); print("checks lookahead", res["lookahead"][:2], "mirror", res["mirror"][:2], flush=True)


def m_plant(sign):
    """Alternate judged sessions: arm A's first trade of the day gets +/-0.3 sd in its direction, ramped over 3 minutes after entry and carried on
    (o, h, l, c of that day only). The next session is never planted, so no planted day seeds another planted day. The whole chain is rerun; on
    planted sessions the planted trade must be found again (same minute and side) on >= 98% of sessions and its result must move by >= half the plant."""
    global WORLD
    cal = json.load(open(os.path.join(OUT, "calib.json"))); cA, sd = cal["c_A"], cal["train_sd_bp_at_cA"]
    Cd = load_cands(); jdays = [d for d in ALLD if JUDGE(d)]; Jd = Cd[Cd["di"].map(JUDGE)]
    base = pd.DataFrame([t for r_ in run_pool(book_job, all_day_jobs(Jd, jdays, cA, "A", None, 0.05)) for t in r_])
    first = base.sort_values(["di", "m"]).groupby("di").head(1)
    keep_days = set(jdays[0::2]); first = first[first["di"].isin(keep_days)]; amt = 0.3 * sd * 1e-4 * sign
    O2, H2, L2, C2 = O0.copy(), H0.copy(), L0.copy(), C0.copy()
    for t in first.itertuples():
        i, j = ROW[int(t.di)], int(t.m) - 571; ramp = np.ones(390); seg = np.arange(1, 4)   # audit 2 (Qwen B5): the entry bar j+1 is untouched; ramp on j+2..j+4
        ramp[j + 2:j + 5] = 1 + t.side * amt * seg[: len(ramp[j + 2:j + 5])] / 3; ramp[j + 5:] = 1 + t.side * amt
        for Z in (O2, H2, L2, C2): Z[i] = Z[i] * ramp
    WORLD = World(O2, H2, L2, C2, V0)
    pdays = sorted(first["di"].astype(int)); res = run_pool(day_job, [(d,) for d in pdays])
    Cp = add_urel(pd.DataFrame([x for d, cs in zip(pdays, res) for x in to_rows(d, cs)]))
    pl = pd.DataFrame([t for r_ in run_pool(book_job, all_day_jobs(Cp, pdays, cA, "A", None, 0.05)) for t in r_])
    M = first.merge(pl, on=["di", "m", "side"], suffixes=("_r", "_p"))
    ch = float((M["bp_p"] - M["bp_r"]).mean()) if len(M) else float("nan"); found = len(M) / max(1, len(first)); need = 0.5 * 0.3 * sd
    out = {"sign": sign, "planted_bp": 0.3 * sd * sign, "planted_sessions": int(len(first)), "found_share": found, "mean_change_bp": ch, "engine": engine_hash(),
           "pass": bool(found >= 0.98 and (ch >= need if sign > 0 else ch <= -need))}                  # audit 2 (Fable): the first trade must be found ~always
    json.dump(out, open(os.path.join(OUT, f"plant_{'pos' if sign > 0 else 'neg'}.json"), "w"), indent=1); print("plant", out, flush=True)


def _m_real_superseded():                                                                      # replaced by m_real below (audit 3: dead code renamed)
    ck = json.load(open(os.path.join(OUT, "checks.json"))); pp = json.load(open(os.path.join(OUT, "plant_pos.json"))); pn = json.load(open(os.path.join(OUT, "plant_neg.json")))
    if ck["lookahead"][0] or ck["mirror"][0] or not pp["pass"] or not pn["pass"] or not os.path.exists(os.path.join(OUT, "AUDIT_OK")):   # audit B6: refuse unless every check passed
        raise SystemExit(f"refused: checks {ck['lookahead'][:2]} {ck['mirror'][:2]}, plants {pp['pass']} {pn['pass']}, audit flag {os.path.exists(os.path.join(OUT, 'AUDIT_OK'))}")
    cal = json.load(open(os.path.join(OUT, "calib.json"))); cA = cal["c_A"]; B = json.load(open(os.path.join(OUT, "armB.json"))); beta = list(B["beta"].values())
    Cd = load_cands(); jdays = [d for d in ALLD if JUDGE(d)]; Jd = Cd[Cd["di"].map(JUDGE)]; nS = len(jdays)
    bg = {d: background(d) for d in jdays}; drift = {}
    out = {"c_A": cA, "cut_B": B["cut_B"], "judged_sessions": nS}
    trades = {}
    for kind, cut, bt, tie in (("A", cA, None, 0.05), ("B", B["cut_B"], beta, B["tie_B"])):
        tr = pd.DataFrame([t for r_ in run_pool(book_job, all_day_jobs(Jd, jdays, cut, kind, bt, tie)) for t in r_]); trades[kind] = tr
        tr.to_parquet(os.path.join(OUT, f"trades_{kind}_hold{HOLD}.parquet"))
        if not len(tr): out[f"arm_{kind}"] = {"n": 0, "pass": False}; continue
        rng = np.random.default_rng(11); raw = (tr["bp"] * tr["side"]).to_numpy()
        shuf = float(np.mean([np.mean(raw * rng.choice([-1, 1], len(raw))) for _ in range(200)]))
        cands_by = by_day(Jd); rr = []
        for t in tr.itertuples():                                                              # random minutes: same day, hour bucket, side and count; same management incl. opposite exits
            d = int(t.di); day = Day(WORLD, d); rows = cands_by.get(d, []); cs = from_rows(rows); bym = {}
            if kind == "B" and cs:
                pr = feats(pd.DataFrame(rows)) @ np.asarray(beta)
                for cd, p_ in zip(cs, pr): cd["pred"] = float(p_)
            for cd in cs: bym.setdefault(cd["m"], []).append(cd)
            fn = clarity if kind == "A" else (lambda cd: cd["pred"])
            lo_, hi_ = {0: (575, 630), 1: (631, 690), 2: (691, 840), 3: (841, LAST_DEC)}[HB(int(t.m))]
            for _ in range(20):
                mr = int(rng.integers(lo_, hi_ + 1)); jj = mr - 571; u = day.U(mr)
                if np.isfinite(day.c[jj]) and np.isfinite(u):
                    stop = (day.l[jj] - 0.5 * u) if t.side > 0 else (day.h[jj] + 0.5 * u)
                    xm, bp = manage(day, mr, int(t.side), stop, cut, fn, bym)
                    if bp is not None: rr.append(dict(di=d, bp=bp)); break
        R = pd.DataFrame(rr)
        S = stats(tr, nS); Rs = stats(R, nS)
        dd = tr.groupby("di")["bp"].mean(); rd = R.groupby("di")["bp"].mean() if len(R) else pd.Series(dtype=float); jj = dd.index.intersection(rd.index)
        diff = (dd[jj] - rd[jj]).to_numpy(); bi = np.random.default_rng(8).integers(0, max(1, len(diff)), (5000, max(1, len(diff))))
        lb_rand = float(np.percentile(diff[bi].mean(1), 2.5)) if len(diff) else float("nan")
        yrs = S["by_year"]; npos = sum(1 for y in (2022, 2023, 2024, 2025) if yrs.get(y, -1) > 0)
        S.update(control_side_shuffled_bp=shuf, control_random_minute=Rs, lb2_5_vs_random=lb_rand, four_bp_line_info=4.0,
                 passes={"mean_gt0": S["mean_bp"] > 0, "lb_gt0": S["lb2_5"] > 0, "days_ge100": S["days"] >= 100, "years_ge3": npos >= 3, "vs_shuffle": S["lb2_5"] > shuf, "vs_random": lb_rand > 0})
        S["pass"] = bool(all(S["passes"].values()))
        tr = tr.assign(h=tr["m"].map(HB), bg_daily=tr["di"].map(lambda d: bg[int(d)]["daily"]), bg_h1=tr["di"].map(lambda d: bg[int(d)]["h1"]))
        for dct, col in (("calls_puts", "side"), ("by_hour", "h"), ("by_tf", "tf"), ("by_verdict", "verdict"), ("by_attempt", "attempt"), ("by_t5", "t5"), ("by_bg_daily", "bg_daily"), ("by_bg_h1", "bg_h1")):
            S[dct] = {str(k): stats(g, nS) for k, g in tr.groupby(col)}
        for d in tr["di"].unique():
            if int(d) not in drift: drift[int(d)] = Day(WORLD, int(d)).day_drift()
        S["demeaned_mean_bp"] = float((tr["bp"] - tr["side"] * tr["di"].map(drift) * (tr["exit_m"] - tr["m"]) / 15.0).mean())
        out[f"arm_{kind}"] = S; print(kind, {k: S.get(k) for k in ("n", "days", "mean_bp", "lb2_5", "per_session", "pass")}, S["passes"], flush=True)
    if len(trades.get("A", [])) and len(trades.get("B", [])):
        a_ = trades["A"].groupby("di")["bp"].mean(); b_ = trades["B"].groupby("di")["bp"].mean(); jj = a_.index.intersection(b_.index)
        out["paired_A_minus_B_bp"] = float((a_[jj] - b_[jj]).mean()) if len(jj) else None
    grid = {}
    for c_ in (0.3, 0.4, 0.5, 0.6, 0.7):                                                       # shown only
        tg = pd.DataFrame([t for r_ in run_pool(book_job, all_day_jobs(Jd, jdays, c_, "A", None, 0.05)) for t in r_]); grid[str(c_)] = stats(tg, nS)
    out["armA_cut_grid_shown"] = grid; out["just_the_level_baseline_bp"] = 0.05
    json.dump(out, open(os.path.join(OUT, f"result_hold{HOLD}.json"), "w"), indent=1, default=str)


def rand_job(args):
    """Random-minute control for one session (audit 2): for each trade, up to 50 valid random minutes in the same hour bucket, inside the session's
    decision window, same side and the same management as the arm (opposite exits included); returns the mean result per trade."""
    d, trs, rows, kind, beta, cut = args
    day = Day(WORLD, d); cs = from_rows(rows) if rows else []
    if kind == "B" and cs:
        pr = feats(pd.DataFrame(rows)) @ np.asarray(beta)
        for cd, p_ in zip(cs, pr): cd["pred"] = float(p_)
    bym = {}
    for cd in cs: bym.setdefault(cd["m"], []).append(cd)
    fn = clarity if kind == "A" else (lambda cd: cd["pred"])
    rng = np.random.default_rng(d); ld = last_dec(day); out = []
    for t in trs:
        lo_, hi_ = {0: (575, 630), 1: (631, 690), 2: (691, 840), 3: (841, LAST_DEC)}[HB(int(t["m"]))]
        valid = [mm for mm in range(lo_, min(hi_, ld) + 1) if np.isfinite(day.c[mm - 571]) and np.isfinite(day.U(mm))]
        if not valid: continue
        vals = []
        for mr in rng.choice(valid, size=min(50, len(valid)), replace=False):
            jj = int(mr) - 571; u = day.U(int(mr)); side = int(t["side"])
            stop = (day.l[jj] - 0.5 * u) if side > 0 else (day.h[jj] + 0.5 * u)
            xm, bp = manage(day, int(mr), side, stop, cut, fn, bym)
            if bp is not None: vals.append(bp)
        if vals: out.append(dict(di=d, bp=float(np.mean(vals))))
    return out


def m_real():
    h = engine_hash(); ck = json.load(open(os.path.join(OUT, "checks.json"))); pp = json.load(open(os.path.join(OUT, "plant_pos.json"))); pn = json.load(open(os.path.join(OUT, "plant_neg.json")))
    audit_ok = open(os.path.join(OUT, "AUDIT_OK")).read().strip() if os.path.exists(os.path.join(OUT, "AUDIT_OK")) else ""
    ok = (ck["lookahead"][0] == 0 and ck["mirror"][0] == 0 and pp["pass"] and pn["pass"] and ck.get("engine") == h and pp.get("engine") == h and pn.get("engine") == h and audit_ok == h)
    if not ok: raise SystemExit(f"refused: checks {ck['lookahead'][:2]} {ck['mirror'][:2]} plants {pp['pass']} {pn['pass']} hashes {ck.get('engine')} {pp.get('engine')} {pn.get('engine')} audit {audit_ok} engine {h}")
    cal = json.load(open(os.path.join(OUT, "calib.json"))); cA = cal["c_A"]; B = json.load(open(os.path.join(OUT, "armB.json"))); beta = list(B["beta"].values())
    Cd = load_cands(); jdays = [d for d in ALLD if JUDGE(d)]; Jd = Cd[Cd["di"].map(JUDGE)]; nS = len(jdays)
    case_days = {c[0] for c in cases()}
    bg = {d: background(d) for d in jdays}; drift = {}
    out = {"engine": h, "c_A": cA, "cut_B": B["cut_B"], "judged_sessions": nS, "armB_note": B.get("note")}
    trades = {}; cands_by = by_day(Jd)
    for kind, cut, bt, tie in (("A", cA, None, 0.05), ("B", B["cut_B"], beta, B["tie_B"])):
        tr = pd.DataFrame([t for r_ in run_pool(book_job, all_day_jobs(Jd, jdays, cut, kind, bt, tie)) for t in r_]); trades[kind] = tr
        tr.to_parquet(os.path.join(OUT, f"trades_{kind}_hold{HOLD}.parquet"))
        if not len(tr): out[f"arm_{kind}"] = {"n": 0, "pass": False}; continue
        rng = np.random.default_rng(11); raw = (tr["bp"] * tr["side"]).to_numpy()
        shuf = float(np.mean([np.mean(raw * rng.choice([-1, 1], len(raw))) for _ in range(200)]))
        tby = {int(d): g.to_dict("records") for d, g in tr.groupby("di")}
        R = pd.DataFrame([x for r_ in run_pool(rand_job, [(d, tby[d], cands_by.get(d, []), kind, bt, cut) for d in sorted(tby)]) for x in r_])
        S = stats(tr, nS); Rs = stats(R, nS)
        dd = tr.groupby("di")["bp"].mean(); rd = R.groupby("di")["bp"].mean() if len(R) else pd.Series(dtype=float); jj = dd.index.intersection(rd.index)
        diff = (dd[jj] - rd[jj]).to_numpy(); bi = np.random.default_rng(8).integers(0, max(1, len(diff)), (5000, max(1, len(diff))))
        lb_rand = float(np.percentile(diff[bi].mean(1), 2.5)) if len(diff) else float("nan")
        yrs = S["by_year"]; npos = sum(1 for y in (2022, 2023, 2024, 2025) if yrs.get(y, -1) > 0)
        S.update(control_side_shuffled_bp_shown=shuf, control_random_minute=Rs, lb2_5_vs_random=lb_rand, four_bp_line_info=4.0,
                 passes={"mean_gt0": S["mean_bp"] > 0, "lb_gt0": S["lb2_5"] > 0, "days_ge100": S["days"] >= 100, "years_ge3": npos >= 3, "vs_random": lb_rand > 0})
        S["pass"] = bool(all(S["passes"].values()))                                          # audit 2 (Fable): a 50/50 side shuffle has expectation 0, so the bound above 0 is that test
        S["without_case_days"] = stats(tr[~tr["di"].isin(case_days)], nS - len(case_days & set(jdays)))
        tr = tr.assign(h=tr["m"].map(HB), bg_daily=tr["di"].map(lambda d: bg[int(d)]["daily"]), bg_h4=tr["di"].map(lambda d: bg[int(d)]["h4"]), bg_h1=tr["di"].map(lambda d: bg[int(d)]["h1"]))
        for dct, col in (("calls_puts", "side"), ("by_hour", "h"), ("by_tf", "tf"), ("by_verdict", "verdict"), ("by_attempt", "attempt"), ("by_t5", "t5"),
                         ("by_bg_daily", "bg_daily"), ("by_bg_h4", "bg_h4"), ("by_bg_h1", "bg_h1")):
            S[dct] = {str(k): stats(g, nS) for k, g in tr.groupby(col)}
        for d in tr["di"].unique():
            if int(d) not in drift: drift[int(d)] = Day(WORLD, int(d)).day_drift()
        S["demeaned_mean_bp"] = float((tr["bp"] - tr["side"] * tr["di"].map(drift) * (tr["exit_m"] - tr["m"]) / 15.0).mean())
        out[f"arm_{kind}"] = S; print(kind, {k: S.get(k) for k in ("n", "days", "mean_bp", "lb2_5", "per_session", "pass")}, S["passes"], flush=True)
    if len(trades.get("A", [])) and len(trades.get("B", [])):
        a_ = trades["A"].groupby("di")["bp"].mean(); b_ = trades["B"].groupby("di")["bp"].mean(); jj = a_.index.intersection(b_.index)
        out["paired_A_minus_B_bp"] = float((a_[jj] - b_[jj]).mean()) if len(jj) else None
    grid = {}
    for c_ in (0.3, 0.4, 0.5, 0.6, 0.7):
        tg = pd.DataFrame([t for r_ in run_pool(book_job, all_day_jobs(Jd, jdays, c_, "A", None, 0.05)) for t in r_]); grid[str(c_)] = stats(tg, nS)
    out["armA_cut_grid_shown"] = grid; out["just_the_level_baseline_bp"] = 0.05
    json.dump(out, open(os.path.join(OUT, f"result_hold{HOLD}.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    t0 = time.time(); WORLD = World(O0, H0, L0, C0, V0); print(f"world built {time.time() - t0:.0f}s", flush=True)
    {"fidelity": m_fidelity, "cands": m_cands, "calib": m_calib, "fitB": m_fitB, "calibB": m_calibB, "checks": m_checks,
     "plant": lambda: m_plant(PSIGN), "real": m_real}[MODE]()
    print(f"mode {MODE} done {time.time() - t0:.0f}s", flush=True)
