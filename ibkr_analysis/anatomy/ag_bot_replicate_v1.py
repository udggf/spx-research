"""TASK 3 PART 1: Independent Replication of Claude's Tests 1-4 (PREREG_2026-11-28_bot-rerun-clarif5-7_v1.md)
plus 2 pre-registered reversal-exit variants (Rev1m_AfterProfit, Rev5m_Mid).
Written purely from the written prereg rules BEFORE viewing Claude's .out/.csv results.
"""
import json, math, os, sys
import numpy as np
import pandas as pd

AN = r"D:\0dte\ibkr_analysis\anatomy"
sys.path.insert(0, AN)
import ag_bot_core_v1 as core  # noqa: E402


def fit_multi_logit(Xtr, ytr, Xte, K=3, lam=0.2, it=600, lr=0.1):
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
    return Pte


def stats_line(arr):
    a = np.asarray(arr, float)
    a = a[np.isfinite(a)]
    if not len(a):
        return dict(n=0, mean=np.nan, trim2=np.nan, med=np.nan, win=np.nan)
    return dict(
        n=int(len(a)),
        mean=round(float(a.mean()), 2),
        trim2=round(core.sym_trim(a, 2), 2),
        med=round(float(np.median(a)), 2),
        win=round(float((a > 0).mean()) * 100, 1),
    )


def main():
    store = core.UnifiedSpyStore()
    df_main, _ = core.load_all_moments()
    Qmap = core.load_quotes_map()
    print(f"Loaded unified SPY store: {len(store.days)} days (moomoo clamped={store.n_clamped}) | moments={len(df_main)}")

    # Extract 78 causal features (first 72 = 62 v1 + 10 copy_model_v2_rules)
    feat_rows = [core.extract_78_feats(store, r.date, int(r.t)) for r in df_main.itertuples()]
    F78 = pd.DataFrame(feat_rows).fillna(0.0)
    cols72 = list(F78.columns[:72])

    # ================= TEST 1: EXIT COMPARISON ON OWNER'S BUY/SELL CALLS =================
    t1_rows = []
    for r in df_main.itertuples():
        if r.dir not in ("buy", "sell"):
            continue
        q = Qmap.get(r.id)
        if q is None:
            continue
        t = int(r.t)
        sgn = 1 if r.dir == "buy" else -1
        right = "C" if sgn > 0 else "P"
        strike = core.pick_atm_strike(q, t + 1)
        if strike is None:
            continue
        # Verify both C and P exist at t+1 (same as price_owner_calls_v1)
        p_own = core.price_trade_window(q, t + 1, min(t + 1 + int(r.horizon), 959), right, strike)
        p_opp = core.price_trade_window(q, t + 1, min(t + 1 + int(r.horizon), 959), "P" if right == "C" else "C", strike)
        if p_own is None or p_opp is None:
            continue
        p_f60 = core.price_trade_window(q, t + 1, min(t + 61, 959), right, strike)

        # Claude reversal exit: cap 60, 120, 15:55 (955)
        ex60, why60 = core.compute_exit_minute(store, r.date, t, sgn, "rev1m", cap_min=60)
        ex120, _ = core.compute_exit_minute(store, r.date, t, sgn, "rev1m", cap_min=120)
        ex_eod, _ = core.compute_exit_minute(store, r.date, t, sgn, "rev1m", cap_abs=955)
        # Our 2 pre-registered sensitivity variants
        ex_prof, _ = core.compute_exit_minute(store, r.date, t, sgn, "rev1m_profit", cap_min=60)
        ex_5m, _ = core.compute_exit_minute(store, r.date, t, sgn, "rev5m", cap_min=60)

        p_r60 = core.price_trade_window(q, t + 1, ex60, right, strike)
        p_r120 = core.price_trade_window(q, t + 1, ex120, right, strike)
        p_reod = core.price_trade_window(q, t + 1, ex_eod, right, strike)
        p_prof = core.price_trade_window(q, t + 1, ex_prof, right, strike)
        p_5m = core.price_trade_window(q, t + 1, ex_5m, right, strike)

        t1_rows.append(dict(
            id=r.id, src=r.src, date=r.date, t=t, dir=r.dir, h=r.horizon, edited=r.edited,
            claude_cond=r.claude_cond, strike=strike, ask0=p_own["ask0"],
            own=p_own["ret"], f60=p_f60["ret"],
            rev60=p_r60["ret"], rev60_held=p_r60["held"], rev60_why=why60,
            rev120=p_r120["ret"], rev_eod=p_reod["ret"],
            rev_prof=p_prof["ret"], rev_prof_held=p_prof["held"],
            rev5m=p_5m["ret"], rev5m_held=p_5m["held"],
        ))
    T1 = pd.DataFrame(t1_rows)

    print("\n================ TEST 1: EXIT COMPARISON (REPLICATION + 2 VARIANTS) ================")
    t1_summary = {}
    for label, sub in [
        ("Pooled ALL", T1),
        ("Pooled EX-EDITED", T1[~T1.edited]),
        ("Replay Desk m069-119", T1[T1.src == "desk"]),
        ("SPX Desk ALL", T1[T1.src == "spx"]),
        ("SPX Desk EX-EDITED", T1[(T1.src == "spx") & (~T1.edited)]),
    ]:
        s_own = stats_line(sub.own)
        s_f60 = stats_line(sub.f60)
        s_r60 = stats_line(sub.rev60)
        s_r120 = stats_line(sub.rev120)
        s_reod = stats_line(sub.rev_eod)
        s_prof = stats_line(sub.rev_prof)
        s_5m = stats_line(sub.rev5m)
        med_h = float(np.median(sub.rev60_held)) if len(sub) else np.nan
        le5 = int((sub.rev60_held <= 5).sum())
        med_prof = float(np.median(sub.rev_prof_held)) if len(sub) else np.nan
        med_5m = float(np.median(sub.rev5m_held)) if len(sub) else np.nan
        lead = bool(s_r60["mean"] >= max(s_own["mean"], s_f60["mean"]) + 3.0 and s_r60["trim2"] > max(s_own["trim2"], s_f60["trim2"]))
        t1_summary[label] = dict(own=s_own, f60=s_f60, rev60=s_r60, rev120=s_r120, rev_eod=s_reod,
                                 rev_prof=s_prof, rev5m=s_5m, med_held=round(med_h, 1), out_le5m=le5,
                                 med_prof_held=round(med_prof, 1), med_5m_held=round(med_5m, 1), lead=lead)
        print(f"\n  [{label}] n={s_own['n']}:")
        print(f"    Own holds     : mean={s_own['mean']:+6.2f}% | trim2={s_own['trim2']:+6.2f}% | win={s_own['win']:4.1f}%")
        print(f"    Fixed 60m     : mean={s_f60['mean']:+6.2f}% | trim2={s_f60['trim2']:+6.2f}% | win={s_f60['win']:4.1f}%")
        print(f"    Rev1m (cap 60): mean={s_r60['mean']:+6.2f}% | trim2={s_r60['trim2']:+6.2f}% | win={s_r60['win']:4.1f}% | med_held={med_h:.1f}m | <=5m={le5}/{len(sub)} | LEAD={lead}")
        print(f"    Rev1m (120/EoD): 120m={s_r120['mean']:+6.2f}% (trim {s_r120['trim2']:+6.2f}%) | 15:55={s_reod['mean']:+6.2f}% (trim {s_reod['trim2']:+6.2f}%)")
        print(f"    Rev1m_Profit  : mean={s_prof['mean']:+6.2f}% | trim2={s_prof['trim2']:+6.2f}% | win={s_prof['win']:4.1f}% | med_held={med_prof:.1f}m")
        print(f"    Rev5m_Mid     : mean={s_5m['mean']:+6.2f}% | trim2={s_5m['trim2']:+6.2f}% | win={s_5m['win']:4.1f}% | med_held={med_5m:.1f}m")

    # Manual 5-trade verification on SPX desk
    print("\n--- Manual 5-Trade Verification (SPX desk, first 5 trades) ---")
    for r in T1[T1.src == "spx"].head(5).itertuples():
        print(f"  {r.id} ({r.date} t={r.t} {r.dir} K={r.strike} ask0={r.ask0:.2f}): own({r.h}m)={r.own:+.1f}% | fix60={r.f60:+.1f}% | rev1m={r.rev60:+.1f}% ({r.rev60_held}m, {r.rev60_why}) | rev5m={r.rev5m:+.1f}% ({r.rev5m_held}m)")

    # ================= TEST 2: CONDITIONAL ENTRY ON 1M CONFIRMATION =================
    print("\n================ TEST 2: CONDITIONAL ENTRY (CLAUDE NOTE RULE) ================")
    t2_rows = []
    for r in T1[T1.claude_cond].itertuples():
        q = Qmap[r.id]
        sgn = 1 if r.dir == "buy" else -1
        right = "C" if sgn > 0 else "P"
        t_conf, spy_px = core.find_confirm_1m_entry(store, r.date, int(r.t), sgn, "claude")
        if t_conf is None:
            ret_conf, skipped, ent_delay = 0.0, True, np.nan
        else:
            m_ent = t_conf + 1
            ex_c, _ = core.compute_exit_minute(store, r.date, t_conf, sgn, "rev1m", cap_min=60)
            p_c = core.price_trade_window(q, m_ent, ex_c, right, spy_px_at_ent=spy_px)
            if p_c is None:
                ret_conf, skipped, ent_delay = 0.0, True, np.nan
            else:
                ret_conf, skipped, ent_delay = p_c["ret"], False, int(m_ent - (r.t + 1))
        t2_rows.append(dict(id=r.id, src=r.src, dir=r.dir, edited=r.edited, at_once=r.rev60,
                            confirm=ret_conf, skipped=skipped, delay=ent_delay))
    T2 = pd.DataFrame(t2_rows)
    n_skip = int(T2.skipped.sum()) if len(T2) else 0
    print(f"  Conditional trades matched by Claude note rule: n={len(T2)} | skipped={n_skip} | ids={list(T2.id) if len(T2) else []}")
    if len(T2):
        print(f"  At once (+rev1m): mean={T2.at_once.mean():+6.2f}% | On 1m confirm (+rev1m, skip=0): mean={T2.confirm.mean():+6.2f}% | LEAD={bool(T2.confirm.mean() >= T2.at_once.mean() + 3.0)}")
        for r in T2.itertuples():
            print(f"    {r.id} ({r.dir}, ed={r.edited}): at_once={r.at_once:+.1f}% | confirm={r.confirm:+.1f}% (skipped={r.skipped}, delay={r.delay})")

    # ================= TEST 3: COPY BOT 3-CLASS LOO (n=96) =================
    print("\n================ TEST 3: COPY BOT 3-CLASS LOO (n=96, 72 inputs) ================")
    dir_map = {"buy": 0, "hold": 1, "sell": 2}
    y_click = np.array([dir_map[d] for d in df_main.dir], int)
    y_adj = np.array([1 if (d != "hold" and c) else dir_map[d] for d, c in zip(df_main.dir, df_main.claude_cond)], int)
    X72 = F78[cols72].to_numpy(float)

    t3_summary = {}
    loo_preds_adj = {}
    for lam in (0.2, 1.0):
        pc, pa = np.zeros(len(df_main), int), np.zeros(len(df_main), int)
        for i in range(len(df_main)):
            tr = np.ones(len(df_main), bool); tr[i] = False
            pc[i] = int(fit_multi_logit(X72[tr], y_click[tr], X72[i:i+1], K=3, lam=lam).argmax(1)[0])
            pa[i] = int(fit_multi_logit(X72[tr], y_adj[tr], X72[i:i+1], K=3, lam=lam).argmax(1)[0])
        acc_c, kap_c = float((pc == y_click).mean()) * 100, core.cohen_kappa(y_click, pc, [0, 1, 2])
        acc_a, kap_a = float((pa == y_adj).mean()) * 100, core.cohen_kappa(y_adj, pa, [0, 1, 2])
        # Also ex-6-edited subset scores
        m_un = ~df_main.edited.values
        kap_c_un = core.cohen_kappa(y_click[m_un], pc[m_un], [0, 1, 2])
        kap_a_un = core.cohen_kappa(y_adj[m_un], pa[m_un], [0, 1, 2])
        t3_summary[f"L2={lam}"] = dict(
            click_acc=round(acc_c, 1), click_kappa=round(kap_c, 3),
            adj_acc=round(acc_a, 1), adj_kappa=round(kap_a, 3),
            un_click_kappa=round(kap_c_un, 3), un_adj_kappa=round(kap_a_un, 3),
            lead=bool(kap_a >= kap_c + 0.10),
        )
        loo_preds_adj[lam] = pa
        print(f"  L2={lam}: As-clicked acc={acc_c:.1f}% kappa={kap_c:+.3f} (ex-ed {kap_c_un:+.3f}) | Note-adj acc={acc_a:.1f}% kappa={kap_a:+.3f} (ex-ed {kap_a_un:+.3f}) | LEAD={kap_a >= kap_c + 0.10}")

    # ================= TEST 4: BOT MONEY ON LOO (ii) CALLS =================
    print("\n================ TEST 4: BOT MONEY ON LOO NOTE-ADJUSTED CALLS ================")
    t4_summary = {}
    for lam in (0.2, 1.0):
        pa = loo_preds_adj[lam]
        b_rows = []
        for idx_r, r in enumerate(df_main.itertuples()):
            p = int(pa[idx_r])
            if p == 1:
                continue
            q = Qmap.get(r.id)
            if q is None:
                continue
            t = int(r.t)
            sgn = 1 if p == 0 else -1
            right = "C" if sgn > 0 else "P"
            strike = core.pick_atm_strike(q, t + 1)
            if strike is None:
                continue
            p_f60 = core.price_trade_window(q, t + 1, min(t + 61, 959), right, strike)
            if p_f60 is None:
                continue
            ex_r, _ = core.compute_exit_minute(store, r.date, t, sgn, "rev1m", cap_min=60)
            ex_5, _ = core.compute_exit_minute(store, r.date, t, sgn, "rev5m", cap_min=60)
            p_r = core.price_trade_window(q, t + 1, ex_r, right, strike)
            p_5 = core.price_trade_window(q, t + 1, ex_5, right, strike)
            b_rows.append(dict(id=r.id, src=r.src, edited=r.edited, f60=p_f60["ret"], rev1m=p_r["ret"], rev5m=p_5["ret"]))
        B = pd.DataFrame(b_rows)
        sf60, srev, s5m = stats_line(B.f60), stats_line(B.rev1m), stats_line(B.rev5m)
        t4_summary[f"L2={lam}"] = dict(n=len(B), f60=sf60, rev1m=srev, rev5m=s5m)
        print(f"  L2={lam} (n={len(B)} priced bot calls): fix60={sf60['mean']:+6.2f}% (trim {sf60['trim2']:+6.2f}%) | rev1m={srev['mean']:+6.2f}% (trim {srev['trim2']:+6.2f}%) | rev5m={s5m['mean']:+6.2f}% (trim {s5m['trim2']:+6.2f}%)")

    T1.to_csv(os.path.join(AN, "ag_bot_rep_t1_v1.csv"), index=False)
    json.dump(dict(t1=t1_summary, t2=T2.to_dict("records"), t3=t3_summary, t4=t4_summary),
              open(os.path.join(AN, "ag_bot_rep_summary_v1.json"), "w", encoding="utf8"), indent=2)
    print("\nSaved ag_bot_rep_t1_v1.csv and ag_bot_rep_summary_v1.json.")


if __name__ == "__main__":
    main()
