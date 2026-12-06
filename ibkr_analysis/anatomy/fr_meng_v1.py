"""Massive engulfing as a direct entry, not stretched (PREREG_2026-12-06_massive-engulfing-entry_v1.md). 2019-2020. Engine unchanged."""
import os, sys, json, hashlib
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
_h = hashlib.sha256(open("fr_engine_train2_v1.py", "rb").read()).hexdigest()[:16]; assert _h == "059c7ca342e2c470", _h
WORLD = World(O0, H0, L0, C0, V0)
_src = open("fr_ft_v1.py").read(); exec(_src[_src.index("def load_sec"):_src.index("def job")])         # load_sec, first_touch: the audited first-touch code
M_FIRST, M_LAST = 577, 945; SEC = os.path.expanduser("~/mm/spy1s/out")
DAYS = [d for d in ALLD if 20190101 <= d <= 20201231]; assert DAYS and max(DAYS) <= 20201231


def roll_band(X):
    flat = X.reshape(-1); ok = np.isfinite(flat); mid = np.full(flat.shape, np.nan); sd = np.full(flat.shape, np.nan)
    s_ = pd.Series(flat[ok]); mid[ok] = s_.rolling(20, min_periods=20).mean().to_numpy(); sd[ok] = s_.rolling(20, min_periods=20).std(ddof=0).to_numpy()
    return mid, sd


M1, S1 = [a.reshape(C0.shape) for a in roll_band(C0)]
BANDS = {5: (WORLD.c5, *roll_band(WORLD.c5)), 15: (WORLD.c15, *roll_band(WORLD.c15))}


def band_at(tf, i, m):
    X, mid, sd = BANDS[tf]; n = X.shape[1]; q = (m - 575) // 5 if tf == 5 else (m - 585) // 15; k = i * n + q; ks = k
    while ks >= 0 and not np.isfinite(mid[ks]) and k - ks < n: ks -= 1
    if ks < 0 or not np.isfinite(mid[ks]) or not sd[ks] > 0: return np.nan, np.nan, np.nan
    return X.reshape(-1)[ks], mid[ks], sd[ks]


def job(args):
    d, = args; i = ROW[d]; day = Day(WORLD, d); sec = load_sec(d, i); o, h, l, c, v = day.o, day.h, day.l, day.c, day.v
    rng = np.random.default_rng(d); out, ctl = [], []
    for side in (1, -1):
        for m in range(M_FIRST, M_LAST + 1):
            j = m - 571
            if j < 21 or not all(np.isfinite(x) for x in (o[j], c[j], o[j - 1], c[j - 1])): continue
            if not (side * (c[j] - o[j]) > 0 and side * (c[j - 1] - o[j - 1]) < 0): continue
            if not (max(o[j], c[j]) >= max(o[j - 1], c[j - 1]) and min(o[j], c[j]) <= min(o[j - 1], c[j - 1])): continue
            ratio = abs(c[j] - o[j]) / max(abs(c[j - 1] - o[j - 1]), 1.0)
            if ratio < 2: continue                                                                     # 2 x is the smallest shown variant
            z1 = side * (c[j] - M1[i, j]) / (2 * S1[i, j]) if np.isfinite(M1[i, j]) and S1[i, j] > 0 else np.nan
            zz = [z1]
            for tf in (5, 15):
                _, mid_, sd_ = band_at(tf, i, m); zz.append(side * (c[j] - mid_) / (2 * sd_) if np.isfinite(mid_) else np.nan)
            z_known = bool(np.isfinite(zz).all()); stretched = bool(not z_known or max(zz) > 1)            # amendment 1: unknown counts as not eligible
            c15, mid15, _ = band_at(15, i, m); t15 = day.trend(15, m)
            with_trend = bool(t15 == side or (np.isfinite(c15) and side * (c15 - mid15) > 0))
            vm = np.nanmedian(v[j - 20:j]); spike = bool(np.isfinite(vm) and vm > 0 and v[j] >= 2 * vm)
            lvl = day.level_score(m, side, l[j] if side > 0 else h[j], ext_before=m)[0]
            ft, tm, why = first_touch(day, sec, m, side, 1.0)
            je = j + 1; f = lambda k: side * (o[je + k] / o[je] - 1) * 1e4 if je + k < 390 and np.isfinite(o[je + k]) and np.isfinite(o[je]) else np.nan
            cw = cn = 0
            for mm in rng.integers(M_FIRST, M_LAST + 1, 20):
                r0 = first_touch(day, sec, int(mm), side, 1.0)[0]
                if r0 != 0: cn += 1; cw += int(r0 > 0)
            out.append(dict(di=d, m=m, side=side, ratio=float(ratio), z_known=z_known, ctl_w=cw, ctl_n=cn, stretched=stretched, with_trend=with_trend, spike=spike, at_floor=bool(lvl >= 0.5),
                            ft=ft, tm=tm, why=why, f5=f(5), f15=f(15)))
    return out, ctl


def declust(x):
    """10 minutes per day and side, applied to each variant on its own (amendment 1)."""
    keep, last = [], {}
    for r_ in x.sort_values(["di", "side", "m"]).itertuples():
        k = (r_.di, r_.side)
        if k in last and r_.m - last[k] < 10: continue
        last[k] = r_.m; keep.append(r_.Index)
    return x.loc[keep]


def share(x, col="ft"):
    x = x[x[col] != 0]
    if len(x) < 20: return {"n": int(len(x)), "insufficient": True}
    w = (x[col] > 0).astype(float); g = x.assign(w=w).groupby("di")["w"]; sm, cn = g.sum().to_numpy(), g.count().to_numpy()
    bt = sm[(bi := np.random.default_rng(18).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1)
    yr = lambda q: float((x[q][col] > 0).mean()) if q.any() else float("nan")
    return {"n": int(len(x)), "days": int(x["di"].nunique()), "share": float(w.mean()), "lb": float(np.percentile(bt, 2.5)), "y2019": yr(x["di"] < 20200101), "y2020": yr(x["di"] >= 20200101)}


if __name__ == "__main__":
    res = run_pool(job, [(d,) for d in DAYS]); A = pd.DataFrame([x for r_ in res for x in r_[0]])
    A.to_parquet(os.path.join(OUT, "meng_2019_2020.parquet"))
    if not len(A): raise SystemExit("no candidates")
    V = lambda mask: declust(A[mask]); P = V((A.ratio >= 2) & ~A.stretched)
    out = {"candidates_2x": int(len(A)), "primary_entries": int(len(P)), "count_first_ok": bool(len(P) >= 200), "primary": share(P), "excluded_unknown_z": int((~A.z_known).sum()), "unresolved": {str(a): int(b) for a, b in P["why"].value_counts().items()},
           "control_share": float(P["ctl_w"].sum() / max(1, P["ctl_n"].sum())),
           "primary_f5_f15": {"f5": float(P["f5"].mean()), "f15": float(P["f15"].mean())}}
    ea = P[P.ft != 0].assign(w=lambda z: (z.ft > 0).astype(float)).groupby("di")["w"].mean(); g_ = P.groupby("di")[["ctl_w", "ctl_n"]].sum(); ra = (g_["ctl_w"] / g_["ctl_n"].where(g_["ctl_n"] > 0))
    jj = ea.index.intersection(ra.dropna().index); dd = (ea[jj] - ra[jj]).to_numpy()
    if len(dd) < 2: out["paired_vs_control"] = {"days": int(len(dd)), "insufficient": True}
    else: bi = np.random.default_rng(19).integers(0, len(dd), (4000, len(dd))); out["paired_vs_control"] = {"days": int(len(dd)), "mean": float(dd.mean()), "lb": float(np.percentile(dd[bi].mean(1), 2.5))}
    out["shown"] = {"calls": share(P[P.side == 1]), "puts": share(P[P.side == -1]), "ratio3_not_stretched": share(V((A.ratio >= 3) & ~A.stretched)), "ratio4_not_stretched": share(V((A.ratio >= 4) & ~A.stretched)),
                    "ratio2_no_stretch_filter": share(V(A.ratio >= 2)), "ratio2_stretched_only": share(V((A.ratio >= 2) & A.stretched & A.z_known)),   # audit 2 (Qwen b)
                    "at_floor": share(P[P.at_floor]), "not_at_floor": share(P[~P.at_floor]), "with_trend": share(P[P.with_trend]), "against_trend": share(P[~P.with_trend]),
                    "volume_spike": share(P[P.spike]), "no_spike": share(P[~P.spike]), "calls_with_trend": share(P[(P.side == 1) & P.with_trend])}
    s = out["primary"]; p = out["paired_vs_control"]
    out["pass"] = bool(out["count_first_ok"] and not s.get("insufficient") and not p.get("insufficient") and s["share"] > 0.5 and s["lb"] > 0.5 and s["y2019"] > 0.5 and s["y2020"] > 0.5 and p["lb"] > 0)
    json.dump(out, open(os.path.join(OUT, "meng_2019_2020.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
