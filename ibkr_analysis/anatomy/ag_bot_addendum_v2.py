"""TASK 3 ADDENDUM v2: Clarifications 8 & 9 + 18 Must-Have Plan Bot (<=20 inputs).
Strictly conforms to ADDENDUM v2 in ag_bot_prereg_v1.md:
- 18 causal Must-Have inputs (D/4h/1h forming candle SHAPE primary, band secondary) + 8-input Shape+Color minimal subset.
- Strict nested LOO inside n=96 (51 Desk + 45 SPX; reported ALL 96, EX-EDITED 90, SPX 45, SPX EX-EDITED 39).
- Clarification 8 branches: No-chase pullback entry branch (not hard gate) + Other-TF exits (5m 2-close mid loss, 1h flip, 3x 1m rejection).
- Anonymous aggregate count ONLY of clear D/4h shapes in s045-s079 (NEVER displays any individual s045-s079 moment!).
"""
import json, math, os, sys
import numpy as np
import pandas as pd

AN = r"D:\0dte\ibkr_analysis\anatomy"
IB = r"D:\0dte\ibkr_analysis"
sys.path.insert(0, AN)
import ag_bot_core_v1 as core  # noqa: E402

MUST18_COLS = [
    "D_body", "D_tail_asym", "4h_body", "4h_tail_asym", "1h_body", "1h_tail_asym",
    "htf_band", "htf_slope",
    "m1_band", "m5_mid_state",
    "m1_body", "m5_body_tail",
    "brk_net", "stretch_net", "flip_1h",
    "gap", "abs_gap", "eff_15m",
]
SHAPE8_COLS = [
    "D_body", "D_tail_asym", "4h_body", "4h_tail_asym",
    "gap", "m1_body", "m5_body_tail", "m1_band",
]
EXIT_VARIANTS = [
    "E1_fix60",
    "E2_5m2_1h",
    "E3_5m2_1h_3rej",
    "E4_nochase_5m2_1h",
    "E5_nochase_5m2_1h_3rej",
]
DIR_MAP = {"buy": 0, "hold": 1, "sell": 2}
DIR_INV = {0: "buy", 1: "hold", 2: "sell"}
SIDE_MAP = {"buy": 0, "wait": 1, "sell": 2}


def extract_18_must_haves(store: core.UnifiedSpyStore, d: str, t: int):
    """Extracts the 18 pre-registered Must-Have causal inputs plus raw 1m/5m bands & forming D/4h shape flags."""
    f78 = core.extract_78_feats(store, d, t)
    # Forming 1h candle shape (strictly < t)
    H1 = store.bars_arr(d, t, 60, 30, True)
    o1h, h1h, l1h, c1h = H1[-1, 1], H1[-1, 2], H1[-1, 3], H1[-1, 4]
    rg1h = max(h1h - l1h, 1e-9)
    body1h = (c1h - o1h) / rg1h
    uwick1h = (h1h - max(o1h, c1h)) / rg1h
    lwick1h = (min(o1h, c1h) - l1h) / rg1h

    # Forming D and 4h shapes (already forming in extract_78_feats)
    D_body = float(f78["D_body"])
    D_lw, D_uw = float(f78["D_lwick"]), float(f78["D_uwick"])
    H4_body = float(f78["4h_body"])
    H4_lw, H4_uw = float(f78["4h_lwick"]), float(f78["4h_uwick"])

    # Clear D/4h shape indicator (Clarification 9: long tail >= 0.40 & small body <= 0.40, OR gap-reversal push)
    gap = float(f78["gap"])
    clear_D_bull = (D_lw >= 0.40 and abs(D_body) <= 0.45) or (gap <= -0.15 and D_body >= 0.30)
    clear_D_bear = (D_uw >= 0.40 and abs(D_body) <= 0.45) or (gap >= 0.15 and D_body <= -0.30)
    clear_4h_bull = (H4_lw >= 0.40 and abs(H4_body) <= 0.45)
    clear_4h_bear = (H4_uw >= 0.40 and abs(H4_body) <= 0.45)

    out = {
        "D_body": D_body,
        "D_tail_asym": D_lw - D_uw,
        "4h_body": H4_body,
        "4h_tail_asym": H4_lw - H4_uw,
        "1h_body": float(body1h),
        "1h_tail_asym": float(lwick1h - uwick1h),
        "htf_band": 0.5 * (float(f78["4h_band"]) + float(f78["D_band"])),
        "htf_slope": 0.5 * (float(f78["4h_slope"]) + float(f78["D_slope"])),
        "m1_band": float(f78["1m_band"]),
        "m5_mid_state": float(f78["fail_mid_up"] - f78["fail_mid_dn"]) + float(np.clip(f78["5m_band"], -1.0, 1.0)),
        "m1_body": float(f78["1m_body"]),
        "m5_body_tail": float(f78["5m_body"]) + 0.5 * (float(f78["5m_lwick"]) - float(f78["5m_uwick"])),
        "brk_net": float(np.clip(f78["brk_hi"], -2.0, 2.0) - np.clip(f78["brk_lo"], -2.0, 2.0)),
        "stretch_net": (float(f78["n_up_str"]) - float(f78["n_dn_str"])) / 6.0,
        "flip_1h": float(f78["flip_up_1h"] - f78["flip_dn_1h"]),
        "gap": gap,
        "abs_gap": abs(gap),
        "eff_15m": float(f78["eff_15m"]),
        # Auxiliary flags (NOT fed as model inputs beyond the 18!)
        "_m5_band": float(f78["5m_band"]),
        "_clear_D": int(clear_D_bull or clear_D_bear),
        "_clear_4h": int(clear_4h_bull or clear_4h_bear),
        "_clear_any": int(clear_D_bull or clear_D_bear or clear_4h_bull or clear_4h_bear),
        "_D_long_lwick": int(D_lw >= 0.40),
        "_D_long_uwick": int(D_uw >= 0.40),
    }
    return out


def knn_probs(Xtr, ytr, Xte, k=7):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    Ztr = (Xtr - mu) / sd
    Zte = (Xte - mu) / sd
    P = np.empty((len(Zte), 3), float)
    for i in range(len(Zte)):
        dist = np.sqrt(((Ztr - Zte[i]) ** 2).sum(1))
        nn = np.argsort(dist)[:k]
        w = 1.0 / (dist[nn] + 0.15)
        for c in range(3):
            P[i, c] = w[ytr[nn] == c].sum() / w.sum()
    return P


def logit_balanced_probs(Xtr, ytr, Xte, lam=1.5, it=500, lr=0.12):
    # Class-balanced L2 multinomial logistic (prevents 74/96 Buy collapse while respecting linear boundaries)
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    Ztr, Zte = (Xtr - mu) / sd, (Xte - mu) / sd
    n = len(ytr)
    counts = np.bincount(ytr, minlength=3).astype(float)
    # Mild square-root inverse frequency balance so Wait (24/96) isn't crushed to 1/96, without over-predicting Hold
    cw = np.sqrt((n / 3.0) / np.maximum(counts, 1.0))
    sw = cw[ytr]
    sw /= sw.mean()
    W = np.zeros((Ztr.shape[1], 3))
    b = np.zeros(3)
    Y = np.eye(3)[ytr]
    for _ in range(it):
        L = Ztr @ W + b
        L -= L.max(1, keepdims=True)
        P = np.exp(L); P /= P.sum(1, keepdims=True)
        diff = (P - Y) * sw[:, None]
        W -= lr * (Ztr.T @ diff / n + lam * W)
        b -= lr * diff.mean(0)
    Lte = Zte @ W + b
    Lte -= Lte.max(1, keepdims=True)
    Pte = np.exp(Lte); Pte /= Pte.sum(1, keepdims=True)
    return Pte, (mu, sd, W, b)


def nested_loo_knn(X, y, ks=(5, 7, 9), X_extra=None, y_extra=None):
    """Strict nested LOO: for each outer i, choose k in ks maximizing inner-LOO kappa on the other n-1 moments."""
    n = len(y)
    P_out = np.zeros((n, 3), float)
    chosen_k = np.zeros(n, int)
    for i in range(n):
        tr = np.ones(n, bool); tr[i] = False
        Xtr_d, ytr_d = X[tr], y[tr]
        best_k, best_kap = ks[0], -9.0
        for k in ks:
            # Inner LOO strictly over the n-1 Desk/SPX training points
            p_in = np.zeros(len(ytr_d), int)
            for j in range(len(ytr_d)):
                m = np.ones(len(ytr_d), bool); m[j] = False
                Xij = np.vstack([Xtr_d[m], X_extra]) if X_extra is not None else Xtr_d[m]
                yij = np.concatenate([ytr_d[m], y_extra]) if y_extra is not None else ytr_d[m]
                p_in[j] = int(knn_probs(Xij, yij, Xtr_d[j:j+1], k=k).argmax(1)[0])
            kap = core.cohen_kappa(ytr_d, p_in, [0, 1, 2])
            if kap > best_kap:
                best_kap, best_k = kap, k
        chosen_k[i] = best_k
        Xf = np.vstack([Xtr_d, X_extra]) if X_extra is not None else Xtr_d
        yf = np.concatenate([ytr_d, y_extra]) if y_extra is not None else ytr_d
        P_out[i] = knn_probs(Xf, yf, X[i:i+1], k=best_k)[0]
    return P_out, chosen_k


def nested_loo_logit(X, y, lams=(0.5, 1.5, 4.0), X_extra=None, y_extra=None):
    """Strict nested LOO: for each outer i, choose lam in lams maximizing inner 5-fold CV kappa on other n-1 moments."""
    n = len(y)
    P_out = np.zeros((n, 3), float)
    chosen_lam = np.zeros(n, float)
    for i in range(n):
        tr = np.ones(n, bool); tr[i] = False
        Xtr_d, ytr_d = X[tr], y[tr]
        best_l, best_kap = lams[0], -9.0
        for lam in lams:
            p_in = np.zeros(len(ytr_d), int)
            for fk in range(5):
                va = np.arange(len(ytr_d)) % 5 == fk
                tr_in = ~va
                Xij = np.vstack([Xtr_d[tr_in], X_extra]) if X_extra is not None else Xtr_d[tr_in]
                yij = np.concatenate([ytr_d[tr_in], y_extra]) if y_extra is not None else ytr_d[tr_in]
                pr, _ = logit_balanced_probs(Xij, yij, Xtr_d[va], lam=lam, it=350)
                p_in[va] = pr.argmax(1)
            kap = core.cohen_kappa(ytr_d, p_in, [0, 1, 2])
            if kap > best_kap:
                best_kap, best_l = kap, lam
        chosen_lam[i] = best_l
        Xf = np.vstack([Xtr_d, X_extra]) if X_extra is not None else Xtr_d
        yf = np.concatenate([ytr_d, y_extra]) if y_extra is not None else ytr_d
        P_out[i] = logit_balanced_probs(Xf, yf, X[i:i+1], lam=best_l, it=500)[0][0]
    return P_out, chosen_lam


def find_nochase_pullback_entry(store: core.UnifiedSpyStore, d: str, t: int, sgn: int, b1_t: float, b5_t: float):
    """Clarification 8 no-chase branch:
    If stretched at t (sgn*max(b1,b5)>=0.8 for buy / min<=-0.8 for sell), wait up to 20m for:
      1) pullback (1m low <= 1m_mid or sgn*1m_band < 0.5), THEN
      2) confirming 1m candle closing in trade direction (sgn*(c-o) > 0 and sgn*(c-1m_mid) > 0).
    Returns (t_confirm_end, spy_px, was_stretched). If not stretched, returns (t, None, False).
    If stretched and never confirms within 20m, returns (None, None, True).
    """
    stretched = (max(b1_t, b5_t) >= 0.8) if sgn > 0 else (min(b1_t, b5_t) <= -0.8)
    if not stretched:
        return t, None, False

    i_d = store.di[d]
    prev_1m = store.BY[store.days[i_d - 1]]
    today_1m = store.BY[d]
    all_1m = np.vstack([prev_1m, today_1m])
    mid1, sd1 = core.rolling_mean_std(all_1m[:, 4], 20)
    off = len(prev_1m)
    m_to_idx = {int(mv): off + idx for idx, mv in enumerate(today_1m[:, 0].astype(int))}

    pulled_back = False
    for bar_m in range(t, min(t + 20, 955)):
        idx = m_to_idx.get(bar_m)
        if idx is None or idx < 21 or not np.isfinite(mid1[idx]):
            continue
        o_cur, h_cur, l_cur, c_cur = all_1m[idx, 1], all_1m[idx, 2], all_1m[idx, 3], all_1m[idx, 4]
        w2 = max(2.0 * sd1[idx], 1e-9)
        b1 = (c_cur - mid1[idx]) / w2
        if not pulled_back:
            pb = (l_cur <= mid1[idx] or b1 < 0.5) if sgn > 0 else (h_cur >= mid1[idx] or b1 > -0.5)
            if pb:
                pulled_back = True
            continue
        # Confirming 1m candle after pullback
        conf = (c_cur > o_cur and c_cur > mid1[idx]) if sgn > 0 else (c_cur < o_cur and c_cur < mid1[idx])
        if conf:
            return bar_m + 1, float(c_cur), True
    return None, None, True


def compute_other_tf_exit(store: core.UnifiedSpyStore, d: str, t_start: int, sgn: int, use_3rej: bool = False, cap_min: int = 60):
    """Clarifications 5 + 8 other-timeframe exit (hold through 1m stretch!):
    Exit on:
      (a) 1h forming candle flips against trade from 20-hour extreme, OR
      (b) 5m loses its 20-bar middle line AND fails to recover it (2 consecutive finished 5m closes on wrong side after being on right side), OR
      (c) [if use_3rej] 3 consecutive 1m rejections against trade (bar closes opposite OR opposing wick > 45% of range) after >= 5m.
    Returns (exit_quote_min, reason).
    """
    m_ent = t_start + 1
    max_quote_min = min(m_ent + cap_min, 959)
    i_d = store.di[d]
    prev_1m = store.BY[store.days[i_d - 1]]
    today_1m = store.BY[d]
    all_1m = np.vstack([prev_1m, today_1m])
    off = len(prev_1m)
    m_today = today_1m[:, 0].astype(int)
    m_to_idx = {int(mv): off + idx for idx, mv in enumerate(m_today)}

    prev_1h = np.vstack([store.day_arr(x, 60) for x in store.days[max(0, i_d - 30):i_d]])
    today_1h_full = store.day_arr(d, 60)

    def check_1h_flip(bar_m: int) -> bool:
        b_start = 570 + 60 * ((bar_m - 570) // 60)
        sub = today_1m[(m_today >= b_start) & (m_today <= bar_m)]
        if len(sub) == 0:
            return False
        fo, fh, fl, fc = sub[0, 1], sub[:, 2].max(), sub[:, 3].min(), sub[-1, 4]
        earlier = today_1h_full[today_1h_full[:, 0] < b_start]
        hist = np.vstack([prev_1h, earlier]) if len(earlier) else prev_1h
        if sgn > 0:
            return bool(fc < fo and fh >= hist[-19:, 2].max())
        return bool(fc > fo and fl <= hist[-19:, 3].min())

    prev_5m = np.vstack([store.day_arr(x, 5) for x in store.days[max(0, i_d - 3):i_d]])
    t5 = store.day_arr(d, 5)
    all_5m = np.vstack([prev_5m, t5])
    mid5_all, _ = core.rolling_mean_std(all_5m[:, 4], 20)
    off5 = len(prev_5m)
    end5_to_idx = {int(t5[k, 0]) + 5: off5 + k for k in range(len(t5))}

    rej_streak = 0
    for bar_m in range(t_start + 1, min(max_quote_min - 1, 959)):
        idx = m_to_idx.get(bar_m)
        if idx is None or idx < 21:
            continue
        elapsed = (bar_m + 1) - t_start

        if check_1h_flip(bar_m):
            return min(max(m_ent + 1, bar_m + 2), max_quote_min), "1h_flip"

        fin_t = bar_m + 1
        if fin_t in end5_to_idx:
            i5 = end5_to_idx[fin_t]
            if i5 >= 22 and np.isfinite(mid5_all[i5 - 2]):
                was_ok = (sgn * (all_5m[i5 - 2, 4] - mid5_all[i5 - 2])) > 0
                crossed = (sgn * (all_5m[i5 - 1, 4] - mid5_all[i5 - 1])) < 0
                still_bad = (sgn * (all_5m[i5, 4] - mid5_all[i5])) < 0
                if was_ok and crossed and still_bad:
                    return min(max(m_ent + 1, fin_t + 1), max_quote_min), "5m_mid2"

        if use_3rej and elapsed >= 5:
            o_c, h_c, l_c, c_c = all_1m[idx, 1], all_1m[idx, 2], all_1m[idx, 3], all_1m[idx, 4]
            rg = max(h_c - l_c, 1e-9)
            opp_wick = ((h_c - max(o_c, c_c)) / rg) if sgn > 0 else ((min(o_c, c_c) - l_c) / rg)
            is_rej = ((sgn * (c_c - o_c)) < 0) or (opp_wick > 0.45)
            rej_streak = (rej_streak + 1) if is_rej else 0
            if rej_streak >= 3:
                return min(max(m_ent + 1, bar_m + 2), max_quote_min), "3rej_1m"

    return max_quote_min, "cap"


def eval_5_variants_one(store, q_id, date, t, sgn, b1_t, b5_t):
    right = "C" if sgn > 0 else "P"
    st0 = core.pick_atm_strike(q_id, t + 1)
    if st0 is None:
        return None
    p1 = core.price_trade_window(q_id, t + 1, min(t + 61, 959), right, st0)
    if p1 is None:
        return None
    ex2, w2 = compute_other_tf_exit(store, date, t, sgn, use_3rej=False, cap_min=60)
    ex2_120, _ = compute_other_tf_exit(store, date, t, sgn, use_3rej=False, cap_min=120)
    ex3, w3 = compute_other_tf_exit(store, date, t, sgn, use_3rej=True, cap_min=60)
    p2 = core.price_trade_window(q_id, t + 1, ex2, right, st0)
    p2_120 = core.price_trade_window(q_id, t + 1, ex2_120, right, st0)
    p3 = core.price_trade_window(q_id, t + 1, ex3, right, st0)
    if any(x is None for x in (p2, p2_120, p3)):
        return None

    # Clarification 8 No-Chase entry branch
    t_nc, spy_px, was_str = find_nochase_pullback_entry(store, date, t, sgn, b1_t, b5_t)
    if not was_str:
        r4, r5, h4, skip_nc = p2["ret"], p3["ret"], p2["held"], 0
    elif t_nc is None:
        r4, r5, h4, skip_nc = 0.0, 0.0, 0, 1
    else:
        m_ent = t_nc + 1
        st_nc = core.pick_atm_strike(q_id, m_ent, spy_px_at_ent=spy_px)
        if st_nc is None:
            r4, r5, h4, skip_nc = 0.0, 0.0, 0, 1
        else:
            ex4, _ = compute_other_tf_exit(store, date, t_nc, sgn, use_3rej=False, cap_min=60)
            ex5, _ = compute_other_tf_exit(store, date, t_nc, sgn, use_3rej=True, cap_min=60)
            p4 = core.price_trade_window(q_id, m_ent, ex4, right, st_nc)
            p5 = core.price_trade_window(q_id, m_ent, ex5, right, st_nc)
            if p4 is None or p5 is None:
                r4, r5, h4, skip_nc = 0.0, 0.0, 0, 1
            else:
                r4, r5, h4, skip_nc = p4["ret"], p5["ret"], p4["held"], 0

    return {
        "E1_fix60": p1["ret"],
        "E2_5m2_1h": p2["ret"],
        "E3_5m2_1h_3rej": p3["ret"],
        "E4_nochase_5m2_1h": r4,
        "E5_nochase_5m2_1h_3rej": r5,
        "_e2_120": p2_120["ret"],
        "_e2_held": p2["held"],
        "_e3_held": p3["held"],
        "_was_str": int(was_str),
        "_skip_nc": int(skip_nc),
        "_e2_why": w2,
    }


def boot_kappa_ci(y_true, y_pred, seed=20261128, n_boot=10000):
    n = len(y_true)
    acc = float((y_true == y_pred).mean()) * 100.0
    kap = core.cohen_kappa(y_true, y_pred, [0, 1, 2])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    yt, yp = y_true[idx], y_pred[idx]
    a_b = (yt == yp).mean(1)
    pe = sum(((yt == c).mean(1)) * ((yp == c).mean(1)) for c in (0, 1, 2))
    k_b = np.where(1.0 - pe > 1e-9, (a_b - pe) / (1.0 - pe), 0.0)
    return dict(
        acc=round(acc, 1),
        acc_ci90=[round(float(np.percentile(a_b, 5)) * 100, 1), round(float(np.percentile(a_b, 95)) * 100, 1)],
        kappa=round(kap, 3),
        k_ci90=[round(float(np.percentile(k_b, 5)), 3), round(float(np.percentile(k_b, 95)), 3)],
        pred_mix=[int((y_pred == c).sum()) for c in (0, 1, 2)],
    )


def nested_exit_eval(R, RC, RP, own_ref, label, seed=20261128):
    N, S = R.shape
    tot = R.sum(0)
    pick = np.zeros(N, int)
    nest = np.zeros(N, float)
    for i in range(N):
        pick[i] = int(np.argmax((tot - R[i]) / (N - 1)))
        nest[i] = R[i, pick[i]]
    ins = R.mean(0)
    j_best = int(np.argmax(ins))
    counts = np.bincount(pick, minlength=S)
    picks = {EXIT_VARIANTS[k]: int(counts[k]) for k in np.argsort(-counts) if counts[k] > 0}

    rng = np.random.default_rng(seed)
    flips = rng.integers(0, 2, size=(10000, N)).astype(bool)
    rc_st, rp_st = RC[np.arange(N), pick], RP[np.arange(N), pick]
    rand_st = np.where(flips, rc_st, rp_st).mean(1)
    p95 = float(np.percentile(rand_st, 95))
    beats = float(np.mean(rand_st < nest.mean())) * 100.0
    own_m = float(own_ref.mean()) if own_ref is not None else None
    print(f"\n  [{label}] N={N}:")
    if own_m is not None:
        print(f"    Own holds   : mean={own_m:+6.2f}% | trim2={core.sym_trim(own_ref,2):+6.2f}%")
    print(f"    Fixed 60    : mean={R[:,0].mean():+6.2f}% | trim2={core.sym_trim(R[:,0],2):+6.2f}%")
    print(f"    In-sample   : {EXIT_VARIANTS[j_best]:22s} mean={ins[j_best]:+6.2f}% | trim2={core.sym_trim(R[:,j_best],2):+6.2f}% [OPTIMISTIC]")
    print(f"    NESTED LOO  : mean={nest.mean():+6.2f}% | trim2={core.sym_trim(nest,2):+6.2f}% | win={(nest>0).mean():.1%} | picks={picks} | beats rand10k={beats:.1f}% (95th={p95:+.2f}%)")
    for k, vn in enumerate(EXIT_VARIANTS):
        print(f"      {vn:22s}: mean={R[:,k].mean():+6.2f}% | trim2={core.sym_trim(R[:,k],2):+6.2f}% | win={(R[:,k]>0).mean():4.0%}")
    return dict(
        N=int(N), own_mean=round(own_m, 2) if own_m is not None else None,
        f60_mean=round(float(R[:, 0].mean()), 2), f60_trim2=round(core.sym_trim(R[:, 0], 2), 2),
        insample_best=EXIT_VARIANTS[j_best], insample_mean=round(float(ins[j_best]), 2),
        insample_trim2=round(core.sym_trim(R[:, j_best], 2), 2),
        nested_mean=round(float(nest.mean()), 2), nested_trim2=round(core.sym_trim(nest, 2), 2),
        picks=picks, rand95=round(p95, 2), beats_rand=round(beats, 1),
        all5={EXIT_VARIANTS[k]: dict(mean=round(float(R[:, k].mean()), 2), trim2=round(core.sym_trim(R[:, k], 2), 2), win=round(float((R[:, k] > 0).mean()) * 100, 1)) for k in range(S)},
    )


def main():
    store = core.UnifiedSpyStore()
    df_main, df_tb = core.load_all_moments()
    Qmap = core.load_quotes_map()
    n = len(df_main)

    F_main = pd.DataFrame([extract_18_must_haves(store, r.date, int(r.t)) for r in df_main.itertuples()]).fillna(0.0)
    F_tb = pd.DataFrame([extract_18_must_haves(store, r.date, int(r.t)) for r in df_tb.itertuples()]).fillna(0.0)

    # Anonymous aggregate count ONLY for fresh s045-s079 (NEVER print individual s045-s079 moments!)
    K_spx = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json")))
    fresh_feats = [extract_18_must_haves(store, K_spx[f"s{i:03d}"]["date"], int(K_spx[f"s{i:03d}"]["t"])) for i in range(45, 80)]
    F_fresh = pd.DataFrame(fresh_feats)
    fresh_counts = dict(
        n_fresh=len(F_fresh),
        clear_D=int(F_fresh["_clear_D"].sum()),
        clear_4h=int(F_fresh["_clear_4h"].sum()),
        clear_any=int(F_fresh["_clear_any"].sum()),
        D_long_lwick=int(F_fresh["_D_long_lwick"].sum()),
        D_long_uwick=int(F_fresh["_D_long_uwick"].sum()),
    )
    print(f"Anonymous shape count on fresh s045-s079 (n={fresh_counts['n_fresh']}): clear_D={fresh_counts['clear_D']}, clear_4h={fresh_counts['clear_4h']}, clear_D_or_4h={fresh_counts['clear_any']} (D_long_lwick={fresh_counts['D_long_lwick']}, D_long_uwick={fresh_counts['D_long_uwick']})")
    print(f"Reference shape count on training 96: clear_D={int(F_main['_clear_D'].sum())}/96, clear_D_or_4h={int(F_main['_clear_any'].sum())}/96")

    X18 = F_main[MUST18_COLS].to_numpy(float)
    X8 = F_main[SHAPE8_COLS].to_numpy(float)
    X18_tb = F_tb[MUST18_COLS].to_numpy(float)
    X8_tb = F_tb[SHAPE8_COLS].to_numpy(float)

    y_click = np.array([DIR_MAP[d] for d in df_main.dir], int)
    y_plan_s = np.array([SIDE_MAP[d] for d in df_main.side], int)
    y_tb_click = np.array([DIR_MAP[d] for d in df_tb.dir], int)

    # ================= PART 1: STRICT NESTED LOO ON 96 (AS-CLICKED & PARSED SIDE) =================
    print("\n================ ADDENDUM PART 1: STRICT NESTED LOO AGREEMENT (n=96, bar kappa >= +0.338, v1+rules = +0.249) ================")
    m_un90 = (~df_main.edited).values
    m_spx45 = (df_main.src == "spx").values
    m_spx39 = m_spx45 & m_un90

    P_knn8, k_knn8 = nested_loo_knn(X8, y_click, ks=(5, 7, 9))
    P_knn18, k_knn18 = nested_loo_knn(X18, y_click, ks=(5, 7, 9))
    P_knn18_tb, k_knn18_tb = nested_loo_knn(X18, y_click, ks=(5, 7, 9), X_extra=X18_tb, y_extra=y_tb_click)
    P_log18, l_log18 = nested_loo_logit(X18, y_click, lams=(0.5, 1.5, 4.0))
    P_log18_tb, l_log18_tb = nested_loo_logit(X18, y_click, lams=(0.5, 1.5, 4.0), X_extra=X18_tb, y_extra=y_tb_click)
    P_hyb18 = 0.5 * (P_knn18 + P_log18)
    P_hyb18_tb = 0.5 * (P_knn18_tb + P_log18_tb)

    models_p = {
        "kNN-ShapeColor (8 in)": P_knn8,
        "kNN-MustHave (18 in)": P_knn18,
        "kNN-MustHave (18+TB)": P_knn18_tb,
        "Logit-MustHave (18 in)": P_log18,
        "Logit-MustHave (18+TB)": P_log18_tb,
        "Hybrid-MustHave (18)": P_hyb18,
        "Hybrid-MustHave (18+TB)": P_hyb18_tb,
    }
    agree_summary = {}
    for mname, P in models_p.items():
        pred = P.argmax(1)
        r96 = boot_kappa_ci(y_click, pred)
        r90 = boot_kappa_ci(y_click[m_un90], pred[m_un90])
        r45 = boot_kappa_ci(y_click[m_spx45], pred[m_spx45])
        r39 = boot_kappa_ci(y_click[m_spx39], pred[m_spx39])
        r_ps = boot_kappa_ci(y_plan_s, pred)
        agree_summary[mname] = dict(all96=r96, uned90=r90, spx45=r45, spx39=r39, parsed_side96=r_ps)
        print(f"  {mname:24s} | ALL96: acc={r96['acc']:4.1f}% k={r96['kappa']:+.3f} {r96['k_ci90']} mix={r96['pred_mix']} | "
              f"Uned90 k={r90['kappa']:+.3f} | SPX45 k={r45['kappa']:+.3f} | SPX39 k={r39['kappa']:+.3f} | PlanSide96 k={r_ps['kappa']:+.3f}")

    print(f"  Nested hyperparameter picks: kNN-Shape8 k={pd.Series(k_knn8).value_counts().to_dict()} | kNN-18 k={pd.Series(k_knn18).value_counts().to_dict()} | Logit-18 lam={pd.Series(l_log18).value_counts().to_dict()}")

    # Full-96 Logit-MustHave weights (plain words explanation)
    _, mod18 = logit_balanced_probs(X18, y_click, X18[:1], lam=1.5)
    w_bs = pd.Series(mod18[2][:, 0] - mod18[2][:, 2], index=MUST18_COLS).sort_values(key=np.abs, ascending=False)
    w_wt = pd.Series(mod18[2][:, 1] - 0.5 * (mod18[2][:, 0] + mod18[2][:, 2]), index=MUST18_COLS).sort_values(key=np.abs, ascending=False)
    print("\n--- What 18-Input Must-Have Bot Learned (Full-96 Standardized Weights) ---")
    print("  Buy (+) vs Sell (-):", w_bs.head(10).round(3).to_dict())
    print("  Hold (+) vs Trade (-):", w_wt.head(8).round(3).to_dict())

    # ================= PART 2: CLARIFICATION 8 EXITS & NO-CHASE BRANCH ON REAL OPTIONS =================
    print("\n================ ADDENDUM PART 2: CLARIFICATION 8 PLAN EXITS (OTHER-TF + NO-CHASE, NaN bid=$0) ================")
    money_summary = {}

    def eval_money_source(tag, pred_arr, is_owner=False):
        rows = []
        for i, r in enumerate(df_main.itertuples()):
            sh = int(pred_arr[i])
            if sh == 1:
                continue
            q = Qmap.get(r.id)
            if q is None:
                continue
            t = int(r.t)
            b1_t, b5_t = float(F_main.loc[i, "m1_band"]), float(F_main.loc[i, "_m5_band"])
            resC = eval_5_variants_one(store, q, r.date, t, +1, b1_t, b5_t)
            resP = eval_5_variants_one(store, q, r.date, t, -1, b1_t, b5_t)
            if resC is None or resP is None:
                continue
            ch = resC if sh == 0 else resP
            own_r = np.nan
            if is_owner:
                st0 = core.pick_atm_strike(q, t + 1)
                po = core.price_trade_window(q, t + 1, min(t + 1 + int(r.horizon), 959), "C" if sh == 0 else "P", st0)
                if po is not None:
                    own_r = po["ret"]
            rows.append(dict(
                id=r.id, src=r.src, edited=r.edited, own_r=own_r,
                e2_120=ch["_e2_120"], e2_held=ch["_e2_held"], e3_held=ch["_e3_held"],
                was_str=ch["_was_str"], skip_nc=ch["_skip_nc"], e2_why=ch["_e2_why"],
                R=[ch[v] for v in EXIT_VARIANTS],
                RC=[resC[v] for v in EXIT_VARIANTS],
                RP=[resP[v] for v in EXIT_VARIANTS],
            ))
        M = pd.DataFrame(rows)
        print(f"\n>>> Source: {tag} (total priced={len(M)}, stretched at t={int(M.was_str.sum())}, no-chase skipped={int(M.skip_nc.sum())}, med_held E2={np.median(M.e2_held):.1f}m / E3={np.median(M.e3_held):.1f}m, E2_120m={M.e2_120.mean():+.2f}%)")
        out = {}
        for sn, mask in [("Pooled ALL", np.ones(len(M), bool)), ("Pooled EX-EDITED", ~M.edited.values), ("SPX EX-EDITED", ((M.src == "spx") & (~M.edited)).values)]:
            sub = M[mask]
            if len(sub) < 5:
                continue
            R = np.vstack(sub.R.values)
            RC = np.vstack(sub.RC.values)
            RP = np.vstack(sub.RP.values)
            own_ref = sub.own_r.to_numpy(float) if (is_owner and np.isfinite(sub.own_r).all()) else None
            out[sn] = nested_exit_eval(R, RC, RP, own_ref, f"{tag} | {sn}")
        money_summary[tag] = out
        return M

    M_own = eval_money_source("Owner Clicked Calls", y_click, is_owner=True)
    eval_money_source("kNN-ShapeColor (8 in)", P_knn8.argmax(1))
    eval_money_source("kNN-MustHave (18 in)", P_knn18.argmax(1))
    eval_money_source("Logit-MustHave (18 in)", P_log18.argmax(1))
    eval_money_source("Hybrid-MustHave (18+TB)", P_hyb18_tb.argmax(1))

    # Manual 5-trade verification on SPX desk (Owner calls)
    print("\n--- Manual 5-Trade Verification (SPX desk, Clarif 8 exits) ---")
    for r in M_own[M_own.src == "spx"].head(5).itertuples():
        print(f"  {r.id}: own={r.own_r:+.1f}% | fix60={r.R[0]:+.1f}% | E2_5m2_1h={r.R[1]:+.1f}% ({r.e2_held}m, {r.e2_why}) | E3_3rej={r.R[2]:+.1f}% ({r.e3_held}m) | E4_nochase={r.R[3]:+.1f}% (str={r.was_str}, skip={r.skip_nc})")

    json.dump(dict(
        fresh_s045_s079_anon_shape_counts=fresh_counts,
        agreement=agree_summary,
        money=money_summary,
        weights_18=dict(buy_vs_sell=w_bs.round(3).to_dict(), hold_vs_trade=w_wt.round(3).to_dict()),
        hyper_picks=dict(
            knn8_k=pd.Series(k_knn8).value_counts().to_dict(),
            knn18_k=pd.Series(k_knn18).value_counts().to_dict(),
            knn18tb_k=pd.Series(k_knn18_tb).value_counts().to_dict(),
            log18_lam=pd.Series(l_log18).value_counts().to_dict(),
            log18tb_lam=pd.Series(l_log18_tb).value_counts().to_dict(),
        ),
    ), open(os.path.join(AN, "ag_bot_addendum_v2_summary.json"), "w", encoding="utf8"), indent=2)
    print("\nSaved ag_bot_addendum_v2_summary.json.")


if __name__ == "__main__":
    main()
