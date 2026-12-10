#!/usr/bin/env python3
"""PREREG_2026-12-08_roan-maverick-two-repos-on-their-own_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rm_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "rm_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0; LAST_ENTRY = 930


# ---------------------------------------------------------------- data
def minute_series(plist):
    B = pd.concat([E.bars_of(V.PERIODS[p]).reset_index() for p in plist]).drop_duplicates(["di", "m"])
    return B[(B.m >= 571) & (B.m <= 960)].sort_values(["di", "m"]).reset_index(drop=True)


def resample(B, tf):
    if tf == "D":
        g = B.groupby("di", sort=True)
        X = g.agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum")).reset_index(); X["t"] = 960
    else:
        g = B.assign(k=(B.m - 571) // tf).groupby(["di", "k"], sort=True)
        X = g.agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum"), t=("m", "max")).reset_index()
    X["last"] = X.di.ne(X.di.shift(-1)).to_numpy()
    return X


def htf_bias(B, X):
    """the previous completed session 4-hour bar's close vs its EMA 50 (Pine [1] + lookahead_on); blocks 9:30-13:30, 13:30-16:00"""
    blk = (B.m > 810).astype(int); F = B.assign(b=blk).groupby(["di", "b"], sort=True).close.last().reset_index()
    e = ema(F.close.to_numpy(float), 50); F["bias"] = np.sign(F.close.to_numpy() - e); F["bias_prev"] = F.bias.shift(1)
    key = dict(zip(zip(F.di, F.b), F.bias_prev)); xb = (X.t.to_numpy() > 810).astype(int)
    return np.array([key.get((d, b), np.nan) for d, b in zip(X.di, xb)])


# ---------------------------------------------------------------- indicators (Pine / the repo's own formulas, causal)
def seeded(x, n, alpha):
    out = np.full(len(x), np.nan); s = 0.0; cnt = 0; prev = np.nan
    for i, v in enumerate(x):
        if np.isnan(v): continue
        if np.isnan(prev):
            cnt += 1; s += v
            if cnt == n: prev = s / n; out[i] = prev
        else:
            prev = alpha * v + (1 - alpha) * prev; out[i] = prev
    return out


def rma(x, n): return seeded(x, n, 1.0 / n)
def ema(x, n): return seeded(x, n, 2.0 / (n + 1))
def sma(x, n): return pd.Series(x).rolling(n).mean().to_numpy()
def lag(x, k=1): return np.r_[np.full(k, np.nan), x[:-k]]


def rsi(c, n):
    ch = np.r_[np.nan, np.diff(c)]; g = np.where(ch > 0, ch, 0.0); lo = np.where(ch < 0, -ch, 0.0); g[0] = lo[0] = np.nan
    ag, al = rma(g, n), rma(lo, n)
    with np.errstate(divide="ignore", invalid="ignore"): r = np.where(al == 0, np.where(ag > 0, 100.0, 50.0), 100 - 100 / (1 + ag / al))
    return np.where(np.isnan(ag), np.nan, r)


def tr_(h, l, c):
    pc = lag(c); t = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))); t[0] = h[0] - l[0]; return t


def dmi(h, l, c, n):
    up = np.r_[np.nan, np.diff(h)]; dn = np.r_[np.nan, -np.diff(l)]
    pdm = np.where((up > dn) & (up > 0), up, 0.0); mdm = np.where((dn > up) & (dn > 0), dn, 0.0); pdm[0] = mdm[0] = np.nan
    tr = tr_(h, l, c); tr[0] = np.nan; at = rma(tr, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        p = 100 * rma(pdm, n) / at; m_ = 100 * rma(mdm, n) / at; s = p + m_; dx = np.abs(p - m_) / np.where(s == 0, 1, s)
    return p, m_, 100 * rma(dx, n)


def linreg_end(y, n):
    k = np.arange(n); out = np.full(len(y), np.nan)
    if len(y) < n: return out
    W = sliding_window_view(y, n); sx, sxx = k.sum(), (k * k).sum(); den = n * sxx - sx * sx
    sy = W.sum(1); sxy = (W * k).sum(1); slope = (n * sxy - sx * sy) / den; out[n - 1:] = (sy - slope * sx) / n + slope * (n - 1); return out


def fv_gap(c, n):
    resid = c - linreg_end(c, n); sd = pd.Series(resid).rolling(n).std(ddof=1).to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"): z = resid / sd
    z[~np.isfinite(z)] = np.nan; return z


def pct_rank(x, n):
    out = np.full(len(x), np.nan)
    if len(x) <= n: return out
    W = sliding_window_view(x[:-1], n); cur = x[n:]; out[n:] = (W <= cur[:, None]).sum(1) / n * 100
    out[n:][np.isnan(W).any(1) | np.isnan(cur)] = np.nan; return out


# ---------------------------------------------------------------- repository A: signals and its own engine
def sig_A(X, name):
    o, h, l, c = (X[k].to_numpy(float) for k in "ohlc"); F = np.zeros(len(X), bool)
    if name == "A1":
        r = rsi(c, 2); s2 = sma(c, 200)
        return dict(el=(r < 10) & (c > s2), xl=r > 70, es=F, xs=F, stop=0.08, hold=0)
    if name.startswith("A2"):
        z = fv_gap(c, 60)
        return dict(el=z < -2, xl=z > 0, es=z > 2, xs=z < 0, stop=0.0, hold=30)
    if name == "A3":
        _, _, adx = dmi(h, l, c, 14); hh = lag(pd.Series(h).rolling(55).max().to_numpy()); ll = lag(pd.Series(l).rolling(20).min().to_numpy())
        return dict(el=(c > hh) & (adx > 20), xl=c < ll, es=F, xs=F, stop=0.0, hold=0)


def engine_A(X, S, same_day):
    """the repository's simulate(): decide at the close, fill at the next open; stop vs the bar's low / high from the fill bar on"""
    o, h, l, c = (X[k].to_numpy(float) for k in "ohlc"); di = X.di.to_numpy(); t_ = X.t.to_numpy(); last = X["last"].to_numpy(); n = len(X)
    el, xl, es, xs = (np.nan_to_num(S[k].astype(float)).astype(bool) for k in ("el", "xl", "es", "xs")); stop, hold = S["stop"], S["hold"]
    pos = desired = 0; ent = 0.0; held = 0; d0 = None; rows = []
    def close(px, side, i): rows.append((int(d0), side, side * (px / ent - 1) * 68000.0, held))
    for i in range(1, n):
        if desired != pos:
            if pos != 0: close(o[i], pos, i)
            if desired != 0: ent = o[i]; held = 0; d0 = di[i]
            pos = desired
        if pos != 0:
            held += 1
            if pos == 1 and stop > 0 and l[i] <= ent * (1 - stop): close(min(o[i], ent * (1 - stop)), 1, i); pos = desired = 0
            elif pos == -1 and stop > 0 and h[i] >= ent * (1 + stop): close(max(o[i], ent * (1 + stop)), -1, i); pos = desired = 0
        if same_day and last[i] and pos != 0: close(c[i], pos, i); pos = 0
        can = not (same_day and (t_[i] > LAST_ENTRY or last[i]))
        if pos == 1:
            desired = 1
            if xl[i] or (hold > 0 and held >= hold): desired = 0
            if es[i] and not el[i] and can: desired = -1
        elif pos == -1:
            desired = -1
            if xs[i] or (hold > 0 and held >= hold): desired = 0
            if el[i] and not es[i] and can: desired = 1
        else:
            desired = 1 if (el[i] and not es[i] and can) else -1 if (es[i] and not el[i] and can) else 0
    if pos != 0: close(c[-1], pos, n - 1)
    return rows


# ---------------------------------------------------------------- repository B: AI Agent Lens
def sig_B(X, bias):
    o, h, l, c, v = (X[k].to_numpy(float) for k in "ohlcv")
    eF, eM, eS = ema(c, 20), ema(c, 50), ema(c, 200); r = rsi(c, 14); mc = ema(c, 12) - ema(c, 26); hist = mc - ema(mc, 9)
    dp, dm, adx = dmi(h, l, c, 14); tr = tr_(h, l, c); tr[0] = np.nan; at = rma(tr, 14); ap = pct_rank(at, 100); va = sma(v, 20)
    with np.errstate(divide="ignore", invalid="ignore"): rv = np.where(va > 0, v / va, np.nan)
    bull, bear = c > o, c < o; hp = lag(hist)
    lT = 7 * (eF > eM) + 7 * (eM > eS) + 6 * (c > eF); sT = 7 * (eF < eM) + 7 * (eM < eS) + 6 * (c < eF)
    lM = np.where(r > 50, np.where(r >= 75, 4, 10), 0) + 5 * (hist > 0) + 5 * (hist > hp); sM = np.where(r < 50, np.where(r <= 25, 4, 10), 0) + 5 * (hist < 0) + 5 * (hist < hp)
    lS = 10 * (dp > dm) + 10 * ((dp > dm) & (adx >= 20)); sS = 10 * (dm > dp) + 10 * ((dm > dp) & (adx >= 20))
    lV = np.where(bull & (rv >= 1.5), 20, np.where(bull & (rv >= 1.0), 12, np.where(bull, 6, 0))); sV = np.where(bear & (rv >= 1.5), 20, np.where(bear & (rv >= 1.0), 12, np.where(bear, 6, 0)))
    b = np.nan_to_num(bias, nan=0.0); lH = np.where(b == 1, 20, np.where(b == 0, 10, 0)); sH = np.where(b == -1, 20, np.where(b == 0, 10, 0))
    L = (lT + lM + lS + lV + lH).astype(float); S_ = (sT + sM + sS + sV + sH).astype(float)
    ok = np.isfinite(eS) & np.isfinite(lag(eS, 5)) & np.isfinite(r) & np.isfinite(hist) & np.isfinite(hp) & np.isfinite(adx) & np.isfinite(ap) & np.isfinite(rv) & np.isfinite(at)
    hv = ap >= 90; tu = (c > eS) & (eS > lag(eS, 5)) & (adx >= 20); td = (c < eS) & (eS < lag(eS, 5)) & (adx >= 20)
    lc = (L >= 70) & (lag(L) < 70) & ~(td & ~hv) & ~hv; sc = (S_ >= 70) & (lag(S_) < 70) & ~(tu & ~hv) & ~hv
    lc &= ok & np.isfinite(lag(L)); sc &= ok & np.isfinite(lag(S_))
    return lc & ~sc, sc & ~lc, at


def engine_B(X, ls, ss, at, same_day):
    o, h, l, c = (X[k].to_numpy(float) for k in "ohlc"); di = X.di.to_numpy(); t_ = X.t.to_numpy(); last = X["last"].to_numpy(); n = len(X)
    side = 0; ent = stop = t2 = 0.0; tb = -1; d0 = None; rows = []
    def close(px, i): rows.append((int(d0), side, side * (px / ent - 1) * 68000.0, i - tb))
    for i in range(n):
        if side != 0 and i > tb:
            if side == 1:
                if l[i] <= stop: close(min(o[i], stop), i); side = 0
                elif h[i] >= t2: close(max(o[i], t2), i); side = 0
            else:
                if h[i] >= stop: close(max(o[i], stop), i); side = 0
                elif l[i] <= t2: close(min(o[i], t2), i); side = 0
        can = not (same_day and (t_[i] > LAST_ENTRY or last[i]))
        for want, sg in ((1, ls[i]), (-1, ss[i])):
            if sg and side != want and can and np.isfinite(at[i]):
                if side != 0: close(c[i], i)
                side = want; ent = c[i]; risk = 1.5 * at[i]; stop = ent - want * risk; t2 = ent + want * 3.0 * risk; tb = i; d0 = di[i]
                break
        if same_day and last[i] and side != 0: close(c[i], i); side = 0
    if side != 0: close(c[-1], n - 1)
    return rows


# ---------------------------------------------------------------- checks
def driftless_check():
    rng = np.random.default_rng(5); out = []
    for rep in range(30):
        nd = 120; steps = rng.normal(0, 0.0007 / np.sqrt(200), (nd * 390, 200)); px = 300 * np.exp(np.cumsum(steps.ravel())).reshape(nd * 390, 200)
        o = np.r_[300.0, px[:-1, -1]]; B = pd.DataFrame(dict(di=np.repeat(np.arange(nd) + 20990101, 390), m=np.tile(np.arange(571, 961), nd), open=o, high=np.maximum(px.max(1), o),
                                                          low=np.minimum(px.min(1), o), close=px[:, -1], volume=rng.integers(1000, 5000, nd * 390).astype(float)))
        X = resample(B, 15)
        for nm in ("A1", "A2", "A3"): out += [r[2] for r in engine_A(X, sig_A(X, nm), True)]
        ls, ss, at = sig_B(X, htf_bias(B, X)); out += [r[2] for r in engine_B(X, ls, ss, at, True)]
    y = np.array(out); se = y.std() / np.sqrt(len(y)); print(f"driftless check: {len(y)} trades, mean {y.mean():+.2f}c (se {se:.2f})")
    assert abs(y.mean()) < 3 * se, "engine biased"


def period_of(d):
    for p in PER:
        a, b = V.PERIODS[p][1], V.PERIODS[p][2]
        if a <= d <= b: return p
    return None


def cell(G, bench):
    G = G[G.p.notna()]
    if len(G) < 20: return dict(n=int(len(G)))
    y = G.y.to_numpy() - COST; per = {p: round(float(y[(G.p == p).to_numpy()].mean()), 1) for p in PER if (G.p == p).any()}
    sc = float(H.score(y, G.d.to_numpy())); ok = len(per) == 3 and all(v > 0 for v in per.values())
    word = "TOO FEW" if len(G) < 60 else "PASS" if ok and sc >= 2.5 else "LEAN" if ok and sc >= 1.5 else "NO"
    r = dict(n=int(len(G)), before=round(float(G.y.mean()), 1), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), right=round(float((G.y > 0).mean() * 100)),
             score=round(sc, 2), per=per, word=word, bars_held=round(float(G.held.mean()), 1))
    if bench is not None and (G.side > 0).all(): r["excess_over_holding"] = round(float((G.y - G.held * G.p.map(bench)).mean()), 1)
    return r


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    driftless_check()
    A_CELLS = [("A1", 1), ("A2 long", 1), ("A2 short", -1), ("A3", 1)]; out = {}; allA = {}; allB = {}
    for series in (("early", "check"), ("build",)):
        B = minute_series(series)
        for tf in ("D", 60, 15, 5):
            X = resample(B, tf); bias = htf_bias(B, X) if tf != "D" else np.zeros(len(X))
            n0 = len(X) * 2 // 3; X0 = X.iloc[:n0].reset_index(drop=True)
            bench = {p: float((X.c / X.c.shift(1) - 1)[X.di.map(period_of) == p].mean() * 68000.0) for p in PER}
            forms = (False,) if tf == "D" else (False, True)
            if tf != 5:
                for nm in ("A1", "A2", "A3"):
                    S = sig_A(X, nm); S0 = sig_A(X0, nm)
                    for k in ("el", "xl", "es", "xs"): assert (np.nan_to_num(S0[k].astype(float)) == np.nan_to_num(S[k][:n0].astype(float))).all(), f"look-ahead {nm} {k}"
                    for sd in forms:
                        for d, s, y, hd in engine_A(X, S, sd): allA.setdefault((nm, tf, sd), []).append((d, s, y, hd))
                allA.setdefault(("bench", tf), {}).update({p: bench[p] for p in series})
            ls, ss, at = sig_B(X, bias); ls0, ss0, _ = sig_B(X0, bias[:n0]); assert (ls0 == ls[:n0]).all() and (ss0 == ss[:n0]).all(), "look-ahead B"
            for sd in forms:
                for d, s, y, hd in engine_B(X, ls, ss, at, sd): allB.setdefault((tf, sd), []).append((d, s, y, hd))
            allB.setdefault(("bench", tf), {}).update({p: bench[p] for p in series})
    lab = lambda tf, sd: ("daily" if tf == "D" else f"{tf}m") + ("" if tf == "D" else (" same-day" if sd else " as designed"))
    for nm, side in A_CELLS:
        base = nm.split()[0]
        for tf in ("D", 60, 15):
            for sd in ((False,) if tf == "D" else (False, True)):
                G = pd.DataFrame(allA.get((base, tf, sd), []), columns=["d", "side", "y", "held"]); G = G[G.side == side]; G["p"] = G.d.map(period_of)
                out[f"A|{nm}|{lab(tf, sd)}"] = cell(G, allA[("bench", tf)] if side > 0 and not sd else None)
    for tf in ("D", 60, 15, 5):
        for sd in ((False,) if tf == "D" else (False, True)):
            G0 = pd.DataFrame(allB.get((tf, sd), []), columns=["d", "side", "y", "held"]); G0["p"] = G0.d.map(period_of)
            for side, sn in ((1, "long"), (-1, "short")): out[f"B|Lens {sn}|{lab(tf, sd)}"] = cell(G0[G0.side == side], allB[("bench", tf)] if side > 0 and not sd else None)
    res = dict(counts={w: sum(v.get("word") == w for v in out.values()) for w in ("PASS", "LEAN", "NO", "TOO FEW")}, cells=out)
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print(res["counts"])
    for k, v in out.items(): print(k, v)
