"""Learned model v2 frozen, applied once to 2022-2025 (PREREG_2026-12-06_learned-v2-oos-2022-2025_v1.md). FR_STEP=rows | fit."""
import os, sys, json
OOS_STEP = os.environ.get("FR_STEP", "rows")
_l2 = open("fr_learn_v2.py").read().rsplit("\nif __name__ == \"__main__\":", 1)[0]; exec(_l2)          # v1 + v2 inputs, row_job2, helpers
DAYS = [d for d in DI if 20220110 <= d <= 20251119 and DI.index(d) >= 22]
BLIND, ANS = {}, {}                                                                                     # no blind moments in these years


if __name__ == "__main__":
    if OOS_STEP == "rows":
        X = pd.DataFrame([r for rr in run_pool(row_job2, [(d,) for d in DAYS]) for r in rr]); X.to_parquet(os.path.join(OUT, "learn_rows_v2_2022_2025.parquet")); print("rows", len(X))
    else:
        from sklearn.ensemble import HistGradientBoostingRegressor
        A = pd.read_parquet(os.path.join(OUT, "learn_rows_v2_2019_2020.parquet")); B = pd.read_parquet(os.path.join(OUT, "learn_rows_v2_2022_2025.parquet"))
        FEATS = [c for c in A.columns if c not in ("di", "m", "call", "put", "y", "grid", "cheat3")]; assert list(FEATS) == [c for c in B.columns if c not in ("di", "m", "call", "put", "y", "grid", "cheat3")]
        mdl = HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=200, min_samples_leaf=200, random_state=0).fit(A[FEATS], A["y"])
        B = B[B.grid == 1].copy(); B["pred"] = mdl.predict(B[FEATS]); sec_share = float(B["sec_ok"].mean()); B = B[B["pred"] != 0]; s = np.sign(B["pred"])   # audit: zero predictions dropped
        B["sk"] = np.where(s > 0, B["call"] - B["put"], B["put"] - B["call"]) / 2; B["r"] = np.where(s > 0, B["call"], B["put"])
        def st(t, col):
            g = t.groupby("di")[col]; sm, cn = g.sum().to_numpy(), g.count().to_numpy(); bt = sm[(bi := np.random.default_rng(71).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1)
            return {"n": int(len(t)), "days": int(t["di"].nunique()), "mean_bp": float(t[col].mean()), "lb": float(np.percentile(bt, 2.5)),
                    "by_year": {int(y): float(v) for y, v in t.groupby(t["di"] // 10000)[col].mean().items()}}
        top = B[B["pred"].abs() >= B["pred"].abs().quantile(0.8)]
        out = {"rows": int(len(B)), "top_fifth_side_skill": st(top, "sk"), "top_fifth_result": st(top, "r"), "all_side_skill": st(B, "sk"),
               "always_call_top_fifth": float(top["call"].mean()), "sec_ok_share": sec_share}
        t = out["top_fifth_side_skill"]; npos = sum(1 for v in t["by_year"].values() if v > 0)
        out["pass"] = bool(t["mean_bp"] > 0 and t["lb"] > 0 and npos >= 3 and out["top_fifth_result"]["mean_bp"] > 0)
        json.dump(out, open(os.path.join(OUT, "learn_v2_oos_2022_2025.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
