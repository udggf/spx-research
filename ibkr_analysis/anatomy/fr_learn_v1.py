"""Learned model vs the owner (PREREG_2026-12-06_bot-vs-owner-learned_v1.md). 2019-2020, out of fold by day. FR_STEP=rows | fit."""
import os, sys, json, hashlib
STEP = os.environ.get("FR_STEP", "rows"); sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
_src = open("fr_fair_v1.py").read().rsplit("\nif __name__ == \"__main__\":", 1)[0]; exec(_src)          # data, World, frozen his_exit, S5 / S15 trend
Y0, Y1 = 20190101, 20201231
DAYS = [d for d in DI if Y0 <= d <= Y1 and DI.index(d) >= 22]
BLIND = {k["id"]: k for k in json.load(open(os.path.join(OUT, "blind", "blind_key.json")))}
ANS = json.load(open(os.path.join(OUT, "blind", "answers.json")))
VOLREF = {}


def feats(i, n, m, day):
    """Continuous inputs at the close of bar m (all from bars <= m)."""
    o, h, l, c, v = day.o, day.h, day.l, day.c, day.v; j = m - 571
    if j < 6 or j >= 389: return None                                                                  # audit (Qwen 1): no wrap-around
    p5 = at(S5, i, m, None); p15 = at(S15, i, m, None); u = S5["U"][p5] if p5 >= 0 else np.nan
    if not np.isfinite(u) or u <= 0 or not np.isfinite(c[j]): return None
    f = {}
    for w in (5, 15, 30, 60, 120):
        a = max(0, j - w + 1); seg = c[a:j + 1]; seg = seg[np.isfinite(seg)]
        if len(seg) < 3: f.update({f"r{w}": 0.0, f"eff{w}": 0.0, f"pos{w}": 0.5, f"sl{w}": 0.0}); continue
        hh, ll = np.nanmax(h[a:j + 1]), np.nanmin(l[a:j + 1]); net = seg[-1] - seg[0]; path = np.sum(np.abs(np.diff(seg)))
        f[f"r{w}"] = net / u; f[f"eff{w}"] = net / path if path > 0 else 0.0; f[f"pos{w}"] = (c[j] - ll) / (hh - ll) if hh > ll else 0.5
        f[f"sl{w}"] = np.polyfit(np.arange(len(seg)), seg, 1)[0] / u
    mid1 = MID.reshape(C0.shape)[i, j]; sd1 = SD.reshape(C0.shape)[i, j]
    f["z1"] = (c[j] - mid1) / (2 * sd1) if np.isfinite(mid1) and sd1 > 0 else 0.0
    f["mid1_sl"] = (mid1 - MID.reshape(C0.shape)[i, max(0, j - 5)]) / u if np.isfinite(mid1) else 0.0
    for nm, S, p in (("5", S5, p5), ("15", S15, p15)):
        f["z" + nm] = z_of(S, p, 1) if np.isfinite(z_of(S, p, 1)) else 0.0
        f["mid" + nm + "_sl"] = (S["mid"][p] - S["mid"][max(0, p - 3)]) / u if p >= 3 and np.isfinite(S["mid"][p]) and np.isfinite(S["mid"][max(0, p - 3)]) else 0.0
        f["t" + nm] = float(S["trend"][p]) if p >= 0 else 0.0
    vv = np.nan_to_num(v[:j + 1]); tp = (h[:j + 1] + l[:j + 1] + c[:j + 1]) / 3; ok = np.isfinite(tp)
    vw = np.sum(tp[ok] * vv[ok]) / np.sum(vv[ok]) if np.sum(vv[ok]) > 0 else c[j]; f["vwap_d"] = (c[j] - vw) / u
    pi = ROW[DI[n - 1]]; pc_ = C0[pi][np.isfinite(C0[pi])]
    pdh, pdl, pdc = np.nanmax(H0[pi]), np.nanmin(L0[pi]), pc_[-1]
    f["pdh_d"], f["pdl_d"], f["pdc_d"] = (c[j] - pdh) / u, (c[j] - pdl) / u, (c[j] - pdc) / u
    j0 = int(np.flatnonzero(np.isfinite(o))[0]); f["gap"] = (o[j0] - pdc) / u
    for k, jj in enumerate((j, j - 1, j - 2)):
        f[f"b{k}"] = (c[jj] - o[jj]) / u; f[f"uw{k}"] = (h[jj] - max(o[jj], c[jj])) / u; f[f"lw{k}"] = (min(o[jj], c[jj]) - l[jj]) / u
    ref = [V0[ROW[DI[k]], j] for k in range(n - 20, n) if np.isfinite(V0[ROW[DI[k]], j])]
    f["vrel"] = float(np.log((v[j] + 1) / (np.median(ref) + 1))) if ref and np.isfinite(v[j]) else 0.0
    f["tod"] = float(m - 570)
    u20 = [S5["U"][at(S5, ROW[DI[k]], m, None)] for k in range(n - 20, n)]                              # audit (Qwen 2): same clock minute
    f["u_rel"] = float(u / np.nanmean(u20)) if np.isfinite(np.nanmean(u20)) else 1.0
    f["cheat3"] = float(np.sign(c[min(389, j + 3)] - o[min(389, j + 1)])) if np.isfinite(c[min(389, j + 3)]) else 0.0      # control only, never a model input
    return {k: float(np.nan_to_num(x)) for k, x in f.items()}


def row_job(args):
    d, = args; i = ROW[d]; n = DI.index(d); day = Day(WORLD, d); out = []
    mins = set(range(580, 931, 5)) | {int(k["m"]) for k in BLIND.values() if k["d"] == d and k["id"] in ANS and k["kind"] != "mirror"}
    for m in sorted(mins):
        f = feats(i, n, m, day)
        if f is None: continue
        pc, _ = his_exit(day, m, 1); pp, _ = his_exit(day, m, -1)
        if pc is None or pp is None: continue
        out.append(dict(di=d, m=m, call=pc * 100, put=pp * 100, y=(pc - pp) * 100, grid=int(m % 5 == 0 and 580 <= m <= 930), **f))
    return out


if __name__ == "__main__":
    if STEP == "rows":
        X = pd.DataFrame([r for rr in run_pool(row_job, [(d,) for d in DAYS]) for r in rr]); X.to_parquet(os.path.join(OUT, "learn_rows_2019_2020.parquet")); print("rows", len(X))
    else:
        from sklearn.ensemble import HistGradientBoostingRegressor
        from sklearn.model_selection import GroupKFold
        X = pd.read_parquet(os.path.join(OUT, "learn_rows_2019_2020.parquet")); FEATS = [c for c in X.columns if c not in ("di", "m", "call", "put", "y", "grid", "cheat3")]
        def oof(cols, y):
            p = np.zeros(len(X))
            for tr, te in GroupKFold(5).split(X, y, X["di"]):
                p[te] = HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=200, min_samples_leaf=200, random_state=0).fit(X.iloc[tr][cols], y[tr]).predict(X.iloc[te][cols])
            return p
        y = X["y"].to_numpy(); X["pred"] = oof(FEATS, y)
        rng = np.random.default_rng(3); X["pred_shuf"] = oof(FEATS, rng.permutation(y)); X["pred_cheat"] = oof(FEATS + ["cheat3"], y)
        def side_res(df, col):
            s = np.sign(df[col]); r = np.where(s > 0, df["call"], df["put"]); sk = np.where(s > 0, df["call"] - df["put"], df["put"] - df["call"]) / 2
            return pd.DataFrame(dict(di=df["di"], r=r, sk=sk))
        def st(t, col):
            g = t.groupby("di")[col]; sm, cn = g.sum().to_numpy(), g.count().to_numpy(); bt = sm[(bi := np.random.default_rng(61).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1)
            def yb(u_):
                g2 = u_.groupby("di")[col]; a2, b2 = g2.sum().to_numpy(), g2.count().to_numpy()
                if len(a2) < 10: return float("nan")
                b_ = a2[(i2 := np.random.default_rng(62).integers(0, len(a2), (4000, len(a2))))].sum(1) / b2[i2].sum(1); return float(np.percentile(b_, 2.5))
            a19, a20 = t[t.di < 20200101], t[t.di >= 20200101]                                          # audit (Qwen 3): per-year bounds
            return {"n": int(len(t)), "days": int(t["di"].nunique()), "mean_bp": float(t[col].mean()), "lb": float(np.percentile(bt, 2.5)), "win": float((t[col] > 0).mean()),
                    "y2019": float(a19[col].mean()), "y2020": float(a20[col].mean()), "lb2019": yb(a19), "lb2020": yb(a20), "days2019": int(a19["di"].nunique()), "days2020": int(a20["di"].nunique())}
        G = X[X.grid == 1]; out = {"rows": int(len(G)), "days": int(G["di"].nunique())}
        for nm, col in (("model", "pred"), ("shuffled_labels", "pred_shuf"), ("cheat_control", "pred_cheat")):
            top = G[G[col].abs() >= G[col].abs().quantile(0.8)]; T = side_res(top, col)
            out[nm] = {"top_fifth_result": st(T, "r"), "top_fifth_side_skill": st(T, "sk"), "all_side_skill": st(side_res(G, col), "sk")}
        # head to head on his blind moments (out of fold: the model never saw those days)
        rows, seen = [], set()
        for cid, a in ANS.items():
            k = BLIND[cid]
            if k["kind"] == "mirror" or a.get("pick") not in ("Call", "Put"): continue
            r = X[(X.di == k["d"]) & (X.m == k["m"])]
            if r.empty: continue
            if (k["d"], k["m"], a["pick"]) in seen: continue                                                # audit (Qwen 4): a repeat chart counts once
            seen.add((k["d"], k["m"], a["pick"])); r = r.iloc[0]; hs = 1 if a["pick"] == "Call" else -1; bs = 1 if r["pred"] > 0 else -1
            rows.append(dict(id=cid, his=r["call"] if hs > 0 else r["put"], bot=r["call"] if bs > 0 else r["put"], agree=int(hs == bs), call=r["call"], put=r["put"]))
        H = pd.DataFrame(rows)
        out["head_to_head"] = {"n": int(len(H)), "his_mean_bp": float(H["his"].mean()), "bot_mean_bp": float(H["bot"].mean()), "his_winners": int((H["his"] > 0).sum()),
                               "bot_winners": int((H["bot"] > 0).sum()), "agree_share": float(H["agree"].mean()), "always_call_bp": float(H["call"].mean()),
                               "random_side_bp": float(((H["call"] + H["put"]) / 2).mean())} if len(H) else {"n": 0}
        m_ = out["model"]; t, s = m_["top_fifth_result"], m_["top_fifth_side_skill"]
        out["pass"] = bool(t["mean_bp"] > 0 and t["lb"] > 0 and s["mean_bp"] > 0 and s["lb"] > 0 and t["lb2019"] > 0 and t["lb2020"] > 0 and s["lb2019"] > 0 and s["lb2020"] > 0)
        json.dump(out, open(os.path.join(OUT, "learn_2019_2020.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
