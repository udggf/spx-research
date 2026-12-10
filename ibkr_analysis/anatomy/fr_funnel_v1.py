"""Layer funnel and early-entry screen, 2019-2020 only (PREREG_2026-12-06_full-read-layer-funnel_v1.md). Reads the engine's candidates; changes no rule."""
import os, sys, json
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
import hashlib; _h = hashlib.sha256(open("fr_engine_train2_v1.py", "rb").read()).hexdigest()[:16]; assert _h == "059c7ca342e2c470", _h
C = pd.read_parquet(os.path.join(OUT, "cands.parquet")); C = C[C["di"].map(TRAIN)]
assert C["di"].max() <= 20201231
C = C[C["verdict"].isin(["recovery", "rejection"])].copy()
lvl = C["s0"] >= 0.5; clar = (C["s4"] > 0) | (C["s5"] > 0) | (C["s6"] > 0)
C["grp"] = np.where(~lvl, "G0", np.where(clar, "G3", "G2"))
C["early"] = C["s2"] == 0


def declust(df):
    keep, last = [], {}
    for r_ in df.sort_values(["di", "m"]).itertuples():
        k = (r_.di, r_.side)
        if k in last and r_.m - last[k] < 10: continue
        last[k] = r_.m; keep.append(r_.Index)
    return df.loc[keep]


def moves(df):
    f5, f15, pre = [], [], []
    for r_ in df.itertuples():
        i, j = ROW[int(r_.di)], int(r_.m) - 571; o, c = O0[i], C0[i]; je = j + 1
        def mv(k): return r_.side * (o[je + k] / o[je] - 1) * 1e4 if je + k < 390 and np.isfinite(o[je + k]) and np.isfinite(o[je]) else np.nan
        f5.append(mv(5)); f15.append(mv(15)); pre.append(r_.side * (c[j] / c[j - 5] - 1) * 1e4 if j >= 5 else np.nan)
    return df.assign(f5=f5, f15=f15, pre5=pre)


def st(df, col="f5"):
    x = df.dropna(subset=[col])
    if len(x) < 20: return {"n": int(len(x))}
    g = x.groupby("di")[col]; sm, cn = g.sum().to_numpy(), g.count().to_numpy(); bi = np.random.default_rng(5).integers(0, len(sm), (4000, len(sm)))
    bt = sm[bi].sum(1) / cn[bi].sum(1)
    return {"n": int(len(x)), "days": int(x["di"].nunique()), "mean": round(float(x[col].mean()), 3), "lb": round(float(np.percentile(bt, 2.5)), 3),
            "f15": round(float(x["f15"].mean()), 3), "pre5": round(float(x["pre5"].mean()), 2),
            "y2019": round(float(x[x.di < 20200101][col].mean()), 3), "y2020": round(float(x[x.di >= 20200101][col].mean()), 3)}


def paired(a, b, col="f5"):
    da = a.groupby("di")[col].mean(); db = b.groupby("di")[col].mean(); jj = da.index.intersection(db.index)
    if len(jj) < 20: return {"days": int(len(jj))}
    d = (da[jj] - db[jj]).to_numpy(); bi = np.random.default_rng(6).integers(0, len(d), (4000, len(d)))
    return {"days": int(len(jj)), "mean": round(float(d.mean()), 3), "lb": round(float(np.percentile(d[bi].mean(1), 2.5)), 3)}


G = {}
for grp in ("G0", "G2", "G3", "G4"):
    for early in (True, False):
        sub = C[(C["grp"] == ("G3" if grp == "G4" else grp)) & (C["early"] == early)]
        if grp == "G4": sub = sub[sub["t5"] != -sub["side"]]
        G[(grp, early)] = moves(declust(sub))
out = {f"{g}_{'EARLY' if e else 'LATE'}": st(df) for (g, e), df in G.items()}
g4e = G[("G4", True)]
out["G4E_by_tf"] = {str(k): st(x) for k, x in g4e.groupby("tf")}
out["G4E_by_side"] = {str(k): st(x) for k, x in g4e.groupby("side")}
out["paired_G4E_minus_G0E"] = paired(g4e, G[("G0", True)])
out["paired_G4E_minus_G4L"] = paired(g4e, G[("G4", False)])
s = out["G4_EARLY"]; p0 = out["paired_G4E_minus_G0E"]
out["worth_building_v1_1"] = bool(s.get("n", 0) >= 300 and s["mean"] > 0 and s["lb"] > 0 and s["y2019"] > 0 and s["y2020"] > 0
                                  and p0.get("lb", -1) > 0 and s["mean"] > out["G4_LATE"].get("mean", 1e9))
json.dump(out, open(os.path.join(OUT, "funnel_2019_2020.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
