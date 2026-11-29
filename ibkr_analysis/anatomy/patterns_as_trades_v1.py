"""Chart patterns tested as TRADES (PLAN_2026-11-26_patterns-as-trades_v1.md, Amendment 1 = the definitions used here).
train2:  nice python -I patterns_as_trades_v1.py <out dir>      (SPY 1-minute base files, ~/mm/in/lockbox_build/base/2016..2025.parquet)"""
import os
import sys
import json
import numpy as np
import pandas as pd

HOME = os.path.expanduser("~"); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
BASE = f"{HOME}/mm/in/lockbox_build/base"; END = os.environ.get("PAT_END", "2025-10-31"); COST = 1e-4; NDRAW = 200; RR_MIN = 1.5; BUF = 0.05
rng = np.random.default_rng(20261126)
LOG = open(os.path.join(OUT, "run.log"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)


# ---------------- data ----------------
M = pd.concat([pd.read_parquet(f"{BASE}/{y}.parquet", columns=["date", "minute", "B_open", "B_high", "B_low", "B_close", "B_volume"]) for y in range(2016, int(END[:4]) + 1)])
M = M.dropna(subset=["B_open"]).rename(columns=lambda c: c.replace("B_", "")); M["date"] = M.date.astype(str); M = M[M.date <= END].sort_values(["date", "minute"]).reset_index(drop=True)
P("minutes", len(M), M.date.min(), M.date.max())

S = pd.read_csv(f"{HOME}/fwdD/data/SPY_daily_current.csv"); S["date"] = S.date.astype(str).str[:10]; dv = pd.read_csv(f"{HOME}/fwdD/data/SPY_div_current.csv")
d0 = S.date.values; c0 = S.close.values.astype(float); Dv = np.zeros(len(S))
for e, am in zip(dv.ex_date, dv.amount):
    k = int(np.searchsorted(d0, str(e)[:10]))
    if k < len(S) and d0[k] == str(e)[:10]:
        Dv[k] += am
ac = np.empty(len(S)); ac[0] = c0[0]
for k in range(1, len(S)):
    ac[k] = ac[k - 1] * (c0[k] + Dv[k]) / c0[k - 1]
up200 = pd.Series(ac > pd.Series(ac).rolling(200).mean().values, index=d0)          # state at that day's close
prev_up = up200.shift(1)                                                              # known before the day opens


def bars(tf):
    if tf == "daily":
        g = M.groupby("date"); B = pd.DataFrame(dict(open=g.open.first(), high=g.high.max(), low=g.low.min(), close=g.close.last(), volume=g.volume.sum())).reset_index()
        B["slot"] = 0; B["trend"] = B.date.map(up200).astype(float)
    else:
        w = dict(m15=15, m30=30, h1=60)[tf]; X = M.assign(slot=(M.minute - 570) // w)
        g = X.groupby(["date", "slot"]); B = pd.DataFrame(dict(open=g.open.first(), high=g.high.max(), low=g.low.min(), close=g.close.last(), volume=g.volume.sum())).reset_index()
        B["trend"] = B.date.map(prev_up).astype(float)
    dv_ = B.date.astype(str).values; B["date"] = dv_; B["last"] = np.append(dv_[1:] != dv_[:-1], True)
    pc = B.close.shift(1); tr = np.maximum(B.high - B.low, np.maximum((B.high - pc).abs(), (B.low - pc).abs()))
    B["atr"] = tr.rolling(14).mean(); return B


# ---------------- simulator (vectorised over trades) ----------------
def sim(B, e, dr, stop, tgt, intraday, maxb=10):
    """e = entry bar (fill at its open); dr = +1 / -1; stop, tgt = price levels (tgt nan = no target). Returns R after cost, exit index."""
    O, H, L, C, last = (B[k].values for k in ("open", "high", "low", "close", "last")); n = len(O)
    e = np.asarray(e); dr = np.asarray(dr, float); stop = np.asarray(stop, float); tgt = np.asarray(tgt, float)
    ent = O[e]; risk = dr * (ent - stop); px = np.full(len(e), np.nan); alive = risk > 0; xi = np.full(len(e), -1)
    for k in range(maxb):
        i = np.minimum(e + k, n - 1); a = alive & np.isnan(px)
        if not a.any():
            break
        hitT = a & np.isfinite(tgt) & (np.where(dr > 0, H[i] >= tgt, L[i] <= tgt))
        hitS = a & (np.where(dr > 0, C[i] < stop, C[i] > stop))
        endb = a & ((intraday & last[i]) | (k == maxb - 1) | (e + k >= n - 1))
        s = hitS
        nxt = np.minimum(i + 1, n - 1); sp = np.where(intraday & last[i], C[i], O[nxt])
        px[s] = sp[s]; xi[s] = i[s]
        t = hitT & ~hitS
        tp = np.where(k == 0, tgt, np.where(dr > 0, np.maximum(O[i], tgt), np.minimum(O[i], tgt))); px[t] = tp[t]; xi[t] = i[t]
        z = endb & np.isnan(px); px[z] = C[i][z]; xi[z] = i[z]
    R = np.where(alive, (dr * (px - ent) - COST * ent) / np.where(risk > 0, risk, np.nan), np.nan)
    return R, xi


def control(B, sig, intraday):
    """200 random entries per real trade: same slot, same trend state, same direction, same stop / target distance in ATR."""
    key = B.slot.values * 2 + (B.trend.values > 0.5); pool = {}
    ok = np.arange(15, len(B) - 12)
    for k in np.unique(key[ok]):
        pool[k] = ok[key[ok] == k]
    out = np.full((len(sig), NDRAW), np.nan)
    for j, r in enumerate(sig.itertuples()):
        cand = pool.get(key[r.e]);
        if cand is None or len(cand) < 50:
            continue
        ee = rng.choice(cand, NDRAW); a = B.atr.values[ee - 1]; ent = B.open.values[ee]
        st = ent - r.dr * r.ks * a; tg = ent + r.dr * r.kt * a
        R2, _ = sim(B, ee, np.full(NDRAW, r.dr), st, tg, intraday)
        if np.isfinite(r.kt1):                                                    # two-target lines: half at T1, half at T2, as the real trade
            R1, _ = sim(B, ee, np.full(NDRAW, r.dr), st, ent + r.dr * r.kt1 * a, intraday); R2 = (R1 + R2) / 2
        out[j] = R2
    return out


# ---------------- helpers ----------------
def swings(B):
    H, L = B.high.values, B.low.values; n = len(H); sh = np.zeros(n, bool); sl = np.zeros(n, bool)
    for j in range(3, n - 3):
        sh[j] = H[j] == H[j - 3:j + 4].max(); sl[j] = L[j] == L[j - 3:j + 4].min()
    return sh, sl


def day_levels(B):
    """prior-day H/L/C, prior-week H/L, opening range (first 30 min) per date."""
    g = M.groupby("date"); D = pd.DataFrame(dict(h=g.high.max(), l=g.low.min(), c=g.close.last()))
    orr = M[M.minute < 600].groupby("date"); D["orh"], D["orl"] = orr.high.max(), orr.low.min()
    wk = pd.to_datetime(D.index).to_period("W"); W = D.groupby(wk).agg(h=("h", "max"), l=("l", "min")); W = W.shift(1)
    D["pwh"], D["pwl"] = W.h.reindex(wk).values, W.l.reindex(wk).values
    D[["pdh", "pdl", "pdc"]] = D[["h", "l", "c"]].shift(1).values
    return D


def levels_at(B, i, sh, sl, D, tf):
    H, L = B.high.values, B.low.values; lo = max(0, i - (250 if tf == "daily" else 100)); lv = []
    js = np.arange(lo, i - 2); lv += list(H[js[sh[js]]]) + list(L[js[sl[js]]])
    r = D.loc[B.date.values[i]]
    lv += [r.pwh, r.pwl]
    if tf != "daily":
        lv += [r.pdh, r.pdl, r.pdc]
        if B.slot.values[i] * dict(m15=15, m30=30, h1=60)[tf] >= 30:
            lv += [r.orh, r.orl]
    return np.array([x for x in lv if np.isfinite(x)])


def shapes(B):
    O, H, L, C = (B[k].values for k in ("open", "high", "low", "close")); body = np.abs(C - O); rg = H - L
    lo_sh = np.minimum(O, C) - L; up_sh = H - np.maximum(O, C); A = B.atr.values
    hammer = (rg > 0) & (lo_sh >= 2 * body) & (up_sh <= 0.25 * rg)
    star = (rg > 0) & (up_sh >= 2 * body) & (lo_sh <= 0.25 * rg)
    bull_eng = np.r_[False, (C[:-1] < O[:-1]) & (C[1:] > O[1:]) & (O[1:] <= C[:-1]) & (C[1:] >= O[:-1]) & (body[1:] > body[:-1])]
    bear_eng = np.r_[False, (C[:-1] > O[:-1]) & (C[1:] < O[1:]) & (O[1:] >= C[:-1]) & (C[1:] <= O[:-1]) & (body[1:] > body[:-1])]
    ms = np.zeros(len(O), bool); es = np.zeros(len(O), bool)
    for i in range(2, len(O)):
        if C[i - 2] < O[i - 2] and body[i - 2] >= 0.5 * A[i] and body[i - 1] <= 0.3 * body[i - 2] and max(O[i - 1], C[i - 1]) <= C[i - 2] + 0.1 * A[i] and C[i] > O[i] and C[i] > (O[i - 2] + C[i - 2]) / 2:
            ms[i] = True
        if C[i - 2] > O[i - 2] and body[i - 2] >= 0.5 * A[i] and body[i - 1] <= 0.3 * body[i - 2] and min(O[i - 1], C[i - 1]) >= C[i - 2] - 0.1 * A[i] and C[i] < O[i] and C[i] < (O[i - 2] + C[i - 2]) / 2:
            es[i] = True
    return dict(hammer=hammer, star=star, bull_eng=bull_eng, bear_eng=bear_eng, ms=ms, es=es)


def gate(B, i, dr):
    t = B.trend.values[i]
    return np.isfinite(t) and ((dr > 0 and t > 0.5) or (dr < 0 and t < 0.5))


# ---------------- detectors: each returns list of dict(i=signal bar, dr, stop, t1, t2) ----------------
def det_P1(B, tf, D, variant):
    O, H, L, C, A = (B[k].values for k in ("open", "high", "low", "close", "atr")); out = []; last_i = -99
    for i in range(30, len(B) - 1):
        for dr in (1, -1):
            if not gate(B, i, dr):
                continue
            seg = slice(i - 23, i - 3)
            sup = L[seg].min() if dr > 0 else H[seg].max(); top = H[seg].max() if dr > 0 else L[seg].min()
            levels = [sup]
            if tf != "daily":
                r = D.loc[B.date.values[i]]; levels.append(r.pdl if dr > 0 else r.pdh)
            for lv in levels:
                if not np.isfinite(lv):
                    continue
                for j in range(i - 2, i + 1):
                    probe = (L[j] < lv and lv - L[j] <= A[i]) if dr > 0 else (H[j] > lv and H[j] - lv <= A[i])
                    if not probe:
                        continue
                    back = (C[i] > lv) if dr > 0 else (C[i] < lv)
                    prior_back = any(((C[k] > lv) if dr > 0 else (C[k] < lv)) for k in range(j, i))
                    if back and not prior_back and i > last_i:
                        ext = L[j:i + 1].min() if dr > 0 else H[j:i + 1].max()
                        st = (ext - dr * BUF * A[i]) if variant == "A" else ((H[j] + L[j]) / 2 - dr * BUF * A[i])
                        t1 = H[max(0, j - 5):j].max() if dr > 0 else L[max(0, j - 5):j].min()
                        out.append(dict(i=i, dr=dr, stop=st, t1=t1, t2=top)); last_i = i
                    break
    return out


def det_P2(B, tf):
    H, L, C, A = (B[k].values for k in ("high", "low", "close", "atr")); out = []
    for i in range(30, len(B) - 1):
        for dr in (1, -1):
            if not gate(B, i, dr):
                continue
            for f in range(3, 13):
                s = i - f
                if s - 8 < 0:
                    break
                fh, fl = H[s:i].max(), L[s:i].min()
                if dr > 0:
                    pole = H[s - 3:s].max() - L[s - 8:s - 3].min(); top = H[s - 3:s].max()
                    if pole >= 3 * A[i] and fh - fl <= 0.5 * pole and fh <= top and C[i] > fh:
                        out.append(dict(i=i, dr=1, stop=fl - BUF * A[i], t1=np.nan, t2=fl + pole)); break
                else:
                    pole = H[s - 8:s - 3].max() - L[s - 3:s].min(); bot = L[s - 3:s].min()
                    if pole >= 3 * A[i] and fh - fl <= 0.5 * pole and fl >= bot and C[i] < fl:
                        out.append(dict(i=i, dr=-1, stop=fh + BUF * A[i], t1=np.nan, t2=fh - pole)); break
    return out


def boxes(B):
    """box flag per signal bar i over bars i-20..i-1: returns arrays top, bot (nan if no box)."""
    H, L, C, A = (B[k].values for k in ("high", "low", "close", "atr")); n = len(B); top = np.full(n, np.nan); bot = np.full(n, np.nan)
    for i in range(21, n):
        h, l = H[i - 20:i], L[i - 20:i]; T, Bt = h.max(), l.min(); ht = T - Bt; a = A[i]
        if not (np.isfinite(a) and 0 < ht <= 4 * a):
            continue
        if (h >= T - 0.2 * a).sum() >= 2 and (l <= Bt + 0.2 * a).sum() >= 2 and abs(C[i - 20] - C[i - 1]) <= 0.5 * ht:
            top[i], bot[i] = T, Bt
    return top, bot


def det_P3(B, tf, variant, BX):
    C, A = B.close.values, B.atr.values; top, bot = BX; out = []
    for i in range(21, len(B) - 1):
        if not np.isfinite(top[i]):
            continue
        ht = top[i] - bot[i]; mid = (top[i] + bot[i]) / 2
        if C[i] > top[i] and gate(B, i, 1):
            out.append(dict(i=i, dr=1, stop=(mid if variant == "A" else bot[i]) - BUF * A[i], t1=np.nan, t2=top[i] + ht))
        elif C[i] < bot[i] and gate(B, i, -1):
            out.append(dict(i=i, dr=-1, stop=(mid if variant == "A" else top[i]) + BUF * A[i], t1=np.nan, t2=bot[i] - ht))
    return out


def det_P4(B, tf):
    H, L, C, A = (B[k].values for k in ("high", "low", "close", "atr")); out = []; x = np.arange(20)
    for i in range(21, len(B) - 1):
        h, l = H[i - 20:i], L[i - 20:i]; a = A[i]
        if not np.isfinite(a):
            continue
        sl_l = np.polyfit(x, l, 1)[0]; sl_h, ic_h = np.polyfit(x, h, 1)
        T = h.max(); Bt = l.min()
        asc = (h >= T - 0.2 * a).sum() >= 2 and sl_l > 0 and l[10:].min() > l[:10].min()
        desc = (l <= Bt + 0.2 * a).sum() >= 2 and sl_h < 0 and h[10:].max() < h[:10].max()
        if asc and C[i] > T and gate(B, i, 1):
            out.append(dict(i=i, dr=1, stop=L[i - 5:i].min() - BUF * a, t1=np.nan, t2=T + (T - l[:10].min()), kind="asc_up"))
        if desc and C[i] < Bt and gate(B, i, -1):
            out.append(dict(i=i, dr=-1, stop=H[i - 5:i].max() + BUF * a, t1=np.nan, t2=Bt - (h[:10].max() - Bt), kind="desc_down"))
        if desc and C[i] > H[i - 5:i].max() and C[i] > sl_h * 20 + ic_h and gate(B, i, 1):
            out.append(dict(i=i, dr=1, stop=L[i - 5:i].min() - BUF * a, t1=np.nan, t2=C[i] + (h[:10].max() - Bt), kind="desc_up"))
    return out


def det_P5(B, tf, sh, sl):
    H, L, C, A = (B[k].values for k in ("high", "low", "close", "atr")); out = []; used = set()
    for i in range(60, len(B) - 1):
        a = A[i]
        if not np.isfinite(a):
            continue
        js_l = [j for j in range(i - 55, i - 3) if sl[j] and j + 3 <= i]; js_h = [j for j in range(i - 55, i - 3) if sh[j] and j + 3 <= i]
        if gate(B, i, 1):
            for b in reversed(js_l):
                if i - b > 15 or (b, 1) in used:
                    continue
                for a_ in reversed([j for j in js_l if 5 <= b - j <= 40]):
                    if abs(L[a_] - L[b]) > 0.5 * a:
                        continue
                    pk = H[a_:b + 1].max()
                    if pk - max(L[a_], L[b]) < 2 * a or H[max(0, a_ - 15):a_].max() <= pk:
                        continue
                    if C[i] > pk and C[i - 1] <= pk:
                        ht = pk - min(L[a_], L[b]); out.append(dict(i=i, dr=1, stop=L[b] - BUF * a, t1=np.nan, t2=pk + ht)); used.add((b, 1))
                    break
        if gate(B, i, -1):
            for b in reversed(js_h):
                if i - b > 15 or (b, -1) in used:
                    continue
                for a_ in reversed([j for j in js_h if 5 <= b - j <= 40]):
                    if abs(H[a_] - H[b]) > 0.5 * a:
                        continue
                    tr = L[a_:b + 1].min()
                    if min(H[a_], H[b]) - tr < 2 * a or L[max(0, a_ - 15):a_].min() >= tr:
                        continue
                    if C[i] < tr and C[i - 1] >= tr:
                        ht = max(H[a_], H[b]) - tr; out.append(dict(i=i, dr=-1, stop=H[b] + BUF * a, t1=np.nan, t2=tr - ht / 2)); used.add((b, -1))
                    break
    return out


def next_level(lv, ent, dr, a):
    c = lv[(lv > ent + 0.1 * a)] if dr > 0 else lv[(lv < ent - 0.1 * a)]
    return (c.min() if dr > 0 else c.max()) if len(c) else np.nan


def det_P6(B, tf, sh, sl, D, SH):
    H, L, C, A = (B[k].values for k in ("high", "low", "close", "atr")); out = []; done = set()
    for i in range(110, len(B) - 1):
        a = A[i]
        if not np.isfinite(a):
            continue
        for dr in (1, -1):
            cand = SH["hammer"][i] or SH["bull_eng"][i] if dr > 0 else SH["star"][i] or SH["bear_eng"][i]
            if not cand or not gate(B, i, dr):
                continue
            piv = [j for j in range(i - 100, i - 3) if (sh[j] if dr > 0 else sl[j])]
            vals = np.array([H[j] if dr > 0 else L[j] for j in piv])
            for X in np.unique(np.round(vals / (0.25 * a))) * 0.25 * a if len(vals) else []:
                grp = [j for j, v in zip(piv, vals) if abs(v - X) <= 0.25 * a]
                if len(grp) < 2:
                    continue
                lvl = np.mean([H[j] if dr > 0 else L[j] for j in grp]); after = max(grp)
                brk = [k for k in range(after + 1, i) if (C[k] > lvl + 0.25 * a if dr > 0 else C[k] < lvl - 0.25 * a)]
                if not brk or i - brk[0] > 20 or (round(lvl, 2), dr) in done:
                    continue
                touch = (L[i] <= lvl + 0.25 * a and C[i] > lvl) if dr > 0 else (H[i] >= lvl - 0.25 * a and C[i] < lvl)
                if touch:
                    st = (L[i - 1:i + 1].min() - BUF * a) if dr > 0 else (H[i - 1:i + 1].max() + BUF * a)
                    tg = next_level(levels_at(B, i, sh, sl, D, tf), C[i], dr, a)
                    out.append(dict(i=i, dr=dr, stop=st, t1=np.nan, t2=tg)); done.add((round(lvl, 2), dr)); break
    return out


def det_P7(B, tf, sh, sl, D, SH):
    L, C, A = B.low.values, B.close.values, B.atr.values; out = []
    for i in range(110, len(B) - 1):
        a = A[i]
        if not np.isfinite(a) or not gate(B, i, 1):
            continue
        for name, ln in (("hammer", 1), ("bull_eng", 2), ("ms", 3)):
            if not SH[name][i]:
                continue
            s = i - ln + 1
            if not C[s - 1] < C[s - 6]:
                continue
            plow = L[s:i + 1].min(); lv = levels_at(B, i, sh, sl, D, tf)
            if not len(lv) or np.abs(lv - plow).min() > 0.25 * a:
                continue
            out.append(dict(i=i, dr=1, stop=plow - BUF * a, t1=np.nan, t2=next_level(lv, C[i], 1, a), kind=name)); break
    return out


def det_P8(B):
    H, L, C, O, A = (B[k].values for k in ("high", "low", "close", "open", "atr")); out = []
    for k in range(1, len(B) - 1):
        if L[k] > H[k - 1]:
            wb, wt = H[k - 1], L[k]
            for i in range(k + 1, min(k + 21, len(B) - 1)):
                if L[i] <= wt:
                    if C[i] >= wb and C[i] > O[i] and gate(B, i, 1):
                        out.append(dict(i=i, dr=1, stop=wb - BUF * A[i], t1=np.nan, t2=H[k:i].max()))
                    break
    return out


def det_P10(B, tf, BX):
    H, L, C, A = (B[k].values for k in ("high", "low", "close", "atr")); top, bot = BX; out = []; used = -1
    for k in range(21, len(B) - 12):
        if not np.isfinite(top[k]) or k <= used:
            continue
        T, Bt = top[k], bot[k]; ht = T - Bt
        for dr0 in (1, -1):
            if not ((C[k] > T) if dr0 > 0 else (C[k] < Bt)):
                continue
            for i in range(k + 1, k + 11):
                ext = H[k:i + 1].max() if dr0 > 0 else L[k:i + 1].min()
                if (ext > T + 0.5 * ht) if dr0 > 0 else (ext < Bt - 0.5 * ht):
                    break
                if (C[i] < Bt) if dr0 > 0 else (C[i] > T):
                    dr = -dr0
                    if gate(B, i, dr):
                        st = ext + dr0 * BUF * A[i]; risk = dr * (C[i] - st)
                        out.append(dict(i=i, dr=dr, stop=st, t1=C[i] + dr * abs(risk), t2=(Bt - ht) if dr < 0 else (T + ht)))
                    used = i; break
    return out


# ---------------- run one setup line ----------------
RES = {}; ALL = []


def per(d):
    return "2016-19" if d < "2020" else ("2020-23" if d < "2024" else "2024-25")


def run_line(name, B, sigs, intraday, rr_gate=True):
    if not sigs:
        P(name, "no signals"); return
    G = pd.DataFrame(sigs); G["e"] = G.i + 1; A = B.atr.values; O = B.open.values
    G = G[G.e < len(B) - 1]
    if intraday:
        G = G[B.date.values[G.e] == B.date.values[G.i]]                               # entry bar must be the same day
    G["ent"] = O[G.e]; G["risk"] = G.dr * (G.ent - G.stop); G = G[(G.risk > 0) & np.isfinite(G.t2)]
    G = G[G.risk >= 0.25 * A[G.i.values]]                                           # Amendment 2: no stop closer than 0.25 ATR
    G["rr"] = G.dr * (G.t2 - G.ent) / G.risk; G = G[(G.rr >= RR_MIN) if rr_gate else (G.rr > 0)].copy()
    G = G.drop_duplicates("e").reset_index(drop=True)
    if not len(G):
        P(name, "no trades after the R:R gate"); return
    a = A[G.i.values]; G["ks"] = G.risk / a; G["kt"] = G.dr * (G.t2 - G.ent) / a
    t1ok = np.isfinite(G.t1.values) & (G.dr.values * (G.t1.values - G.ent.values) > 0)
    G["kt1"] = np.where(t1ok, G.dr * (G.t1 - G.ent) / a, np.nan)
    R2, x2 = sim(B, G.e.values, G.dr.values, G.stop.values, G.t2.values, intraday)
    R1, _ = sim(B, G.e.values, G.dr.values, G.stop.values, np.where(t1ok, G.t1.values, G.t2.values), intraday)
    G["R"] = np.where(t1ok, (R1 + R2) / 2, R2); G["pct"] = G.R * G.risk / G.ent * 100; G["tgt_pct"] = G.dr * (G.t2 - G.ent) / G.ent * 100
    G["date"] = B.date.values[G.e]; G["per"] = G.date.map(per)
    Cn = control(B, G, intraday)
    G["ctrl"] = np.nanmean(Cn, axis=1)
    out = {}
    for p, g in G.groupby("per"):
        cm = np.nanmean(Cn[g.index.values], axis=0)                                                # 200 control means
        mu = float(g.R.mean()); c95 = float(np.nanpercentile(cm, 95)); z = (mu - np.nanmean(cm)) / np.nanstd(cm) if np.nanstd(cm) > 0 else np.nan
        out[p] = dict(n=len(g), win=round(float((g.R > 0).mean() * 100)), meanR=round(mu, 3), ctrl_meanR=round(float(np.nanmean(cm)), 3), ctrl95=round(c95, 3),
                      z=round(float(z), 2), mean_pct=round(float(g.pct.mean()), 3), tgt_pct=round(float(g.tgt_pct.mean()), 2), long_share=round(float((g.dr > 0).mean() * 100)))
    RES[name] = out; G.assign(line=name).to_csv(os.path.join(OUT, f"trades_{name}.csv"), index=False)
    P(name, json.dumps(out))


TFS = dict(P1=["m30", "h1", "daily"], P2=["m15", "h1"], P3=["m15", "h1", "daily"], P4=["h1", "daily"], P5=["h1", "daily"], P6=["m15", "h1", "daily"],
           P7=["m15", "h1", "daily"], P8=["daily"], P10=["h1", "daily"])
Dl = day_levels(None)
for tf in ["m15", "m30", "h1", "daily"]:
    B = bars(tf); intraday = tf != "daily"; sh, sl = swings(B); SH = shapes(B); BX = boxes(B)
    P(f"--- {tf}: {len(B)} bars")
    if tf in TFS["P1"]:
        for v in ("A", "B"):
            run_line(f"P1{v}_{tf}", B, det_P1(B, tf, Dl, v), intraday)
    if tf in TFS["P2"]:
        run_line(f"P2_{tf}", B, det_P2(B, tf), intraday)
    if tf in TFS["P3"]:
        for v in ("A", "B"):
            run_line(f"P3{v}_{tf}", B, det_P3(B, tf, v, BX), intraday, rr_gate=(v == "A"))
    if tf in TFS["P4"]:
        s4 = det_P4(B, tf)
        for kind in ("asc_up", "desc_down", "desc_up"):
            run_line(f"P4{kind}_{tf}", B, [s for s in s4 if s["kind"] == kind], intraday)
    if tf in TFS["P5"]:
        run_line(f"P5_{tf}", B, det_P5(B, tf, sh, sl), intraday, rr_gate=False)
    if tf in TFS["P6"]:
        run_line(f"P6_{tf}", B, det_P6(B, tf, sh, sl, Dl, SH), intraday)
    if tf in TFS["P7"]:
        run_line(f"P7_{tf}", B, det_P7(B, tf, sh, sl, Dl, SH), intraday)
    if tf in TFS["P8"]:
        run_line(f"P8_{tf}", B, det_P8(B), intraday)
    if tf in TFS["P10"]:
        run_line(f"P10_{tf}", B, det_P10(B, tf, BX), intraday)
    json.dump(RES, open(os.path.join(OUT, "result_partial.json"), "w"), indent=1)


# ---------------- P9: Crabel ORB after a contraction day, his management, 1-minute ----------------
def run_P9():
    g = M.groupby("date"); D = pd.DataFrame(dict(o=g.open.first(), h=g.high.max(), l=g.low.min(), c=g.close.last())).reset_index()
    rgd = D.h - D.l; D["nr4"] = rgd <= rgd.rolling(4).min(); D["nr7"] = rgd <= rgd.rolling(7).min()
    D["inside"] = (D.h <= D.h.shift(1)) & (D.l >= D.l.shift(1)); D["setup"] = (D.nr4 | D.nr7 | D.inside).shift(1).fillna(False).astype(bool)
    D["stretch"] = np.minimum(D.h - D.o, D.o - D.l).rolling(10).mean().shift(1)
    pc = D.c.shift(1); tr = np.maximum(rgd, np.maximum((D.h - pc).abs(), (D.l - pc).abs())); D["atr"] = tr.rolling(14).mean().shift(1)
    D["trend"] = D.date.map(prev_up).astype(float)
    MD = {d: x for d, x in M.groupby("date")}; dates = list(D.date); di = {d: k for k, d in enumerate(dates)}

    def day_trade(k, dr, stretch, trig_min=None):
        x = MD[dates[k]]; o = D.o[k]; hi, lo, cl, mi = x.high.values, x.low.values, x.close.values, x.minute.values
        lvl = o + dr * stretch
        if trig_min is None:
            hit = np.where((hi >= lvl) if dr > 0 else (lo <= lvl))[0]
            if not len(hit):
                return None
            t = hit[0]
        else:
            t = int(np.searchsorted(mi, trig_min)); lvl = cl[t - 1] if t > 0 else o
            if t >= len(cl) - 1:
                return None
        ent = lvl if trig_min is None else cl[t]; risk = abs(ent - o) if trig_min is None else stretch
        stop = ent - dr * risk
        for u in range(t, len(cl)):
            if u - t <= 10:
                if u - t == 10 and dr * (cl[u] - ent) <= 0 and not any(dr * (cl[t:u + 1] - ent) > 0):
                    return (dr * (cl[u] - ent) - COST * ent) / risk, mi[t]
            if (lo[u] <= stop) if dr > 0 else (hi[u] >= stop):
                return (dr * (stop - ent) - COST * ent) / risk, mi[t]
        R = dr * (cl[-1] - ent) / risk
        if dr > 0 and cl[-1] - ent >= 2 * stretch:
            for j in range(k + 1, min(k + 6, len(dates))):
                if D.c[j] < D.c[j - 1] or j == min(k + 5, len(dates) - 1):
                    R = (D.c[j] - ent) / risk; break
        return R - COST * ent / risk, mi[t]

    rows = []
    for k in range(20, len(D)):
        if not D.setup[k] or not np.isfinite(D.stretch[k]) or D.stretch[k] <= 0 or not np.isfinite(D.trend[k]):
            continue
        dr = 1 if D.trend[k] > 0.5 else -1
        r = day_trade(k, dr, D.stretch[k])
        if r:
            rows.append(dict(date=dates[k], dr=dr, R=r[0], minute=r[1], ks=D.stretch[k] / D.atr[k], per=per(dates[k])))
    G = pd.DataFrame(rows); pool = {s: [k for k in range(20, len(D)) if np.isfinite(D.trend[k]) and (D.trend[k] > 0.5) == s and np.isfinite(D.atr[k])] for s in (True, False)}
    Cn = np.full((len(G), NDRAW), np.nan)
    for j, r in enumerate(G.itertuples()):
        ks = rng.choice(pool[r.dr > 0], NDRAW)
        for q, k in enumerate(ks):
            z = day_trade(k, r.dr, r.ks * D.atr[k], trig_min=r.minute)
            Cn[j, q] = z[0] if z else np.nan
    out = {}
    for p, g in G.groupby("per"):
        idx = list(g.index); cm = np.nanmean(Cn[idx], axis=0); mu = float(g.R.mean())
        out[p] = dict(n=len(g), win=round(float((g.R > 0).mean() * 100)), meanR=round(mu, 3), ctrl_meanR=round(float(np.nanmean(cm)), 3), ctrl95=round(float(np.nanpercentile(cm, 95)), 3),
                      z=round(float((mu - np.nanmean(cm)) / np.nanstd(cm)), 2), long_share=round(float((g.dr > 0).mean() * 100)))
    RES["P9_1m"] = out; G.to_csv(os.path.join(OUT, "trades_P9_1m.csv"), index=False); P("P9_1m", json.dumps(out))


run_P9()
N = len(RES)
from statistics import NormalDist
zc = NormalDist().inv_cdf(1 - 0.05 / max(N, 1))
summary = {}
for k, v in RES.items():
    f, c = v.get("2016-19"), v.get("2020-23")
    ok = bool(f and c and f["n"] >= 30 and c["n"] >= 30 and f["meanR"] > 0 and c["meanR"] > 0 and f["meanR"] > f["ctrl95"] and c["meanR"] > c["ctrl95"])
    summary[k] = dict(PASS=ok, PASS_at_5pct_over_N=bool(ok and c["z"] >= zc))
json.dump(dict(results=RES, summary=summary, N=N, z_needed=round(zc, 2)), open(os.path.join(OUT, "result.json"), "w"), indent=1)
P("N lines", N, "z needed", round(zc, 2)); P(json.dumps(summary, indent=0))
