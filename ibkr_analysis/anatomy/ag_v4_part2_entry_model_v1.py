"""v4 Part 2: Small Entry-Timing Model (L2 Logistic + Shallow depth-2 GBDT) with Hard 0.60 OOS AUC Gate.

Pre-registered in PREREG_2026-11-30_v4_part2_entry_model_v1.md (2026-11-30 22:46 AEST).
Zero reuse of the 37 spent v3 TEST days (>= 2025-10-13).
Local execution only; aggregate totals printed, zero individual trade rows output.
"""
from __future__ import annotations

import glob
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
os.chdir(AN)
sys.path.insert(0, AN)

import ag_v4_part1_market_poolD_v1 as P1  # noqa: E402
import claude_spy0dte_quotes_v1 as Q  # noqa: E402

# Load NumpyGBDT, auc_score, ap_score from ag_m13_gbdt_exit_v1.py & ag_midline_test_v1.py
G = {"np": np, "math": math, "pd": pd}
_src1 = open(os.path.join(AN, "ag_m13_gbdt_exit_v1.py"), encoding="utf8").read()
exec("class NumpyGBDT:" + _src1.split("class NumpyGBDT:")[1].split("def main():")[0], G)
_src2 = open(os.path.join(AN, "ag_midline_test_v1.py"), encoding="utf8").read()
exec(_src2.split("def norm_cdf")[1].split("def eval_part1_rule")[0].replace("(z):", "def norm_cdf(z):", 1), G)
_src3 = open(os.path.join(AN, "ag_htf_stretch_test_v1.py"), encoding="utf8").read()
exec("def build_forming_htf_bb" + _src3.split("def build_forming_htf_bb")[1].split("def main():")[0], G)

NumpyGBDT = G["NumpyGBDT"]
FastMarketSimulator, build_tf_midline_table = G["FastMarketSimulator"], G["build_tf_midline_table"]
build_forming_htf_bb = G["build_forming_htf_bb"]


def auc_score(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Exact ROC-AUC (Mann-Whitney U with average rank for ties)."""
    y = np.asarray(y_true, dtype=np.float64) > 0.5
    s = np.asarray(y_score, dtype=np.float64)
    n1 = int(y.sum())
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    order = np.argsort(s, kind="mergesort")
    s_sorted = s[order]
    ranks = np.empty(len(s), dtype=np.float64)
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s_sorted[j + 1] == s_sorted[i]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        ranks[order[i:j + 1]] = avg_r
        i = j + 1
    return float((ranks[y].sum() - n1 * (n1 + 1.0) / 2.0) / (n1 * n0))


def ap_score(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Exact Average Precision (area under precision-recall step curve)."""
    y = (np.asarray(y_true, dtype=np.float64) > 0.5).astype(np.float64)
    s = np.asarray(y_score, dtype=np.float64)
    n1 = float(y.sum())
    if n1 <= 0:
        return 0.0
    order = np.argsort(-s, kind="mergesort")
    y_s = y[order]
    tp = np.cumsum(y_s)
    prec = tp / np.arange(1.0, len(y_s) + 1.0)
    return float((prec * y_s).sum() / n1)


class L2Logistic:
    """Balanced L2-regularized Logistic Regression via Newton-IRLS (pure NumPy)."""
    def __init__(self, c_reg: float = 0.1, max_iter: int = 25):
        self.c_reg = c_reg
        self.max_iter = max_iter
        self.mu = None
        self.sd = None
        self.w = None
        self.b = 0.0

    def fit(self, X: np.ndarray, y: np.ndarray, sw: np.ndarray | None = None):
        self.mu = X.mean(axis=0)
        self.sd = X.std(axis=0) + 1e-6
        Z = np.clip((X - self.mu) / self.sd, -6.0, 6.0)
        n, p = Z.shape
        Zb = np.c_[np.ones(n), Z]
        if sw is None:
            p1 = max(float(y.mean()), 1e-4)
            sw = np.where(y == 1, 0.5 / p1, 0.5 / max(1.0 - p1, 1e-4))
        sw = sw / sw.mean()
        lam = 1.0 / max(self.c_reg, 1e-4)
        theta = np.zeros(p + 1, dtype=np.float64)
        pen = np.diag(np.r_[0.0, np.full(p, lam)])
        for _ in range(self.max_iter):
            z = np.clip(Zb @ theta, -15.0, 15.0)
            pr = 1.0 / (1.0 + np.exp(-z))
            grad = Zb.T @ (sw * (pr - y)) + pen @ theta
            w_irls = sw * np.maximum(pr * (1.0 - pr), 1e-4)
            H = (Zb.T * w_irls) @ Zb + pen + 1e-6 * np.eye(p + 1)
            step = np.linalg.solve(H, grad)
            theta -= step
            if float(np.max(np.abs(step))) < 1e-5:
                break
        self.b = float(theta[0])
        self.w = theta[1:]
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        Z = np.clip((X - self.mu) / self.sd, -6.0, 6.0)
        z = np.clip(self.b + Z @ self.w, -15.0, 15.0)
        return 1.0 / (1.0 + np.exp(-z))


def rank01(a: np.ndarray) -> np.ndarray:
    if len(a) <= 1:
        return np.full_like(a, 0.5, dtype=np.float64)
    order = np.argsort(a)
    r = np.empty(len(a), dtype=np.float64)
    r[order] = np.linspace(0.0, 1.0, len(a))
    return r


class FeatureExtractor24:
    """Strictly causal 24-feature extractor using closed bars <= t - 1."""
    def __init__(self, spy: pd.DataFrame, sim: FastMarketSimulator):
        self.sim = sim
        self.htf_fn = build_forming_htf_bb(spy)
        self.tf5 = build_tf_midline_table(spy, 5)
        self.tk5 = np.array([sim.di[d] for d in self.tf5["date"]], np.int32) * 1000 + self.tf5["end_m"]

        days = sim.days
        self.rng20_d = {}
        for i, d in enumerate(days):
            if i >= 20:
                self.rng20_d[d] = float(np.mean([sim.by[days[j]][2].max() - sim.by[days[j]][3].min() for j in range(i - 20, i)]))
            else:
                self.rng20_d[d] = 4.0

        self.day_cache = {}
        self.feat_memo = {}

    def _prep_day(self, d: str):
        if d in self.day_cache:
            return self.day_cache[d]
        m, o, h, l, c, v = self.sim.by[d]
        tp = (h + l + c) / 3.0
        vw = np.cumsum(tp * v) / np.maximum(np.cumsum(v), 1.0)
        hod = np.maximum.accumulate(h)
        lod = np.minimum.accumulate(l)
        s_c = pd.Series(c)
        s_v = pd.Series(v)
        prev_c = s_c.shift(1).fillna(s_c)
        tr1 = np.maximum(h - l, np.maximum(np.abs(h - prev_c.values), np.abs(l - prev_c.values)))
        atr1 = pd.Series(tr1).rolling(20, min_periods=5).mean().bfill().clip(lower=0.03).to_numpy()
        med_v = s_v.rolling(20, min_periods=5).median().bfill().clip(lower=1.0).to_numpy()
        ma20 = s_c.rolling(20, min_periods=5).mean().bfill().to_numpy()
        sd20 = s_c.rolling(20, min_periods=5).std().bfill().clip(lower=0.02).to_numpy()
        bb1 = np.clip((c - ma20) / (2.0 * sd20), -1.5, 1.5)
        self.day_cache[d] = (m, o, h, l, c, v, vw, hod, lod, atr1, med_v, ma20, bb1)
        return self.day_cache[d]

    def get(self, d: str, t: int) -> np.ndarray:
        key = (d, int(t))
        if key in self.feat_memo:
            return self.feat_memo[key]
        m, o, h, l, c, v, vw, hod, lod, atr1, med_v, ma20, bb1 = self._prep_day(d)
        m2i = self.sim.m2idx[d]
        k = m2i.get(int(t) - 1)
        if k is None:
            k = max(0, int(np.searchsorted(m, int(t) - 1, side="right")) - 1)

        a1 = float(atr1[k])
        px = float(c[k])
        r1 = (px - float(c[max(0, k - 1)])) / a1
        r3 = (px - float(c[max(0, k - 3)])) / a1
        r5 = (px - float(c[max(0, k - 5)])) / a1
        r15 = (px - float(c[max(0, k - 15)])) / a1
        r30 = (px - float(c[max(0, k - 30)])) / a1

        rng1 = max(float(h[k] - l[k]), 1e-4)
        body1 = float(c[k] - o[k]) / rng1
        wick1 = float((min(o[k], c[k]) - l[k]) - (h[k] - max(o[k], c[k]))) / rng1
        v_surge = float(np.clip(v[k] / med_v[k], 0.0, 6.0))

        day_rng = max(float(hod[k] - lod[k]), 0.05)
        pos_rng = float(np.clip((px - lod[k]) / day_rng, 0.0, 1.0))

        # 5m table lookup strictly <= t-1 (end_m <= t)
        di_ = self.sim.di[d]
        q5 = di_ * 1000 + int(t)
        j5 = int(np.searchsorted(self.tk5, q5, side="right")) - 1
        if j5 >= 25:
            atr5 = max(float(self.tf5["atr20"][j5]), 0.08)
            bb5 = float(np.clip(self.tf5["bb_pos"][j5] if "bb_pos" in self.tf5 else 0.0, -1.5, 1.5))
            w20 = self.tf5["windows"][30]
            mid_bal = float(w20["n_hold"][j5] - w20["n_rej"][j5]) / 10.0
            d_bb3_5 = float(self.tf5["d_bb3"][j5])
        else:
            atr5, bb5, mid_bal, d_bb3_5 = max(a1 * 2.2, 0.08), 0.0, 0.0, 0.0

        dist_vw = float(np.clip((px - vw[k]) / atr5, -6.0, 6.0))
        rel_drng = float(np.clip(day_rng / max(self.rng20_d.get(d, 4.0), 0.5), 0.0, 3.0))
        is_10_11 = 1.0 if 600 <= t < 660 else 0.0
        ang = 2.0 * math.pi * (t - 570.0) / 390.0
        sin_m, cos_m = math.sin(ang), math.cos(ang)

        k45 = max(0, k - 45)
        box45 = float(np.clip((h[k45:k + 1].max() - l[k45:k + 1].min()) / atr5, 0.2, 10.0))
        k30 = max(0, k - 30)
        mid_slope30 = float(np.clip((ma20[k] - ma20[k30]) / atr5, -5.0, 5.0))

        # Forming 1h / 4h / D body-to-range + D/4h outside-band stretch from htf_fn
        htf_vec = self.htf_fn(d, int(t))  # 8 dims: [d_bb, h4_bb, d_body, h4_body, d_uwick, d_lwick, str_flag, ...]
        d_bb = float(htf_vec[0]) if len(htf_vec) > 0 else 0.0
        h4_bb = float(htf_vec[1]) if len(htf_vec) > 1 else 0.0
        d_body = float(htf_vec[2]) if len(htf_vec) > 2 else 0.0
        h4_body = float(htf_vec[3]) if len(htf_vec) > 3 else 0.0
        str_flag = float(htf_vec[6]) if len(htf_vec) > 6 else 0.0

        # Forming 1h body/range
        k60 = max(0, k - ((int(t) - 1 - 570) % 60))
        h1_rng = max(float(h[k60:k + 1].max() - l[k60:k + 1].min()), 0.05)
        h1_body = float(px - o[k60]) / h1_rng

        vec = np.array([
            np.clip(r1, -6, 6), np.clip(r3, -6, 6), np.clip(r5, -6, 6), np.clip(r15, -6, 6), np.clip(r30, -6, 6),
            body1, wick1, v_surge,
            pos_rng, dist_vw, rel_drng, is_10_11, sin_m, cos_m,
            float(bb1[k]), bb5, mid_bal, d_bb3_5, box45, mid_slope30,
            h1_body, h4_body, d_body, str_flag + 0.25 * (d_bb + h4_bb),
        ], dtype=np.float64)
        vec = np.nan_to_num(vec, nan=0.0, posinf=6.0, neginf=-6.0)
        self.feat_memo[key] = vec
        return vec


def build_datasets(spy: pd.DataFrame, sim: FastMarketSimulator) -> tuple[pd.DataFrame, pd.DataFrame]:
    # 1. Pre-cutoff Real US-hours trades (< 2025-10-13 ONLY — zero touch of 37 v3 days!)
    P = pd.read_csv(os.path.join(AN, "owner_real_trades_decompose_v2.csv"))
    U = P[(P.zone == "US hours") & (P.m >= 575) & (P.date < "2025-10-13") & P.date.isin(sim.by)].copy()
    U["exm"] = U["exm"].clip(upper=960)
    E = U.groupby(["date", "m"], as_index=False).agg(exm=("exm", "max"), dr=("dr", "first"))
    E["m"] = E["m"].astype(int)
    E["exm"] = E["exm"].astype(int)

    ud = sorted(E["date"].unique())
    n_tr_d = int(round(0.70 * len(ud)))  # 59 train days, 25 held-out pre-cutoff real days!
    tr_days = set(ud[:n_tr_d])

    real_rows = []
    for d, grp in E.groupby("date"):
        ents = grp["m"].values
        exms = grp["exm"].values
        drs = grp["dr"].values
        for m_e, dr_e in zip(ents, drs):
            real_rows.append((d, int(m_e), 1, 1 if dr_e > 0 else -1, d in tr_days))

        # Pre-entry waits (k=5..30) + in-session 5m flat grid between first and last activity
        cand_w = set()
        for m_e in ents:
            for k in range(5, 31, 5):
                if m_e - k >= 575:
                    cand_w.add(int(m_e - k))
        lo_m, hi_m = int(ents.min()), int(exms.max())
        for m_g in range(((lo_m // 5) * 5), min(hi_m, 945) + 1, 5):
            if m_g >= 575:
                cand_w.add(int(m_g))
        for mw in sorted(cand_w):
            in_hold = any(a <= mw < b for a, b in zip(ents, exms))
            near_ent = int(np.min(np.abs(ents - mw))) < 4
            if not in_hold and not near_ent:
                real_rows.append((d, mw, 0, 0, d in tr_days))

    df_real = pd.DataFrame(real_rows, columns=["date", "t", "y_enter", "side", "is_train"])

    # 2. Playback dataset (47 clean charts)
    pb_k = json.load(open(os.path.join(AN, "..", "paper_bots", "playback_key_LOCAL_ONLY.json"), encoding="utf8"))
    pb_charts = []
    for f in sorted(glob.glob(os.path.join(AN, "playback_db_LOCAL_ONLY", "data", "users", "me", "p*.json"))):
        r = json.load(open(f, encoding="utf8"))
        r = r.get("data", r)
        if r.get("excluded") or r["mid"] == "p008" or r.get("watched", 0) < 15:
            continue
        d = pb_k[r["mid"]]["date"]
        if d not in sim.by:
            continue
        trs = [x for x in r.get("trades", []) if not x.get("excluded") and not x.get("practice") and x["exit_m"] != x["m"] and int(x["m"]) < 945]
        sort_ts = str(r.get("saved_at", r.get("updated_at", r["mid"])))
        pb_charts.append((sort_ts, r["mid"], d, int(r["t0"]), int(r["t0"]) + int(r["watched"]), trs))

    pb_charts.sort(key=lambda x: (x[0], x[1]))
    n_pb_tr = int(round(0.70 * len(pb_charts)))
    pb_rows = []
    for idx_c, (_, mid, d, t0, t_end, trs) in enumerate(pb_charts):
        is_tr = (idx_c < n_pb_tr)
        ents = [int(x["m"]) for x in trs]
        exms = [int(x["exit_m"]) for x in trs]
        for x in trs:
            pb_rows.append((d, int(x["m"]), 1, 1 if x["side"] > 0 else -1, is_tr, mid))
        for mw in range(max(t0 + 2, 575), min(t_end, 944) + 1, 3):
            in_hold = any(a <= mw < b for a, b in zip(ents, exms))
            near_ent = (len(ents) > 0 and min(abs(e - mw) for e in ents) < 3)
            if not in_hold and not near_ent:
                pb_rows.append((d, int(mw), 0, 0, is_tr, mid))

    df_pb = pd.DataFrame(pb_rows, columns=["date", "t", "y_enter", "side", "is_train", "mid"])
    return df_real, df_pb


def make_gbdt(seed: int = 42):
    return NumpyGBDT(task="cls", n_trees=50, max_depth=2, lr=0.05, lam=20.0, min_child_weight=8.0, colsample=0.7, subsample=0.8, n_bins=32, seed=seed)


def main() -> None:
    t0 = time.time()
    spy = pd.read_parquet(os.path.join(AN, "ag_colab_chart_encoder_v1", "upload_to_colab", "spy_1m_clean_2016_2026.parquet"))
    pool_D, _ = P1.build_pools(spy)
    sim = FastMarketSimulator(spy)
    fx = FeatureExtractor24(spy, sim)

    df_real, df_pb = build_datasets(spy, sim)
    X_real = np.array([fx.get(d, t) for d, t in zip(df_real.date, df_real.t)], dtype=np.float64)
    X_pb = np.array([fx.get(d, t) for d, t in zip(df_pb.date, df_pb.t)], dtype=np.float64)

    tr_r = df_real["is_train"].values
    va_r = ~tr_r
    tr_p = df_pb["is_train"].values
    va_p = ~tr_p

    yr_tr, yr_va = df_real["y_enter"].values[tr_r].astype(float), df_real["y_enter"].values[va_r].astype(float)
    yp_tr, yp_va = df_pb["y_enter"].values[tr_p].astype(float), df_pb["y_enter"].values[va_p].astype(float)
    yp_all = df_pb["y_enter"].values.astype(float)

    print(f"REAL (<2025-10-13): TR n={tr_r.sum()} (enter={int(yr_tr.sum())}, {df_real[tr_r].date.nunique()}d) | VAL n={va_r.sum()} (enter={int(yr_va.sum())}, {df_real[va_r].date.nunique()}d)", flush=True)
    print(f"PLAYBACK (47 chrts): TR n={tr_p.sum()} (enter={int(yp_tr.sum())}, {df_pb[tr_p].mid.nunique()}c) | VAL n={va_p.sum()} (enter={int(yp_va.sum())}, {df_pb[va_p].mid.nunique()}c)", flush=True)

    # Fit E1 (Logit), E2 (GBDT), E3 (Blend), E4 (Joint GBDT)
    m_e1 = L2Logistic(c_reg=0.1).fit(X_real[tr_r], yr_tr)
    p1 = yr_tr.mean()
    sw_r = np.where(yr_tr == 1, 0.5 / p1, 0.5 / (1.0 - p1))
    m_e2 = make_gbdt(42)
    m_e2.fit(X_real[tr_r], yr_tr, sw_r)

    X_j = np.vstack([X_real[tr_r], X_pb[tr_p]])
    y_j = np.r_[yr_tr, yp_tr]
    pj = y_j.mean()
    sw_j = np.where(y_j == 1, 0.5 / pj, 0.5 / (1.0 - pj)) * np.r_[np.ones(len(yr_tr)), np.full(len(yp_tr), 0.5)]
    m_e4 = make_gbdt(44)
    m_e4.fit(X_j, y_j, sw_j)

    def _score_pair(p_va_r, p_va_p, p_all_p):
        ch_r = float(yr_va.mean())
        ch_p = float(yp_va.mean())
        return dict(
            real_val_auc=round(float(auc_score(yr_va, p_va_r)), 4),
            real_val_ap_x=round(float(ap_score(yr_va, p_va_r) / max(ch_r, 1e-4)), 2),
            pb_val_auc=round(float(auc_score(yp_va, p_va_p)), 4),
            pb_val_ap_x=round(float(ap_score(yp_va, p_va_p) / max(ch_p, 1e-4)), 2),
            pb_all_auc=round(float(auc_score(yp_all, p_all_p)), 4),
        )

    p1_r, p1_pv, p1_pa = m_e1.predict(X_real[va_r]), m_e1.predict(X_pb[va_p]), m_e1.predict(X_pb)
    p2_r, p2_pv, p2_pa = m_e2.predict(X_real[va_r]), m_e2.predict(X_pb[va_p]), m_e2.predict(X_pb)
    p3_r = 0.5 * (rank01(p1_r) + rank01(p2_r))
    p3_pv = 0.5 * (rank01(p1_pv) + rank01(p2_pv))
    p3_pa = 0.5 * (rank01(p1_pa) + rank01(p2_pa))
    p4_r, p4_pv, p4_pa = m_e4.predict(X_real[va_r]), m_e4.predict(X_pb[va_p]), m_e4.predict(X_pb)

    model_scores = {
        "E1_Logit_RealTr": _score_pair(p1_r, p1_pv, p1_pa),
        "E2_GBDT_RealTr":  _score_pair(p2_r, p2_pv, p2_pa),
        "E3_Blend_RealTr": _score_pair(p3_r, p3_pv, p3_pa),
        "E4_GBDT_JointTr": _score_pair(p4_r, p4_pv, p4_pa),
    }

    # E5: Dedicated Call-Timing inside 10:00-11:00 NY (feature 11 is is_10_11 == 1)
    m10_r = (df_real["t"].values >= 600) & (df_real["t"].values < 660) & (df_real["side"].values >= 0)
    m10_p = (df_pb["t"].values >= 600) & (df_pb["t"].values < 660) & (df_pb["side"].values >= 0)
    tr5 = tr_r & m10_r
    va5 = va_r & m10_r
    y5_tr, y5_va = (df_real["side"].values[tr5] == 1).astype(float), (df_real["side"].values[va5] == 1).astype(float)
    lg5 = L2Logistic(0.1).fit(X_real[tr5], y5_tr)
    gb5 = make_gbdt(45)
    gb5.fit(X_real[tr5], y5_tr, np.where(y5_tr == 1, 0.5 / max(y5_tr.mean(), 1e-4), 0.5 / max(1 - y5_tr.mean(), 1e-4)))
    p5_r = 0.5 * (rank01(lg5.predict(X_real[va5])) + rank01(gb5.predict(X_real[va5])))
    p5_pa = 0.5 * (rank01(lg5.predict(X_pb[m10_p])) + rank01(gb5.predict(X_pb[m10_p])))
    model_scores["E5_CallGate_10_11"] = dict(
        real_val_n=int(va5.sum()), real_val_pos=int(y5_va.sum()),
        real_val_auc=round(float(auc_score(y5_va, p5_r)), 4),
        real_val_ap_x=round(float(ap_score(y5_va, p5_r) / max(float(y5_va.mean()), 1e-4)), 2),
        pb_all_auc=round(float(auc_score((df_pb["side"].values[m10_p] == 1).astype(float), p5_pa)), 4) if m10_p.sum() > 5 else float("nan"),
    )

    # E6: Dedicated Put-Timing inside pos_in_day_range < 1/3 (feature 8 is pos_rng < 1/3)
    mb_r = (X_real[:, 8] < (1.0 / 3.0)) & (df_real["side"].values <= 0)
    mb_p = (X_pb[:, 8] < (1.0 / 3.0)) & (df_pb["side"].values <= 0)
    tr6 = tr_r & mb_r
    va6 = va_r & mb_r
    y6_tr, y6_va = (df_real["side"].values[tr6] == -1).astype(float), (df_real["side"].values[va6] == -1).astype(float)
    lg6 = L2Logistic(0.1).fit(X_real[tr6], y6_tr)
    gb6 = make_gbdt(46)
    gb6.fit(X_real[tr6], y6_tr, np.where(y6_tr == 1, 0.5 / max(y6_tr.mean(), 1e-4), 0.5 / max(1 - y6_tr.mean(), 1e-4)))
    p6_r = 0.5 * (rank01(lg6.predict(X_real[va6])) + rank01(gb6.predict(X_real[va6])))
    p6_pa = 0.5 * (rank01(lg6.predict(X_pb[mb_p])) + rank01(gb6.predict(X_pb[mb_p])))
    model_scores["E6_PutGate_Bot3rd"] = dict(
        real_val_n=int(va6.sum()), real_val_pos=int(y6_va.sum()),
        real_val_auc=round(float(auc_score(y6_va, p6_r)), 4),
        real_val_ap_x=round(float(ap_score(y6_va, p6_r) / max(float(y6_va.mean()), 1e-4)), 2),
        pb_all_auc=round(float(auc_score((df_pb["side"].values[mb_p] == -1).astype(float), p6_pa)), 4) if mb_p.sum() > 5 else float("nan"),
    )

    # Also fit Side model on REAL_TR entries to report OOS Side AUC on REAL_VAL & PB
    ent_tr = tr_r & (df_real["y_enter"].values == 1)
    ent_va = va_r & (df_real["y_enter"].values == 1)
    ys_tr = (df_real["side"].values[ent_tr] == 1).astype(float)
    ys_va = (df_real["side"].values[ent_va] == 1).astype(float)
    s_lg = L2Logistic(0.1).fit(X_real[ent_tr], ys_tr)
    s_gb = make_gbdt(47)
    s_gb.fit(X_real[ent_tr], ys_tr, np.where(ys_tr == 1, 0.5 / ys_tr.mean(), 0.5 / (1.0 - ys_tr.mean())))
    ps_va = 0.5 * (s_lg.predict(X_real[ent_va]) + s_gb.predict(X_real[ent_va]))
    side_val_auc = round(float(auc_score(ys_va, ps_va)), 4)

    print("\n================ PART 2: OOS ENTRY-TIMING AUC GATE (6 PRE-REGISTERED LOOKS) ================", flush=True)
    for k_nm, sc in model_scores.items():
        print(f"  {k_nm:20s} -> {sc}", flush=True)
    print(f"  Side Model OOS AUC on REAL_VAL entries: {side_val_auc:.4f}", flush=True)

    best_nm = max(model_scores.keys(), key=lambda k: model_scores[k]["real_val_auc"])
    best_auc = model_scores[best_nm]["real_val_auc"]
    gate_pass = bool(best_auc >= 0.60)
    print(f"\n  Best REAL_VAL Timing Model: {best_nm} (AUC = {best_auc:.4f}) | 0.60 GATE PASS = {gate_pass}", flush=True)

    money_test = None
    extra_looks = 0
    if gate_pass:
        print(f"\n=== RUNNING CONDITIONAL ONE-SHOT POOL D MONEY TEST FOR {best_nm} ===", flush=True)
        p1_data = P1.precompute_day_features_and_exits(spy, sim, pool_D)
        q_cache = {d: Q.load_day(d) if d >= "2025-11-03" else None for d in pool_D}

        # Calibrate threshold strictly on REAL_TR (top 25% of valid candidate slots — ~2-3 trades/day, zero Pool D peek!)
        def _score_vec(X_mat: np.ndarray) -> np.ndarray:
            if best_nm == "E1_Logit_RealTr":
                return m_e1.predict(X_mat)
            if best_nm == "E2_GBDT_RealTr":
                return m_e2.predict(X_mat)
            if best_nm == "E3_Blend_RealTr":
                return 0.5 * (m_e1.predict(X_mat) + m_e2.predict(X_mat))
            if best_nm == "E4_GBDT_JointTr":
                return m_e4.predict(X_mat)
            if best_nm == "E5_CallGate_10_11":
                return 0.5 * (lg5.predict(X_mat) + gb5.predict(X_mat))
            return 0.5 * (lg6.predict(X_mat) + gb6.predict(X_mat))

        if best_nm == "E5_CallGate_10_11":
            sc_tr = _score_vec(X_real[tr5])
            thr = float(np.quantile(sc_tr, 1.0 - float(y5_tr.mean())))
        elif best_nm == "E6_PutGate_Bot3rd":
            sc_tr = _score_vec(X_real[tr6])
            thr = float(np.quantile(sc_tr, 1.0 - float(y6_tr.mean())))
        else:
            sc_tr = _score_vec(X_real[tr_r])
            thr = float(np.quantile(sc_tr, 1.0 - float(yr_tr.mean())))

        money_test = {"threshold_train": round(thr, 5), "exits": {}}
        for ei, ex_nm in ((0, "E2_15"), (1, "f10"), (2, "f5")):
            extra_looks += 1
            trades, base_trades = [], []
            for d in pool_D:
                f_d = p1_data["day_feats"][d]
                di = f_d["di"]
                free_at, free_b = 0, 0
                for gi, t in enumerate(P1.GRID_MINS):
                    t_int = int(t)
                    if t_int < 600 or not np.isfinite(f_d["s0_px"][gi]):
                        continue
                    # Check domain gate if E5 or E6
                    if best_nm == "E5_CallGate_10_11" and not (600 <= t_int <= 655):
                        continue
                    if best_nm == "E6_PutGate_Bot3rd" and not (f_d["rng"][gi] >= 0.20 and f_d["pos_rng"][gi] < (1.0 / 3.0)):
                        continue

                    x_row = fx.get(d, t_int)[None, :]
                    sc_val = float(_score_vec(x_row)[0])
                    if best_nm == "E5_CallGate_10_11":
                        sgn = +1
                    elif best_nm == "E6_PutGate_Bot3rd":
                        sgn = -1
                    else:
                        p_side = 0.5 * (float(s_lg.predict(x_row)[0]) + float(s_gb.predict(x_row)[0]))
                        sgn = +1 if p_side >= 0.5 else -1

                    si = 0 if sgn > 0 else 1
                    exm = int(p1_data["exm_grid"][di, gi, ei, si])
                    r = float(p1_data["ret_grid"][di, gi, ei, si])
                    if not np.isfinite(r):
                        continue
                    if t_int >= free_b:
                        base_trades.append((di, d, gi, t_int, sgn, exm, r, float(f_d["s0_px"][gi])))
                        free_b = exm
                    if sc_val >= thr and t_int >= free_at:
                        trades.append((di, d, gi, t_int, sgn, exm, r, float(f_d["s0_px"][gi])))
                        free_at = exm

            st = P1.eval_trades_full(trades, base_trades, pool_D, p1_data, ei, q_cache)
            money_test["exits"][ex_nm] = st
            o1 = st.get("opt_lag1", {})
            print(f"  [{best_nm} | {ex_nm}] N={st.get('n',0)} SPY={st.get('spy_mean',0):+.4f}% t={st.get('t_cl',0):+.2f} pShf={st.get('p_shift',1):.3f} H1={st.get('h1',0):+.4f}% H2={st.get('h2',0):+.4f}% PairD={st.get('paired_diff',0):+.4f}% | Opt1={o1.get('mean',0):+.1f}% Ex3={o1.get('ex3',0):+.1f}% Flat$=${o1.get('flat_usd',0):+.0f}", flush=True)
    else:
        print("  GATE BLOCKED (best REAL_VAL AUC < 0.60): Stopping before Pool D money test as pre-registered.", flush=True)

    out_fp = os.path.join(AN, "ag_v4_part2_results_v1.json")
    with open(out_fp, "w", encoding="utf8") as f:
        json.dump(dict(
            total_timing_looks=6,
            conditional_money_looks=extra_looks,
            side_val_auc=side_val_auc,
            model_scores=model_scores,
            best_model=best_nm,
            best_real_val_auc=best_auc,
            gate_060_pass=gate_pass,
            money_test=money_test,
        ), f, indent=2)
    print(f"\nSaved {out_fp} in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
