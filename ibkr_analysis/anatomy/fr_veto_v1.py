"""Owner's bigger-chart vetoes on full-read arm A trades, 2019-2020 screen (PREREG_2026-12-06_owner-context-vetoes_v1.md). Engine unchanged."""
import os, sys, json, hashlib
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
_h = hashlib.sha256(open("fr_engine_train2_v1.py", "rb").read()).hexdigest()[:16]; assert _h == "059c7ca342e2c470", _h
WORLD = World(O0, H0, L0, C0, V0)


def roll_band(X):
    flat = X.reshape(-1); ok = np.isfinite(flat); mid = np.full(flat.shape, np.nan); sd = np.full(flat.shape, np.nan)
    s_ = pd.Series(flat[ok]); mid[ok] = s_.rolling(20, min_periods=20).mean().to_numpy(); sd[ok] = s_.rolling(20, min_periods=20).std(ddof=0).to_numpy()
    return mid, sd


M1, S1 = roll_band(C0); M1, S1 = M1.reshape(C0.shape), S1.reshape(C0.shape); UP1, DN1 = M1 + 2 * S1, M1 - 2 * S1
E60 = np.array([630, 690, 750, 810, 870, 930, 960]); C60 = C0[:, E60 - 571].copy()
BANDS = {5: (WORLD.c5, *roll_band(WORLD.c5)), 15: (WORLD.c15, *roll_band(WORLD.c15)), 60: (C60, *roll_band(C60))}


def last_q(tf, m):
    """Index of the last candle of timeframe tf completed by the end of minute m (q = -1: previous day's last)."""
    return (m - 575) // 5 if tf == 5 else ((m - 585) // 15 if tf == 15 else int((E60 <= m).sum()) - 1)


def band_at(tf, i, m):
    X, mid, sd = BANDS[tf]; n = X.shape[1]; k = i * n + last_q(tf, m); ks = k
    while ks >= 0 and not np.isfinite(mid[ks]) and k - ks < n: ks -= 1                              # skip an incomplete candle back to the last completed one
    if ks < 0 or not np.isfinite(mid[ks]) or not sd[ks] > 0: return np.nan, np.nan, np.nan
    return X.reshape(-1)[ks], mid[ks], sd[ks]


T = pd.read_parquet(os.path.join(OUT, "exit_trades_2019_2020.parquet")); assert T["di"].min() >= 20190101 and T["di"].max() <= 20201231 and len(T) == 1200   # audit (Qwen 2)


def job(args):
    d, rows = args; i = ROW[d]; day = Day(WORLD, d); o, c, h, l = day.o, day.c, day.h, day.l; out = []
    for r_ in rows:
        m, side = int(r_["m"]), int(r_["side"]); j = m - 571; t5, t15 = day.trend(5, m), day.trend(15, m)
        v1 = False
        if t5 == -side:                                                                             # put in an uptrend (or call in a downtrend)
            for k in (j - 2, j - 1, j):
                if k < 0: continue
                touched = (l[k] <= DN1[i, k] and c[k] >= DN1[i, k]) if side < 0 else (h[k] >= UP1[i, k] and c[k] <= UP1[i, k])
                if touched and any((c[k2] >= M1[i, k2]) if side < 0 else (c[k2] <= M1[i, k2]) for k2 in range(k + 1, j + 1)): v1 = True; break
        c15, mid15, sd15 = band_at(15, i, m); z15 = (c15 - mid15) / (2 * sd15) if np.isfinite(c15) else np.nan
        v2 = bool(t15 == 0 and np.isfinite(z15) and abs(z15) >= 0.8)
        v3 = bool(np.isfinite(c15) and side * (c15 - mid15) < 0)
        zs = []
        for tf in (5, 15, 60):
            _, mid_, sd_ = band_at(tf, i, m); zs.append(side * (c[j] - mid_) / (2 * sd_) if np.isfinite(mid_) else np.nan)
        v4 = bool(np.isfinite(zs).any() and np.nanmax(zs) >= 1)
        je = j + 1; f = lambda k: side * (o[je + k] / o[je] - 1) * 1e4 if je + k < 390 and np.isfinite(o[je + k]) and np.isfinite(o[je]) else np.nan
        out.append(dict(di=d, m=m, side=side, v1=v1, v2=v2, v3=v3, v4=v4, z15=z15, f5=f(5), f15=f(15), own=r_["OWN_bp"], xb=r_["XB_bp"]))
    return out


def st(x, col):
    x = x.dropna(subset=[col])
    if len(x) < 20: return {"n": int(len(x))}
    g = x.groupby("di")[col]; sm, cn = g.sum().to_numpy(), g.count().to_numpy(); bt = sm[(bi := np.random.default_rng(12).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1)
    return {"n": int(len(x)), "days": int(x["di"].nunique()), "mean": float(x[col].mean()), "lb": float(np.percentile(bt, 2.5)),
            "y2019": float(x[x.di < 20200101][col].mean()), "y2020": float(x[x.di >= 20200101][col].mean())}


def paired(a, b, col):
    da = a.groupby("di")[col].mean(); db = b.groupby("di")[col].mean(); jj = da.index.intersection(db.index); dd = (da[jj] - db[jj]).dropna().to_numpy()
    if len(dd) < 20: return {"days": int(len(dd))}
    bi = np.random.default_rng(13).integers(0, len(dd), (4000, len(dd))); return {"days": int(len(dd)), "mean": float(dd.mean()), "lb": float(np.percentile(dd[bi].mean(1), 2.5))}


if __name__ == "__main__":
    R = pd.DataFrame([x for rr in run_pool(job, [(int(d), g.to_dict("records")) for d, g in T.groupby("di")]) for x in rr])
    R["veto"] = R[["v1", "v2", "v3", "v4"]].any(axis=1); K, V = R[~R.veto], R[R.veto]
    R.to_parquet(os.path.join(OUT, "veto_trades_2019_2020.parquet"))
    out = {"trades": int(len(R)), "kept": int(len(K)), "share_kept": float(len(K) / len(R)), "count_first_ok": bool(len(K) >= 150)}
    for nm, X in (("ALL", R), ("KEPT", K), ("VETOED", V)):
        out[nm] = {col: st(X, col) for col in ("f15", "f5", "own", "xb")}
    out["KEPT_minus_VETOED_f15"] = paired(K, V, "f15")
    for v in ("v1", "v2", "v3", "v4"):
        out[f"{v}_alone"] = {"vetoed": int(R[v].sum()), "kept_f15": st(R[~R[v]], "f15"), "vetoed_f15": st(R[R[v]], "f15")}
    out["KEPT_by_side_f15"] = {str(k): st(g, "f15") for k, g in K.groupby("side")}
    s = out["KEPT"]["f15"]; p = out["KEPT_minus_VETOED_f15"]
    out["pass"] = bool(out["count_first_ok"] and s.get("mean", -1) > 0 and s.get("lb", -1) > 0 and s.get("y2019", -1) > 0 and s.get("y2020", -1) > 0 and p.get("lb", -1) > 0)
    json.dump(out, open(os.path.join(OUT, "veto_2019_2020.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
