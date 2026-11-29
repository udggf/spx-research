"""TASK 3 PART 2: Multi-Branch Plan Bot (Clarification 6) trained on notes + buttons.
Strictly conforms to ag_bot_prereg_v1.md:
- 3-part parsed Plan: (side, entry_mode, exit_plan) on 96 full-screen moments (51 Desk + 45 SPX; also ex-6-edited 90 / 39).
- 3 model families: kNN-Plan (k=5), Logit-Plan (L2=1.0), StumpBoost-Plan (20 rounds depth-1), plus +TB check.
- Part-by-part agreement + Cohen's kappa + 10,000-rep bootstrap 90% CIs.
- Real-option money via Nested LOO across 8 pre-registered plan-execution variants + 10,000 random-direction runs + symmetric trim.
"""
import json, math, os, sys
import numpy as np
import pandas as pd

AN = r"D:\0dte\ibkr_analysis\anatomy"
sys.path.insert(0, AN)
import ag_bot_core_v1 as core  # noqa: E402

PLAN_VARIANTS = [
    "P1_direct_fix60",
    "P2_direct_rev1m",
    "P3_direct_rev1m_profit",
    "P4_direct_rev5m",
    "P5_branch_rev1m_5m",
    "P6_branch_rev5m_fix60",
    "P7_branch_2rej",
    "P8_branch_clarif4b",
]
SIDE_MAP = {"buy": 0, "wait": 1, "sell": 2}
SIDE_INV = {0: "buy", 1: "wait", 2: "sell"}
ENT_MAP = {"now": 0, "confirm_1m": 1, "wait": 2}
ENT_INV = {0: "now", 1: "confirm_1m", 2: "wait"}
EX_MAP = {"rev_tight": 0, "rev_room": 1, "wait": 2}
EX_INV = {0: "rev_tight", 1: "rev_room", 2: "wait"}


def fit_multi_logit(Xtr, ytr, Xte, K=3, lam=1.0, it=500, lr=0.12):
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


def fit_bin_logit(Xtr, ytr, Xte, lam=1.5, it=500, lr=0.12):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    Ztr, Zte = (Xtr - mu) / sd, (Xte - mu) / sd
    w = np.zeros(Ztr.shape[1])
    p0 = float(np.clip(ytr.mean(), 0.05, 0.95))
    b = math.log(p0 / (1.0 - p0))
    n = len(ytr)
    for _ in range(it):
        p = 1.0 / (1.0 + np.exp(-np.clip(Ztr @ w + b, -25, 25)))
        w -= lr * (Ztr.T @ (p - ytr) / n + lam * w)
        b -= lr * (p - ytr).mean()
    pte = 1.0 / (1.0 + np.exp(-np.clip(Zte @ w + b, -25, 25)))
    return pte, (mu, sd, w, b)


def fit_stump_boost(Xtr, ytr, Xte, n_rounds=20, lr=0.2, min_leaf=6):
    p0 = float(np.clip(ytr.mean(), 0.05, 0.95))
    f0 = math.log(p0 / (1.0 - p0))
    ftr = np.full(len(ytr), f0)
    fte = np.full(len(Xte), f0)
    n, d = Xtr.shape
    qs = np.quantile(Xtr, np.linspace(0.15, 0.85, 9), axis=0)
    L_all = Xtr[:, None, :] <= qs[None, :, :]
    nL = L_all.sum(0).astype(float)
    nR = float(n) - nL
    valid = (nL >= min_leaf) & (nR >= min_leaf)
    if not valid.any():
        return 1.0 / (1.0 + np.exp(-fte))
    nLs = np.where(valid, nL, 1.0)
    nRs = np.where(valid, nR, 1.0)
    Lf = L_all.astype(float)
    for _ in range(n_rounds):
        ptr = 1.0 / (1.0 + np.exp(-np.clip(ftr, -20, 20)))
        res = ytr - ptr
        sumL = np.einsum("i,iqd->qd", res, Lf)
        sumR = res.sum() - sumL
        gain = np.where(valid, (sumL ** 2) / nLs + (sumR ** 2) / nRs, -1.0)
        qb, jb = np.unravel_index(np.argmax(gain), gain.shape)
        if gain[qb, jb] < 0.0:
            break
        thr = qs[qb, jb]
        vL, vR = sumL[qb, jb] / nLs[qb, jb], sumR[qb, jb] / nRs[qb, jb]
        hess = max(float(np.mean(ptr * (1.0 - ptr))), 0.05)
        sL, sR = np.clip(vL / hess, -2.0, 2.0), np.clip(vR / hess, -2.0, 2.0)
        ftr += lr * np.where(Xtr[:, jb] <= thr, sL, sR)
        fte += lr * np.where(Xte[:, jb] <= thr, sL, sR)
    return 1.0 / (1.0 + np.exp(-np.clip(fte, -20, 20)))


def build_entry_X(F):
    return pd.DataFrame({
        "abs_gap": F["abs_gap"],
        "max_str": np.maximum(F["n_up_str"], F["n_dn_str"]),
        "tf_disp": F["tf_disp"],
        "eff_5m": F["eff_5m"],
        "eff_15m": F["eff_15m"],
        "fail_mid": np.maximum(F["fail_mid_dn"], F["fail_mid_up"]),
        "flip_1h": np.maximum(F["flip_dn_1h"], F["flip_up_1h"]),
        "stopped": np.maximum(F["ll_stopped"], F["hh_stopped"]),
        "abs_1m_body": F["1m_body"].abs(),
        "abs_5m_body": F["5m_body"].abs(),
        "abs_1m_band": F["1m_band"].abs(),
        "abs_D_band": F["D_band"].abs(),
        "tod": F["tod"],
    }).to_numpy(float)


def build_exit_X(F, sgn):
    sgn = np.asarray(sgn, float)
    b1, b5, bD = F["1m_band"].values, F["5m_band"].values, F["D_band"].values
    room_dir = np.where(
        sgn > 0,
        ((np.maximum(b1, b5) > 0.8) & (bD < 0.0)).astype(float),
        ((np.minimum(b1, b5) < -0.8) & (bD > 0.0)).astype(float),
    )
    short_ext = np.where(sgn > 0, np.maximum(b1, b5), -np.minimum(b1, b5))
    return pd.DataFrame({
        "D_band_dir": sgn * bD,
        "4h_band_dir": sgn * F["4h_band"].values,
        "1h_band_dir": sgn * F["1h_band"].values,
        "5m_band_dir": sgn * b5,
        "1m_band_dir": sgn * b1,
        "room_dir": room_dir,
        "room_cont": short_ext - sgn * bD,
        "brk_dir": np.where(sgn > 0, F["brk_hi"].values, F["brk_lo"].values),
        "D_slope_dir": sgn * F["D_slope"].values,
        "4h_slope_dir": sgn * F["4h_slope"].values,
        "1h_slope_dir": sgn * F["1h_slope"].values,
        "eff_5m": F["eff_5m"].values,
        "eff_15m": F["eff_15m"].values,
        "tod": F["tod"].values,
        "abs_gap": F["abs_gap"].values,
    }).to_numpy(float)


def eval_plan_metrics(y_s, y_e, y_x, p_s, p_e, p_x, mask=None, seed=20261128, n_boot=10000):
    if mask is not None:
        y_s, y_e, y_x = y_s[mask], y_e[mask], y_x[mask]
        p_s, p_e, p_x = p_s[mask], p_e[mask], p_x[mask]
    n = len(y_s)
    full_t = y_s * 100 + y_e * 10 + y_x
    full_p = p_s * 100 + p_e * 10 + p_x
    s_acc = float((y_s == p_s).mean())
    e_acc = float((y_e == p_e).mean())
    x_acc = float((y_x == p_x).mean())
    f_acc = float((full_t == full_p).mean())
    ks = core.cohen_kappa(y_s, p_s, [0, 1, 2])
    ke = core.cohen_kappa(y_e, p_e, [0, 1, 2])
    kx = core.cohen_kappa(y_x, p_x, [0, 1, 2])
    kf = core.cohen_kappa(full_t, full_p, sorted(set(full_t.tolist()) | set(full_p.tolist())))

    # Conditional accuracy where true side is a trade (y_s != 1) and both trade
    bt = (y_s != 1) & (p_s != 1)
    bs_both = float((y_s[bt] == p_s[bt]).mean()) if bt.any() else np.nan
    ent_both = float((y_e[bt] == p_e[bt]).mean()) if bt.any() else np.nan
    ex_both = float((y_x[bt] == p_x[bt]).mean()) if bt.any() else np.nan

    # Vectorized 10,000-rep bootstrap 90% CI
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    ys_b, ps_b = y_s[idx], p_s[idx]
    ye_b, pe_b = y_e[idx], p_e[idx]
    yx_b, px_b = y_x[idx], p_x[idx]
    ft_b, fp_b = full_t[idx], full_p[idx]

    bs_acc = (ys_b == ps_b).mean(1)
    bf_acc = (ft_b == fp_b).mean(1)
    pe_s = sum(((ys_b == c).mean(1)) * ((ps_b == c).mean(1)) for c in (0, 1, 2))
    bk_s = np.where(1.0 - pe_s > 1e-9, (bs_acc - pe_s) / (1.0 - pe_s), 0.0)
    be_acc = (ye_b == pe_b).mean(1)
    pe_e = sum(((ye_b == c).mean(1)) * ((pe_b == c).mean(1)) for c in (0, 1, 2))
    bk_e = np.where(1.0 - pe_e > 1e-9, (be_acc - pe_e) / (1.0 - pe_e), 0.0)
    bx_acc = (yx_b == px_b).mean(1)
    pe_x = sum(((yx_b == c).mean(1)) * ((px_b == c).mean(1)) for c in (0, 1, 2))
    bk_x = np.where(1.0 - pe_x > 1e-9, (bx_acc - pe_x) / (1.0 - pe_x), 0.0)

    def ci_p(a): return [round(float(np.percentile(a, 5)) * 100, 1), round(float(np.percentile(a, 95)) * 100, 1)]
    def ci_k(a): return [round(float(np.percentile(a, 5)), 3), round(float(np.percentile(a, 95)), 3)]

    return dict(
        n=int(n),
        side_acc=round(s_acc * 100, 1), side_ci90=ci_p(bs_acc), side_k=round(ks, 3), side_k_ci90=ci_k(bk_s),
        ent_acc=round(e_acc * 100, 1), ent_k=round(ke, 3), ent_k_ci90=ci_k(bk_e),
        ex_acc=round(x_acc * 100, 1), ex_k=round(kx, 3), ex_k_ci90=ci_k(bk_x),
        full_acc=round(f_acc * 100, 1), full_ci90=ci_p(bf_acc), full_k=round(kf, 3),
        n_both=int(bt.sum()), bs_both=round(bs_both * 100, 1) if np.isfinite(bs_both) else None,
        ent_both=round(ent_both * 100, 1) if np.isfinite(ent_both) else None,
        ex_both=round(ex_both * 100, 1) if np.isfinite(ex_both) else None,
        n_pred_wait=int((p_s == 1).sum()), n_pred_conf=int((p_e == 1).sum()),
    )


def eval_plan_money_one(store, q_id, date, t, sgn, entry_mode, confirm_type, exit_plan):
    """Computes returns for all 8 pre-registered plan variants on ONE (moment, direction sgn) leg.
    Returns dict {variant: ret_pct} (skipped conditional trades = 0.0), or None if no valid t+1 quote.
    """
    right = "C" if sgn > 0 else "P"
    strike0 = core.pick_atm_strike(q_id, t + 1)
    if strike0 is None:
        return None
    p_f60 = core.price_trade_window(q_id, t + 1, min(t + 61, 959), right, strike0)
    if p_f60 is None:
        return None

    # Direct variants (P1..P4)
    ex_r1, _ = core.compute_exit_minute(store, date, t, sgn, "rev1m", cap_min=60)
    ex_rp, _ = core.compute_exit_minute(store, date, t, sgn, "rev1m_profit", cap_min=60)
    ex_r5, _ = core.compute_exit_minute(store, date, t, sgn, "rev5m", cap_min=60)
    p_r1 = core.price_trade_window(q_id, t + 1, ex_r1, right, strike0)
    p_rp = core.price_trade_window(q_id, t + 1, ex_rp, right, strike0)
    p_r5 = core.price_trade_window(q_id, t + 1, ex_r5, right, strike0)

    # Branch entry: immediate if entry_mode == 'now', else wait <=15m for 1m confirmation
    if entry_mode == "confirm_1m":
        ctype = confirm_type if confirm_type in ("break_hl", "reclaim_mid") else "claude"
        t_ent_start, spy_px = core.find_confirm_1m_entry(store, date, t, sgn, ctype)
        if t_ent_start is None:
            branch_rets = {k: 0.0 for k in PLAN_VARIANTS[4:]}
            return {
                "P1_direct_fix60": p_f60["ret"],
                "P2_direct_rev1m": p_r1["ret"],
                "P3_direct_rev1m_profit": p_rp["ret"],
                "P4_direct_rev5m": p_r5["ret"],
                **branch_rets,
                "_skipped": 1,
            }
        m_ent = t_ent_start + 1
        st_b = core.pick_atm_strike(q_id, m_ent, spy_px_at_ent=spy_px)
        if st_b is None:
            branch_rets = {k: 0.0 for k in PLAN_VARIANTS[4:]}
            return {
                "P1_direct_fix60": p_f60["ret"],
                "P2_direct_rev1m": p_r1["ret"],
                "P3_direct_rev1m_profit": p_rp["ret"],
                "P4_direct_rev5m": p_r5["ret"],
                **branch_rets,
                "_skipped": 1,
            }
    else:
        t_ent_start, m_ent, st_b = t, t + 1, strike0

    # Branch exits (P5..P8)
    # P5: rev_tight -> rev1m_profit, rev_room -> rev5m
    m5 = "rev1m_profit" if exit_plan == "rev_tight" else "rev5m"
    ex5, _ = core.compute_exit_minute(store, date, t_ent_start, sgn, m5, cap_min=60)
    p5 = core.price_trade_window(q_id, m_ent, ex5, right, st_b)

    # P6: rev_tight -> rev5m, rev_room -> fix60 (or 1h flip? prereg says fix60 or 1h flip; keep pure fix60 cap on rev_room)
    if exit_plan == "rev_tight":
        ex6, _ = core.compute_exit_minute(store, date, t_ent_start, sgn, "rev5m", cap_min=60)
    else:
        ex6 = min(m_ent + 60, 959)
    p6 = core.price_trade_window(q_id, m_ent, ex6, right, st_b)

    # P7: rev_tight -> rev2rej, rev_room -> rev5m
    m7 = "rev2rej" if exit_plan == "rev_tight" else "rev5m"
    ex7, _ = core.compute_exit_minute(store, date, t_ent_start, sgn, m7, cap_min=60)
    p7 = core.price_trade_window(q_id, m_ent, ex7, right, st_b)

    # P8: clarif4b (30m vs 60m)
    ex8, _ = core.compute_exit_minute(store, date, t_ent_start, sgn, "clarif4b", cap_min=60)
    p8 = core.price_trade_window(q_id, m_ent, ex8, right, st_b)

    if any(px is None for px in (p5, p6, p7, p8)):
        return None
    return {
        "P1_direct_fix60": p_f60["ret"],
        "P2_direct_rev1m": p_r1["ret"],
        "P3_direct_rev1m_profit": p_rp["ret"],
        "P4_direct_rev5m": p_r5["ret"],
        "P5_branch_rev1m_5m": p5["ret"],
        "P6_branch_rev5m_fix60": p6["ret"],
        "P7_branch_2rej": p7["ret"],
        "P8_branch_clarif4b": p8["ret"],
        "_skipped": 0,
    }


def nested_money_eval(R, RC, RP, own_ref, label, seed=20261128):
    N, S = R.shape
    if N < 5:
        return dict(N=int(N), error="too_few")
    tot = R.sum(0)
    pick = np.zeros(N, int)
    nest = np.zeros(N, float)
    for i in range(N):
        pick[i] = int(np.argmax((tot - R[i]) / (N - 1)))
        nest[i] = R[i, pick[i]]

    ins_means = R.mean(0)
    j_best = int(np.argmax(ins_means))
    j_f60 = 0
    counts = np.bincount(pick, minlength=S)
    sel_freq = {PLAN_VARIANTS[k]: int(counts[k]) for k in np.argsort(-counts) if counts[k] > 0}
    modal_name = PLAN_VARIANTS[int(np.argmax(counts))]

    rng = np.random.default_rng(seed)
    flips = rng.integers(0, 2, size=(10000, N)).astype(bool)
    rc_st = RC[np.arange(N), pick]
    rp_st = RP[np.arange(N), pick]
    rand_st = np.where(flips, rc_st, rp_st).mean(1)
    # Full nested random-dir
    rand_fn = np.empty(10000, float)
    for b in range(10000):
        M = np.where(flips[b][:, None], RC, RP)
        pk = np.argmax(M.sum(0)[None, :] - M, axis=1)
        rand_fn[b] = M[np.arange(N), pk].mean()

    nest_m = float(nest.mean())
    nest_t = core.sym_trim(nest, 2)
    f60_m = float(R[:, j_f60].mean())
    f60_t = core.sym_trim(R[:, j_f60], 2)
    p95 = float(np.percentile(rand_st, 95))
    beat_p = float(np.mean(rand_st < nest_m)) * 100.0
    p95_fn = float(np.percentile(rand_fn, 95))
    beat_fn = float(np.mean(rand_fn < nest_m)) * 100.0

    own_m = float(own_ref.mean()) if own_ref is not None else None
    passed = bool(
        (own_m is None or nest_m > own_m) and
        nest_m > f60_m and
        nest_m > p95 and
        nest_t > 0.0
    )

    print(f"\n  [{label}] N={N}:")
    if own_m is not None:
        print(f"    Owner own holds  : mean={own_m:+6.2f}% | trim2={core.sym_trim(own_ref,2):+6.2f}%")
    print(f"    Fixed 60 (P1)    : mean={f60_m:+6.2f}% | trim2={f60_t:+6.2f}% | win={(R[:,0]>0).mean():.1%}")
    print(f"    In-sample BEST   : {PLAN_VARIANTS[j_best]:22s} mean={ins_means[j_best]:+6.2f}% | trim2={core.sym_trim(R[:,j_best],2):+6.2f}% [OPTIMISTIC]")
    print(f"    NESTED LOO (OOS) : mean={nest_m:+6.2f}% | trim2={nest_t:+6.2f}% | med={np.median(nest):+6.2f}% | win={(nest>0).mean():.1%} | picks={sel_freq}")
    print(f"    Random-dir 10k   : stitched 95th={p95:+6.2f}% (beats {beat_p:.1f}%) | full-nest 95th={p95_fn:+6.2f}% (beats {beat_fn:.1f}%) | PASS={passed}")
    for k, vn in enumerate(PLAN_VARIANTS):
        print(f"      {vn:22s}: mean={R[:,k].mean():+6.2f}% | trim2={core.sym_trim(R[:,k],2):+6.2f}% | win={(R[:,k]>0).mean():4.0%}")

    return dict(
        N=int(N), own_mean=round(own_m, 2) if own_m is not None else None,
        f60_mean=round(f60_m, 2), f60_trim2=round(f60_t, 2),
        insample_best=PLAN_VARIANTS[j_best], insample_mean=round(float(ins_means[j_best]), 2),
        insample_trim2=round(core.sym_trim(R[:, j_best], 2), 2),
        nested_mean=round(nest_m, 2), nested_trim2=round(nest_t, 2),
        nested_med=round(float(np.median(nest)), 2), nested_win=round(float((nest > 0).mean()) * 100, 1),
        picks=sel_freq, modal=modal_name,
        rand95_stitched=round(p95, 2), beats_stitched=round(beat_p, 1),
        rand95_fullnest=round(p95_fn, 2), beats_fullnest=round(beat_fn, 1),
        PASS=passed,
        all8={PLAN_VARIANTS[k]: dict(mean=round(float(R[:, k].mean()), 2), trim2=round(core.sym_trim(R[:, k], 2), 2), win=round(float((R[:, k] > 0).mean()) * 100, 1)) for k in range(S)},
    )


def main():
    store = core.UnifiedSpyStore()
    df_main, df_tb = core.load_all_moments()
    Qmap = core.load_quotes_map()
    n = len(df_main)

    print("================ PARSED OWNER PLANS SUMMARY (n=96: 51 Desk + 45 SPX) ================")
    for tag, sub in [("Pooled 96", df_main), ("SPX 45", df_main[df_main.src == "spx"]), ("SPX ex-edited 39", df_main[(df_main.src == "spx") & (~df_main.edited)]), ("Desk 51", df_main[df_main.src == "desk"])]:
        print(f"  {tag:18s}: side={sub.side.value_counts().to_dict()} | entry={sub.entry_mode.value_counts().to_dict()} | exit={sub.exit_plan.value_counts().to_dict()}")
    print("  Parsed confirm_1m ids:", list(df_main[df_main.entry_mode == "confirm_1m"].id))

    F78 = pd.DataFrame([core.extract_78_feats(store, r.date, int(r.t)) for r in df_main.itertuples()]).fillna(0.0)
    F78_tb = pd.DataFrame([core.extract_78_feats(store, r.date, int(r.t)) for r in df_tb.itertuples()]).fillna(0.0)
    X78 = F78.to_numpy(float)
    X78_tb = F78_tb.to_numpy(float)
    X_ent = build_entry_X(F78)
    X_ent_tb = build_entry_X(F78_tb)

    y_s = np.array([SIDE_MAP[v] for v in df_main.side], int)
    y_e = np.array([ENT_MAP[v] for v in df_main.entry_mode], int)
    y_x = np.array([EX_MAP[v] for v in df_main.exit_plan], int)
    y_s_tb = np.array([SIDE_MAP[v] for v in df_tb.side], int)
    y_e_tb = np.array([ENT_MAP[v] for v in df_tb.entry_mode], int)

    model_preds = {}
    knn_neighbors_log = {}

    # 1. Baselines: Majority & Random-in-Mix (10k)
    maj_s = np.array([int(pd.Series(np.delete(y_s, i)).mode().iloc[0]) for i in range(n)])
    maj_e = np.where(maj_s == 1, 2, 0)
    maj_x = np.where(maj_s == 1, 2, 1)
    model_preds["Majority Baseline"] = (maj_s, maj_e, maj_x)

    # 2. Family 1: kNN-Plan (k=5, standardized L2) — Pooled 96 AND Pooled 96 + TB 30
    for tag, use_tb in [("kNN-Plan k=5 (96)", False), ("kNN-Plan k=5 (96+TB)", True)]:
        ps, pe, px = np.zeros(n, int), np.zeros(n, int), np.zeros(n, int)
        for i in range(n):
            tr = np.ones(n, bool); tr[i] = False
            if not use_tb:
                Xtr, ys_tr, ye_tr, yx_tr = X78[tr], y_s[tr], y_e[tr], y_x[tr]
                id_tr = df_main.id.values[tr]
            else:
                Xtr = np.vstack([X78[tr], X78_tb])
                ys_tr = np.concatenate([y_s[tr], y_s_tb])
                ye_tr = np.concatenate([y_e[tr], y_e_tb])
                yx_tr = np.concatenate([y_x[tr], np.full(len(y_s_tb), -1, int)])
                id_tr = np.concatenate([df_main.id.values[tr], df_tb.id.values])
            mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
            Ztr = (Xtr - mu) / sd
            zte = (X78[i] - mu) / sd
            dist = np.sqrt(((Ztr - zte) ** 2).sum(1))
            nn = np.argsort(dist)[:5]
            w = 1.0 / (dist[nn] + 0.1)
            scores_s = np.array([w[ys_tr[nn] == c].sum() for c in range(3)])
            s_hat = int(np.argmax(scores_s))
            ps[i] = s_hat
            if s_hat == 1:
                pe[i], px[i] = 2, 2
            else:
                # Among traded neighbors in top-k (fallback to top-5 traded overall)
                m_t = ys_tr[nn] != 1
                if m_t.any():
                    nn_e, w_e = nn[m_t], w[m_t]
                else:
                    trd_idx = np.where(ys_tr != 1)[0]
                    nn_e = trd_idx[np.argsort(dist[trd_idx])[:5]]
                    w_e = 1.0 / (dist[nn_e] + 0.1)
                pe[i] = 1 if w_e[ye_tr[nn_e] == 1].sum() > w_e[ye_tr[nn_e] == 0].sum() else 0

                # Exit plan among traded non-TB neighbors (yx_tr in {0, 1})
                m_x = (ys_tr[nn] != 1) & (yx_tr[nn] >= 0)
                if m_x.any():
                    nn_x, w_x = nn[m_x], w[m_x]
                else:
                    trd_x = np.where((ys_tr != 1) & (yx_tr >= 0))[0]
                    nn_x = trd_x[np.argsort(dist[trd_x])[:5]]
                    w_x = 1.0 / (dist[nn_x] + 0.1)
                px[i] = 1 if w_x[yx_tr[nn_x] == 1].sum() >= w_x[yx_tr[nn_x] == 0].sum() else 0

            if not use_tb and i >= 51:
                knn_neighbors_log[df_main.id.values[i]] = [
                    f"{id_tr[j]}({SIDE_INV[ys_tr[j]]}/{ENT_INV[ye_tr[j]]}/{EX_INV[yx_tr[j]]})" for j in nn
                ]
        model_preds[tag] = (ps, pe, px)

    # 3. Family 2: Logit-Plan (L2=1.0) — Pooled 96 AND Pooled 96 + TB 30
    for tag, use_tb in [("Logit-Plan (96)", False), ("Logit-Plan (96+TB)", True)]:
        ps, pe, px = np.zeros(n, int), np.zeros(n, int), np.zeros(n, int)
        for i in range(n):
            tr = np.ones(n, bool); tr[i] = False
            if not use_tb:
                Xtr, ys_tr, ye_tr, Xe_tr = X78[tr], y_s[tr], y_e[tr], X_ent[tr]
            else:
                Xtr = np.vstack([X78[tr], X78_tb])
                ys_tr = np.concatenate([y_s[tr], y_s_tb])
                ye_tr = np.concatenate([y_e[tr], y_e_tb])
                Xe_tr = np.vstack([X_ent[tr], X_ent_tb])
            P_s, _ = fit_multi_logit(Xtr, ys_tr, X78[i:i+1], K=3, lam=1.0)
            s_hat = int(P_s.argmax(1)[0])
            ps[i] = s_hat
            if s_hat == 1:
                pe[i], px[i] = 2, 2
            else:
                m_tr = ys_tr != 1
                p_c, _ = fit_bin_logit(Xe_tr[m_tr], (ye_tr[m_tr] == 1).astype(float), X_ent[i:i+1], lam=1.5)
                pe[i] = 1 if p_c[0] >= 0.5 else 0
                # Exit plan trained on non-TB traded moments (direction-conditioned)
                m_x = tr & (y_s != 1)
                sgn_tr = np.where(y_s[m_x] == 0, 1.0, -1.0)
                Xx_tr = build_exit_X(F78.iloc[m_x], sgn_tr)
                Xx_te = build_exit_X(F78.iloc[i:i+1], [1.0 if s_hat == 0 else -1.0])
                p_r, _ = fit_bin_logit(Xx_tr, (y_x[m_x] == 1).astype(float), Xx_te, lam=1.5)
                px[i] = 1 if p_r[0] >= 0.5 else 0
        model_preds[tag] = (ps, pe, px)

    # 4. Family 3: StumpBoost-Plan (20 rounds depth-1 boosted stumps, 96)
    ps, pe, px = np.zeros(n, int), np.zeros(n, int), np.zeros(n, int)
    for i in range(n):
        tr = np.ones(n, bool); tr[i] = False
        probs3 = np.array([
            fit_stump_boost(X78[tr], (y_s[tr] == c).astype(float), X78[i:i+1], n_rounds=20, lr=0.2, min_leaf=6)[0]
            for c in range(3)
        ])
        s_hat = int(np.argmax(probs3))
        ps[i] = s_hat
        if s_hat == 1:
            pe[i], px[i] = 2, 2
        else:
            m_tr = tr & (y_s != 1)
            pc = fit_stump_boost(X_ent[m_tr], (y_e[m_tr] == 1).astype(float), X_ent[i:i+1], n_rounds=20, lr=0.2, min_leaf=6)[0]
            pe[i] = 1 if pc >= 0.5 else 0
            sgn_tr = np.where(y_s[m_tr] == 0, 1.0, -1.0)
            Xx_tr = build_exit_X(F78.iloc[m_tr], sgn_tr)
            Xx_te = build_exit_X(F78.iloc[i:i+1], [1.0 if s_hat == 0 else -1.0])
            pr = fit_stump_boost(Xx_tr, (y_x[m_tr] == 1).astype(float), Xx_te, n_rounds=20, lr=0.2, min_leaf=6)[0]
            px[i] = 1 if pr >= 0.5 else 0
    model_preds["StumpBoost-Plan (96)"] = (ps, pe, px)

    # Random-in-Mix analytical / 10k expectation
    rng = np.random.default_rng(20261128)
    full_t = y_s * 100 + y_e * 10 + y_x
    r_idx = rng.integers(0, n, size=(10000, n))
    rand_plan = dict(
        side_acc=round(float((y_s[r_idx] == y_s[None, :]).mean()) * 100, 1),
        ent_acc=round(float((y_e[r_idx] == y_e[None, :]).mean()) * 100, 1),
        ex_acc=round(float((y_x[r_idx] == y_x[None, :]).mean()) * 100, 1),
        full_acc=round(float((full_t[r_idx] == full_t[None, :]).mean()) * 100, 1),
    )

    print("\n================ PART 2A: PLAN AGREEMENT SCORES (LOO ON n=96 & SUBSETS) ================")
    print(f"  Random-in-Mix (96): side={rand_plan['side_acc']:.1f}% | entry={rand_plan['ent_acc']:.1f}% | exit={rand_plan['ex_acc']:.1f}% | full={rand_plan['full_acc']:.1f}%")
    plan_scores = {"random_in_mix": rand_plan, "models": {}}
    m_spx = (df_main.src == "spx").values
    m_un90 = (~df_main.edited).values
    m_spx39 = m_spx & m_un90
    for name, (ps, pe, px) in model_preds.items():
        r96 = eval_plan_metrics(y_s, y_e, y_x, ps, pe, px)
        r90 = eval_plan_metrics(y_s, y_e, y_x, ps, pe, px, mask=m_un90)
        r45 = eval_plan_metrics(y_s, y_e, y_x, ps, pe, px, mask=m_spx)
        r39 = eval_plan_metrics(y_s, y_e, y_x, ps, pe, px, mask=m_spx39)
        plan_scores["models"][name] = dict(all96=r96, unedited90=r90, spx45=r45, spx39=r39)
        print(f"  {name:24s} | ALL96: side={r96['side_acc']:4.1f}% {r96['side_ci90']} k={r96['side_k']:+.3f} {r96['side_k_ci90']} | ent={r96['ent_acc']:4.1f}%(k={r96['ent_k']:+.3f}) | ex={r96['ex_acc']:4.1f}%(k={r96['ex_k']:+.3f}) | full={r96['full_acc']:4.1f}% {r96['full_ci90']}")
        print(f"    -> Uned90: side={r90['side_acc']:4.1f}%(k={r90['side_k']:+.3f}) full={r90['full_acc']:4.1f}% | SPX45: side={r45['side_acc']:4.1f}%(k={r45['side_k']:+.3f}) full={r45['full_acc']:4.1f}% | SPX39: side={r39['side_acc']:4.1f}%(k={r39['side_k']:+.3f}) full={r39['full_acc']:4.1f}%")

    # Explain what Logit-Plan learned on all 96 (top weights) + show 3 kNN neighbor examples on SPX desk
    _, mod_s = fit_multi_logit(X78, y_s, X78[:1], K=3, lam=1.0)
    w_bs = pd.Series(mod_s[2][:, 0] - mod_s[2][:, 2], index=F78.columns).sort_values(key=np.abs, ascending=False)
    w_wt = pd.Series(mod_s[2][:, 1] - 0.5 * (mod_s[2][:, 0] + mod_s[2][:, 2]), index=F78.columns).sort_values(key=np.abs, ascending=False)
    m_tr96 = y_s != 1
    Xx96 = build_exit_X(F78.iloc[m_tr96], np.where(y_s[m_tr96] == 0, 1.0, -1.0))
    _, mod_x = fit_bin_logit(Xx96, (y_x[m_tr96] == 1).astype(float), Xx96[:1], lam=1.5)
    ex_cols = ["D_band_dir", "4h_band_dir", "1h_band_dir", "5m_band_dir", "1m_band_dir", "room_dir", "room_cont",
               "brk_dir", "D_slope_dir", "4h_slope_dir", "1h_slope_dir", "eff_5m", "eff_15m", "tod", "abs_gap"]
    w_ex = pd.Series(mod_x[2], index=ex_cols).sort_values(key=np.abs, ascending=False)
    print("\n--- What Plan Bot Learned (Full 96 Standardized Weights) ---")
    print("  Buy (+) vs Sell (-) top 8:", w_bs.head(8).round(3).to_dict())
    print("  Wait (+) vs Trade (-) top 8:", w_wt.head(8).round(3).to_dict())
    print("  Rev-Room (+) vs Rev-Tight (-) top 8:", w_ex.head(8).round(3).to_dict())
    print("  Sample kNN-5 interpretable neighbor matches on SPX desk:")
    for sid in ["s000", "s011", "s034"]:
        if sid in knn_neighbors_log:
            print(f"    {sid}: {knn_neighbors_log[sid]}")

    # ================= PART 2B: REAL-OPTION MONEY WITH NESTED LOO (8 VARIANTS) =================
    print("\n================ PART 2B: REAL-OPTION MONEY (NESTED LOO, 8 PLAN VARIANTS) ================")
    money_summary = {}

    def run_money_for_plan(plan_tag, p_side_arr, p_ent_arr, p_ex_arr, confirm_types_arr, include_own_ref=False):
        rows_m = []
        for idx_r, r in enumerate(df_main.itertuples()):
            sh = int(p_side_arr[idx_r])
            if sh == 1:  # wait
                continue
            q = Qmap.get(r.id)
            if q is None:
                continue
            t = int(r.t)
            em = ENT_INV[int(p_ent_arr[idx_r])]
            xp = EX_INV[int(p_ex_arr[idx_r])]
            ct = confirm_types_arr[idx_r]
            resC = eval_plan_money_one(store, q, r.date, t, +1, em, ct, xp)
            resP = eval_plan_money_one(store, q, r.date, t, -1, em, ct, xp)
            if resC is None or resP is None:
                continue
            chosen = resC if sh == 0 else resP
            own_r = np.nan
            if include_own_ref and r.dir in ("buy", "sell"):
                st0 = core.pick_atm_strike(q, t + 1)
                po = core.price_trade_window(q, t + 1, min(t + 1 + int(r.horizon), 959), "C" if r.dir == "buy" else "P", st0)
                if po is not None:
                    own_r = po["ret"]
            rows_m.append(dict(
                id=r.id, src=r.src, edited=r.edited, side=SIDE_INV[sh], em=em, xp=xp, own_r=own_r,
                skipped=chosen["_skipped"],
                R=[chosen[v] for v in PLAN_VARIANTS],
                RC=[resC[v] for v in PLAN_VARIANTS],
                RP=[resP[v] for v in PLAN_VARIANTS],
            ))
        Mdf = pd.DataFrame(rows_m)
        out = {}
        for sub_name, mask in [
            ("Pooled ALL", np.ones(len(Mdf), bool)),
            ("Pooled EX-EDITED", ~Mdf.edited.values),
            ("SPX ALL", (Mdf.src == "spx").values),
            ("SPX EX-EDITED", ((Mdf.src == "spx") & (~Mdf.edited)).values),
        ]:
            sub = Mdf[mask]
            if len(sub) < 5:
                continue
            R = np.vstack(sub.R.values)
            RC = np.vstack(sub.RC.values)
            RP = np.vstack(sub.RP.values)
            own_ref = sub.own_r.to_numpy(float) if (include_own_ref and np.isfinite(sub.own_r).all()) else None
            out[sub_name] = nested_money_eval(R, RC, RP, own_ref, f"{plan_tag} | {sub_name}")
        money_summary[plan_tag] = out

    # Evaluate money for: (a) Owner's parsed plans, (b) kNN-Plan (96) LOO, (c) Logit-Plan (96) LOO, (d) StumpBoost-Plan (96) LOO
    run_money_for_plan("Owner Parsed Plan", y_s, y_e, y_x, df_main.confirm_type.values, include_own_ref=True)
    for mname in ("kNN-Plan k=5 (96)", "Logit-Plan (96)", "StumpBoost-Plan (96)"):
        ps, pe, px = model_preds[mname]
        run_money_for_plan(mname, ps, pe, px, ["claude"] * n, include_own_ref=False)

    # Save predictions & summary JSON
    out_csv = df_main[["id", "src", "date", "t", "dir", "horizon", "edited", "side", "entry_mode", "confirm_type", "exit_plan"]].copy()
    for mname, col_p in [("kNN-Plan k=5 (96)", "knn"), ("Logit-Plan (96)", "logit"), ("StumpBoost-Plan (96)", "sb")]:
        ps, pe, px = model_preds[mname]
        out_csv[f"{col_p}_side"] = [SIDE_INV[v] for v in ps]
        out_csv[f"{col_p}_entry"] = [ENT_INV[v] for v in pe]
        out_csv[f"{col_p}_exit"] = [EX_INV[v] for v in px]
    out_csv.to_csv(os.path.join(AN, "ag_bot_plan_preds_v1.csv"), index=False)
    json.dump(dict(
        plan_scores=plan_scores,
        money=money_summary,
        weights=dict(buy_vs_sell=w_bs.head(8).round(3).to_dict(), wait_vs_trade=w_wt.head(8).round(3).to_dict(), exit_room_vs_tight=w_ex.head(8).round(3).to_dict()),
        knn_examples={k: knn_neighbors_log[k] for k in ("s000", "s011", "s034") if k in knn_neighbors_log},
    ), open(os.path.join(AN, "ag_bot_plan_summary_v1.json"), "w", encoding="utf8"), indent=2)
    print("\nSaved ag_bot_plan_preds_v1.csv and ag_bot_plan_summary_v1.json.")


if __name__ == "__main__":
    main()
