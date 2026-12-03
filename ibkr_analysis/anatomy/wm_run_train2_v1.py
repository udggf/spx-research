#!/usr/bin/env python3
"""PREREG_2026-12-03_wick-map-multitimeframe_v1.md, step 3: the ONE outcome run (after the independent audit).
Moments, classes and flags come from wm_lib.py (the dry-run functions, verbatim) at z = 1.25 (the dry-run change).
Usage (train2): WM_Z=1.25 nice -n 10 ~/mm/venv/bin/python wm_run_train2_v1.py   -> wm_out/wm_results_v1.json"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault("WM_Z", "1.25")
import wm_lib as W
assert W.Z == 1.25, "z must be the dry-run value 1.25"
P = W.P; SPY, R = W.SPY, W.R; SEED, NB, COST = 20261203, 20000, 9.0
OUTD = os.path.join(HERE, "wm_out"); os.makedirs(OUTD, exist_ok=True); RES = {"z": W.Z}
CUT5 = [0.20374010950627433, 0.49864653084480476]; MED5 = 0.3284085731114155       # dry-run cut points (written in the prereg)
CUT1 = [0.20824154476704115, 0.5129647983181698]; CUT15 = [0.24957524213602073, 0.646793176331991]

data = {s: W.load(s)[0] for s in [SPY] + R}; v_by = {s: W.vol_regime(data[s]) for s in [SPY] + R}
RES["split_fixes"] = W.OUT.get("split_fixes")


# ---------------- prices, u and outcomes ----------------
class Px:
    def __init__(self, r):
        r = r.reset_index(drop=True); self.r = r
        self.key = pd.Series(np.arange(len(r)), index=pd.MultiIndex.from_arrays([r["di"], r["m"]]))
        self.H, self.L, self.C = r["high"].to_numpy(), r["low"].to_numpy(), r["close"].to_numpy()
        pv = r.pivot_table(index="di", columns="m", values="close").reindex(columns=range(571, 961))
        self.days = pv.index.to_numpy(); self.row = {d: i for i, d in enumerate(self.days)}; self.CM = pv.to_numpy(float)
        self.era = r.groupby("di")["era"].first().reindex(pv.index).to_numpy(); self._u = {}

    def U(self, H):
        """u[day, m] = RMS over the previous 20 kept sessions of the era of (close m+1+H - close m+1), same clock minute"""
        if H in self._u: return self._u[H]
        D = np.full_like(self.CM, np.nan); n = self.CM.shape[1]
        for j in range(n):
            j1, j2 = j + 1, j + 1 + H
            if j2 < n: D[:, j] = self.CM[:, j2] - self.CM[:, j1]
        out = np.full_like(D, np.nan); sq = pd.DataFrame(D ** 2)
        for e in np.unique(self.era):
            ix = np.where(self.era == e)[0]
            out[ix] = np.sqrt(sq.iloc[ix].rolling(20, min_periods=20).mean().shift(1).to_numpy())
        self._u[H] = out; return out


PX = {s: Px(data[s]) for s in [SPY] + R}


def outcome(m, sym, H):
    """adds p0 (close of minute t+1), end (close of t+1+H), u, signed move (clip +-4u), cents (clip), path class"""
    px = PX[sym]; U = px.U(H); rows = []
    for d, mm, s in zip(m["di"].to_numpy(), m["m"].to_numpy(), m["s"].to_numpy()):
        i0 = px.key.get((d, mm + 1)); iE = px.key.get((d, mm + 1 + H)); dr = px.row.get(d)
        u = U[dr, mm - 571] if (dr is not None and 571 <= mm <= 960) else np.nan
        if i0 is None or iE is None or not np.isfinite(u) or u <= 0: rows.append((np.nan, np.nan, np.nan, "drop")); continue
        p0 = px.C[i0]; hh = px.H[i0 + 1:iE + 1]; ll = px.L[i0 + 1:iE + 1]
        up, dn = hh >= p0 + u, ll <= p0 - u
        ch, rv = (up, dn) if s > 0 else (dn, up)
        fc = int(np.argmax(ch)) if ch.any() else 10 ** 9; fr = int(np.argmax(rv)) if rv.any() else 10 ** 9
        path = "stall" if fc == fr == 10 ** 9 else ("both" if fc == fr else ("continue" if fc < fr else "reverse"))
        mv = s * (px.C[iE] - p0) / u; rows.append((float(np.clip(mv, -4, 4)), float(np.clip(s * (px.C[iE] - p0) * 100, -400 * u, 400 * u)), mv, path))
    o = pd.DataFrame(rows, columns=["mv", "cents", "mv_raw", "path"], index=m.index)
    m = pd.concat([m, o], axis=1); m["stall"] = (m["path"] == "stall").astype(float)
    return m[m["path"] != "drop"].copy()


# ---------------- statistic and bootstrap ----------------
SPYD = np.sort(data[SPY]["di"].unique()); ERA = np.where(SPYD <= 20201222, 1, 2)
BLK = {}
for e in (1, 2):
    ds = SPYD[ERA == e]
    for i, d in enumerate(ds): BLK[int(d)] = (e, i // 5)
BIDS = sorted(set(BLK.values())); BIX = {b: i for i, b in enumerate(BIDS)}; NBLK = len(BIDS); BERA = np.array([b[0] for b in BIDS])


def cells(df, g1, strata):
    code = df[strata].astype(str).agg("|".join, axis=1) if strata else pd.Series("all", index=df.index)
    return code, df[g1].astype(bool).to_numpy()


def used_strata(df, g1, strata):
    code, g = cells(df, g1, strata); t = pd.crosstab(code, g)
    if True not in t.columns or False not in t.columns: return []
    return sorted(t.index[(t[True] >= 20) & (t[False] >= 20)])


def D_of(df, val, g1, strata, used):
    """stratified gap: sum w (mean g1 - mean g2), w ~ group-1 count; strata fixed to `used`, empty-group strata skipped"""
    if len(df) == 0: return np.nan
    code, g = cells(df, g1, strata); v = df[val].to_numpy(float); num = 0.0; wsum = 0.0
    for c in used:
        k = (code == c).to_numpy(); a, b = v[k & g], v[k & ~g]
        if len(a) == 0 or len(b) == 0: continue
        num += len(a) * (a.mean() - b.mean()); wsum += len(a)
    return num / wsum if wsum else np.nan


def boot(df, val, g1, strata, used, pred, rng):
    """5-session blocks within era, all symbols together; returns (D, p) with p = (1 + #D* zero or wrong side) / (NB + 1)"""
    code, g = cells(df, g1, strata); cidx = {c: i for i, c in enumerate(used)}; nc = len(used)
    keep = code.isin(used).to_numpy(); v = df[val].to_numpy(float)[keep]; cc = code[keep].map(cidx).to_numpy() * 2 + g[keep].astype(int)
    bk = np.array([BIX[BLK[int(d)]] for d in df["di"].to_numpy()[keep]])
    S = np.zeros((NBLK, 2 * nc)); N = np.zeros((NBLK, 2 * nc)); np.add.at(S, (bk, cc), v); np.add.at(N, (bk, cc), 1.0)

    def Dvec(Ss, Nn):
        n0, n1 = Nn[..., 0::2], Nn[..., 1::2]; ok = (n0 > 0) & (n1 > 0)
        m1 = np.where(ok, Ss[..., 1::2] / np.where(n1 > 0, n1, 1), 0); m0 = np.where(ok, Ss[..., 0::2] / np.where(n0 > 0, n0, 1), 0)
        w = np.where(ok, n1, 0); return (w * (m1 - m0)).sum(-1) / np.maximum(w.sum(-1), 1e-12)
    D0 = float(Dvec(S, N)); bad = 0
    for _ in range(NB // 2000):
        C = np.zeros((2000, NBLK))
        for e in (1, 2):
            ix = np.where(BERA == e)[0]; C[:, ix] = rng.multinomial(len(ix), np.full(len(ix), 1.0 / len(ix)), size=2000)
        Ds = Dvec(C @ S, C @ N); bad += int((Ds >= 0).sum() if pred < 0 else (Ds <= 0).sum())
    return D0, (1 + bad) / (NB + 1)


def test(name, df, val, g1, strata, pred, thr, size, extra=None, rep=None, rep_df=None):
    rng = np.random.default_rng(SEED); used = used_strata(df, g1, strata)
    D, p = boot(df, val, g1, strata, used, pred, rng)
    eras = {e: D_of(df[df["era"] == e], val, g1, strata, used) for e in (1, 2)}
    o = {"n_g1": int(df[g1].astype(bool).sum()), "n_g2": int((~df[g1].astype(bool)).sum()), "strata_used": len(used), "D": round(D, 4), "p": p,
         "E1": round(eras[1], 4), "E2": round(eras[2], 4)}
    side = (lambda x: np.isfinite(x) and (x < 0 if pred < 0 else x > 0))
    ok = p < thr and (D <= size if pred < 0 else D >= size) and side(eras[1]) and side(eras[2])
    if rep_df is not None:
        o["rep"] = round(D_of(rep_df, val, g1, strata, used), 4); ok = ok and side(o["rep"])
    if extra:
        for k, (dfx, valx, lim) in extra.items():
            x = D_of(dfx, valx, g1, strata, used); o[k] = round(x, 4) if np.isfinite(x) else None
            if lim is not None: ok = ok and np.isfinite(x) and (x <= lim if pred < 0 else x >= lim)
            elif lim is None and k.startswith("chk_"): ok = ok and side(x)
    o["by_regime"] = {str(h): round(D_of(df[df["hiv"] == h], val, g1, [s for s in strata if s != "hiv"], [u.split("|", 1)[1] if "|" in u else u for u in used if u.split("|")[0] == str(h)]), 4) for h in (False, True)} if "hiv" in strata and strata[0] == "hiv" else None
    raw = df.groupby(df[g1].astype(bool))[val].mean().to_dict(); o["raw_means"] = {str(k): round(float(v), 4) for k, v in raw.items()}
    o["pass"] = bool(ok); RES.setdefault("tests", {})[name] = o; P(name, o); return o


# ---------------- moments, classes, flags (dry-run definitions) ----------------
def moments(sym, tf, k, off=0, closes_only=False):
    a = W.features(W.bars(data[sym], k, off, closes_only), same_session=tf in ("1m", "5m", "15m"))
    lo, hi = W.WIN[tf]; m = a[a["push"] & a["atr"].notna() & (a["m"] >= lo) & (a["m"] <= hi)].copy()
    if tf == "5m":
        sess = a.groupby("era")["di"].transform(lambda x: x.rank(method="dense")); m = m[sess.loc[m.index] >= 23]
    m["sym"] = sym; m = W.regime_at(m, v_by[sym]); m = m[m["v"].notna()].copy(); m["hiv"] = m["v"] >= 1.0; return m


def aux(sym, off15=0, off60=0, closes_only=False):
    r = data[sym]; b1 = W.bars(r, 1); b1["atr"] = (b1["h"] - b1["l"]).groupby(b1["era"]).transform(lambda x: x.rolling(20, min_periods=20).mean())
    B15 = W.features(W.bars(r, 15, off15, closes_only), True).reset_index(drop=True)
    B60 = W.bars(r, 60, off60, closes_only).reset_index(drop=True); BD = W.bars(r, None, 0, closes_only).reset_index(drop=True)
    for B in (B60, BD): B["atr"] = (B["h"] - B["l"]).groupby(B["era"]).transform(lambda x: x.rolling(20, min_periods=20).mean())
    one = r.reset_index(drop=True); bucket = np.floor_divide(one["m"].to_numpy() - 571 - off60, 60)
    hcol, lcol = (one[["open", "close"]].max(axis=1), one[["open", "close"]].min(axis=1)) if closes_only else (one["high"], one["low"])
    g = pd.DataFrame({"di": one["di"], "b": bucket, "h": hcol, "l": lcol, "m": one["m"]})
    B60["hm"] = g.loc[g.groupby(["di", "b"])["h"].idxmax().values, "m"].to_numpy(); B60["lm"] = g.loc[g.groupby(["di", "b"])["l"].idxmin().values, "m"].to_numpy()
    return {"one": one, "b1": b1.set_index(["di", "m"]), "B15": B15, "B60": B60, "BD": BD, "hcol": hcol.to_numpy(), "lcol": lcol.to_numpy()}


def flags(m, A):
    one = A["one"]; key = pd.Series(np.arange(len(one)), index=pd.MultiIndex.from_arrays([one["di"], one["m"]]))
    H1, L1 = A["hcol"], A["lcol"]; B15, B60, BD = A["B15"], A["B60"], A["BD"]
    k15 = (B15["di"] * 10000 + B15["m"]).to_numpy(); k60 = (B60["di"] * 10000 + B60["m"]).to_numpy(); kD = BD["di"].to_numpy()
    lastrow = one.reset_index().groupby("di")["index"].max(); out = {"I1": [], "I15": [], "I60": [], "ID": []}
    for _, q in m.iterrows():
        d, mm, sg, a5, era = int(q["di"]), int(q["m"]), q["s"], q["atr"], q["era"]; ix = key.get((d, mm))
        w = one.iloc[ix - 3:ix + 1]; atr1 = A["b1"]["atr"].get((d, mm), np.nan); rg = w["high"] - w["low"]
        aw = (w["high"] - np.maximum(w["open"], w["close"])) if sg > 0 else (np.minimum(w["open"], w["close"]) - w["low"])
        out["I1"].append(bool(w["di"].nunique() == 1 and np.isfinite(atr1) and ((rg > 0) & (aw >= W.WK * atr1) & (aw >= W.WSH * rg)).sum() >= 2))
        j15 = int(np.searchsorted(k15, d * 10000 + mm, side="right")) - 1
        if mm < 630 or j15 < 3: out["I15"].append(None)
        else:
            w4 = B15.iloc[j15 - 3:j15 + 1]; atr15 = B15["atr"].iloc[j15]; rg = w4["h"] - w4["l"]
            aw = (w4["h"] - np.maximum(w4["o"], w4["c"])) if sg > 0 else (np.minimum(w4["o"], w4["c"]) - w4["l"])
            out["I15"].append(bool(w4["di"].nunique() == 1 and int(w4["di"].iloc[-1]) == d and ((rg > 0) & (aw >= W.WK * atr15) & (aw >= W.WSH * rg)).sum() >= 2))
        c0 = float(q["c"]); p60 = int(np.searchsorted(k60, d * 10000 + mm, side="right")); pD = int(np.searchsorted(kD, d, side="left"))
        c60 = B60.iloc[max(0, p60 - 6):p60]; cD = BD.iloc[max(0, pD - 3):pD]
        for nm, cand in (("I60", c60[c60["era"] == era]), ("ID", cD[cD["era"] == era])):
            on = False
            for _, z in cand.iterrows():
                rg = z["h"] - z["l"]
                if not (rg > 0 and np.isfinite(z["atr"])): continue
                aw = (z["h"] - max(z["o"], z["c"])) if sg > 0 else (min(z["o"], z["c"]) - z["l"])
                if not (aw >= W.WK * z["atr"] and aw >= W.WSH * rg): continue
                zlo, zhi = (max(z["o"], z["c"]), z["h"]) if sg > 0 else (z["l"], min(z["o"], z["c"]))
                if nm == "I60":
                    tx = z["hm"] if sg > 0 else z["lm"]
                    if int(z["di"]) == d and tx > mm - 30: continue
                    start = key.get((int(z["di"]), int(z["m"])))
                else:
                    start = int(lastrow.get(int(z["di"]), -1)); start = None if start < 0 else start
                if start is None: continue
                seg_h, seg_l = H1[start + 1:ix + 1], L1[start + 1:ix + 1]
                live = True if len(seg_h) == 0 else bool(seg_h.max() <= z["h"]) if sg > 0 else bool(seg_l.min() >= z["l"])
                inzone = (zlo - 0.5 * a5 <= c0 <= zhi) if sg > 0 else (zlo <= c0 <= zhi + 0.5 * a5)
                if live and inzone: on = True; break
            out[nm].append(on)
    m = m.copy()
    for k_, v_ in out.items(): m[k_] = v_
    return m


def five(sym, off15=0, off60=0, closes_only=False):
    m = moments(sym, "5m", 5, 0, closes_only); m = flags(m, aux(sym, off15, off60, closes_only))
    m["dterc"] = np.digitize(m["dist"], CUT5); m["dhalf"] = (m["dist"] > MED5).astype(int)
    m["C"] = m["cls"] == "C"; m["B"] = m["cls"] == "B"; m["S5f"] = m["S5"].astype(bool); return outcome(m, sym, 15)


# ---------------- main 5m set ----------------
F5 = {s: five(s) for s in [SPY] + R}; P("5m built")
spy = F5[SPY]; Rr = pd.concat([F5[s] for s in R], ignore_index=True)
Zi = np.load(os.path.join(HERE, "ag_n6_inputs.npz")); Dn = np.load(os.path.join(HERE, "ag_n1_dataset.npz"))
side = pd.DataFrame({"di": Dn["dec_dt"].astype(np.int64), "m": Dn["dec_tm"].astype(int), "sym": Dn["dec_sym"].astype(int), "htf": Zi["X1"][:, 19]})
spy = spy.merge(side[side["sym"] == 0].drop(columns="sym"), on=["di", "m"], how="left")
ST = ["hiv", "dterc"]; STI = ["cls", "hiv", "dhalf"]


def iset(df, nm):
    x = df[df[nm].notna()].copy(); x[nm] = x[nm].astype(bool); return x


# closes-only and shifted-grid variants (features only; outcomes are the real prices)
CO = {s: five(s, closes_only=True) for s in [SPY]}; P("closes-only built")
G5 = five(SPY, off15=5); G10 = five(SPY, off15=10); G30 = five(SPY, off60=30); P("shifted grids built")

t = test("H1", spy, "mv", "C", ST, -1, 0.01, -0.10, extra={"cents_D": (spy, "cents", -12.0), "chk_closes_only": (CO[SPY], "mv", None)}, rep_df=Rr)
test("H2", spy, "stall", "B", ST, +1, 0.01, 0.08, extra={"chk_closes_only": (CO[SPY], "stall", None)}, rep_df=Rr)
test("S5", spy, "mv", "S5f", ST, +1, 0.004, 0.10, extra={"chk_closes_only": (CO[SPY], "mv", None)}, rep_df=Rr)
test("I1", spy, "mv", "I1", STI, -1, 0.004, -0.10, rep_df=Rr)
test("I15", iset(spy, "I15"), "mv", "I15", STI, -1, 0.004, -0.10, rep_df=iset(Rr, "I15"),
     extra={"chk_grid5": (iset(G5, "I15"), "mv", None), "chk_grid10": (iset(G10, "I15"), "mv", None), "chk_closes_only": (iset(CO[SPY], "I15"), "mv", None)})
test("I60", spy, "mv", "I60", STI, -1, 0.004, -0.10, rep_df=Rr, extra={"chk_grid30": (G30, "mv", None), "chk_closes_only": (CO[SPY], "mv", None)})
test("ID", spy, "mv", "ID", STI, -1, 0.004, -0.10, rep_df=Rr, extra={"chk_closes_only": (CO[SPY], "mv", None)})

# H3 (gated on H1 passing every condition)
if RES["tests"]["H1"]["pass"]:
    a = spy[spy["htf"].notna() & (np.sign(spy["htf"]) * spy["s"] < 0)]; w_ = spy[spy["htf"].notna() & (np.sign(spy["htf"]) * spy["s"] > 0)]
    ua, uw = used_strata(a, "C", ST), used_strata(w_, "C", ST)
    da, pa = boot(a, "mv", "C", ST, ua, -1, np.random.default_rng(SEED)); dw, pw = boot(w_, "mv", "C", ST, uw, -1, np.random.default_rng(SEED))
    RES["tests"]["H3"] = {"D_against": da, "D_with": dw, "diff": da - dw, "note": "bootstrap of the difference run below"}
    # joint bootstrap of the difference: same block draws for both subsets
    rng = np.random.default_rng(SEED); diffs = []
    for _ in range(NB // 2000):
        C = np.zeros((2000, NBLK))
        for e in (1, 2):
            ix = np.where(BERA == e)[0]; C[:, ix] = rng.multinomial(len(ix), np.full(len(ix), 1.0 / len(ix)), size=2000)
        wts = {}
        for nm_, df_, used_ in (("a", a, ua), ("w", w_, uw)):
            code, g = cells(df_, "C", ST); cidx = {c: i for i, c in enumerate(used_)}; keep = code.isin(used_).to_numpy()
            v = df_["mv"].to_numpy(float)[keep]; cc = code[keep].map(cidx).to_numpy() * 2 + g[keep].astype(int)
            bk = np.array([BIX[BLK[int(d)]] for d in df_["di"].to_numpy()[keep]]); S = np.zeros((NBLK, 2 * len(used_))); N = np.zeros_like(S)
            np.add.at(S, (bk, cc), v); np.add.at(N, (bk, cc), 1.0); Ss, Nn = C @ S, C @ N; n0, n1 = Nn[:, 0::2], Nn[:, 1::2]; ok = (n0 > 0) & (n1 > 0)
            m1 = np.where(ok, Ss[:, 1::2] / np.where(n1 > 0, n1, 1), 0); m0 = np.where(ok, Ss[:, 0::2] / np.where(n0 > 0, n0, 1), 0); ww = np.where(ok, n1, 0)
            wts[nm_] = (ww * (m1 - m0)).sum(1) / np.maximum(ww.sum(1), 1e-12)
        diffs.append(wts["a"] - wts["w"])
    diffs = np.concatenate(diffs); p3 = (1 + int((diffs >= 0).sum())) / (NB + 1)
    e_ok = all(np.isfinite(D_of(a[a["era"] == e], "mv", "C", ST, ua) - D_of(w_[w_["era"] == e], "mv", "C", ST, uw)) and (D_of(a[a["era"] == e], "mv", "C", ST, ua) - D_of(w_[w_["era"] == e], "mv", "C", ST, uw)) < 0 for e in (1, 2))
    RES["tests"]["H3"].update({"p": p3, "pass": bool(p3 < 0.01 and (da - dw) <= -0.10 and e_ok)})
else:
    RES["tests"]["H3"] = {"not_tested": "H1 did not meet every condition"}

# T1 (1m SPY, replication = the seven stocks) and T15 (15m pooled SPY + R, replication = SPY alone)
m1 = {s: moments(s, "1m", 1) for s in [SPY] + R}
for s in m1: m1[s]["dterc"] = np.digitize(m1[s]["dist"], CUT1); m1[s]["C"] = m1[s]["cls"] == "C"; m1[s] = outcome(m1[s], s, 10)
test("T1", m1[SPY], "mv", "C", ST, -1, 0.004, -0.15, rep_df=pd.concat([m1[s] for s in R], ignore_index=True))
del m1


def m15(off=0, co=False):
    xs = []
    for s in [SPY] + R:
        x = moments(s, "15m", 15, off, co); x["dterc"] = np.digitize(x["dist"], CUT15); x["C"] = x["cls"] == "C"; xs.append(outcome(x, s, 90))
    return pd.concat(xs, ignore_index=True)


T = m15(); TG5 = m15(5); TG10 = m15(10); TCO = m15(0, True)
test("T15", T, "mv", "C", ST, -1, 0.004, -0.10, rep_df=T[T["sym"] == SPY],
     extra={"chk_grid5": (TG5, "mv", None), "chk_grid10": (TG10, "mv", None), "chk_closes_only": (TCO, "mv", None)})

# ---------------- shown only ----------------
SH = {}
SH["path_split_5m_SPY_all_moments"] = spy["path"].value_counts(normalize=True).round(3).to_dict()
SH["outcome_by_K_5m_SPY"] = spy.groupby("K")["mv"].agg(["size", "mean"]).round(4).reset_index().values.tolist()
SH["clipped_counts_5m_SPY"] = int((spy["mv_raw"].abs() > 4).sum())
SH["H1_D_by_year"] = {int(y): round(D_of(g, "mv", "C", ST, used_strata(spy, "C", ST)), 4) for y, g in spy.groupby(spy["di"] // 10000)}
SH["confluence_I_flags_5m_SPY"] = spy.assign(nf=spy[["I1", "I60", "ID"]].astype(bool).sum(1) + spy["I15"].fillna(False).astype(bool)).groupby("nf")["mv"].agg(["size", "mean"]).round(4).reset_index().values.tolist()
SH["first_hour_vs_rest_C_minus_rest"] = {k: round(D_of(spy[(spy["m"] <= 630) == (k == "first_hour")], "mv", "C", ST, used_strata(spy, "C", ST)), 4) for k in ("first_hour", "rest")}
SH["cents_mean_by_class_5m_SPY"] = spy.groupby("cls")["cents"].mean().round(2).to_dict()
h1 = moments(SPY, "1h", 60); h1 = outcome(h1, SPY, 120)
SH["map_1h_SPY"] = {c: [int(len(g)), round(float(g["mv"].mean()), 4), round(float(1.96 * g["mv"].std(ddof=1) / max(np.sqrt(len(g)), 1)), 4)] for c, g in h1.groupby("cls")}
dd = W.features(W.bars(data[SPY], None), same_session=False); dd = dd.sort_values("di").reset_index(drop=True)
dd["oc"] = dd["c"] - dd["o"]; dd["u"] = dd.groupby("era")["oc"].transform(lambda x: np.sqrt((x ** 2).rolling(20, min_periods=20).mean().shift(1)))
nxt = dd.groupby("era")[["oc", "u"]].shift(-1); dd["mv"] = dd["s"] * nxt["oc"] / nxt["u"]
dm = dd[dd["push"] & dd["mv"].notna()]
SH["map_daily_SPY_1m_built"] = {c: [int(len(g)), round(float(g["mv"].mean()), 4), round(float(1.96 * g["mv"].std(ddof=1) / max(np.sqrt(len(g)), 1)), 4)] for c, g in dm.groupby("cls")}
SH["not_produced_this_run"] = ["Antigravity state 3", "real-option P&L", "2x2 context tables", "first moment per horizon tables", "secondary horizons 30 / 60 min", "1h with / without night-crossing sequences", "N6 target-style cents"]
RES["shown"] = SH

# ---------------- N6 diagnostic (shown only) ----------------
G6 = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); a5 = W.features(W.bars(data[SPY], 5), True).set_index(["di", "m"])
reviewed = {(20250407, 620), (20250404, 650), (20220615, 875), (20220504, 875), (20230207, 815), (20250409, 815), (20250407, 600), (20250409, 800), (20250407, 615), (20250408, 760), (20250408, 915), (20250409, 920)}
kb = os.path.join(HERE, "blind_v1", "sealed", "key.csv")
if os.path.exists(kb): reviewed |= {(int(d), int(t_)) for d, t_ in pd.read_csv(kb)[["date", "tm"]].values}
rows = []
for d, tm_, ac, rc in G6[["date", "tm", "action", "result_c"]].values:
    q = a5.loc[(int(d), int(tm_))] if (int(d), int(tm_)) in a5.index else None
    if q is None: continue
    rows.append({"key": (int(d), int(tm_)), "cls": q["cls"] if np.sign(q["s"]) == (1 if ac == 1 else -1) else "opp", "net": rc - COST})
N6 = pd.DataFrame(rows); N6["rev"] = N6["key"].isin(reviewed)
RES["n6_diagnostic"] = {k: {c: [int(len(g)), round(float(g["net"].mean()), 1)] for c, g in df_.groupby("cls")} for k, df_ in (("all", N6), ("without_reviewed", N6[~N6["rev"]]))}
RES["n6_diagnostic"]["note"] = "class from the 5m bar closing at the decision minute; 'opp' = the bar's own push sign was against the trade (classes defined only along the bar's sign in wm_lib)"

json.dump(RES, open(os.path.join(OUTD, "wm_results_v1.json"), "w"), indent=1, default=str)
P("PASSES:", {k: v.get("pass") for k, v in RES["tests"].items()}); P("WM_RUN_END")
