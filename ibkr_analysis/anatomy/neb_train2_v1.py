#!/usr/bin/env python3
"""PREREG_2026-12-08_nebula-detectors-screen-pool10_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore neb_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "neb_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0; SCREEN = ((20190102, 20201222), (20220110, 20231229)); M0, M1 = 630, 895


def S(x): return pd.Series(np.asarray(x, float))
def sma(x, n): return S(x).rolling(n).mean().to_numpy()
def sd(x, n): return S(x).rolling(n).std(ddof=0).to_numpy()
def hi(x, n): return S(x).rolling(n).max().to_numpy()
def lo(x, n): return S(x).rolling(n).min().to_numpy()
def rma(x, n): return S(x).ewm(alpha=1.0 / n, adjust=False).mean().to_numpy()
def sh(x, k): return S(x).shift(k).to_numpy() if np.asarray(x).dtype != bool else pd.Series(x).shift(k, fill_value=False).to_numpy(bool)
def wma(x, n): w = np.arange(1, n + 1.0); w /= w.sum(); return S(x).rolling(n).apply(lambda a: a @ w, raw=True).to_numpy()
def anyprev(b, k0, k1): return np.any([sh(b, k) for k in range(k0, k1 + 1)], axis=0)
def xo(a, b): return (a > b) & (sh(a, 1) <= sh(b, 1))
def xu(a, b): return (a < b) & (sh(a, 1) >= sh(b, 1))
def rsi(c, n): d = np.diff(c, prepend=np.nan); u = rma(np.maximum(d, 0), n); dn = rma(-np.minimum(d, 0), n); return np.where(dn == 0, 100.0, 100 - 100 / (1 + u / np.where(dn == 0, 1, dn)))


def linreg(x, n):
    i = np.arange(n); xm = i.mean(); w = 1.0 / n + (i - xm) * ((n - 1) - xm) / ((i - xm) ** 2).sum(); return S(x).rolling(n).apply(lambda a: a @ w, raw=True).to_numpy()


def wave(o, c):
    n = len(o); G = c > o; R = c < o; bG = np.zeros(n, bool); bR = np.zeros(n, bool); wb = np.zeros(n, bool); wsl = np.zeros(n, bool); gG = np.zeros(n, bool); gR = np.zeros(n, bool); st = np.zeros(n, int); sp = np.zeros(n, int); ws = 0
    for t in range(n):
        wsp = ws; nog = nor = False
        if G[t]:
            for j in range(t - 1, max(t - 201, -1), -1):
                if bR[j]: break
                if ws == 1 and R[j]: break
                if ws == 2 and o[t] >= c[j] and G[j]: nog = True; bG[t] = True; ws = 1; break
            if t and G[t - 1] and o[t] >= c[t - 1]: ws = 1; bG[t] = True; gG[t] = True
        if R[t]:
            for j in range(t - 1, max(t - 201, -1), -1):
                if bG[j]: break
                if ws == 2 and G[j]: break
                if ws == 1 and o[t] <= c[j] and R[j]: nor = True; bR[t] = True; ws = 2; break
            if t and R[t - 1] and o[t] < c[t - 1]: ws = 2; bR[t] = True; gR[t] = True
        wb[t] = nog and wsp == 2; wsl[t] = nor and wsp == 1; st[t] = ws; sp[t] = wsp
    return wb, wsl, st, sp


def detect(o, h, l, c, v):
    """returns {name: (buy, sell)} boolean arrays; every value at bar t uses bars <= t only"""
    n = len(c); G = c > o; R = c < o; chg = np.diff(c, prepend=np.nan); D = {}
    wb, wsl, st, sp = wave(o, c); D["wave"] = (wb, wsl)
    # ultimate: watch then trigger
    r32 = rsi(c, 32); rb = wma(r32, 32); rdv = sd(r32, 32); rma_ = wma(r32, 24); pb = sma(c, 20); pdv = 2.0 * sd(c, 20); tr = np.maximum(h - l, np.maximum(np.abs(h - sh(c, 1)), np.abs(l - sh(c, 1)))); atr = rma(np.where(np.isfinite(tr), tr, h - l), 30); am = wma(c, 10)
    bw = xo(c, pb - pdv) | xo(r32, rb - 2 * rdv) | xo(r32, np.full(n, 25.0)) | xu(h, am - 1.5 * atr); sw = xu(c, pb + pdv) | xu(r32, rb + 2 * rdv) | xu(r32, np.full(n, 75.0)) | xo(l, am + 1.5 * atr)
    bt = xo(r32, rb) | xo(r32, np.full(n, 25.0)) | xo(r32, rma_); stg = xu(r32, rb) | xu(r32, np.full(n, 75.0)) | xu(r32, rma_); ub = np.zeros(n, bool); us = np.zeros(n, bool); lb = ls = -10 ** 9
    for t in range(n):
        if bw[t]: lb = t
        if sw[t]: ls = t
        pbuy = (t - lb < 35) and bt[t] and not bw[t]; psell = (not pbuy) and (t - ls < 35) and stg[t] and not sw[t]
        if pbuy or psell: lb = ls = -10 ** 9
        ub[t] = pbuy; us[t] = psell
    D["ultimate"] = (ub, us); D["strong"] = (wb & (ub | anyprev(ub, 1, 3)), wsl & (us | anyprev(us, 1, 3)))
    # trampoline
    r14 = rsi(c, 14); bb = sma(c, 20); dv = 2.0 * sd(c, 20); bbw = 2 * dv / bb; tdn = R & (r14 <= 25) & (c < bb - dv) & (bbw > 0.0015); tup = G & (r14 >= 72) & (c > bb + dv) & (bbw > 0.0015)
    gu = G & anyprev(tdn, 1, 5) & (h > sh(h, 1)); gd = R & anyprev(tup, 1, 5) & (l < sh(l, 1)); tb = gu & ~anyprev(gu, 1, 4); ts = gd & ~anyprev(gd, 1, 4); D["trampoline"] = (tb, ts)
    # nine count
    nb = np.zeros(n, bool); ns = np.zeros(n, bool); b = s = 0
    for t in range(4, n):
        pb_, ps_ = b, s
        if c[t] < c[t - 4]: b = 1 if b == 9 else b + 1; s = 0
        else: s = 1 if s == 9 else s + 1; b = 0
        nb[t] = b == 9 or (pb_ == 8 and s == 1); ns[t] = s == 9 or (ps_ == 8 and b == 1)
    D["nine"] = (nb, ns)
    # engulfing after a 50-bar extreme
    l3, l50, h3, h50 = lo(l, 3), lo(l, 50), hi(h, 3), hi(h, 50); c1, o1 = sh(c, 1), sh(o, 1)
    eb = (c1 < o1) & G & (c > o1) & ((l3 < sh(l50, 1)) | (l3 < sh(l50, 2)) | (l3 < sh(l50, 3))); es = (c1 > o1) & R & (c < o1) & ((h3 > sh(h50, 1)) | (h3 > sh(h50, 2)) | (h3 > sh(h50, 3))); D["engulf"] = (eb, es)
    # squeeze momentum turn (threshold 0.02% of price instead of 5 NQ points)
    sb = sma(c, 20); sdv = 1.5 * sd(c, 20); rm = sma(h - l, 20); on = (sb - sdv > sb - 1.5 * rm) & (sb + sdv < sb + 1.5 * rm); val = linreg(c - ((hi(h, 20) + lo(l, 20)) / 2 + sb) / 2, 20); thr = 0.0002 * c; qb = np.zeros(n, bool); qs = np.zeros(n, bool); cr = cg = 0
    for t in range(1, n):
        vp = val[t - 1] if np.isfinite(val[t - 1]) else 0.0; x = val[t]
        if not np.isfinite(x): continue
        if x < vp and x < thr[t] and not on[t]: cr += 1
        if x > vp and x > thr[t] and not on[t]: cg += 1
        if x > vp and cr > 2 and x < thr[t] and not qb[t - 1]: cr = 0; qb[t] = True
        if x < vp and cg > 2 and x > thr[t] and not qs[t - 1]: cg = 0; qs[t] = True
    D["squeeze"] = (qb, qs)
    # shark, wick
    b5 = sma(r14, 30); d5 = 2.0 * sd(r14, 30); D["shark"] = (r14 < b5 - d5, r14 > b5 + d5); wbb = sma(c, 20); wd = 2.5 * sd(c, 20); kb = (l <= wbb - wd) & (c >= wbb - wd) & R; ks = (h >= wbb + wd) & (c < wbb + wd) & G; D["wick"] = (kb, ks)
    # vodka
    va = sma(v, 70); vdev = (va + 1.618034 * sd(va, 70)) / va * 0.11; spike = (v / va) * 0.145898 > vdev; vmin, vmax = lo(v, 20), hi(v, 20); vola = np.where(vmax > vmin, (v - vmin) / np.where(vmax > vmin, vmax - vmin, 1), 0.0)
    Rr = (hi(h, 2) - lo(l, 2)) / 2; rsr = np.clip(chg / np.where(Rr > 0, Rr, np.nan), -1, 1); cc = S(rsr * vola).ffill().to_numpy(); av = wma(vola, 12); av = np.where(av > 0, av, np.nan); dem = wma(np.maximum(cc, 0), 12) / av; sup = wma(-np.minimum(cc, 0), 12) / av
    bo = S(100 * wma(np.nan_to_num(sup), 5)).ffill().to_numpy(); bc = S(100 * wma(np.nan_to_num(dem), 5)).ffill().to_numpy(); rising = (bc - sh(bc, 1)) > 0; LL = wma(wma(wma(c, 7), 7), 7); up = (LL > sh(LL, 1)) & (bc > bo) & rising & G & spike; dn = (LL < sh(LL, 1)) & (bc < bo) & ~rising & R & spike
    D["vodka"] = (up & ~anyprev(up, 1, 4) & (sp == 1), dn & ~sh(dn, 1) & ~anyprev(up, 2, 4) & (sp == 2))
    # RSI divergence, known 5 bars after the pivot
    rs = S(r14); ph = (rs.shift(5) == rs.rolling(11).max()).to_numpy() & np.isfinite(r14); pl = (rs.shift(5) == rs.rolling(11).min()).to_numpy() & np.isfinite(r14); db = np.zeros(n, bool); ds = np.zeros(n, bool); lastH = lastL = None
    for t in range(10, n):
        if ph[t]:
            if lastH and 5 <= t - 1 - lastH[0] <= 60 and r14[t - 5] < lastH[1] and h[t - 5] > lastH[2]: ds[t] = True
            lastH = (t, r14[t - 5], h[t - 5])
        if pl[t]:
            if lastL and 5 <= t - 1 - lastL[0] <= 60 and r14[t - 5] > lastL[1] and l[t - 5] < lastL[2]: db[t] = True
            lastL = (t, r14[t - 5], l[t - 5])
    D["divergence"] = (db, ds)
    # early reversal: vector candle within 3 bars after a close through the last fractal
    pv = S(v).shift(1); spv = S(v * (h - l)); vec = (v >= 2 * pv.rolling(10).mean().to_numpy()) | (spv.to_numpy() >= spv.shift(1).rolling(10).max().to_numpy()); sgh = np.sign(h - sh(h, 1)); sgl = np.sign(l - sh(l, 1)); dh = sgh + sh(sgh, 1); dl = sgl + sh(sgl, 1)
    bullf = (dh == -2) & (sh(dh, 2) == 2) & (sh(h, 2) == hi(h, 5)); bearf = (dl == 2) & (sh(dl, 2) == -2) & (sh(l, 2) == lo(l, 5)); uv = S(np.where(bullf, sh(h, 2), np.nan)).ffill().to_numpy(); lv = S(np.where(bearf, sh(l, 2), np.nan)).ffill().to_numpy(); upc = xo(c, uv); dnc = xu(c, lv)
    yb = vec & G & (upc | anyprev(upc, 1, 3)); ys = vec & R & (dnc | anyprev(dnc, 1, 3)); D["early"] = (yb, ys)
    # points total against the running wave (first bar at or above the level)
    def two(b): return b | sh(b, 1)
    pts = 2 * two(eb | es) + 3 * two(nb | ns) + 4 * two(tb | ts) + 4 * two(qb | qs) + 2 * two(yb | ys) + 2 * two(D["shark"][0] | D["shark"][1]) + 2 * two(kb | ks)
    for k in (5, 7): a = pts >= k; f = a & ~sh(a, 1); D[f"conf{k}"] = (f & (st == 2), f & (st == 1))
    return D


def period(p):
    b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.m >= 571) & (b.m <= 960)].sort_values(["di", "m"]).reset_index(drop=True); days = np.sort(b.di.unique())
    Cc = b.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float); lr = np.diff(np.log(Cc), axis=1, prepend=np.nan); lr[:, 0] = np.nan; sq = np.nan_to_num(lr) ** 2; cs = np.cumsum(sq, axis=1); rv = np.sqrt(cs - np.concatenate([np.zeros((len(days), 60)), cs[:, :-60]], axis=1))
    out = {}
    for tf in (1, 5):
        if tf == 1: X = b
        else: g = b.assign(k=(b.m - 571) // 5).groupby(["di", "k"], sort=True); X = g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum"), m=("m", "max")).reset_index(); X = X[X.m % 5 == 0].reset_index(drop=True)
        Dd = detect(*(X[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))); ok = (X.m.to_numpy() >= M0) & (X.m.to_numpy() <= M1) & (np.arange(len(X)) >= 300); out[tf] = (X.di.to_numpy(), X.m.to_numpy(), {k: (a & ok, s & ok) for k, (a, s) in Dd.items()})
    return dict(days=days, Cc=Cc, rv=rv, sig=out)


def trades(P, d, m, fire, cut, p):
    """first firing, then none of the same detector until that trade is closed"""
    rows = []; last = (0, -999)
    for i in np.flatnonzero(fire):
        if d[i] == last[0] and m[i] < last[1] + 61: continue
        di = np.searchsorted(P["days"], d[i]); k = m[i] - 571; e, x = P["Cc"][di, k + 1], P["Cc"][di, k + 61]
        if not (np.isfinite(e) and np.isfinite(x)): continue
        last = (d[i], m[i]); rows.append((d[i], m[i], (x / e - 1) * 68000.0, P["rv"][di, k] > cut[k], p))
    return rows


def cell(T, side):
    if not len(T): return dict(n=0, WORD="TOO FEW")
    y = side * T.rem.to_numpy() - COST; per = {p: (round(float(y[(T.p == p).to_numpy()].mean()), 1) if (T.p == p).any() else None) for p in PER}; sc = float(H.score(y, T.d.to_numpy())) if len(T) >= 20 else 0.0; pos = all(v is not None and v > 0 for v in per.values())
    word = "TOO FEW" if len(T) < 60 else "PASS" if (pos and sc >= 2.5) else "LEAN" if (pos and sc >= 1.5) else "NO"
    return dict(n=int(len(T)), after=round(float(y.mean()), 1), right=round(float((side * T.rem > 0).mean() * 100)), score=round(sc, 2), per=per, WORD=word)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    P = {p: period(p) for p in PER}; rvs = []
    for p in PER:
        dd = P[p]["days"]; mk = np.zeros(len(dd), bool)
        for a, b_ in SCREEN: mk |= (dd >= a) & (dd <= b_)
        rvs.append(P[p]["rv"][mk])
    cut = np.nanquantile(np.vstack(rvs), 2 / 3, axis=0); out = {}; cols = ["d", "m", "rem", "busy", "p"]; rng = np.random.default_rng(8)
    for tf in (1, 5):
        names = list(P["build"]["sig"][tf][2])
        for nm in names:
            for si, sd_ in ((0, "buy"), (1, "sell")):
                T = pd.DataFrame([r for p in PER for r in trades(P[p], P[p]["sig"][tf][0], P[p]["sig"][tf][1], P[p]["sig"][tf][2][nm][si], cut, p)], columns=cols); side = 1.0 if si == 0 else -1.0
                out[f"{nm}|{tf}m|{sd_}|all"] = cell(T, side); out[f"{nm}|{tf}m|{sd_}|busy"] = cell(T[T.busy.astype(bool)], side)
    # controls on the 5-minute grid
    ctl = {}
    for nm in ("hindsight", "random", "every"):
        rows = []
        for p in PER:
            d, m, _ = P[p]["sig"][5]; ok = (m >= M0) & (m <= M1); di = np.searchsorted(P[p]["days"], d); k = m - 571; fut = np.where(ok, P[p]["Cc"][di, np.minimum(k + 61, 389)] / P[p]["Cc"][di, np.minimum(k + 1, 389)] - 1, np.nan)
            fire = ok & (fut <= np.nanquantile(fut, 0.1)) if nm == "hindsight" else ok & (rng.random(len(d)) < 0.03) if nm == "random" else ok
            if nm == "every": rows += [(d[i], m[i], fut[i] * 68000.0, P[p]["rv"][di[i], k[i]] > cut[k[i]], p) for i in np.flatnonzero(fire & np.isfinite(fut))]
            else: rows += trades(P[p], d, m, fire, cut, p)
        T = pd.DataFrame(rows, columns=cols); ctl[nm] = dict(sell_all=cell(T, -1.0), sell_busy=cell(T[T.busy.astype(bool)], -1.0), buy_all=cell(T, 1.0), buy_busy=cell(T[T.busy.astype(bool)], 1.0))
    void = ctl["hindsight"]["sell_all"]["WORD"] != "PASS"; words = {}
    for k, v in out.items(): words.setdefault(v["WORD"], []).append(k)
    res = dict(VOID=void, tries=len(out), counts={k: len(v) for k, v in words.items()}, PASS=words.get("PASS", []), LEAN=words.get("LEAN", []), controls=ctl, cells=out)
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print("VOID", void, "tries", len(out), res["counts"]); print("PASS", res["PASS"]); print("LEAN", res["LEAN"])
    for k, v in ctl.items(): print(k, {a: (b.get("n"), b.get("after"), b.get("score"), b["WORD"]) for a, b in v.items()})
    for k, v in sorted(out.items(), key=lambda kv: -(kv[1].get("score") or -9)): print(k, v.get("n"), v.get("after"), v.get("right"), v.get("score"), v.get("per"), v["WORD"])
