"""PREREG_2026-11-19_direction-rebuild-2024-25.md - Stage 1: choose settings on PLANTED signals only, then train the
final models on all of 2018-2023 and save them. The real-direction IC of any item is never computed here.
Train 2018-2021, score 2022-2023 for the selection.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr
from xgboost import XGBClassifier, XGBRegressor

HERE = Path(__file__).parent
META = ["d", "T", "target", "y", "rv_local", "yr", "spy_px"]
S1 = dict(max_depth=2, learning_rate=0.03, n_estimators=400, colsample_bytree=0.4, reg_lambda=20.0, min_child_weight=50)
S2 = dict(max_depth=2, learning_rate=0.015, n_estimators=800, colsample_bytree=0.3, reg_lambda=40.0, min_child_weight=200)
MENU = {"R1": ("reg", S1, "all"), "R2": ("reg", S2, "all"), "R3": ("reg", S1, "pruned"),
        "C1": ("cls", S1, "all"), "C2": ("cls", S2, "all"), "C3": ("cls", S1, "pruned")}
SEEDS_FINAL = (7, 11, 23, 41, 59)


def gauss_rank(x):
    r = pd.Series(x).astype(float).rank(pct=True, na_option="keep")
    return np.nan_to_num(norm.ppf(r.clip(1e-4, 1 - 1e-4)), nan=0.0)


def prune(G, feats):
    """Greedy, in the builder's fixed column order: keep a feature unless abs(Spearman) >= 0.70 with one kept."""
    R = G[feats].rank().corr().abs().to_numpy()
    keep = []
    for i in range(len(feats)):
        if all(not (R[i, j] >= 0.70) for j in keep):
            keep.append(i)
    return [feats[i] for i in keep]


def make_model(kind, st, seed):
    common = dict(subsample=0.8, tree_method="hist", n_jobs=8, random_state=seed, **st)
    return XGBRegressor(**common) if kind == "reg" else XGBClassifier(objective="binary:logistic", **common)


def fit(kind, st, X, y, rv, seed):
    """Returns (model, clip bounds). reg: target y / rv_local clipped at training 1% / 99%; cls: y > 0."""
    if kind == "reg":
        z = y / rv
        lo, hi = np.nanquantile(z, [0.01, 0.99])
        m = make_model(kind, st, seed).fit(X, np.clip(z, lo, hi))
        return m, (float(lo), float(hi))
    m = make_model(kind, st, seed).fit(X, (y > 0).astype(int))
    return m, None


def predict(kind, m, X):
    return m.predict(X) if kind == "reg" else m.predict_proba(X)[:, 1] - 0.5


def main():
    A = pd.read_parquet(HERE / "rebuild_2018_2023.parquet")
    assert A.d.max() <= "2023-12-31"
    feats = [c for c in A.columns if c not in META]
    assert feats == (HERE / "rebuild_features.txt").read_text().split()
    rng = np.random.default_rng(2026)
    tr0 = A[(A.target == "15m") & (A.yr <= 2021)]
    cand = [f for f in feats if tr0[f].nunique() >= 50]
    pick = list(rng.choice(cand, size=7, replace=False))
    lin, inter = pick[:3], [(pick[3], pick[4]), (pick[5], pick[6])]
    out = [f"features {len(feats)}; planted linear on {lin}; interactions {inter}"]
    plan = {}
    for h in ("15m", "60m"):
        G = A[A.target == h].reset_index(drop=True)
        tr = (G.yr <= 2021).to_numpy(); te = (G.yr >= 2022).to_numpy()
        pruned = prune(G[tr], feats)
        y, rv = G.y.to_numpy(float), G.rv_local.to_numpy(float)
        sd = np.nanstd(y[tr])
        plants = [(f"lin {f} c{c}", gauss_rank(G[f]), c) for f in lin for c in (0.03, 0.05)]
        for f1, f2 in inter:
            z = np.sign(gauss_rank(G[f1])) * gauss_rank(G[f2]); z = (z - z.mean()) / z.std()
            plants.append((f"int {f1} x {f2} c0.05", z, 0.05))
        out.append(f"\n=== {h}: rows train {tr.sum()} / score {te.sum()}; pruned set {len(pruned)} features ===")
        res = {k: [] for k in MENU}
        for pname, z, c in plants:
            yp = y + c * sd * z
            oracle = spearmanr(z[te], yp[te]).statistic
            line = f"  {pname:<40} oracle {oracle:+.3f} |"
            for k, (kind, st, fs) in MENU.items():
                cols = feats if fs == "all" else pruned
                X = G[cols].to_numpy(np.float32)
                m, _ = fit(kind, st, X[tr], yp[tr], rv[tr], 7)
                ic = spearmanr(predict(kind, m, X[te]), yp[te]).statistic
                res[k].append(ic / oracle)
                line += f" {k} {ic / oracle:4.0%}"
            out.append(line)
        score = {k: float(np.mean(v)) for k, v in res.items()}
        best = max(score.values())
        simp = {k: (MENU[k][1]["n_estimators"], len(feats) if MENU[k][2] == "all" else len(pruned)) for k in MENU}
        near = [k for k in MENU if score[k] >= best - 0.02]
        win = sorted(near, key=lambda k: (simp[k], -score[k]))[0]
        out.append("  mean recovery: " + ", ".join(f"{k} {v:.1%}" for k, v in score.items()) + f"  -> WINNER {win}")
        plan[h] = {"item": win, "kind": MENU[win][0], "settings": MENU[win][1],
                   "features": feats if MENU[win][2] == "all" else pruned, "recovery": score}
    # final models: winner per horizon, all of 2018-2023, 5 seeds
    for h, p in plan.items():
        G = A[A.target == h]
        X = G[p["features"]].to_numpy(np.float32)
        clips = []
        for sd_ in SEEDS_FINAL:
            m, cb = fit(p["kind"], p["settings"], X, G.y.to_numpy(float), G.rv_local.to_numpy(float), sd_)
            m.save_model(HERE / f"rebuild_model_{h}_s{sd_}.json"); clips.append(cb)
        p["clip"] = clips
        p["seeds"] = list(SEEDS_FINAL)
    (HERE / "rebuild_plan.json").write_text(json.dumps(plan, indent=1))
    out.append("\nfinal models saved: rebuild_model_<h>_s<seed>.json; plan: rebuild_plan.json")
    print("\n".join(out)); (HERE / "rebuild_select.log").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
