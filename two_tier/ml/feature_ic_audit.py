"""Descriptive feature-level IC & collinearity audit on pure SPY/TA/macro features (2018-2023 only; 2024+ locked).

Excludes sparse 0DTE/option-smile `extra` columns (sm_*, gx_*, fl_*, vi_*, ev_*, x_* from extra_2018_2023).
For each horizon (15m, 60m, D1):
  1. Computes pooled Spearman IC and clustered t-stat separately on Discovery (2018-2021) and Validation (2022-2023).
  2. Computes pairwise collinearity on Discovery (2018-2021) ONLY, greedily pruning any feature with |corr| >= 0.70
     to a higher-|IC_disc| feature, yielding a minimal orthogonal shortlist (top 10 per horizon) selected strictly
     on Discovery, then displays their unseen 2022-2023 Validation IC beside them.
Diagnostic only (not a pass/fail strategy test).
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
DATA_PATH = HERE / "ens_dir_2018_2023.parquet"
OUT_LOG = HERE / "feature_ic_audit.log"

# Exclude 0DTE/option-smile `extra` prefixes so only dense SPY/TA/context/cross-asset/VIX features remain
EXTRA_PREFIXES = ("fl_", "gx_", "sm_", "vi_", "ev_", "sq_", "ex_", "x_")


def pooled_spearman(x: np.ndarray, y: np.ndarray) -> float:
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 30:
        return np.nan
    rx = pd.Series(x[m]).rank().to_numpy(dtype=float, copy=True)
    ry = pd.Series(y[m]).rank().to_numpy(dtype=float, copy=True)
    rx = rx - rx.mean()
    ry = ry - ry.mean()
    den = math.sqrt(float(np.sum(rx ** 2) * np.sum(ry ** 2)))
    return float(np.sum(rx * ry) / den) if den > 0 else np.nan


def clustered_ic_t(x: np.ndarray, y: np.ndarray, clusters: np.ndarray) -> tuple[float, float]:
    """Pooled Spearman IC and cluster-robust t-stat (via rank-standardized z_x * z_y clustered by day/month)."""
    m = np.isfinite(x) & np.isfinite(y)
    n = int(m.sum())
    if n < 30:
        return np.nan, np.nan
    rx = pd.Series(x[m]).rank().to_numpy(dtype=float, copy=True)
    ry = pd.Series(y[m]).rank().to_numpy(dtype=float, copy=True)
    sx, sy = rx.std(ddof=0), ry.std(ddof=0)
    if sx == 0 or sy == 0:
        return np.nan, np.nan
    zx = (rx - rx.mean()) / sx
    zy = (ry - ry.mean()) / sy
    prod = zx * zy
    ic = float(prod.mean())
    e = prod - ic
    _, inv = np.unique(clusters[m], return_inverse=True)
    G = int(inv.max()) + 1
    if G < 2:
        return ic, np.nan
    sums = np.bincount(inv, weights=e, minlength=G)
    se = math.sqrt(float(np.sum(sums ** 2)) * (G / (G - 1.0)) / (n ** 2))
    return ic, (ic / se if se > 0 else np.nan)


def main() -> None:
    A = pd.read_parquet(DATA_PATH)
    assert A["night"].max() < "2024-01-01", "Locked 2024+ leaked!"

    meta = {"night", "T", "target", "y", "y_volscale", "yr"}
    all_f = [c for c in A.columns if c not in meta]
    pure_f = [c for c in all_f if not c.startswith(EXTRA_PREFIXES)]

    lines = [
        f"Feature-Level IC & Collinearity Audit (2018-2023 only; {len(pure_f)} pure SPY/TA/context/ETF/VIX features, {len(all_f)-len(pure_f)} 0DTE/extra cols excluded).",
        "Selection & collinearity pruning (|corr| >= 0.70) done STRICTLY on Discovery (2018-2021); Validation (2022-2023) shown beside.",
        "",
    ]

    for target in ("15m", "60m", "D1"):
        G = A[A["target"] == target].reset_index(drop=True)
        daily = (target == "D1")
        D = G[G["yr"] <= 2021]
        V = G[G["yr"] >= 2022]
        cl_d = D["night"].str[:7].to_numpy() if daily else D["night"].to_numpy()
        cl_v = V["night"].str[:7].to_numpy() if daily else V["night"].to_numpy()
        yd = D["y"].to_numpy(float)
        yv = V["y"].to_numpy(float)

        rows = []
        for c in pure_f:
            xd = D[c].to_numpy(float)
            if np.isfinite(xd).mean() < 0.80:
                continue
            ic_d, t_d = clustered_ic_t(xd, yd, cl_d)
            if not np.isfinite(ic_d):
                continue
            ic_v, t_v = clustered_ic_t(V[c].to_numpy(float), yv, cl_v)
            rows.append(dict(feat=c, ic_d=ic_d, t_d=t_d, abs_d=abs(ic_d), ic_v=ic_v, t_v=t_v,
                             same_sign=bool(np.isfinite(ic_v) and ic_d * ic_v > 0)))
        R = pd.DataFrame(rows).sort_values("abs_d", ascending=False).reset_index(drop=True)

        # Collinearity summary + greedy orthogonal pruning on Discovery ONLY (|corr| >= 0.70)
        # Precompute ranks on top 80 Discovery features for fast exact Spearman correlation matrix
        top_cand = R.head(100)["feat"].tolist()
        X_rk = D[top_cand].rank().fillna(D[top_cand].rank().median()).to_numpy(dtype=float)
        X_rk -= X_rk.mean(axis=0, keepdims=True)
        norms = np.linalg.norm(X_rk, axis=0, keepdims=True)
        norms = np.where(norms > 0, norms, 1.0)
        Cmat = (X_rk.T @ X_rk) / (norms.T @ norms)

        # Count high-collinearity pairs among top 100
        tri = np.abs(Cmat[np.triu_indices(len(top_cand), k=1)])
        n_pairs_70 = int((tri >= 0.70).sum())
        n_pairs_90 = int((tri >= 0.90).sum())

        kept_idx: list[int] = []
        dropped_by: dict[str, str] = {}
        for i, fname in enumerate(top_cand):
            hit = None
            for k in kept_idx:
                if abs(Cmat[i, k]) >= 0.70:
                    hit = top_cand[k]
                    break
            if hit is None:
                kept_idx.append(i)
            else:
                dropped_by[fname] = hit
            if len(kept_idx) >= 12:
                break

        orth_feats = [top_cand[i] for i in kept_idx]
        orth = R[R["feat"].isin(orth_feats)].copy()
        n_same_top12 = int(orth["same_sign"].sum())
        n_strong_both = int(((R["abs_d"] >= 0.03) & (R["same_sign"]) & (R["ic_v"].abs() >= 0.03)).sum())

        lines += [
            f"================ {target} (dense pure features tested={len(R)}, |corr|>=0.70 pairs in top100={n_pairs_70}, >=0.90={n_pairs_90}) ================",
            f"  Features with |IC| >= 0.03 in BOTH 2018-21 AND 2022-23 (same sign): {n_strong_both} of {len(R)}",
            f"  Top 12 NON-COLLINEAR features (selected strictly on Discovery 2018-21, |corr| < 0.70; same sign in Val: {n_same_top12}/12):",
            f"  {'#':>2s}  {'feature':<24s}  {'IC_disc':>8s}  {'t_disc':>7s}  {'IC_val':>8s}  {'t_val':>7s}  {'hold?':>6s}",
        ]
        for rank_i, rw in enumerate(orth.itertuples(), start=1):
            hold = "YES" if (rw.same_sign and abs(rw.t_v) >= 1.5) else ("sign" if rw.same_sign else "FLIP")
            lines.append(
                f"  {rank_i:2d}  {rw.feat:<24s}  {rw.ic_d:+8.4f}  {rw.t_d:+7.2f}  {rw.ic_v:+8.4f}  {rw.t_v:+7.2f}  {hold:>6s}"
            )
        # Also show overall best features across ALL tested that held same sign & |t_v|>=1.5 (descriptive)
        both_ok = R[R["same_sign"] & (R["t_d"].abs() >= 2.0) & (R["t_v"].abs() >= 1.5)].head(8)
        if len(both_ok):
            lines.append("  Descriptive: all dense features with |t_disc|>=2.0 AND same-sign |t_val|>=1.5:")
            for rw in both_ok.itertuples():
                lines.append(f"      {rw.feat:<24s}  disc {rw.ic_d:+.4f} (t={rw.t_d:+.2f}) | val {rw.ic_v:+.4f} (t={rw.t_v:+.2f})")
        else:
            lines.append("  Descriptive: ZERO dense features had |t_disc|>=2.0 AND same-sign |t_val|>=1.5.")
        lines.append("")

    txt = "\n".join(lines)
    print(txt)
    OUT_LOG.write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
