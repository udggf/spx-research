#!/usr/bin/env python3
"""PREREG_2026-12-06_v3.3-wick-vetoes-on-push_v1.md: the owner's 1-minute (V1) and 5-minute (V2) rejection-wick vetoes (5 Dec definitions, unchanged) on the
plain push's trades of 2019-2020 and 2022 - 19 Nov 2025, and on v2's 907 trades (reported only). SPY bars END-labelled (j = m - 571). Writes v33_out/v33wk_result.json."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
OUT = os.path.join(HERE, "v33_out"); P = lambda *a: print(*a, flush=True)  # noqa: E731

D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int)
entm = D["dec_entm"].astype(np.int64); sr = np.where(sym == 0)[0]; key = pd.Series(sr, index=pd.MultiIndex.from_arrays([dt[sr], tm[sr]]))


def with_entm(df):
    ix = key.reindex(pd.MultiIndex.from_arrays([df["date"], df["tm"]])).to_numpy(); assert np.isfinite(ix.astype(float)).all(); df = df.copy(); df["entm"] = entm[ix.astype(np.int64)]; return df


A = pd.read_csv(os.path.join(OUT, "v33p2_trades.csv")); assert len(A) == 525 and int(A["priced"].sum()) == 288; A["set"] = "push_2019_2020"
B = with_entm(pd.read_csv(os.path.join(OUT, "v33s0_baseline_trades.csv"))); assert len(B) == 1082; B["set"] = "push_2022_2025"
C = with_entm(pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv"))); assert len(C) == 907; C["set"] = "v2_2022_2025"
if "entm" not in A: A = with_entm(A)
T = pd.concat([A, B, C], ignore_index=True, sort=False); T["side"] = np.where(T["action"] == 1, 1, -1); assert T["action"].isin([1, 5]).all()
HO.refuse(T["date"].to_numpy(), "v33wk trades"); assert (T["date"] >= 20181220).all() and (T["date"] <= 20251119).all()
assert np.isfinite(T["result_c"].to_numpy(float)).all()                                                                   # audit 2

spy = L.load_rth("SPY", cols=("high", "low", "close"), first="2018-11", last="2025-11"); spy["di"] = L.date_int(spy["date"])
spy = spy[HO.keep(spy["di"].to_numpy()) & (spy["di"] <= 20251119)]; HO.refuse(spy["di"].to_numpy(), "v33wk bars")
DAYS = np.array(sorted(spy["di"].unique())); ROW = {int(d): i for i, d in enumerate(DAYS)}
piv = lambda c: spy.pivot(index="di", columns="m", values=c).reindex(index=DAYS, columns=range(571, 961)).to_numpy(float)  # noqa: E731
H, Lo, Cl = piv("high"), piv("low"), piv("close")


def v1(h, l, c, ej, side):                                                         # verbatim from wv_veto_train2_v1.py
    for b in range(max(15, ej - 2), ej + 1):
        if side < 0:
            w = l[b - 15:b]
            if not np.isfinite(w).all(): continue
            old = w.min()
            if l[b] < old and c[b] > old: return True
        else:
            w = h[b - 15:b]
            if not np.isfinite(w).all(): continue
            old = w.max()
            if h[b] > old and c[b] < old: return True
    return False


def v2(h, l, c, em, side):                                                         # verbatim from wv_veto_train2_v1.py
    e = em - (em % 5)
    def cnd(end):
        j1 = end - 571; j0 = j1 - 4
        if j0 < 0: return None
        hh, ll = h[j0:j1 + 1], l[j0:j1 + 1]
        if not (np.isfinite(hh).all() and np.isfinite(ll).all() and np.isfinite(c[j1])): return None
        return hh.max(), ll.min(), c[j1]
    cur = cnd(e); prev = [cnd(e - 5 * q) for q in (1, 2, 3)]
    if cur is None or any(p is None for p in prev): return False
    if side < 0:
        old = min(p[1] for p in prev); return bool(cur[1] < old and cur[2] > old)
    old = max(p[0] for p in prev); return bool(cur[0] > old and cur[2] < old)


va1, va2, la_bad, pc_changed = [], [], 0, 0
for t in T.itertuples():
    k = ROW[int(t.date)]; h, l, c = H[k], Lo[k], Cl[k]; em = int(t.entm); ej = em - 571; side = int(t.side)
    a1, a2 = v1(h, l, c, ej, side), v2(h, l, c, em, side); va1.append(a1); va2.append(a2)
    h2, l2, c2 = h.copy(), l.copy(), c.copy(); h2[ej + 1:] = np.nan; l2[ej + 1:] = np.nan; c2[ej + 1:] = np.nan
    la_bad += int((a1, a2) != (v1(h2, l2, c2, ej, side), v2(h2, l2, c2, em, side)))
    if ej + 1 <= 389: pc_changed += int(v1(h, l, c, ej + 1, side) != a1)                                                # audit 3
T["V1"], T["V2"] = va1, va2; assert la_bad == 0 and pc_changed > 0; T["year"] = T["date"] // 10000
P("[v33wk] trades %d; look-ahead 0 bad; positive control changed %d" % (len(T), pc_changed))


def cr1(v, g):
    v = np.asarray(v, float); s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")


def kept_minus_all(x, vt, days, n=5000, seed=7):
    s = pd.DataFrame(dict(x=x, k=np.where(vt, np.nan, x), d=days)); g = s.groupby("d")
    sa, na, sk, nk = g["x"].sum().to_numpy(), g["x"].count().to_numpy(), g["k"].sum().to_numpy(), g["k"].count().to_numpy()
    i = np.random.default_rng(seed).integers(0, len(sa), (n, len(sa))); nks = nk[i].sum(1); ok = nks > 0
    d = sk[i].sum(1)[ok] / nks[ok] - sa[i].sum(1)[ok] / na[i].sum(1)[ok]
    return {"point": round(float(x[~vt].mean() - x.mean()), 2), "lb1_25": round(float(np.percentile(d, 1.25)), 2), "lb2_5": round(float(np.percentile(d, 2.5)), 2), "hi97_5": round(float(np.percentile(d, 97.5)), 2),
            "lb1_25_raw": float(np.percentile(d, 1.25))}                                                                    # audit 1: the rule reads unrounded values


def cents(x):
    return {"n": int(len(x)), "mean": round(float(x["result_c"].mean()), 2) if len(x) else None, "se": round(cr1(x["result_c"], x["date"]), 2) if len(x) > 1 else None}


def rop(x):
    p = x[x["priced"] == True]  # noqa: E712
    return {"n": int(len(p)), "rop_pct": round(100.0 * float(p["usd"].sum() / p["prem"].sum()), 2) if len(p) else None}


out = {"look_ahead_bad": la_bad, "positive_control_changed": pc_changed, "sets": {}}
for sname, X in list(T.groupby("set")) + [("push_six_years", T[T["set"] != "v2_2022_2025"])]:
    o = {}
    for v in ("V1", "V2"):
        vt = X[v].to_numpy(bool)
        o[v] = {"vetoed": int(vt.sum()), "vetoed_calls": int((vt & (X["side"] > 0)).sum()), "vetoed_puts": int((vt & (X["side"] < 0)).sum()),
                "all": cents(X), "kept": cents(X[~vt]), "vetoed_c": cents(X[vt]), "kept_minus_all": kept_minus_all(X["result_c"].to_numpy(float), vt, X["date"].to_numpy()),
                "by_year": {str(y): {"kept": cents(g[~g[v]])["mean"], "vetoed": cents(g[g[v]])["mean"], "n_vetoed": int(g[v].sum()),
                                     "kept_raw": float(g.loc[~g[v], "result_c"].mean()) if (~g[v]).any() else None,
                                     "vetoed_raw": float(g.loc[g[v], "result_c"].mean()) if g[v].any() else None} for y, g in X.groupby("year")}}
        if sname == "push_2019_2020": o[v]["options_real_bid_ask"] = {"all": rop(X), "kept": rop(X[~vt]), "vetoed": rop(X[vt])}
    out["sets"][sname] = o; P("[v33wk] %s: %s" % (sname, {v: (o[v]["vetoed"], o[v]["kept_minus_all"]) for v in ("V1", "V2")}))
six = out["sets"]["push_six_years"]
for v in ("V1", "V2"):
    yrs = [y for y in six[v]["by_year"].values() if y["n_vetoed"] >= 5 and y["vetoed_raw"] is not None and y["kept_raw"] is not None]
    worse = sum(y["vetoed_raw"] < y["kept_raw"] for y in yrs)
    six[v]["HELPS"] = bool(six[v]["kept_minus_all"]["lb1_25_raw"] > 0 and six[v]["vetoed"] >= 40 and worse >= 4); six[v]["years_vetoed_worse"] = f"{worse} of {len(yrs)}"
json.dump(out, open(os.path.join(OUT, "v33wk_result.json"), "w"), indent=1, default=str)
P("[v33wk] READ: " + json.dumps({v: {"HELPS": six[v]["HELPS"], "vetoed": six[v]["vetoed"], "kept_minus_all": six[v]["kept_minus_all"], "years_worse": six[v]["years_vetoed_worse"]} for v in ("V1", "V2")}))
P("V33WK_END")
