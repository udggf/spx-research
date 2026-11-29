"""FROZEN SCORER FOR FRESH OUT-OF-SAMPLE SPX DESK s045-s079 (35 moments).
Frozen at 2026-11-28 21:42:29 AEST in ag_bot_prereg_v1.md (ADDENDUM v2).
DO NOT RUN until the owner has answered s045-s079 in spx_desk_answers\data\users\me\s045..s079.json.
Never prints unanswered moments.
"""
import glob, json, os, sys
import numpy as np
import pandas as pd

AN = r"D:\0dte\ibkr_analysis\anatomy"
IB = r"D:\0dte\ibkr_analysis"
sys.path.insert(0, AN)
import ag_bot_core_v1 as core  # noqa: E402
import ag_bot_addendum_v2 as v2  # noqa: E402


def main():
    ans_dir = os.path.join(AN, "spx_desk_answers", "data", "users", "me")
    fresh_ids = [f"s{i:03d}" for i in range(45, 80)]
    present = [mid for mid in fresh_ids if os.path.exists(os.path.join(ans_dir, f"{mid}.json"))]
    if len(present) < len(fresh_ids):
        print(f"HOLD: only {len(present)}/35 fresh moments answered so far. Refusing to score early (zero peeking).")
        return

    store = core.UnifiedSpyStore()
    df_main, df_tb = core.load_all_moments()
    Qmap = core.load_quotes_map()
    K_spx = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json")))

    # Fixed training set: 90 unedited full-screen + 30 TB
    df_tr90 = df_main[~df_main.edited].reset_index(drop=True)
    F_tr90 = pd.DataFrame([v2.extract_18_must_haves(store, r.date, int(r.t)) for r in df_tr90.itertuples()]).fillna(0.0)
    F_tb = pd.DataFrame([v2.extract_18_must_haves(store, r.date, int(r.t)) for r in df_tb.itertuples()]).fillna(0.0)

    X18_tr = np.vstack([F_tr90[v2.MUST18_COLS].to_numpy(float), F_tb[v2.MUST18_COLS].to_numpy(float)])
    y_tr = np.concatenate([[v2.DIR_MAP[d] for d in df_tr90.dir], [v2.DIR_MAP[d] for d in df_tb.dir]])
    X8_tr = F_tr90[v2.SHAPE8_COLS].to_numpy(float)
    y8_tr = np.array([v2.DIR_MAP[d] for d in df_tr90.dir], int)

    # Load fresh 35 answers
    te_rows = []
    for mid in fresh_ids:
        raw = json.load(open(os.path.join(ans_dir, f"{mid}.json"), encoding="utf8"))
        a = raw.get("data", raw)
        plan = core.parse_ag_plan(a["dir"], int(a.get("horizon", 60)), a.get("note", ""))
        te_rows.append(dict(id=mid, date=K_spx[mid]["date"], t=int(K_spx[mid]["t"]),
                            dir=a["dir"], horizon=int(a.get("horizon", 60)), note=a.get("note", "") or "", **plan))
    df_te = pd.DataFrame(te_rows)
    F_te = pd.DataFrame([v2.extract_18_must_haves(store, r.date, int(r.t)) for r in df_te.itertuples()]).fillna(0.0)
    X18_te = F_te[v2.MUST18_COLS].to_numpy(float)
    X8_te = F_te[v2.SHAPE8_COLS].to_numpy(float)
    y_te = np.array([v2.DIR_MAP[d] for d in df_te.dir], int)

    # Frozen Primary: Hybrid-MustHave (18+TB) = 0.5*kNN(k=5) + 0.5*Logit(L2=1.5)
    P_knn = v2.knn_probs(X18_tr, y_tr, X18_te, k=5)
    P_log, _ = v2.logit_balanced_probs(X18_tr, y_tr, X18_te, lam=1.5, it=500)
    P_hyb = 0.5 * (P_knn + P_log)
    pred_hyb = P_hyb.argmax(1)

    # Secondary Money Benchmark: kNN-ShapeColor (8 in, k=9) on 90 unedited
    pred_sh8 = v2.knn_probs(X8_tr, y8_tr, X8_te, k=9).argmax(1)

    print("================ FRESH OOS SCORING: s045-s079 (n=35) ================")
    for name, pred in [("PRIMARY Hybrid-MustHave (18+TB)", pred_hyb), ("SECONDARY kNN-ShapeColor (8, k=9)", pred_sh8)]:
        res = v2.boot_kappa_ci(y_te, pred)
        print(f"\n  {name}: acc={res['acc']:.1f}% {res['acc_ci90']} | kappa={res['kappa']:+.3f} {res['k_ci90']} | mix={res['pred_mix']} | PASS_KAPPA(>0.338)={res['kappa']>=0.338}")
        # Price on SPXW quotes (NaN bid = $0.00)
        rets_f60, rets_e2, rets_e4, rc_e2, rp_e2 = [], [], [], [], []
        for i, r in enumerate(df_te.itertuples()):
            sh = int(pred[i])
            if sh == 1:
                continue
            q = Qmap.get(r.id)
            if q is None:
                continue
            b1_t, b5_t = float(F_te.loc[i, "m1_band"]), float(F_te.loc[i, "_m5_band"])
            rC = v2.eval_5_variants_one(store, q, r.date, int(r.t), +1, b1_t, b5_t)
            rP = v2.eval_5_variants_one(store, q, r.date, int(r.t), -1, b1_t, b5_t)
            if rC is None or rP is None:
                continue
            ch = rC if sh == 0 else rP
            rets_f60.append(ch["E1_fix60"])
            rets_e2.append(ch["E2_5m2_1h"])
            rets_e4.append(ch["E4_nochase_5m2_1h"])
            rc_e2.append(rC["E2_5m2_1h"]); rp_e2.append(rP["E2_5m2_1h"])
        if len(rets_e2):
            rng = np.random.default_rng(20261128)
            fl = rng.integers(0, 2, size=(10000, len(rets_e2))).astype(bool)
            rand_m = np.where(fl, np.array(rc_e2), np.array(rp_e2)).mean(1)
            p95 = float(np.percentile(rand_m, 95))
            e2_m = float(np.mean(rets_e2))
            e2_t = core.sym_trim(rets_e2, 2)
            print(f"    SPXW Money (N={len(rets_e2)}): F60={np.mean(rets_f60):+.2f}% (t {core.sym_trim(rets_f60,2):+.2f}%) | E2_5m2_1h={e2_m:+.2f}% (t {e2_t:+.2f}%) | E4_nochase={np.mean(rets_e4):+.2f}% | rand95={p95:+.2f}% (beats {np.mean(rand_m<e2_m)*100:.1f}%)")


if __name__ == "__main__":
    main()
