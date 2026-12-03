#!/usr/bin/env python3
"""PREREG_2026-12-03_wick-map-multitimeframe_v1.md, step 3: the ONE outcome run (after the independent audit), revised after Fable's
audit (`fable_out/FABLE_2026-12-04_wick-code-audit.md`). Moments, classes and flags come from wm_lib.py at z = 1.25.
Modes (env WM_MODE): dry = counts only, no outcome is computed (writes wm_out/wm_counts_v2.json);
                     noise = full pipeline with seeded noise outcomes (rehearsal, writes wm_out/wm_noise_v1.json);
                     trunc = truncation test on 200 random SPY 5m moments (writes wm_out/wm_trunc_v1.json);
                     real = the one run (asserts pre-outcome counts equal the dry json; writes wm_out/wm_results_v1.json).
Usage (train2): WM_Z=1.25 WM_MODE=dry nice -n 10 ~/mm/venv/bin/python wm_run_train2_v1.py"""
import json, os, sys, traceback
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault("WM_Z", "1.25")
import wm_lib as W
import n6_inputs_lib as L
assert W.Z == 1.25, "z must be the dry-run value 1.25"
MODE = os.environ.get("WM_MODE", "dry"); assert MODE in ("dry", "noise", "trunc", "real")
P = W.P; SPY, R = W.SPY, W.R; SEED, NB, COST = 20261203, 20000, 9.0
OUTD = os.path.join(HERE, "wm_out"); os.makedirs(OUTD, exist_ok=True)
OUTF = os.path.join(OUTD, {"dry": "wm_counts_v2.json", "noise": "wm_noise_v1.json", "trunc": "wm_trunc_v1.json", "real": "wm_results_v1.json"}[MODE])
RES = {"z": W.Z, "mode": MODE, "drops": {}, "counts": {}}
CUT5 = [0.20374010950627433, 0.49864653084480476]; MED5 = 0.3284085731114155        # dry-run cut points (in the prereg)
CUT1 = [0.20824154476704115, 0.5129647983181698]; CUT15 = [0.24957524213602073, 0.646793176331991]


def dump():
    tmp = OUTF + ".tmp"; json.dump(RES, open(tmp, "w"), indent=1, default=str); os.replace(tmp, OUTF)


# inputs read up front (audit fix 4) and checked by name (audit fix 3)
G6 = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); assert set(G6["action"].unique()) <= {1, 5}   # 1 = call (up), 5 = put (down)
KB = pd.read_csv(os.path.join(HERE, "blind_v1", "sealed", "key.csv")); assert len(KB) == 40
Zi = np.load(os.path.join(HERE, "ag_n6_inputs.npz")); Dn = np.load(os.path.join(HERE, "ag_n1_dataset.npz"))
assert L.STAGE1[19] == "s_htf_raw" and len(Zi["X1"]) == len(Dn["dec_dt"])
data = {s: W.load(s)[0] for s in [SPY] + R}; v_by = {s: W.vol_regime(data[s]) for s in [SPY] + R}
RES["split_fixes"] = W.OUT.get("split_fixes")


class Px:
    def __init__(self, r):
        r = r.reset_index(drop=True); self.r = r
        self.key = pd.Series(np.arange(len(r)), index=pd.MultiIndex.from_arrays([r["di"], r["m"]]))
        self.H, self.L, self.C = r["high"].to_numpy(), r["low"].to_numpy(), r["close"].to_numpy()
        pv = r.pivot_table(index="di", columns="m", values="close").reindex(columns=range(571, 961))
        self.days = pv.index.to_numpy(); self.row = {d: i for i, d in enumerate(self.days)}; self.CM = pv.to_numpy(float)
        self.cs = np.isfinite(self.CM).cumsum(1)
        self.era = r.groupby("di")["era"].first().reindex(pv.index).to_numpy(); self._u = {}

    def U(self, H):
        if H in self._u: return self._u[H]
        D = np.full_like(self.CM, np.nan); n = self.CM.shape[1]
        for j in range(n):
            if j + 1 + H < n: D[:, j] = self.CM[:, j + 1 + H] - self.CM[:, j + 1]
        out = np.full_like(D, np.nan); sq = pd.DataFrame(D ** 2)
        for e in np.unique(self.era):
            ix = np.where(self.era == e)[0]; out[ix] = np.sqrt(sq.iloc[ix].rolling(20, min_periods=20).mean().shift(1).to_numpy())
        self._u[H] = out; return out


PX = {s: Px(data[s]) for s in [SPY] + R}


def outcome(m, sym, H, tag):
    """p0 = close of minute t+1, end = close of t+1+H, u from previous sessions, signed move (clip +-4u), cents (clip), path"""
    if MODE == "dry": raise RuntimeError("no outcome in dry mode")
    px = PX[sym]; U = px.U(H); rows = []; rng = np.random.default_rng(SEED + H)
    for d, mm, s in zip(m["di"].to_numpy(), m["m"].to_numpy(), m["s"].to_numpy()):
        i0 = px.key.get((d, mm + 1)); iE = px.key.get((d, mm + 1 + H)); dr = px.row.get(d)
        u = U[dr, mm - 571] if (dr is not None and 571 <= mm <= 960) else np.nan
        if i0 is None or iE is None: rows.append((np.nan, np.nan, np.nan, "drop_minute")); continue
        if not np.isfinite(u) or u <= 0: rows.append((np.nan, np.nan, np.nan, "drop_u")); continue
        if MODE == "noise":                                                                  # rehearsal: seeded noise, same shape
            mv = float(rng.normal()); rows.append((float(np.clip(mv, -4, 4)), mv * u * 100, mv, ["continue", "reverse", "stall", "both"][int(rng.integers(4))])); continue
        p0 = px.C[i0]; hh = px.H[i0 + 1:iE + 1]; ll = px.L[i0 + 1:iE + 1]
        up, dn = hh >= p0 + u, ll <= p0 - u; ch, rv = (up, dn) if s > 0 else (dn, up)
        fc = int(np.argmax(ch)) if ch.any() else 10 ** 9; fr = int(np.argmax(rv)) if rv.any() else 10 ** 9
        path = "stall" if fc == fr == 10 ** 9 else ("both" if fc == fr else ("continue" if fc < fr else "reverse"))
        mv = s * (px.C[iE] - p0) / u; rows.append((float(np.clip(mv, -4, 4)), float(np.clip(s * (px.C[iE] - p0) * 100, -400 * u, 400 * u)), mv, path))
    o = pd.DataFrame(rows, columns=["mv", "cents", "mv_raw", "path"], index=m.index); m = pd.concat([m, o], axis=1)
    RES["drops"][tag] = {k: int(v) for k, v in m["path"].value_counts().items() if str(k).startswith("drop")}
    m["stall"] = (m["path"] == "stall").astype(float); return m[~m["path"].astype(str).str.startswith("drop")].copy()


# ---------------- statistic and bootstrap ----------------
ALLD = np.unique(np.concatenate([data[s]["di"].unique() for s in [SPY] + R])); ERA = np.where(ALLD <= 20201222, 1, 2)   # audit fix 3: union calendar
BLK = {}
for e in (1, 2):
    for i, d in enumerate(ALLD[ERA == e]): BLK[int(d)] = (e, i // 5)
BIDS = sorted(set(BLK.values())); BIX = {b: i for i, b in enumerate(BIDS)}; NBLK = len(BIDS); BERA = np.array([b[0] for b in BIDS])


def cells(df, g1, strata):
    code = df[strata].astype(str).agg("|".join, axis=1) if strata else pd.Series("all", index=df.index)
    return code, df[g1].astype(bool).to_numpy()


def used_strata(df, g1, strata):
    code, g = cells(df, g1, strata); t = pd.crosstab(code, g)
    if True not in t.columns or False not in t.columns: return []
    return sorted(t.index[(t[True] >= 20) & (t[False] >= 20)])


def D_of(df, val, g1, strata, used):
    if len(df) == 0: return np.nan
    code, g = cells(df, g1, strata); v = df[val].to_numpy(float); num = 0.0; wsum = 0.0
    for c in used:
        k = (code == c).to_numpy(); a, b = v[k & g], v[k & ~g]
        if len(a) == 0 or len(b) == 0: continue
        num += len(a) * (a.mean() - b.mean()); wsum += len(a)
    return num / wsum if wsum else np.nan


def block_sums(df, val, g1, strata, used):
    code, g = cells(df, g1, strata); cidx = {c: i for i, c in enumerate(used)}; keep = code.isin(used).to_numpy()
    v = df[val].to_numpy(float)[keep]; cc = code[keep].map(cidx).to_numpy() * 2 + g[keep].astype(int)
    bk = np.array([BIX[BLK[int(d)]] for d in df["di"].to_numpy()[keep]], dtype=int)
    S = np.zeros((NBLK, 2 * len(used))); N = np.zeros_like(S); np.add.at(S, (bk, cc), v); np.add.at(N, (bk, cc), 1.0); return S, N


def Dvec(Ss, Nn):
    n0, n1 = Nn[..., 0::2], Nn[..., 1::2]; ok = (n0 > 0) & (n1 > 0)
    m1 = np.where(ok, Ss[..., 1::2] / np.where(n1 > 0, n1, 1), 0); m0 = np.where(ok, Ss[..., 0::2] / np.where(n0 > 0, n0, 1), 0)
    w = np.where(ok, n1, 0); return (w * (m1 - m0)).sum(-1) / np.maximum(w.sum(-1), 1e-12)


def draws(rng):
    for _ in range(NB // 2000):
        C = np.zeros((2000, NBLK))
        for e in (1, 2):
            ix = np.where(BERA == e)[0]; C[:, ix] = rng.multinomial(len(ix), np.full(len(ix), 1.0 / len(ix)), size=2000)
        yield C


def boot(df, val, g1, strata, used, pred, rng):
    S, N = block_sums(df, val, g1, strata, used)
    D0 = float(Dvec(S.sum(0), N.sum(0))); assert abs(D0 - D_of(df, val, g1, strata, used)) < 1e-9   # audit fix 1
    bad = sum(int((Dvec(C @ S, C @ N) >= 0).sum() if pred < 0 else (Dvec(C @ S, C @ N) <= 0).sum()) for C in draws(rng))
    return D0, (1 + bad) / (NB + 1)


def side(x, pred): return bool(np.isfinite(x) and (x < 0 if pred < 0 else x > 0))


def test(name, df, val, g1, strata, pred, thr, size, extra=None, rep_df=None):
    used = used_strata(df, g1, strata); D, p = boot(df, val, g1, strata, used, pred, np.random.default_rng(SEED))
    eras = {e: D_of(df[df["era"] == e], val, g1, strata, used) for e in (1, 2)}
    o = {"n_g1": int(df[g1].astype(bool).sum()), "n_g2": int((~df[g1].astype(bool)).sum()), "strata_used": len(used), "D": D, "p": p, "E1": eras[1], "E2": eras[2]}
    ok = p < thr and (D <= size if pred < 0 else D >= size) and side(eras[1], pred) and side(eras[2], pred)
    if rep_df is not None:
        r_ = D_of(rep_df, val, g1, strata, used); o["rep"] = r_; ok = ok and side(r_, pred)
    for k, (dfx, valx, lim) in (extra or {}).items():
        x = D_of(dfx, valx, g1, strata, used); o[k] = x
        ok = ok and (side(x, pred) if lim is None else (np.isfinite(x) and (x <= lim if pred < 0 else x >= lim)))
    gb = df[g1].astype(bool)
    if val == "mv":
        o["n_clipped"] = {str(k): int((df.loc[gb == k, "mv_raw"].abs() > 4).sum()) for k in (True, False)}; o["D_unclipped"] = D_of(df, "mv_raw", g1, strata, used)
    o["paths_g1"] = df.loc[gb, "path"].value_counts().to_dict(); o["raw_means"] = {str(k): float(v) for k, v in df.groupby(gb)[val].mean().items()}
    if "hiv" in strata:
        rest = [s for s in strata if s != "hiv"]; o["D_by_regime"] = {str(h): D_of(df[df["hiv"] == h], val, g1, rest, used_strata(df[df["hiv"] == h], g1, rest)) for h in (False, True)}
    o["D_by_year"] = {int(y): D_of(g, val, g1, strata, used) for y, g in df.groupby(df["di"] // 10000)}
    o["pass"] = bool(ok); RES.setdefault("tests", {})[name] = o; P(name, {k: o[k] for k in ("n_g1", "D", "p", "E1", "E2", "pass")}); dump(); return o


# ---------------- moments, classes, flags ----------------
def moments(sym, tf, k, off=0, closes_only=False):
    fl = 0.03 if (sym == SPY and tf == "1m") else 0.0                                                    # audit fix 2
    a = W.features(W.bars(data[sym], k, off, closes_only), same_session=tf in ("1m", "5m", "15m"), floor=fl)
    lo, hi = W.WIN[tf]
    m = a[a["push"] & a["atr"].notna() & (a["atr"] > 0) & np.isfinite(a["dist"]) & (a["m"] >= lo) & (a["m"] <= hi)].copy()   # audit fix 7
    RES["counts"].setdefault("zero_atr_push", {})[f"{tf}_{sym}_{off}_{int(closes_only)}"] = int((a["push"] & (a["atr"] == 0)).sum())
    if tf == "5m":
        sess = a.groupby("era")["di"].transform(lambda x: x.rank(method="dense")); m = m[sess.loc[m.index] >= 23]
    if tf in ("1m", "5m", "15m"):                                                                       # audit fix 5: > 2 missing minutes in t-3..t
        px = PX[sym]; E = np.minimum(960, 570 + off + k * (m["b"].to_numpy() + 1)); lo_ = np.maximum(570, E - 4 * k)
        dr = m["di"].map(px.row).to_numpy(); got = px.cs[dr, E - 571] - np.where(lo_ > 570, px.cs[dr, np.maximum(lo_, 571) - 571], 0)
        keep = (E - lo_) - got <= 2; RES["counts"].setdefault("missing_minute_drops", {})[f"{tf}_{sym}_{off}_{int(closes_only)}"] = int((~keep).sum()); m = m[keep]
    m["sym"] = sym; m = W.regime_at(m, v_by[sym]); m = m[m["v"].notna()].copy(); m["hiv"] = m["v"] >= 1.0; return m


def aux(sym, off15=0, off60=0, closes_only=False):
    r = data[sym]; b1 = W.bars(r, 1); b1["atr"] = (b1["h"] - b1["l"]).groupby(b1["era"]).transform(lambda x: x.rolling(20, min_periods=20).mean())
    B15 = W.features(W.bars(r, 15, off15, closes_only), True).reset_index(drop=True)
    B60 = W.bars(r, 60, off60, closes_only).reset_index(drop=True); BD = W.bars(r, None, 0, closes_only).reset_index(drop=True)
    for B in (B60, BD): B["atr"] = (B["h"] - B["l"]).groupby(B["era"]).transform(lambda x: x.rolling(20, min_periods=20).mean())
    B15["mend"] = np.minimum(960, 570 + off15 + 15 * (B15["b"] + 1)); B60["mend"] = np.minimum(960, 570 + off60 + 60 * (B60["b"] + 1))   # scheduled end: a bar counts as closed only after it
    one = r.reset_index(drop=True); bucket = np.floor_divide(one["m"].to_numpy() - 571 - off60, 60)
    hcol, lcol = (one[["open", "close"]].max(axis=1), one[["open", "close"]].min(axis=1)) if closes_only else (one["high"], one["low"])
    g = pd.DataFrame({"di": one["di"], "b": bucket, "h": hcol, "l": lcol, "m": one["m"]})
    B60["hm"] = g.loc[g.groupby(["di", "b"])["h"].idxmax().values, "m"].to_numpy(); B60["lm"] = g.loc[g.groupby(["di", "b"])["l"].idxmin().values, "m"].to_numpy()
    return {"one": one, "b1": b1.set_index(["di", "m"]), "B15": B15, "B60": B60, "BD": BD, "hcol": hcol.to_numpy(), "lcol": lcol.to_numpy(), "fl": 0.03 if sym == SPY else 0.0}


def flags(m, A):
    one = A["one"]; key = pd.Series(np.arange(len(one)), index=pd.MultiIndex.from_arrays([one["di"], one["m"]]))
    H1, L1 = A["hcol"], A["lcol"]; B15, B60, BD = A["B15"], A["B60"], A["BD"]
    k15 = (B15["di"] * 10000 + B15["mend"]).to_numpy(); k60 = (B60["di"] * 10000 + B60["mend"]).to_numpy(); kD = BD["di"].to_numpy()
    lastrow = one.reset_index().groupby("di")["index"].max(); out = {"I1": [], "I15": [], "I60": [], "ID": []}
    for _, q in m.iterrows():
        d, mm, sg, a5, era = int(q["di"]), int(q["m"]), q["s"], q["atr"], q["era"]; ix = key.get((d, mm))
        w = one.iloc[ix - 3:ix + 1]; atr1 = A["b1"]["atr"].get((d, mm), np.nan); rg = w["high"] - w["low"]
        aw = (w["high"] - np.maximum(w["open"], w["close"])) if sg > 0 else (np.minimum(w["open"], w["close"]) - w["low"])
        out["I1"].append(bool(w["di"].nunique() == 1 and np.isfinite(atr1) and ((rg > 0) & (aw >= W.WK * atr1) & (aw >= W.WSH * rg) & (aw >= A["fl"] - 1e-9)).sum() >= 2))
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


def five_pre(sym, off15=0, off60=0, closes_only=False):
    m = moments(sym, "5m", 5, 0, closes_only); m = flags(m, aux(sym, off15, off60, closes_only))
    m["dterc"] = np.digitize(m["dist"], CUT5); m["dhalf"] = (m["dist"] > MED5).astype(int)
    m["C"] = m["cls"] == "C"; m["B"] = m["cls"] == "B"; m["S5f"] = m["S5"].astype(bool); return m


def count_pre(tag, m, cols):
    RES["counts"][tag] = {"n": int(len(m)), **{c: int(m[c].fillna(False).astype(bool).sum()) for c in cols}}


# ---------------- truncation test (audit / prereg step 2) ----------------
if MODE == "trunc":
    base = five_pre(SPY); rng = np.random.default_rng(SEED); pick = base.iloc[rng.choice(len(base), 200, replace=False)]; bad = []
    for _, q in pick.iterrows():
        d, mm = int(q["di"]), int(q["m"]); full = data[SPY]
        days = np.sort(full["di"].unique()); i = int(np.searchsorted(days, d)); d0 = days[max(0, i - 70)]
        cut = full[(full["di"] >= d0) & ((full["di"] < d) | ((full["di"] == d) & (full["m"] <= mm)))]
        a = W.features(W.bars(cut, 5), True); row = a[(a["di"] == d) & (a["m"] == mm)].iloc[0]
        vv = W.vol_regime(cut); vq = vv[(vv["di"] == d) & (vv["m"] == mm)]["v"]
        saved = data[SPY]; data[SPY] = cut; fq = flags(pd.DataFrame([q]), aux(SPY)).iloc[0]; data[SPY] = saved
        for c, x, y in (("cls", row["cls"], q["cls"]), ("K", row["K"], q["K"]), ("dist", round(row["dist"], 9), round(q["dist"], 9)), ("S5", bool(row["S5"]), bool(q["S5"])),
                        ("v", round(float(vq.iloc[0]), 9) if len(vq) else None, round(float(q["v"]), 9)), ("I1", fq["I1"], q["I1"]), ("I15", fq["I15"], q["I15"]), ("I60", fq["I60"], q["I60"]), ("ID", fq["ID"], q["ID"])):
            if x != y: bad.append([d, mm, c, str(x), str(y)])
    RES["trunc"] = {"checked": 200, "mismatches": len(bad), "first": bad[:20]}; dump(); P("TRUNC", RES["trunc"]); P("WM_TRUNC_END"); sys.exit(0)

# ---------------- build all moment sets (pre-outcome) ----------------
F5 = {s: five_pre(s) for s in [SPY] + R}; P("5m built")
ss = pd.DataFrame({"di": Dn["dec_dt"].astype(np.int64), "m": Dn["dec_tm"].astype(int), "sym": Dn["dec_sym"].astype(int), "htf": Zi["X1"][:, 19]})
ss = ss[ss["sym"] == 0].drop(columns="sym"); assert not ss.duplicated(["di", "m"]).any()
F5[SPY] = F5[SPY].merge(ss, on=["di", "m"], how="left", validate="m:1"); RES["htf_match"] = float(F5[SPY]["htf"].notna().mean())
CO = five_pre(SPY, closes_only=True); G5 = five_pre(SPY, off15=5); G10 = five_pre(SPY, off15=10); G30 = five_pre(SPY, off60=30); P("variants built")
M1 = {s: moments(s, "1m", 1) for s in [SPY] + R}
for s in M1: M1[s]["dterc"] = np.digitize(M1[s]["dist"], CUT1); M1[s]["C"] = M1[s]["cls"] == "C"


def m15_pre(off=0, co=False):
    xs = []
    for s in [SPY] + R:
        x = moments(s, "15m", 15, off, co); x["dterc"] = np.digitize(x["dist"], CUT15); x["C"] = x["cls"] == "C"; xs.append(x)
    return xs


T15 = {k: m15_pre(*a) for k, a in (("base", (0, False)), ("g5", (5, False)), ("g10", (10, False)), ("co", (0, True)))}
FL = ["C", "B", "S5f", "I1", "I15", "I60", "ID"]
count_pre("5m_SPY", F5[SPY], FL); count_pre("5m_R", pd.concat([F5[s] for s in R]), FL); count_pre("5m_SPY_closes_only", CO, FL)
count_pre("5m_SPY_grid15_5", G5, ["I15"]); count_pre("5m_SPY_grid15_10", G10, ["I15"]); count_pre("5m_SPY_grid60_30", G30, ["I60"])
count_pre("1m_SPY", M1[SPY], ["C"]); count_pre("1m_R", pd.concat([M1[s] for s in R]), ["C"])
for k in T15: count_pre("15m_pooled_" + k, pd.concat(T15[k]), ["C"])
dump()
if MODE == "dry": P(json.dumps(RES["counts"], indent=1)); P("WM_DRY_END"); sys.exit(0)
if MODE == "real":
    ref = json.load(open(os.path.join(OUTD, "wm_counts_v2.json")))["counts"]
    assert ref == json.loads(json.dumps(RES["counts"])), "pre-outcome counts differ from the dry run"

# ---------------- outcomes and the nine tests ----------------
spy = outcome(F5[SPY], SPY, 15, "5m_SPY"); Rr = pd.concat([outcome(F5[s], s, 15, "5m_" + s) for s in R], ignore_index=True)
co = outcome(CO, SPY, 15, "5m_SPY_co"); g5 = outcome(G5, SPY, 15, "g5"); g10 = outcome(G10, SPY, 15, "g10"); g30 = outcome(G30, SPY, 15, "g30")
ST = ["hiv", "dterc"]; STI = ["cls", "hiv", "dhalf"]


def iset(df, nm):
    x = df[df[nm].notna()].copy(); x[nm] = x[nm].astype(bool); return x


test("H1", spy, "mv", "C", ST, -1, 0.01, -0.10, extra={"cents_D": (spy, "cents", -12.0), "chk_closes_only": (co, "mv", None)}, rep_df=Rr)
test("H2", spy, "stall", "B", ST, +1, 0.01, 0.08, extra={"chk_closes_only": (co, "stall", None)}, rep_df=Rr)
test("S5", spy, "mv", "S5f", ST, +1, 0.004, 0.10, extra={"chk_closes_only": (co, "mv", None)}, rep_df=Rr)
test("I1", spy, "mv", "I1", STI, -1, 0.004, -0.10, rep_df=Rr)
test("I15", iset(spy, "I15"), "mv", "I15", STI, -1, 0.004, -0.10, rep_df=iset(Rr, "I15"),
     extra={"chk_grid5": (iset(g5, "I15"), "mv", None), "chk_grid10": (iset(g10, "I15"), "mv", None), "chk_closes_only": (iset(co, "I15"), "mv", None)})
test("I60", spy, "mv", "I60", STI, -1, 0.004, -0.10, rep_df=Rr, extra={"chk_grid30": (g30, "mv", None), "chk_closes_only": (co, "mv", None)})
test("ID", spy, "mv", "ID", STI, -1, 0.004, -0.10, rep_df=Rr, extra={"chk_closes_only": (co, "mv", None)})

if RES["tests"]["H1"]["pass"]:                                                                      # H3: gated; strata fixed from the full sample (audit fix 6)
    a = spy[spy["htf"].notna() & (np.sign(spy["htf"]) * spy["s"] < 0)]; w_ = spy[spy["htf"].notna() & (np.sign(spy["htf"]) * spy["s"] > 0)]
    used = used_strata(spy, "C", ST); Sa, Na = block_sums(a, "mv", "C", ST, used); Sw, Nw = block_sums(w_, "mv", "C", ST, used)
    diff0 = float(Dvec(Sa.sum(0), Na.sum(0)) - Dvec(Sw.sum(0), Nw.sum(0)))
    bad = sum(int(((Dvec(C @ Sa, C @ Na) - Dvec(C @ Sw, C @ Nw)) >= 0).sum()) for C in draws(np.random.default_rng(SEED)))
    e_d = {e: D_of(a[a["era"] == e], "mv", "C", ST, used) - D_of(w_[w_["era"] == e], "mv", "C", ST, used) for e in (1, 2)}
    p3 = (1 + bad) / (NB + 1); RES["tests"]["H3"] = {"diff": diff0, "p": p3, "E1": e_d[1], "E2": e_d[2], "pass": bool(p3 < 0.01 and side(e_d[1], -1) and side(e_d[2], -1))}
else:
    RES["tests"]["H3"] = {"not_tested": "H1 did not meet every condition"}
dump()
m1 = {s: outcome(M1[s], s, 10, "1m_" + s) for s in M1}
test("T1", m1[SPY], "mv", "C", ST, -1, 0.004, -0.15, rep_df=pd.concat([m1[s] for s in R], ignore_index=True)); del m1
t15 = {k: pd.concat([outcome(x, x["sym"].iloc[0], 90, f"15m_{k}_{x['sym'].iloc[0]}") for x in T15[k]], ignore_index=True) for k in T15}
test("T15", t15["base"], "mv", "C", ST, -1, 0.004, -0.10, rep_df=t15["base"][t15["base"]["sym"] == SPY],
     extra={"chk_grid5": (t15["g5"], "mv", None), "chk_grid10": (t15["g10"], "mv", None), "chk_closes_only": (t15["co"], "mv", None)})

# ---------------- shown only (errors recorded, never fatal) ----------------
SH = {}
try:
    u5 = used_strata(spy, "C", ST)
    SH["path_split_5m_SPY"] = spy["path"].value_counts(normalize=True).round(3).to_dict()
    SH["outcome_by_K_5m_SPY"] = spy.groupby("K")["mv"].agg(["size", "mean"]).round(4).reset_index().values.tolist()
    aw = np.where(spy["s"] > 0, spy["h"] - np.maximum(spy["o"], spy["c"]), np.minimum(spy["o"], spy["c"]) - spy["l"]) / spy["atr"]
    SH["outcome_by_signal_against_wick_atr"] = spy.groupby(pd.cut(aw, [-0.01, 0.4, 0.8, 99]))["mv"].agg(["size", "mean"]).round(4).reset_index().astype(str).values.tolist()
    SH["raw_C_minus_A_5m_SPY"] = float(spy.loc[spy["cls"] == "C", "mv"].mean() - spy.loc[spy["cls"] == "A", "mv"].mean())
    for H_ in (30, 60):
        x = outcome(F5[SPY], SPY, H_, f"5m_SPY_H{H_}"); SH[f"H1_D_horizon_{H_}"] = D_of(x, "mv", "C", ST, used_strata(x, "C", ST))
    first = spy.sort_values(["di", "m"]); first = first[first.groupby("di")["m"].diff().fillna(99) >= 15]
    SH["H1_D_first_moment_per_15min"] = D_of(first, "mv", "C", ST, used_strata(first, "C", ST))
    SH["confluence_I_flags"] = spy.assign(nf=spy[["I1", "I60", "ID"]].astype(bool).sum(1) + spy["I15"].fillna(False).astype(bool)).groupby("nf")["mv"].agg(["size", "mean"]).round(4).reset_index().values.tolist()
    ctx = {"first_hour": spy["m"] <= 630, "data_slot_1000_1030": (spy["m"] >= 600) & (spy["m"] <= 630), "up_push": spy["s"] > 0}
    SH["context_2x2_C_vs_rest"] = {k: {str(f): [int(((spy["C"]) & (msk == f)).sum()), float(spy.loc[spy["C"] & (msk == f), "mv"].mean()), float(spy.loc[~spy["C"] & (msk == f), "mv"].mean())] for f in (True, False)} for k, msk in ctx.items()}
    SH["cents_mean_by_class_5m_SPY"] = spy.groupby("cls")["cents"].mean().round(2).to_dict()
    h1 = outcome(moments(SPY, "1h", 60), SPY, 120, "1h_SPY")
    SH["map_1h_SPY"] = {c: [int(len(g)), float(g["mv"].mean()), float(1.96 * g["mv"].std(ddof=1) / max(np.sqrt(len(g)), 1))] for c, g in h1.groupby("cls")}
    dd = W.features(W.bars(data[SPY], None), same_session=False).sort_values("di").reset_index(drop=True); dd["oc"] = dd["c"] - dd["o"]
    dd["u"] = dd.groupby("era")["oc"].transform(lambda x: np.sqrt((x ** 2).rolling(20, min_periods=20).mean().shift(1)))
    nxt = dd.groupby("era")[["oc", "u"]].shift(-1); dd["mv"] = np.clip(dd["s"] * nxt["oc"] / nxt["u"], -4, 4); dd["stallD"] = (nxt["oc"].abs() < 0.4 * nxt["u"])
    dm = dd[dd["push"] & dd["mv"].notna()]
    SH["map_daily_SPY_1m_built"] = {c: [int(len(g)), float(g["mv"].mean()), float(1.96 * g["mv"].std(ddof=1) / max(np.sqrt(len(g)), 1)), float(g["stallD"].mean())] for c, g in dm.groupby("cls")}
    SH["deferred_post_hoc_not_produced"] = ["Antigravity state 3", "real-option P&L", "remaining 2x2 context tables (RSI extreme, run size, FOMC, 15m band, range shock, u < 27 cents)", "1h with / without night-crossing sequences"]
    SH["notes"] = ["closes-only variants keep the real-bar volatility regime", "daily map uses the next kept session", "ID liveness cannot see dropped half-days"]
except Exception:
    SH["error"] = traceback.format_exc()
RES["shown"] = SH; dump()

# ---------------- N6 diagnostic (shown only; classes along the trade direction, no push condition) ----------------
try:
    a5 = {sg: W.features(W.bars(data[SPY], 5), True, s_force=sg) for sg in (1, -1)}; A = aux(SPY)
    reviewed = {(20250407, 620), (20250404, 650), (20220615, 875), (20220504, 875), (20230207, 815), (20250409, 815), (20250407, 600), (20250409, 800),
                (20250407, 615), (20250408, 760), (20250408, 915), (20250409, 920)} | {(int(d), int(t_)) for d, t_ in KB[["date", "tm"]].values}
    rows = []
    for d, tm_, ac, rc in G6[["date", "tm", "action", "result_c"]].values:
        sg = 1 if ac == 1 else -1; x = a5[sg]; q = x[(x["di"] == int(d)) & (x["m"] == int(tm_))]
        if not len(q) or not np.isfinite(q["atr"].iloc[0]): continue
        f = flags(q, A).iloc[0]; rows.append({"key": (int(d), int(tm_)), "cls": f["cls"], "S5": bool(f["S5"]), "I1": f["I1"], "I15": bool(f["I15"]) if f["I15"] is not None else False,
                                                 "I60": f["I60"], "ID": f["ID"], "net": rc - COST})
    N6 = pd.DataFrame(rows); N6["rev"] = N6["key"].isin(reviewed)
    def contrast(df):
        out = {}
        for nm, msk in (("C", df["cls"] == "C"), ("B", df["cls"] == "B"), ("A", df["cls"] == "A"), ("S5", df["S5"]), ("I1", df["I1"]), ("I15", df["I15"]), ("I60", df["I60"]), ("ID", df["ID"])):
            msk = msk.astype(bool); out[nm] = [int(msk.sum()), float(df.loc[msk, "net"].mean()) if msk.any() else None, float(df.loc[~msk, "net"].mean())]
        return out
    RES["n6_diagnostic"] = {"all": contrast(N6), "without_reviewed": contrast(N6[~N6["rev"]]), "n": int(len(N6)), "n_reviewed": int(N6["rev"].sum()),
                            "note": "[n in group, mean after-cost cents in group, mean of all others]"}
except Exception:
    RES["n6_diagnostic"] = {"error": traceback.format_exc()}
dump(); P("PASSES:", {k: v.get("pass") for k, v in RES["tests"].items()}); P("WM_RUN_END")
