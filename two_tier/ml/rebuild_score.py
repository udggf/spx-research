"""PREREG_2026-11-19_direction-rebuild-2024-25.md - Stage 2 scorer (frozen at Stage 1).

  --dry                       code check on 2023-H2 (in-sample): prints shapes, missing-value shares and call counts
                              only, never a return or an IC.
  --open-lock-owner-approved  the one shot: 2024-01-02 .. 2025-10-31 (the locked file's last session). Run ONLY after
                              the owner has written "open the lock". Writes rebuild_score.log.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from xgboost import XGBClassifier, XGBRegressor

sys.path.insert(0, str(Path(__file__).parent))
from rebuild_build import META, build  # noqa: E402

HERE = Path(__file__).parent
BAR = 2.24          # two-sided 5%, Bonferroni M = 2
MES_BP, SPY_BP, MES_USD = 2.0, 0.5, 3.74


def cluster_t(u, cl):
    u = np.asarray(u, float); mu = u.mean()
    g = pd.Series(u - mu).groupby(np.asarray(cl)).sum().to_numpy()
    se = np.sqrt((g ** 2).sum()) / len(u)
    return mu / se if se > 0 else np.nan


def ic_t(p, y, cl):
    zx = pd.Series(p).rank().to_numpy(); zy = pd.Series(y).rank().to_numpy()
    zx = (zx - zx.mean()) / zx.std(); zy = (zy - zy.mean()) / zy.std()
    return spearmanr(p, y).statistic, cluster_t(zx * zy, cl)


def predict(plan_h, h, X):
    ps = []
    for s in plan_h["seeds"]:
        m = XGBRegressor() if plan_h["kind"] == "reg" else XGBClassifier()
        m.load_model(HERE / f"rebuild_model_{h}_s{s}.json")
        ps.append(m.predict(X) if plan_h["kind"] == "reg" else m.predict_proba(X)[:, 1] - 0.5)
    return np.mean(ps, axis=0)


def confident(G, test_mask):
    """Causal: per test day, threshold = 80th pct of abs(p) over the previous 60 sessions' rows."""
    days = sorted(G.d.unique()); pos = {d: i for i, d in enumerate(days)}
    di = G.d.map(pos).to_numpy(); ap = G.p.abs().to_numpy()
    take = np.zeros(len(G), bool)
    for d in sorted(G.d[test_mask].unique()):
        i = pos[d]
        prev = (di >= i - 60) & (di < i)
        if prev.sum() == 0:
            continue
        thr = np.quantile(ap[prev], 0.8)
        cur = di == i
        take[cur] = ap[cur] >= thr
    return take & test_mask


def main():
    dry = "--dry" in sys.argv
    real = "--open-lock-owner-approved" in sys.argv
    if dry == real:
        sys.exit("use exactly one of --dry or --open-lock-owner-approved")
    plan = json.loads((HERE / "rebuild_plan.json").read_text())
    feats_all = (HERE / "rebuild_features.txt").read_text().split()
    if real:
        A = build("2023-09-01", "2025-10-31", "2023-04-01"); t0, t1 = "2024-01-01", "2025-10-31"
    else:
        A = build("2023-03-01", "2023-12-31", "2022-10-01"); t0, t1 = "2023-07-01", "2023-12-31"
    assert [c for c in A.columns if c not in META] == feats_all, "feature list changed"
    Tr = pd.read_parquet(HERE / "rebuild_2018_2023.parquet", columns=feats_all + ["target"])
    out = [f"mode {'REAL one-shot' if real else 'DRY (no outcomes printed)'}; test {t0}..{t1}; rows {len(A)}"]
    for h, ph in plan.items():
        G = A[A.target == h].copy().reset_index(drop=True)
        G["p"] = predict(ph, h, G[ph["features"]].to_numpy(np.float32))
        te = ((G.d >= t0) & (G.d <= t1)).to_numpy()
        warm_days = G.d[~te & (G.d < t0)].nunique()
        nan_tr = Tr[Tr.target == h][ph["features"]].isna().mean()
        nan_te = G.loc[te, ph["features"]].isna().mean()
        jump = (nan_te - nan_tr)[lambda s: s.abs() > 0.10]
        take = confident(G, te)
        out.append(f"\n=== {h} ({ph['item']}, {len(ph['features'])} features): test rows {te.sum()}, sessions "
                   f"{G.d[te].nunique()}, warm-up sessions {warm_days}; confident calls {take.sum()} "
                   f"(long {(take & (G.p > 0)).sum()}, short {(take & (G.p < 0)).sum()})")
        out.append(f"  missing-value share moved >10 pts vs training: {jump.round(3).to_dict() or 'none'}")
        if not real:
            continue
        T = G[te]
        ic, t_ic = ic_t(T.p.to_numpy(), T.y.to_numpy(), T.d.to_numpy())
        icy = {yr: spearmanr(g.p, g.y).statistic for yr, g in T.groupby(T.d.str[:4])}
        L1 = ic > 0 and t_ic >= BAR and all(v > 0 for v in icy.values())
        C = G[take].copy()
        C["gross"] = np.sign(C.p) * C.y; C["net_mes"] = C.gross - MES_BP; C["net_spy"] = C.gross - SPY_BP
        t_net = cluster_t(C.net_mes, C.d)
        ny = C.groupby(C.d.str[:4]).net_mes.mean().to_dict()
        along = C.y.mean()
        L2 = C.net_mes.mean() > 0 and t_net >= BAR and all(v > 0 for v in ny.values()) and C.gross.mean() > along
        usd_mes = (C.gross / 1e4 * C.spy_px * 50 - MES_USD)
        usd_spy = 2000 * C.net_spy / 1e4
        out += [f"  L1 IC {ic:+.4f} (day-clustered t {t_ic:+.2f}); by year " + ", ".join(f"{k} {v:+.4f}" for k, v in icy.items())
                + f" -> {'PASS' if L1 else 'FAIL'}",
                f"  L2 confident calls n {len(C)}: gross {C.gross.mean():+.2f} bp, net MES {C.net_mes.mean():+.2f} bp "
                f"(t {t_net:+.2f}), by year " + ", ".join(f"{k} {v:+.2f}" for k, v in ny.items())
                + f"; always-long on same rows {along:+.2f} bp -> {'PASS' if L2 else 'FAIL'}",
                f"  beside: net SPY shares {C.net_spy.mean():+.2f} bp; long {C.gross[C.p > 0].mean():+.2f} bp "
                f"(n {(C.p > 0).sum()}), short {C.gross[C.p < 0].mean():+.2f} bp (n {(C.p < 0).sum()}); "
                f"1 MES ${usd_mes.mean():+.2f}/trade, total ${usd_mes.sum():+.0f}; USD 2,000 SPY ${usd_spy.mean():+.3f}/trade, "
                f"total ${usd_spy.sum():+.1f}"]
    print("\n".join(out))
    (HERE / ("rebuild_score.log" if real else "rebuild_score_dry.log")).write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
