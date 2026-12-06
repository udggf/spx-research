"""Dive in at the reclaim second, cut when it fails (PREREG_2026-12-06_dive-in-cut-fast_v1.md). 2019-2020, 1-second data. Engine unchanged."""
import os, sys, json, hashlib
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
_h = hashlib.sha256(open("fr_engine_train2_v1.py", "rb").read()).hexdigest()[:16]; assert _h == "059c7ca342e2c470", _h
WORLD = World(O0, H0, L0, C0, V0); SEC = os.path.expanduser("~/mm/spy1s/out")
flat = C0.reshape(-1); ok = np.isfinite(flat); MID = np.full(flat.shape, np.nan); SD = np.full(flat.shape, np.nan)
s_ = pd.Series(flat[ok]); MID[ok] = s_.rolling(20, min_periods=20).mean().to_numpy(); SD[ok] = s_.rolling(20, min_periods=20).std(ddof=0).to_numpy()
UP, DN = (MID + 2 * SD).reshape(C0.shape), (MID - 2 * SD).reshape(C0.shape)
E = pd.read_parquet(os.path.join(OUT, "sec_events_2019_2020.parquet")); E = E[E["lag"].notna()].copy()
assert E["di"].min() >= 20190101 and E["di"].max() <= 20201231


def load_sec(d, i):
    x = pd.read_parquet(os.path.join(SEC, f"{d}.parquet")); assert str(x["ts"].dt.tz) == "America/New_York"
    sod = (x["ts"].dt.hour * 3600 + x["ts"].dt.minute * 60 + x["ts"].dt.second).to_numpy(); c = np.round(x["c"].to_numpy(float) * 1e4)
    j = sod // 60 + 1 - 571; okk = (j >= 0) & (j < 390); sod, c, j = sod[okk], c[okk], j[okk]
    keep = np.isfinite(c) & np.isfinite(L0[i, j]) & (c >= L0[i, j] - 200) & (c <= H0[i, j] + 200)
    return sod[keep], c[keep]


def at(sod, c, t):
    k = np.searchsorted(sod, t, side="right") - 1
    return c[k] if k >= 0 and t - sod[k] <= 30 else np.nan


def next_px(sod, c, k):
    """Exit fill: the next priced second after index k (else that second's own close)."""
    return (c[k + 1], int(sod[k + 1])) if k + 1 < len(sod) else (c[k], int(sod[k]))


def run(sod, c, i, t0, p0, side, tgt, hold, cut, tp):
    a = np.searchsorted(sod, t0, side="right"); b = np.searchsorted(sod, t0 + hold, side="left")                  # audit (Qwen 1)
    for k in range(a, b):
        if cut and side * (c[k] - tgt) < 0: px, t = next_px(sod, c, k); return side * (px / p0 - 1) * 1e4, "cut", t - t0
        if tp:
            jb = sod[k] // 60 - 571                                                                       # last completed minute before this second
            if 0 <= jb < 390 and side * (c[k] - p0) > 0 and ((side > 0 and c[k] >= UP[i, jb]) or (side < 0 and c[k] <= DN[i, jb])):
                px, t = next_px(sod, c, k); return side * (px / p0 - 1) * 1e4, "tp", t - t0
    px = at(sod, c, t0 + hold); return (side * (px / p0 - 1) * 1e4 if np.isfinite(px) else np.nan), "end", hold


def job(args):
    d, rows = args; i = ROW[d]; sod, c = load_sec(d, i); w = WORLD; out = []
    for r_ in rows:
        m, side = int(r_["m"]), int(r_["side"]); j1 = m - 1 - 571; cl = C0[i, j1]
        lines = [x for x in (w.bb1[i, j1], w.e9[i, j1], w.vwap[i, j1]) if np.isfinite(x) and side * (cl - x) < 0]
        tgt = min(lines) if side > 0 else max(lines)                                                       # same target as the 1-second screen
        t0 = int(r_["s"] + r_["lag"]); k0 = np.searchsorted(sod, t0); 
        if k0 >= len(sod) or sod[k0] != t0: continue
        p0 = c[k0]; rec = dict(di=d, m=m, side=side, conf=bool(r_["conf"]), spread_bp=100.0 / p0 * 1e4)
        for nm, hold, cut, tp in (("nocut5", 300, False, False), ("cut5", 300, True, False), ("cut5tp", 300, True, True), ("cut15", 900, True, False), ("cut15tp", 900, True, True), ("nocut15", 900, False, False)):
            rec[nm], rec[nm + "_why"], rec[nm + "_secs"] = run(sod, c, i, t0, p0, side, tgt, hold, cut, tp)
        out.append(rec)
    return out


def st(x, col):
    x = x.dropna(subset=[col])
    if len(x) < 20: return {"n": int(len(x)), "insufficient": True}
    g = x.groupby("di")[col]; sm, cn = g.sum().to_numpy(), g.count().to_numpy(); bt = sm[(bi := np.random.default_rng(16).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1)
    return {"n": int(len(x)), "days": int(x["di"].nunique()), "mean": float(x[col].mean()), "lb": float(np.percentile(bt, 2.5)),
            "y2019": float(x[x.di < 20200101][col].mean()), "y2020": float(x[x.di >= 20200101][col].mean()), "share_days_above_4bp": float((g.mean() > 4).mean())}


if __name__ == "__main__":
    R = pd.DataFrame([x for rr in run_pool(job, [(int(d), g.to_dict("records")) for d, g in E.groupby("di")]) for x in rr])
    R.to_parquet(os.path.join(OUT, "dive_2019_2020.parquet"))
    out = {"events": int(len(E)), "simulated": int(len(R)), "spread_bp_mean": float(R["spread_bp"].mean())}
    for nm in ("nocut5", "cut5", "cut5tp", "cut15", "cut15tp", "nocut15"):
        out[nm] = st(R, nm); out[nm]["why"] = {str(a): int(b) for a, b in R[nm + "_why"].value_counts().items()}
        out[nm]["mean_after_spread"] = out[nm].get("mean", float("nan")) - out["spread_bp_mean"]
    cutd = R[R["cut5_why"] == "cut"]; out["cut5_detail"] = {"share_cut": float(len(cutd) / len(R)), "cut_mean_bp": float(cutd["cut5"].mean()),
        "cut_median_secs": float(cutd["cut5_secs"].median()), "uncut_mean_bp": float(R.loc[R["cut5_why"] != "cut", "cut5"].mean()),
        "cut_events_nocut_mean_bp": float(cutd["nocut5"].mean())}
    x = R.dropna(subset=["cut5", "nocut5"]).assign(df=lambda z: z["cut5"] - z["nocut5"]); g = x.groupby("di")["df"]; sm, cn = g.sum().to_numpy(), g.count().to_numpy()
    bt = sm[(bi := np.random.default_rng(17).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1)
    out["paired_cut5_minus_nocut5"] = {"mean": float(x["df"].mean()), "lb": float(np.percentile(bt, 2.5))}
    out["cut5_by_side"] = {str(k): st(g_, "cut5") for k, g_ in R.groupby("side")}
    s = out["cut5"]; p = out["paired_cut5_minus_nocut5"]
    out["pass"] = bool(not s.get("insufficient") and s["mean"] > 0 and s["lb"] > 0 and s["y2019"] > 0 and s["y2020"] > 0 and p["lb"] > 0)
    json.dump(out, open(os.path.join(OUT, "dive_2019_2020.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
