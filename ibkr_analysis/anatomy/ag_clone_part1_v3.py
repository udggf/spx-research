"""TASK 2 (v3) PART 1: Full-screen Clone (two-stage Trade/Hold -> Buy/Sell + Holding Time).
Strictly conforms to ag_clone_prereg_v3.md and ag_clone_design_v3.md.
Zero look-ahead; clean SPY only; NEVER opens IBKR/moomoo trade records or forbidden strategy files.
"""
import glob, json, math, os, sys
import numpy as np
import pandas as pd

AN = r"D:\0dte\ibkr_analysis\anatomy"
IB = r"D:\0dte\ibkr_analysis"
sys.path.insert(0, AN)
from spy_clean_wicks_v1 import clean  # noqa: E402

SPEC = ((1, 1, False, "1m"), (5, 3, False, "5m"), (15, 8, False, "15m"),
        (60, 30, False, "1h"), (240, 60, True, "4h"), (390, 200, True, "D"))
HORIZONS = [5, 15, 30, 60]
H_TO_IDX = {5: 0, 15: 1, 30: 2, 60: 3}


def sma_cn(x, n):
    y, p = [], math.nan
    for v in x:
        if np.isfinite(v):
            p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y.append(p)
    return np.array(y)


class BarStore:
    def __init__(self, X):
        X = X[(X.m >= 570) & (X.m < 960)].copy()
        full = X.groupby("date").m.agg(["min", "max", "size"])
        full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
        X = X[X.date.isin(full)].sort_values(["date", "m"]).reset_index(drop=True)
        self.days = sorted(X.date.unique())
        self.di = {d: i for i, d in enumerate(self.days)}
        self.BY = {d: g[["m", "o", "h", "l", "c"]].reset_index(drop=True) for d, g in X.groupby("date")}
        self.AGG = {}

    def day_bars(self, d, w):
        key = (d, w)
        if key not in self.AGG:
            g = self.BY[d]
            if w == 1:
                self.AGG[key] = g
            else:
                gg = g.assign(b=(g.m - 570) // w).groupby("b")
                self.AGG[key] = pd.DataFrame(dict(
                    m=570 + w * gg.b.first(), o=gg.o.first(), h=gg.h.max(), l=gg.l.min(), c=gg.c.last()
                )).reset_index(drop=True)
        return self.AGG[key]

    def bars(self, d, t, w, nd, forming):
        i = self.di[d]
        P = [self.day_bars(x, w) for x in self.days[max(0, i - nd):i]]
        T = self.BY[d][self.BY[d].m < t]
        if w > 1:
            gg = T.assign(b=(T.m - 570) // w).groupby("b")
            T = pd.DataFrame(dict(
                m=570 + w * gg.b.first(), o=gg.o.first(), h=gg.h.max(), l=gg.l.min(), c=gg.c.last()
            )).reset_index(drop=True)
            if not forming:
                T = T[T.m + w <= t]
        return pd.concat(P + [T], ignore_index=True)


def extract_features_for_moment(store: BarStore, d: str, t: int):
    feats = {}
    bp_list = []
    # 1. 60 v1 TF indicators + compact TF shape/structure pieces
    tf_bars = {}
    for w, nd, fm, tag in SPEC:
        B = store.bars(d, t, w, nd, fm)
        tf_bars[tag] = B
        c, hi, lo, o = B.c.values, B.h.values, B.l.values, B.o.values
        mid = pd.Series(c).rolling(20).mean().values
        sd = pd.Series(c).rolling(20).std(ddof=0).values
        w2 = max(2 * sd[-1], 1e-9)
        d_ = np.r_[np.nan, np.diff(c)]
        rsi = 100 * sma_cn(np.where(np.isfinite(d_), np.maximum(d_, 0), np.nan), 6) / np.maximum(sma_cn(np.abs(d_), 6), 1e-9)

        def rsv(n):
            L = pd.Series(lo).rolling(n).min().values
            H = pd.Series(hi).rolling(n).max().values
            return (c - L) / np.where(H > L, H - L, np.nan) * 100

        rg = max(hi[-1] - lo[-1], 1e-9)
        band = (c[-1] - mid[-1]) / w2
        bp_list.append(float(band) if np.isfinite(band) else 0.0)
        feats[f"{tag}_band"] = band
        feats[f"{tag}_slope"] = (mid[-1] - mid[-6]) / w2
        feats[f"{tag}_rsi"] = rsi[-1]
        feats[f"{tag}_n0s"] = sma_cn(sma_cn(rsv(8), 3), 3)[-1]
        feats[f"{tag}_n0m"] = sma_cn(rsv(21), 5)[-1]
        feats[f"{tag}_n0l"] = sma_cn(rsv(55), 5)[-1]
        feats[f"{tag}_body"] = (c[-1] - o[-1]) / rg
        feats[f"{tag}_uwick"] = (hi[-1] - max(o[-1], c[-1])) / rg
        feats[f"{tag}_lwick"] = (min(o[-1], c[-1]) - lo[-1]) / rg
        feats[f"{tag}_mom3"] = (c[-1] - c[-4]) / w2

    prevc = store.BY[store.days[store.di[d] - 1]].c.iloc[-1]
    gap = (store.BY[d].o.iloc[0] / prevc - 1.0) * 100.0
    feats["gap"] = gap
    feats["tod"] = float(t - 570)

    # 2. 12 Compact candle-shape / structure features (strictly causal)
    def eff_ratio(B, n=12):
        c = B.c.values
        if len(c) <= n:
            return 0.0
        net = abs(c[-1] - c[-1 - n])
        tot = np.sum(np.abs(np.diff(c[-1 - n:])))
        return float(net / max(tot, 1e-9))

    def comp_ratio(B):
        r = B.h.values - B.l.values
        if len(r) < 15:
            return 1.0
        return float(np.mean(r[-3:]) / max(np.mean(r[-15:]), 1e-9))

    def wick_asym3(B):
        hi, lo, o, c = B.h.values[-3:], B.l.values[-3:], B.o.values[-3:], B.c.values[-3:]
        rg = np.maximum(hi - lo, 1e-9)
        uw = (hi - np.maximum(o, c)) / rg
        lw = (np.minimum(o, c) - lo) / rg
        return float(np.mean(lw - uw))

    feats["eff_1m"] = eff_ratio(tf_bars["1m"])
    feats["eff_5m"] = eff_ratio(tf_bars["5m"])
    feats["eff_15m"] = eff_ratio(tf_bars["15m"])
    feats["comp_5m"] = comp_ratio(tf_bars["5m"])
    feats["comp_15m"] = comp_ratio(tf_bars["15m"])
    feats["comp_1h"] = comp_ratio(tf_bars["1h"])
    feats["wick_asym_15m"] = wick_asym3(tf_bars["15m"])
    feats["wick_asym_1h"] = wick_asym3(tf_bars["1h"])
    feats["htf_ltf_align"] = (bp_list[5] + bp_list[4] + bp_list[3]) / 3.0 - (bp_list[0] + bp_list[1]) / 2.0
    feats["tf_disp"] = float(np.std(bp_list))
    T_pre = store.BY[d][store.BY[d].m < t]
    sh, sl, lc1 = float(T_pre.h.max()), float(T_pre.l.min()), float(T_pre.c.iloc[-1])
    feats["sess_pos"] = (lc1 - sl) / max(sh - sl, 1e-9)
    feats["abs_gap"] = abs(gap)

    # 3. 12 Clarified rules (10 from copy_model_v2_rules + 2 index-fixed Clarification 5 room inputs)
    B1 = tf_bars["1m"]
    c1, hi1, lo1 = B1.c.values, B1.h.values, B1.l.values
    mid1 = pd.Series(c1).rolling(20).mean().values
    sd1 = pd.Series(c1).rolling(20).std(ddof=0).values
    n_up_str = float(sum(x > 0.8 for x in bp_list))
    n_dn_str = float(sum(x < -0.8 for x in bp_list))

    def fail_mid(sign):
        k = len(c1)
        below = sign * (c1 - mid1) > 0
        for i in range(k - 10, k):
            if i >= 1 and below[i] and not below[i - 1]:
                after = range(i + 1, k)
                touched = any(
                    abs((hi1[j] if sign < 0 else lo1[j]) - mid1[j]) <= 0.1 * sd1[j]
                    or sign * ((hi1[j] if sign < 0 else lo1[j]) - mid1[j]) <= 0
                    for j in after
                )
                return float(int(touched and len(after) > 0 and all(below[j] for j in after)))
        return 0.0

    H_form = store.bars(d, t, 60, 30, True)
    hh, ll_, oo, cc = H_form.h.values, H_form.l.values, H_form.o.values, H_form.c.values
    flip_dn_1h = float(int(cc[-1] < oo[-1] and hh[-1] >= hh[-20:].max()))
    flip_up_1h = float(int(cc[-1] > oo[-1] and ll_[-1] <= ll_[-20:].min()))
    ll_stopped = float(int(lo1[-10:].min() > lo1[-20:-10].min()))
    hh_stopped = float(int(hi1[-10:].max() < hi1[-20:-10].max()))
    early = T_pre[T_pre.m < t - 30]
    s1 = max(float(sd1[-1]), 1e-9)
    brk_hi = float((c1[-1] - early.h.max()) / s1) if len(early) else 0.0
    brk_lo = float((early.l.min() - c1[-1]) / s1) if len(early) else 0.0
    # Index-fixed Clarification 5: bp[0]=1m, bp[1]=5m, bp[5]=D
    room_buy = float(int(max(bp_list[0], bp_list[1]) > 0.8 and bp_list[5] < 0.0))
    room_sell = float(int(min(bp_list[0], bp_list[1]) < -0.8 and bp_list[5] > 0.0))

    feats.update(dict(
        n_up_str=n_up_str, n_dn_str=n_dn_str,
        fail_mid_dn=fail_mid(-1), fail_mid_up=fail_mid(1),
        flip_dn_1h=flip_dn_1h, flip_up_1h=flip_up_1h,
        ll_stopped=ll_stopped, hh_stopped=hh_stopped,
        brk_hi=brk_hi, brk_lo=brk_lo,
        room_buy=room_buy, room_sell=room_sell
    ))
    return feats


def build_stage1_X(df, conf_dir):
    cols = pd.DataFrame({
        "abs_gap": df["abs_gap"],
        "max_str": np.maximum(df["n_up_str"], df["n_dn_str"]),
        "tf_disp": df["tf_disp"],
        "eff_1m": df["eff_1m"],
        "eff_5m": df["eff_5m"],
        "eff_15m": df["eff_15m"],
        "comp_5m": df["comp_5m"],
        "comp_15m": df["comp_15m"],
        "abs_1h_slope": df["1h_slope"].abs(),
        "abs_4h_slope": df["4h_slope"].abs(),
        "abs_D_slope": df["D_slope"].abs(),
        "abs_4h_band": df["4h_band"].abs(),
        "abs_D_band": df["D_band"].abs(),
        "sess_mid_dist": (df["sess_pos"] - 0.5).abs(),
        "conf_dir": conf_dir,
    })
    return cols


def build_stage3_X(df, sgn, conf_dir):
    # Conditioned on predicted/candidate trade direction sgn (+1 buy, -1 sell)
    sgn = np.asarray(sgn, dtype=float)
    b1 = df["1m_band"].values
    b5 = df["5m_band"].values
    bD = df["D_band"].values
    room_dir = np.where(
        sgn > 0,
        ((np.maximum(b1, b5) > 0.8) & (bD < 0.0)).astype(float),
        ((np.minimum(b1, b5) < -0.8) & (bD > 0.0)).astype(float),
    )
    short_ext = np.where(sgn > 0, np.maximum(b1, b5), -np.minimum(b1, b5))
    room_cont = short_ext - sgn * bD
    all_str_dir = np.sum(np.vstack([sgn * df[f"{t}_band"].values > 0.8 for t in ("1m", "5m", "15m", "1h", "4h", "D")]), axis=0)
    brk_dir = np.where(sgn > 0, df["brk_hi"].values, df["brk_lo"].values)
    X3 = pd.DataFrame({
        "D_band_dir": sgn * bD,
        "4h_band_dir": sgn * df["4h_band"].values,
        "1h_band_dir": sgn * df["1h_band"].values,
        "5m_band_dir": sgn * b5,
        "1m_band_dir": sgn * b1,
        "room_dir": room_dir,
        "room_cont": room_cont,
        "all_str_dir": all_str_dir,
        "brk_dir": brk_dir,
        "eff_5m": df["eff_5m"].values,
        "eff_15m": df["eff_15m"].values,
        "1h_slope_dir": sgn * df["1h_slope"].values,
        "4h_slope_dir": sgn * df["4h_slope"].values,
        "D_slope_dir": sgn * df["D_slope"].values,
        "tod": df["tod"].values,
        "abs_gap": df["abs_gap"].values,
        "conf_dir": conf_dir,
    })
    return X3


def fit_bin_logit(Xtr, ytr, Xte, lam=1.0, it=500, lr=0.15):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    Ztr, Zte = (Xtr - mu) / sd, (Xte - mu) / sd
    w = np.zeros(Ztr.shape[1])
    p0 = float(np.clip(ytr.mean(), 0.05, 0.95))
    b = math.log(p0 / (1.0 - p0))
    n = len(ytr)
    for _ in range(it):
        z = np.clip(Ztr @ w + b, -25, 25)
        p = 1.0 / (1.0 + np.exp(-z))
        w -= lr * (Ztr.T @ (p - ytr) / n + lam * w)
        b -= lr * (p - ytr).mean()
    pte = 1.0 / (1.0 + np.exp(-np.clip(Zte @ w + b, -25, 25)))
    ptr = 1.0 / (1.0 + np.exp(-np.clip(Ztr @ w + b, -25, 25)))
    return ptr, pte, (mu, sd, w, b)


def fit_multi_logit(Xtr, ytr, Xte, K, lam=1.0, it=500, lr=0.15):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    Ztr, Zte = (Xtr - mu) / sd, (Xte - mu) / sd
    W = np.zeros((Ztr.shape[1], K))
    b = np.zeros(K)
    Y = np.eye(K)[ytr]
    n = len(ytr)
    for _ in range(it):
        L = Ztr @ W + b
        L -= L.max(1, keepdims=True)
        P = np.exp(L); P /= P.sum(1, keepdims=True)
        W -= lr * (Ztr.T @ (P - Y) / n + lam * W)
        b -= lr * (P - Y).mean(0)
    Lte = Zte @ W + b
    Lte -= Lte.max(1, keepdims=True)
    Pte = np.exp(Lte); Pte /= Pte.sum(1, keepdims=True)
    return Pte, (mu, sd, W, b)


def fit_stump_boost(Xtr, ytr, Xte, n_rounds=25, lr=0.2, min_leaf=5):
    # Vectorized exact gradient-boosted depth-1 decision stumps for binary log-loss
    p0 = float(np.clip(ytr.mean(), 0.05, 0.95))
    f0 = math.log(p0 / (1.0 - p0))
    ftr = np.full(len(ytr), f0)
    fte = np.full(len(Xte), f0)
    n, d = Xtr.shape
    qs = np.quantile(Xtr, np.linspace(0.15, 0.85, 9), axis=0)  # (9, d)
    L_all = Xtr[:, None, :] <= qs[None, :, :]                  # (n, 9, d)
    nL = L_all.sum(axis=0).astype(float)                       # (9, d)
    nR = float(n) - nL
    valid = (nL >= min_leaf) & (nR >= min_leaf)
    if not valid.any():
        return 1.0 / (1.0 + np.exp(-ftr)), 1.0 / (1.0 + np.exp(-fte))
    nL_safe = np.where(valid, nL, 1.0)
    nR_safe = np.where(valid, nR, 1.0)
    L_f = L_all.astype(float)

    for _ in range(n_rounds):
        ptr = 1.0 / (1.0 + np.exp(-np.clip(ftr, -20, 20)))
        res = ytr - ptr
        sumL = np.einsum("i,iqd->qd", res, L_f)
        sumR = res.sum() - sumL
        gain = np.where(valid, (sumL ** 2) / nL_safe + (sumR ** 2) / nR_safe, -1.0)
        q_best, j_best = np.unravel_index(np.argmax(gain), gain.shape)
        if gain[q_best, j_best] < 0.0:
            break
        thr = qs[q_best, j_best]
        vL = sumL[q_best, j_best] / nL_safe[q_best, j_best]
        vR = sumR[q_best, j_best] / nR_safe[q_best, j_best]
        hess = max(float(np.mean(ptr * (1.0 - ptr))), 0.05)
        sL = np.clip(vL / hess, -2.0, 2.0)
        sR = np.clip(vR / hess, -2.0, 2.0)
        ftr += lr * np.where(Xtr[:, j_best] <= thr, sL, sR)
        fte += lr * np.where(Xte[:, j_best] <= thr, sL, sR)
    ptr_f = 1.0 / (1.0 + np.exp(-np.clip(ftr, -20, 20)))
    pte_f = 1.0 / (1.0 + np.exp(-np.clip(fte, -20, 20)))
    return ptr_f, pte_f


def knn_predict(Xtr, Zte, mu, sd, y_dir_tr, h_tr, k=7, is_desk_tr=None):
    Ztr = (Xtr - mu) / sd
    dist = np.sqrt(((Ztr - Zte) ** 2).sum(1))
    nn = np.argsort(dist)[:k]
    w = 1.0 / (dist[nn] + 0.1)
    yd = y_dir_tr[nn]
    p_hold = w[yd == 1].sum() / w.sum()
    p_buy = w[yd == 0].sum() / max(w[yd != 1].sum(), 1e-9)
    # horizon over Desk traded neighbors (fall back to all Desk traded if none in top-k)
    m_h = (yd != 1) & (h_tr[nn] > 0)
    if m_h.any():
        hw = {}
        for idx_n, wt in zip(nn[m_h], w[m_h]):
            hv = int(h_tr[idx_n])
            hw[hv] = hw.get(hv, 0.0) + float(wt)
        h_hat = max(hw.items(), key=lambda kv: (kv[1], kv[0]))[0]
    else:
        h_hat = 60
    return float(p_hold), float(p_buy), int(h_hat)


def cohen_kappa(y_true, y_pred, classes):
    n = len(y_true)
    po = np.mean(y_true == y_pred)
    pe = sum(np.mean(y_true == c) * np.mean(y_pred == c) for c in classes)
    if 1.0 - pe < 1e-9:
        return 0.0
    return float((po - pe) / (1.0 - pe))


def eval_metrics_with_ci(y_dir, y_h, p_dir, p_h, seed=20261128, n_boot=10000):
    n = len(y_dir)
    exact_dec = (p_dir == y_dir).astype(float)
    joint_true = np.array([100 if d == 1 else d * 100 + h for d, h in zip(y_dir, y_h)])
    joint_pred = np.array([100 if d == 1 else d * 100 + h for d, h in zip(p_dir, p_h)])
    exact_joint = (joint_true == joint_pred).astype(float)

    tr_mask = y_dir != 1
    y_bs = y_dir[tr_mask]
    p_bs = p_dir[tr_mask]
    # Note: for Buy vs Sell across all 44 owner trades, what if clone said Hold? Counting Hold as wrong (conservative) vs conditional
    # Also compute both-trade conditional accuracy!
    bs_all44 = (p_bs == y_bs).astype(float)
    both_mask = tr_mask & (p_dir != 1)
    bs_both = (p_dir[both_mask] == y_dir[both_mask]).astype(float) if both_mask.any() else np.array([0.0])
    h_acc44 = (p_h[tr_mask] == y_h[tr_mask]).astype(float)

    c3 = [0, 1, 2]
    c9 = sorted(set(joint_true.tolist()) | set(joint_pred.tolist()))
    kap3 = cohen_kappa(y_dir, p_dir, c3)
    kap9 = cohen_kappa(joint_true, joint_pred, c9)

    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    yt_m = y_dir[idx]
    pt_m = p_dir[idx]
    jt_m = joint_true[idx]
    jp_m = joint_pred[idx]
    yh_m = y_h[idx]
    ph_m = p_h[idx]
    mt_m = yt_m != 1
    mt_cnt = np.maximum(mt_m.sum(1), 1)
    B_dec = (yt_m == pt_m).mean(1)
    B_jnt = (jt_m == jp_m).mean(1)
    B_bs = ((yt_m == pt_m) & mt_m).sum(1) / mt_cnt
    B_h = ((yh_m == ph_m) & mt_m).sum(1) / mt_cnt
    pe_m = sum(((yt_m == c).mean(1)) * ((pt_m == c).mean(1)) for c in c3)
    B_k3 = np.where(1.0 - pe_m > 1e-9, (B_dec - pe_m) / (1.0 - pe_m), 0.0)

    def ci(arr):
        a = np.array(arr, float)
        a = a[np.isfinite(a)]
        return [round(float(np.percentile(a, 5)) * 100, 1), round(float(np.percentile(a, 95)) * 100, 1)]

    def ci_k(arr):
        a = np.array(arr, float)
        a = a[np.isfinite(a)]
        return [round(float(np.percentile(a, 5)), 3), round(float(np.percentile(a, 95)), 3)]

    return {
        "exact_dec": round(float(exact_dec.mean()) * 100, 1),
        "exact_dec_ci90": ci(B_dec),
        "exact_joint": round(float(exact_joint.mean()) * 100, 1),
        "exact_joint_ci90": ci(B_jnt),
        "bs_44": round(float(bs_all44.mean()) * 100, 1),
        "bs_44_ci90": ci(B_bs),
        "bs_both": round(float(bs_both.mean()) * 100, 1),
        "n_both": int(both_mask.sum()),
        "h_44": round(float(h_acc44.mean()) * 100, 1),
        "h_44_ci90": ci(B_h),
        "kappa3": round(kap3, 3),
        "kappa3_ci90": ci_k(B_k3),
        "kappa9": round(kap9, 3),
        "n_pred_hold": int((p_dir == 1).sum()),
        "n_true_hold_hit": int(((p_dir == 1) & (y_dir == 1)).sum()),
        "n_pred_h60_on44": int((p_h[tr_mask] == 60).sum()),
    }


def main():
    K_desk = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
    K_tb = json.load(open(os.path.join(IB, "paper_bots", "teachback_key_v1_LOCAL_ONLY.json")))
    A_desk = {json.load(open(f, encoding="utf8"))["mid"]: json.load(open(f, encoding="utf8"))
              for f in sorted(glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json")))}
    A_tb = {json.load(open(f, encoding="utf8"))["mid"]: json.load(open(f, encoding="utf8"))
            for f in sorted(glob.glob(os.path.join(AN, "teachback_answers", "data", "users", "me", "t*.json")))}

    # Clean hf SPY for ALL Desk moments
    h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet")
    ny = h.ts.dt.tz_convert("America/New_York")
    Hf = pd.DataFrame(dict(date=ny.dt.strftime("%Y-%m-%d"), m=ny.dt.hour * 60 + ny.dt.minute,
                           o=h.open.values, h=h.high.values, l=h.low.values, c=h.close.values))
    desk_store = BarStore(Hf)

    # Clean moomoo 1m for Teach-back moments
    MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
    tk = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
    Mo = pd.DataFrame(dict(date=tk.dt.strftime("%Y-%m-%d"), m=tk.dt.hour * 60 + tk.dt.minute,
                           o=MM.open.values, h=MM.high.values, l=MM.low.values, c=MM.close.values)).drop_duplicates(["date", "m"])
    Mo = clean(Mo[(Mo.m >= 570) & (Mo.m < 960)])
    tb_store = BarStore(Mo)

    print(f"Stores loaded: desk_days={len(desk_store.days)}, tb_days={len(tb_store.days)}, moomoo_clamped={Mo.attrs.get('n_clamped', 0)}")

    # Build feature matrices for Desk-51 (m069-m119), Desk-early (m000-m068), and TB-30 (t000-t029)
    dir_map = {"buy": 0, "hold": 1, "sell": 2}
    def make_table(ids, key_map, ans_map, store, dir_field="dir", has_h=True):
        rows, ys, hs, out_ids = [], [], [], []
        for mid in ids:
            d, t = key_map[mid]["date"], int(key_map[mid]["t"])
            rows.append(extract_features_for_moment(store, d, t))
            ys.append(dir_map[ans_map[mid][dir_field]])
            hs.append(int(ans_map[mid].get("horizon", 0)) if has_h else 0)
            out_ids.append(mid)
        df = pd.DataFrame(rows).fillna(0.0)
        return df, np.array(ys, int), np.array(hs, int), out_ids

    ids_late = [f"m{i:03d}" for i in range(69, 120)]
    ids_early = [f"m{i:03d}" for i in range(0, 69)]
    ids_tb = [f"t{i:03d}" for i in range(0, 30)]

    df_late, y_late, h_late, _ = make_table(ids_late, K_desk, A_desk, desk_store, "dir", True)
    df_early, y_early, h_early, _ = make_table(ids_early, K_desk, A_desk, desk_store, "dir", True)
    df_tb, y_tb, h_tb, _ = make_table(ids_tb, K_tb, A_tb, tb_store, "own", False)

    # 5-moment manual causality verification on Desk m069..m073 and TB t000
    print("\n--- Manual Zero-Look-Ahead Verification (5 moments) ---")
    for mid in ["m069", "m070", "m098", "m115"]:
        d, t = K_desk[mid]["date"], int(K_desk[mid]["t"])
        b1 = desk_store.bars(d, t, 1, 1, False)
        b60 = desk_store.bars(d, t, 60, 30, False)
        print(f"  {mid} ({d} t={t}): max 1m m={b1.m.iloc[-1]} (<{t}? {b1.m.iloc[-1]<t}) | last 1h end={b60.m.iloc[-1]+60} (<={t}? {b60.m.iloc[-1]+60<=t}) | dir={A_desk[mid]['dir']} h={A_desk[mid]['horizon']}")
    d0, t0 = K_tb["t000"]["date"], int(K_tb["t000"]["t"])
    b1_tb = tb_store.bars(d0, t0, 1, 1, False)
    print(f"  t000 ({d0} t={t0}): max 1m m={b1_tb.m.iloc[-1]} (<{t0}? {b1_tb.m.iloc[-1]<t0}) | own={A_tb['t000']['own']}")

    # Identify exact v1 62 columns vs all 86 columns
    v1_cols = list(df_late.columns[:62])
    all86_cols = list(df_late.columns)
    assert len(all86_cols) == 86, f"Expected 86 features, got {len(all86_cols)}"

    X_v1 = df_late[v1_cols].to_numpy(float)
    X_86 = df_late[all86_cols].to_numpy(float)
    X_86_tb = df_tb[all86_cols].to_numpy(float)

    n = len(ids_late)  # 51

    # Inner cross-validated Stage-2 directional confidence helper (no leakage)
    def get_inner_conf_and_model(df_tr, y_tr, X_tr86, df_te, X_te86):
        m_bs_tr = y_tr != 1
        X_bs = X_tr86[m_bs_tr]
        y_bs = (y_tr[m_bs_tr] == 0).astype(float)  # 1=buy, 0=sell
        # Full fold Stage 2 fit for held-out test point
        _, pte_buy, mod2 = fit_bin_logit(X_bs, y_bs, X_te86, lam=1.0, it=500, lr=0.15)
        conf_te = np.abs(pte_buy - 0.5)
        # Inner 5-fold CV for training points so Stage 1 doesn't overfit Stage 2 in-sample confidence
        conf_tr = np.zeros(len(df_tr))
        idx_bs = np.where(m_bs_tr)[0]
        # Simple deterministic 5-fold across full df_tr
        for fk in range(5):
            va_m = np.arange(len(df_tr)) % 5 == fk
            tr_bs_m = (~va_m) & m_bs_tr
            _, pv, _ = fit_bin_logit(X_tr86[tr_bs_m], (y_tr[tr_bs_m] == 0).astype(float), X_tr86[va_m], lam=1.0, it=350, lr=0.15)
            conf_tr[va_m] = np.abs(pv - 0.5)
        return conf_tr, conf_te, pte_buy, mod2

    # Arrays for all models
    preds = {}

    # Baseline 0: Most-Common (LOO) & always-60
    mc_d = np.array([int(pd.Series(np.delete(y_late, i)).mode().iloc[0]) for i in range(n)])
    mc_h = np.full(n, 60, int)
    preds["Most-Common + Always-60"] = (mc_d, mc_h)

    # Baseline 1: v1-Refit51 (original 62 inputs single-stage multinomial L2=1.0 + 62-input horizon)
    v1_d, v1_h = np.zeros(n, int), np.zeros(n, int)
    for i in range(n):
        tr = np.ones(n, bool); tr[i] = False
        Pte, _ = fit_multi_logit(X_v1[tr], y_late[tr], X_v1[i:i+1], K=3, lam=1.0)
        v1_d[i] = int(Pte.argmax(1)[0])
        tr_bs = tr & (y_late != 1)
        yh = np.array([H_TO_IDX[hh] for hh in h_late[tr_bs]])
        Ph, _ = fit_multi_logit(X_v1[tr_bs], yh, X_v1[i:i+1], K=4, lam=2.0)
        v1_h[i] = HORIZONS[int(Ph.argmax(1)[0])]
    preds["v1-Refit51 (62 inputs)"] = (v1_d, v1_h)

    # Model 1A: Logit-2Stage (Desk 51 only) [PRIMARY]
    l2_d, l2_h = np.zeros(n, int), np.zeros(n, int)
    l2_pbuy, l2_ptrd = np.zeros(n), np.zeros(n)
    l2_h_prob60 = np.zeros(n)
    for i in range(n):
        tr = np.ones(n, bool); tr[i] = False
        df_tr = df_late.iloc[tr].reset_index(drop=True)
        y_tr = y_late[tr]
        h_tr = h_late[tr]
        conf_tr, conf_te, pte_buy, _ = get_inner_conf_and_model(df_tr, y_tr, X_86[tr], df_late.iloc[i:i+1], X_86[i:i+1])
        X1_tr = build_stage1_X(df_tr, conf_tr).to_numpy(float)
        X1_te = build_stage1_X(df_late.iloc[i:i+1], conf_te).to_numpy(float)
        ptr_trd, pte_trd, _ = fit_bin_logit(X1_tr, (y_tr != 1).astype(float), X1_te, lam=1.0)
        # Calibrate Hold threshold to training fold Desk hold rate
        hold_rate = (y_tr == 1).mean()
        thr1 = np.quantile(ptr_trd, hold_rate)
        is_hold = pte_trd[0] < thr1
        pred_buy = pte_buy[0] >= 0.5
        l2_d[i] = 1 if is_hold else (0 if pred_buy else 2)
        l2_pbuy[i] = float(pte_buy[0])
        l2_ptrd[i] = float(pte_trd[0])
        # Stage 3: train on traded Desk examples with true sign, test with Stage-2 predicted sign
        m_tr = y_tr != 1
        sgn_tr = np.where(y_tr[m_tr] == 0, 1.0, -1.0)
        X3_tr = build_stage3_X(df_tr.iloc[m_tr].reset_index(drop=True), sgn_tr, conf_tr[m_tr]).to_numpy(float)
        yh_tr = np.array([H_TO_IDX[hh] for hh in h_tr[m_tr]])
        sgn_hat = [1.0 if pred_buy else -1.0]
        X3_te = build_stage3_X(df_late.iloc[i:i+1], sgn_hat, conf_te).to_numpy(float)
        Ph, _ = fit_multi_logit(X3_tr, yh_tr, X3_te, K=4, lam=2.0)
        l2_h[i] = HORIZONS[int(Ph.argmax(1)[0])]
        l2_h_prob60[i] = float(Ph[0, 3])
    preds["Logit-2Stage (Desk 51)"] = (l2_d, l2_h)

    # Model 1B: Logit-2Stage (Desk 51 + TB 30) [TB in Stages 1-2 only; Desk threshold preserved]
    l2tb_d, l2tb_h = np.zeros(n, int), np.zeros(n, int)
    for i in range(n):
        tr = np.ones(n, bool); tr[i] = False
        df_tr_d = df_late.iloc[tr].reset_index(drop=True)
        y_tr_d = y_late[tr]
        h_tr_d = h_late[tr]
        df_tr = pd.concat([df_tr_d, df_tb], ignore_index=True)
        y_tr = np.concatenate([y_tr_d, y_tb])
        X_tr86 = np.vstack([X_86[tr], X_86_tb])
        conf_tr, conf_te, pte_buy, _ = get_inner_conf_and_model(df_tr, y_tr, X_tr86, df_late.iloc[i:i+1], X_86[i:i+1])
        X1_tr = build_stage1_X(df_tr, conf_tr).to_numpy(float)
        X1_te = build_stage1_X(df_late.iloc[i:i+1], conf_te).to_numpy(float)
        ptr_trd, pte_trd, _ = fit_bin_logit(X1_tr, (y_tr != 1).astype(float), X1_te, lam=1.0)
        # Calibrate strictly on Desk portion so TB's 40% Hold rate doesn't shift Desk base rate
        hold_rate_desk = (y_tr_d == 1).mean()
        thr1 = np.quantile(ptr_trd[:len(df_tr_d)], hold_rate_desk)
        pred_buy = pte_buy[0] >= 0.5
        l2tb_d[i] = 1 if (pte_trd[0] < thr1) else (0 if pred_buy else 2)
        m_tr = y_tr_d != 1
        sgn_tr = np.where(y_tr_d[m_tr] == 0, 1.0, -1.0)
        X3_tr = build_stage3_X(df_tr_d.iloc[m_tr].reset_index(drop=True), sgn_tr, conf_tr[:len(df_tr_d)][m_tr]).to_numpy(float)
        yh_tr = np.array([H_TO_IDX[hh] for hh in h_tr_d[m_tr]])
        X3_te = build_stage3_X(df_late.iloc[i:i+1], [1.0 if pred_buy else -1.0], conf_te).to_numpy(float)
        Ph, _ = fit_multi_logit(X3_tr, yh_tr, X3_te, K=4, lam=2.0)
        l2tb_h[i] = HORIZONS[int(Ph.argmax(1)[0])]
    preds["Logit-2Stage (Desk+TB)"] = (l2tb_d, l2tb_h)

    # Model 2A & 2B: kNN-Clone (k=7) (Desk 51 & Desk+TB)
    for tag, use_tb in [("kNN-Clone k=7 (Desk 51)", False), ("kNN-Clone k=7 (Desk+TB)", True)]:
        kd, kh = np.zeros(n, int), np.zeros(n, int)
        # Collect LOO p_hold for Desk-quantile calibration cleanly per fold (compute train LOO p_hold inside fold)
        for i in range(n):
            tr = np.ones(n, bool); tr[i] = False
            if not use_tb:
                Xtr, ytr, htr = X_86[tr], y_late[tr], h_late[tr]
                n_desk = len(Xtr)
            else:
                Xtr = np.vstack([X_86[tr], X_86_tb])
                ytr = np.concatenate([y_late[tr], y_tb])
                htr = np.concatenate([h_late[tr], np.zeros(len(y_tb), int)])
                n_desk = int(tr.sum())
            mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
            Zte = (X_86[i] - mu) / sd
            p_hold_te, p_buy_te, h_hat_te = knn_predict(Xtr, Zte, mu, sd, ytr, htr, k=7)
            # Fold inner-LOO p_hold on the Desk subset for Hold calibration
            ph_desk = []
            Ztr = (Xtr - mu) / sd
            for j in range(n_desk):
                dist_j = np.sqrt(((np.delete(Ztr, j, 0) - Ztr[j]) ** 2).sum(1))
                nn_j = np.argsort(dist_j)[:7]
                w_j = 1.0 / (dist_j[nn_j] + 0.1)
                yd_j = np.delete(ytr, j)[nn_j]
                ph_desk.append(w_j[yd_j == 1].sum() / w_j.sum())
            thr_h = np.quantile(ph_desk, 1.0 - (y_late[tr] == 1).mean())
            is_h = p_hold_te > thr_h
            kd[i] = 1 if is_h else (0 if p_buy_te >= 0.5 else 2)
            kh[i] = h_hat_te
        preds[tag] = (kd, kh)

    # Model 3: StumpBoost-2Stage (Desk 51)
    sbd, sbh = np.zeros(n, int), np.zeros(n, int)
    for i in range(n):
        tr = np.ones(n, bool); tr[i] = False
        df_tr = df_late.iloc[tr].reset_index(drop=True)
        y_tr, h_tr = y_late[tr], h_late[tr]
        m_tr = y_tr != 1
        # Stage 2 stump boost
        _, pte_buy = fit_stump_boost(X_86[tr][m_tr], (y_tr[m_tr] == 0).astype(float), X_86[i:i+1], n_rounds=25, lr=0.2, min_leaf=5)
        conf_te = np.abs(pte_buy - 0.5)
        # Inner 5-fold conf for Stage 1
        conf_tr = np.zeros(len(df_tr))
        for fk in range(5):
            va_m = np.arange(len(df_tr)) % 5 == fk
            tr_bs_m = (~va_m) & m_tr
            _, pv = fit_stump_boost(X_86[tr][tr_bs_m], (y_tr[tr_bs_m] == 0).astype(float), X_86[tr][va_m], n_rounds=20, lr=0.2, min_leaf=4)
            conf_tr[va_m] = np.abs(pv - 0.5)
        X1_tr = build_stage1_X(df_tr, conf_tr).to_numpy(float)
        X1_te = build_stage1_X(df_late.iloc[i:i+1], conf_te).to_numpy(float)
        ptr_trd, pte_trd = fit_stump_boost(X1_tr, (y_tr != 1).astype(float), X1_te, n_rounds=20, lr=0.2, min_leaf=5)
        thr1 = np.quantile(ptr_trd, (y_tr == 1).mean())
        pred_buy = pte_buy[0] >= 0.5
        sbd[i] = 1 if (pte_trd[0] < thr1) else (0 if pred_buy else 2)
        # Stage 3 binary boosted stumps (60m vs <60m), sub-bucket <60 via nearest <60 neighbor in Stage-3 feature space
        sgn_tr = np.where(y_tr[m_tr] == 0, 1.0, -1.0)
        X3_tr = build_stage3_X(df_tr.iloc[m_tr].reset_index(drop=True), sgn_tr, conf_tr[m_tr]).to_numpy(float)
        y60_tr = (h_tr[m_tr] == 60).astype(float)
        X3_te = build_stage3_X(df_late.iloc[i:i+1], [1.0 if pred_buy else -1.0], conf_te).to_numpy(float)
        _, p60_te = fit_stump_boost(X3_tr, y60_tr, X3_te, n_rounds=20, lr=0.2, min_leaf=5)
        if p60_te[0] >= 0.5:
            sbh[i] = 60
        else:
            sub_m = h_tr[m_tr] < 60
            mu3, sd3 = X3_tr.mean(0), X3_tr.std(0) + 1e-9
            d3 = np.sqrt((((X3_tr[sub_m] - mu3) / sd3 - (X3_te[0] - mu3) / sd3) ** 2).sum(1))
            sbh[i] = int(h_tr[m_tr][sub_m][np.argmin(d3)])
    preds["StumpBoost-2Stage (Desk 51)"] = (sbd, sbh)

    # Analytical & Monte-Carlo Random-in-Mix baseline
    rng = np.random.default_rng(20261128)
    joint_true = np.array([100 if d == 1 else d * 100 + h for d, h in zip(y_late, h_late)])
    tr_mask = y_late != 1
    r_dec, r_jnt, r_bs, r_h = [], [], [], []
    for _ in range(10000):
        rp_idx = rng.integers(0, n, size=n)
        rp_d = y_late[rp_idx]
        rp_j = joint_true[rp_idx]
        rp_h = rng.choice(h_late[tr_mask], size=n, replace=True)
        r_dec.append((rp_d == y_late).mean())
        r_jnt.append((rp_j == joint_true).mean())
        r_bs.append((rp_d[tr_mask] == y_late[tr_mask]).mean())
        r_h.append((rp_h[tr_mask] == h_late[tr_mask]).mean())

    summary = {
        "random_in_mix": {
            "exact_dec": round(float(np.mean(r_dec)) * 100, 1),
            "exact_joint": round(float(np.mean(r_jnt)) * 100, 1),
            "bs_44": round(float(np.mean(r_bs)) * 100, 1),
            "h_44": round(float(np.mean(r_h)) * 100, 1),
            "kappa3": 0.0,
            "kappa9": 0.0,
        },
        "models": {}
    }

    print("\n================ PART 1: FULL-SCREEN CLONE LOO (n=51, m069-m119) ================")
    print(f"Random-in-Mix (10k): dec={summary['random_in_mix']['exact_dec']:.1f}% | joint={summary['random_in_mix']['exact_joint']:.1f}% | B/S={summary['random_in_mix']['bs_44']:.1f}% | hold={summary['random_in_mix']['h_44']:.1f}%")
    for name, (pd_hat, ph_hat) in preds.items():
        res = eval_metrics_with_ci(y_late, h_late, pd_hat, ph_hat)
        summary["models"][name] = res
        pass_dec = res["exact_dec"] >= 65.0
        pass_jnt = res["exact_joint"] >= 2.0 * summary["random_in_mix"]["exact_joint"]
        pass_h = res["h_44"] > 25.0 / 44.0 * 100.0
        res["pass_dec"] = bool(pass_dec)
        res["pass_joint"] = bool(pass_jnt)
        res["pass_h"] = bool(pass_h)
        res["PASS_ALL"] = bool(pass_dec and pass_jnt and pass_h)
        print(f"  {name:28s}: dec={res['exact_dec']:4.1f}% {res['exact_dec_ci90']} | "
              f"joint={res['exact_joint']:4.1f}% {res['exact_joint_ci90']} | "
              f"B/S(44)={res['bs_44']:4.1f}% (both {res['bs_both']:4.1f}% n={res['n_both']}) | "
              f"hold(44)={res['h_44']:4.1f}% {res['h_44_ci90']} | "
              f"k3={res['kappa3']:+.3f} k9={res['kappa9']:+.3f} | "
              f"Holds={res['n_pred_hold']}(hit {res['n_true_hold_hit']}) | h60={res['n_pred_h60_on44']}/44 | PASS={res['PASS_ALL']}")

    # Inspect what full-51 primary clone learned + check on early m000-m068 (NOT trained on!)
    print("\n--- What Logit-2Stage (Desk 51) Learned (Standardized Full-51 Weights) ---")
    # Inner 5-fold conf on all 51
    conf51 = np.zeros(n)
    m51_tr = y_late != 1
    for fk in range(5):
        va_m = np.arange(n) % 5 == fk
        tr_bs_m = (~va_m) & m51_tr
        _, pv, _ = fit_bin_logit(X_86[tr_bs_m], (y_late[tr_bs_m] == 0).astype(float), X_86[va_m], lam=1.0)
        conf51[va_m] = np.abs(pv - 0.5)
    _, p51_buy_in, mod_s2 = fit_bin_logit(X_86[m51_tr], (y_late[m51_tr] == 0).astype(float), X_86, lam=1.0)
    X1_51 = build_stage1_X(df_late, conf51)
    _, ptr_trd_51, mod_s1 = fit_bin_logit(X1_51.to_numpy(float), (y_late != 1).astype(float), X1_51.to_numpy(float), lam=1.0)
    sgn51 = np.where(y_late[m51_tr] == 0, 1.0, -1.0)
    X3_51 = build_stage3_X(df_late.iloc[m51_tr].reset_index(drop=True), sgn51, conf51[m51_tr])
    yh51 = np.array([H_TO_IDX[hh] for hh in h_late[m51_tr]])
    _, mod_s3 = fit_multi_logit(X3_51.to_numpy(float), yh51, X3_51.to_numpy(float), K=4, lam=2.0)

    s1_w = pd.Series(mod_s1[2], index=X1_51.columns).sort_values(key=np.abs, ascending=False)
    s2_w = pd.Series(mod_s2[2], index=all86_cols).sort_values(key=np.abs, ascending=False)
    s3_w60_vs_5 = pd.Series(mod_s3[2][:, 3] - mod_s3[2][:, 0], index=X3_51.columns).sort_values(key=np.abs, ascending=False)
    print("  Stage 1 (Trade + vs Hold -) top weights:\n   ", s1_w.head(8).round(3).to_dict())
    print("  Stage 2 (Buy + vs Sell -) top 10 weights:\n   ", s2_w.head(10).round(3).to_dict())
    print("  Stage 3 (60m + vs 5m -) top 10 weights:\n   ", s3_w60_vs_5.head(10).round(3).to_dict())

    # Evaluate full-51 Logit-2Stage on early m000-m068 (CHECK ONLY)
    X86_e = df_early[all86_cols].to_numpy(float)
    z2_e = (X86_e - mod_s2[0]) / mod_s2[1]
    pbuy_e = 1.0 / (1.0 + np.exp(-np.clip(z2_e @ mod_s2[2] + mod_s2[3], -25, 25)))
    X1_e = build_stage1_X(df_early, np.abs(pbuy_e - 0.5)).to_numpy(float)
    z1_e = (X1_e - mod_s1[0]) / mod_s1[1]
    ptrd_e = 1.0 / (1.0 + np.exp(-np.clip(z1_e @ mod_s1[2] + mod_s1[3], -25, 25)))
    thr51 = np.quantile(ptr_trd_51, (y_late == 1).mean())
    pred_dir_e = np.where(ptrd_e < thr51, 1, np.where(pbuy_e >= 0.5, 0, 2))
    print(f"  Check-only on pre-4h/D early m000-068 (n=69): exact_dec={(pred_dir_e==y_early).mean():.1%} (baseline={np.bincount(y_early).max()/len(y_early):.1%}) | B/S on 54 trades={((pred_dir_e[y_early!=1])==(y_early[y_early!=1])).mean():.1%}")
    summary["early_check_exact_dec"] = round(float((pred_dir_e == y_early).mean()) * 100, 1)
    summary["early_check_baseline"] = round(float(np.bincount(y_early).max() / len(y_early)) * 100, 1)
    summary["top_weights"] = {
        "stage1_trade_vs_hold": s1_w.head(8).round(3).to_dict(),
        "stage2_buy_vs_sell": s2_w.head(10).round(3).to_dict(),
        "stage3_60m_vs_5m": s3_w60_vs_5.head(10).round(3).to_dict(),
    }

    # Save predictions CSV for Part 2
    idx_to_dir = {0: "buy", 1: "hold", 2: "sell"}
    out_df = pd.DataFrame({
        "id": ids_late,
        "date": [K_desk[m]["date"] for m in ids_late],
        "t": [K_desk[m]["t"] for m in ids_late],
        "true_dir": [idx_to_dir[x] for x in y_late],
        "true_h": h_late,
        "v1_dir": [idx_to_dir[x] for x in preds["v1-Refit51 (62 inputs)"][0]],
        "v1_h": preds["v1-Refit51 (62 inputs)"][1],
        "l2_dir": [idx_to_dir[x] for x in l2_d],
        "l2_h": l2_h,
        "l2_pbuy": np.round(l2_pbuy, 4),
        "l2_ptrade": np.round(l2_ptrd, 4),
        "l2_ph60": np.round(l2_h_prob60, 4),
        "l2tb_dir": [idx_to_dir[x] for x in l2tb_d],
        "l2tb_h": l2tb_h,
        "knn_dir": [idx_to_dir[x] for x in preds["kNN-Clone k=7 (Desk 51)"][0]],
        "knn_h": preds["kNN-Clone k=7 (Desk 51)"][1],
        "knntb_dir": [idx_to_dir[x] for x in preds["kNN-Clone k=7 (Desk+TB)"][0]],
        "sb_dir": [idx_to_dir[x] for x in sbd],
        "sb_h": sbh,
    })
    out_df.to_csv(os.path.join(AN, "ag_clone_part1_preds_v3.csv"), index=False)
    json.dump(summary, open(os.path.join(AN, "ag_clone_part1_summary_v3.json"), "w", encoding="utf8"), indent=2)
    print("\nSaved ag_clone_part1_preds_v3.csv and ag_clone_part1_summary_v3.json.")


if __name__ == "__main__":
    main()
