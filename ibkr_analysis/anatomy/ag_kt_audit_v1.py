"""Part A Peer Review Audit: Recompute Steps 1-9 & verify all 4 specific doubts (LOCAL ONLY).

Pre-registered in ag_kt_prereg_v1.md (2026-11-27 23:51:31 AEST).
Run:
  py -3.14 -I -X utf8 D:\\0dte\\ibkr_analysis\\anatomy\\ag_kt_audit_v1.py
"""
from __future__ import annotations

import glob
import json
import os
import sys

import numpy as np
import pandas as pd

AN = r"D:\0dte\ibkr_analysis\anatomy"
IB = os.path.dirname(AN)
sys.path.insert(0, AN)
from spy_clean_wicks_v1 import clean  # noqa: E402


def audit_step1_and_2():
    print("================ STEP 1 & STEP 2 AUDIT ================")
    A = {}
    for f in glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json")):
        d = json.load(open(f, encoding="utf8"))
        A[d["mid"]] = d
    K = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
    tr = [a for a in A.values() if a["dir"] != "hold"]
    early = [a for a in tr if a["mid"] < "m069"]
    late = [a for a in tr if a["mid"] >= "m069"]
    h5 = [a for a in tr if a["horizon"] == 5]
    h60 = [a for a in tr if a["horizon"] == 60]
    print(f"Step 1: n={len(A)}, trades={len(tr)}, right={sum(a['mine']>0 for a in tr)}/{len(tr)} ({np.mean([a['mine']>0 for a in tr]):.1%})")
    print(f"  early(m000-068)={sum(a['mine']>0 for a in early)}/{len(early)} ({np.mean([a['mine']>0 for a in early]):.1%}) | late(m069-119)={sum(a['mine']>0 for a in late)}/{len(late)} ({np.mean([a['mine']>0 for a in late]):.1%})")
    print(f"  h=5m: {sum(a['mine']>0 for a in h5)}/{len(h5)} ({np.mean([a['mine']>0 for a in h5]):.1%}) | h=60m: {sum(a['mine']>0 for a in h60)}/{len(h60)} ({np.mean([a['mine']>0 for a in h60]):.1%})")

    # Check date distribution of the 120 Replay Desk calls (needed for Step 6 audit too!)
    yrs = pd.Series([K[m]["date"][:4] for m in A]).value_counts().sort_index()
    print("  120 desk call years:", yrs.to_dict())

    # Step 2: Recompute option pricing & audit 1-minute delay (t vs t+1) + SPY vs SPX + commissions
    T = pd.read_csv(os.path.join(AN, "owner_calls_options", "owner_calls_priced_v1.csv"))
    Q = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_v1.parquet"))
    rng = np.random.default_rng(7)
    flip = rng.integers(0, 2, size=(10000, len(T))).astype(bool)
    plac = np.where(flip, T.call.values, T.put.values).mean(axis=1)
    print(f"\nStep 2: priced={len(T)}/98 | mean={T.own.mean():+.2f}% | win={(T.own>0).mean():.1%} | sd={T.own.std(ddof=1):.1f}% | late_sd={T[T.late].own.std(ddof=1):.1f}% | placebo_p={np.mean(plac>=T.own.mean()):.3f}")
    print(f"  ex-top2={T.sort_values('own').iloc[:-2].own.mean():+.2f}% | late(m069-119)={T[T.late].own.mean():+.2f}% | h=60m={T[T.h==60].own.mean():+.2f}% | h=5m={T[T.h==5].own.mean():+.2f}%")
    # Audit SPY vs SPX spread and 5m returns
    for und in ("SPY", "SPX"):
        sub = T[T.und == und]
        sub5 = sub[sub.h == 5]
        print(f"  {und}: n={len(sub)}, med_spread={sub.spread0.median():.2f}%, mean={sub.own.mean():+.2f}%, mean_usd=${sub.usd.mean():+.1f} | h=5m n={len(sub5)}, mean={sub5.own.mean() if len(sub5) else float('nan'):+.2f}%, med_spr={sub5.spread0.median() if len(sub5) else float('nan'):.2f}%")
    # Realistic commission impact ($1.30 RT SPY, $2.50 RT SPX)
    comm = np.where(T.und == "SPY", 1.30, 2.50)
    ret_comm = (T.usd - comm) / (T.ask0 * 100.0) * 100.0
    print(f"  After commissions ($1.30 SPY / $2.50 SPX RT): mean={ret_comm.mean():+.2f}% (was {T.own.mean():+.2f}%)")

    # Audit 1-minute entry delay bias: compare entry at minute t (decision stamp) vs t+1 (actual)
    d_rows = []
    for r in T.itertuples():
        q = Q[Q.id == r.id]
        t = K[r.id]["t"]
        right = "C" if r.dir == "buy" else "P"
        # Find the strike that matches ask0 at t+1
        q1 = q[(q.minute == t + 1) & (q.right == right)]
        if q1.empty:
            continue
        k_match = q1.iloc[(q1.ask - r.ask0).abs().argmin()].K
        s = q[(q.right == right) & (q.K == k_match)].set_index("minute").sort_index()
        if t in s.index and (t + 1) in s.index and s.loc[t].ask > 0 and s.loc[t + 1].ask > 0:
            a_t = float(s.loc[t].ask)
            a_t1 = float(s.loc[t + 1].ask)
            x_t = s[(s.index <= t + r.h) & (s.ask > 0)].iloc[-1]
            x_t1 = s[(s.index <= t + 1 + r.h) & (s.ask > 0)].iloc[-1]
            r_t = (max(float(x_t.bid), 0.0) - a_t) / a_t * 100.0
            r_t1 = (max(float(x_t1.bid), 0.0) - a_t1) / a_t1 * 100.0
            d_rows.append((r.h, r.und, (a_t1 / a_t - 1.0) * 100.0, r_t, r_t1))
    ddf = pd.DataFrame(d_rows, columns=["h", "und", "ask_drift_1m", "ret_t0", "ret_t1"])
    print(f"  1m entry delay audit (n={len(ddf)} with t & t+1 quotes): mean ask drift t->t+1 = {ddf.ask_drift_1m.mean():+.2f}% | ret@t0={ddf.ret_t0.mean():+.2f}% vs ret@t1={ddf.ret_t1.mean():+.2f}%")
    d5 = ddf[ddf.h == 5]
    d60 = ddf[ddf.h == 60]
    print(f"    h=5m (n={len(d5)}): ask drift={d5.ask_drift_1m.mean():+.2f}%, ret@t0={d5.ret_t0.mean():+.2f}% vs ret@t1={d5.ret_t1.mean():+.2f}%")
    print(f"    h=60m (n={len(d60)}): ask drift={d60.ask_drift_1m.mean():+.2f}%, ret@t0={d60.ret_t0.mean():+.2f}% vs ret@t1={d60.ret_t1.mean():+.2f}%")


def audit_step3_4_5_6():
    print("\n================ STEP 3, 4, 5, 6 AUDIT ================")
    # Step 3: Teach-back round 1 grades
    tb_files = sorted(glob.glob(os.path.join(AN, "teachback_answers", "**", "*.json"), recursive=True))
    grades = []
    for f in tb_files:
        d = json.load(open(f, encoding="utf8"))
        if isinstance(d, dict) and ("call_grade" in d or "grade" in d or "call" in d):
            grades.append(d)
    if grades:
        g_keys = list(grades[0].keys())
        print(f"Step 3: teachback_answers json files={len(grades)}, sample keys={g_keys[:10]}")
        for k in ("call_grade", "grade", "callGrade"):
            if k in grades[0]:
                print("  grade counts:", pd.Series([g.get(k) for g in grades]).value_counts().to_dict())

    # Step 5: Copy model v1 LOO reproduction
    F120 = pd.read_csv(os.path.join(AN, "owner_copy_model_v1_features.csv"))
    names = [c for c in F120.columns if c not in ("y", "id")]
    Xm = F120[names].values
    y = F120["y"].values

    def fit_logit(X, yy, lam, it=600, lr=0.1):
        mu, sdv = X.mean(0), X.std(0) + 1e-9
        Z = (X - mu) / sdv
        W = np.zeros((Z.shape[1], 3))
        b = np.zeros(3)
        Y = np.eye(3)[yy]
        for _ in range(it):
            P = np.exp(Z @ W + b)
            P /= P.sum(1, keepdims=True)
            G = Z.T @ (P - Y) / len(yy) + lam * W
            W -= lr * G
            b -= lr * (P - Y).mean(0)
        return mu, sdv, W, b

    for lam in (0.2, 1.0):
        hit = 0
        for i in range(len(y)):
            m = fit_logit(np.delete(Xm, i, 0), np.delete(y, i), lam)
            p = np.argmax(((Xm[i:i+1] - m[0]) / m[1]) @ m[2] + m[3], axis=1)[0]
            hit += int(p == y[i])
        print(f"Step 5: 3-class LOO L2={lam}: {hit}/{len(y)} = {hit/len(y):.1%}")
    didx = np.where(y != 1)[0]
    hit2 = 0
    for j, i in enumerate(didx):
        tr = np.delete(didx, j)
        m = fit_logit(Xm[tr], y[tr], 0.2)
        s = ((Xm[i] - m[0]) / m[1]) @ m[2] + m[3]
        hit2 += int((0 if s[0] > s[2] else 2) == y[i])
    print(f"Step 5: 2-class (Buy vs Sell) LOO L2=0.2: {hit2}/{len(didx)} = {hit2/len(didx):.1%}")

    # Step 6: Temporal overlap audit on copy_bot_scale_v1_marks.parquet
    K = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
    F120["year"] = [int(K[mid]["date"][:4]) for mid in F120["id"]]
    print("\nStep 6: 120 training calls by era:",
          "<=2019:", int((F120.year <= 2019).sum()),
          "2020-23:", int(((F120.year >= 2020) & (F120.year <= 2023)).sum()),
          "2024-25:", int((F120.year >= 2024).sum()))
    M = pd.read_parquet(os.path.join(AN, "copy_bot_scale_v1_marks.parquet")).dropna(subset=["lean", "mv30", "mv60"])
    M["yr"] = M.date.str[:4].astype(int)
    M["sgn"] = np.sign(M.lean)
    B, C = M[M.yr <= 2019], M[(M.yr >= 2020) & (M.yr <= 2023)]
    cut30 = B.lean.abs().quantile(0.70)
    R = C[(C.lean.abs() >= cut30) & (np.sign(C.dslope) == C.sgn)]
    x = R.sgn * R.mv60
    print(f"Step 6 reproduced: marks={len(M)} | Confirm chosen (top30%+dslope, 60m): n={len(R)}, right={(x>0).mean():.1%}, mean={x.mean():+.4f}%")
    # Also check day-block correlation: how many unique days in R and what is day-clustered SE?
    day_m = R.assign(x=x).groupby("date").x.mean()
    print(f"  Day-clustered stats on Confirm: days={len(day_m)}, day_mean={day_m.mean():+.4f}%, day_SE={day_m.std(ddof=1)/np.sqrt(len(day_m)):.4f}%, t={day_m.mean()/(day_m.std(ddof=1)/np.sqrt(len(day_m))):.2f}")
    # Check what percentage of Confirm R is Buy vs Sell (bull-market drift check!)
    print(f"  Confirm chosen direction mix: Buy={(R.sgn>0).mean():.1%}, Sell={(R.sgn<0).mean():.1%} | raw 60m SPY drift on R={R.mv60.mean():+.4f}%")
    Cd = C[C.dslope > 0]
    print(f"  Confirm raw 60m SPY drift: all={C.mv60.mean():+.4f}% | dslope>0 only (n={len(Cd)}): {Cd.mv60.mean():+.4f}%")

    # Direct temporal-overlap check: refit CORE (exact 62-feature 3-class logit, L2=0.2) excluding 2020-23 vs all 120
    fcols = [c for c in F120.columns if c not in ("y", "id", "year")]
    def fit3(df, lam=0.2):
        X = df[fcols].to_numpy(float)
        mu, sd = X.mean(0), X.std(0) + 1e-9
        Z = (X - mu) / sd
        y = df["y"].to_numpy(int)
        W = np.zeros((Z.shape[1], 3)); b = np.zeros(3); Y = np.eye(3)[y]
        for _ in range(600):
            P = np.exp(np.clip(Z @ W + b, -30, 30)); P /= P.sum(1, keepdims=True)
            W -= 0.1 * (Z.T @ (P - Y) / len(y) + lam * W)
            b -= 0.1 * (P - Y).mean(0)
        return mu, sd, W, b
    def pred3(df, model):
        mu, sd, W, b = model
        Z = (df[fcols].to_numpy(float) - mu) / sd
        P = np.exp(np.clip(Z @ W + b, -30, 30)); P /= P.sum(1, keepdims=True)
        return P.argmax(1), P[:, 0] - P[:, 2]
    m_all = fit3(F120)
    m_no2023 = fit3(F120[~F120.year.between(2020, 2023)])
    m_pre20 = fit3(F120[F120.year <= 2019])
    F2023 = F120[F120.year.between(2020, 2023)]
    p_no23, lean_no23 = pred3(F2023, m_no2023)
    p_pre20, lean_pre20 = pred3(F2023, m_pre20)
    _, lean_all23 = pred3(F2023, m_all)
    # Weight correlation on (Buy - Sell) lean vector (0=Buy, 1=Hold, 2=Sell)
    w_all = m_all[2][:, 0] - m_all[2][:, 2]
    w_no23 = m_no2023[2][:, 0] - m_no2023[2][:, 2]
    w_pre20 = m_pre20[2][:, 0] - m_pre20[2][:, 2]
    print(f"  CORE refit temporal-overlap check (exact 62-feat 3-class logit):")
    print(f"    excl 2020-23 (n={int((~F120.year.between(2020,2023)).sum())}): lean-weight corr={np.corrcoef(w_all, w_no23)[0,1]:.3f} | 2020-23 desk 3-class acc={(p_no23==F2023.y).mean():.1%} | lean corr={np.corrcoef(lean_all23, lean_no23)[0,1]:.3f}")
    print(f"    causal <=2019 (n={int((F120.year<=2019).sum())}): lean-weight corr={np.corrcoef(w_all, w_pre20)[0,1]:.3f} | 2020-23 desk 3-class acc={(p_pre20==F2023.y).mean():.1%} | lean corr={np.corrcoef(lean_all23, lean_pre20)[0,1]:.3f}")

    # Step 3 & 4: Audit teachback_answers + teachback_src / teachback_r2_src
    print("\nStep 3 & 4 Teach-back audit:")
    for tag, dsrc in [("R1 (t000-t029)", "teachback_src"), ("R2 (r000-r029)", "teachback_r2_src")]:
        src_dir = os.path.join(AN, dsrc)
        moms = json.load(open(os.path.join(src_dir, "moments.json")))
        n_files = len(set(m["file"] for m in moms))
        # Check sample chunk for any forward-bar leakage keys
        sample_file = os.path.join(src_dir, os.path.basename(moms[0]["file"]))
        sd0 = json.load(open(sample_file))
        if isinstance(sd0, dict):
            k0 = list(sd0.keys())[0]
            rec_keys = list(sd0[k0].keys()) if isinstance(sd0[k0], dict) else type(sd0[k0]).__name__
        elif isinstance(sd0, list) and sd0:
            rec_keys = list(sd0[0].keys()) if isinstance(sd0[0], dict) else type(sd0[0]).__name__
        else:
            rec_keys = type(sd0).__name__
        print(f"  {tag}: n_moments={len(moms)}, chunks={n_files}, sample_keys={rec_keys}")
    ans_dir = os.path.join(AN, "teachback_answers", "data", "users")
    if os.path.isdir(ans_dir):
        for fn in sorted(os.listdir(ans_dir)):
            if fn.endswith(".json"):
                ud = json.load(open(os.path.join(ans_dir, fn)))
                t_ans = {k: v for k, v in ud.items() if k.startswith("t")}
                r_ans = {k: v for k, v in ud.items() if k.startswith("r")}
                if t_ans or r_ans:
                    print(f"  teachback_answers/{fn}: t_keys={len(t_ans)}, r_keys={len(r_ans)}")


def audit_step7():
    print("\n================ STEP 7 AUDIT (MOOMOO GROUPING, SUB-MIN LEAKAGE, OPTIONAL STOPPING) ================")
    D = pd.read_csv(os.path.join(IB, "moomoo_records", "moomoo_deals_v2.csv"))
    D["t"] = pd.to_datetime(D.create_time).dt.tz_localize("America/New_York")
    D = D[D.code.str.match(r"US\.(SPXW|SPX|SPY)\d{6}[CP]\d+")].sort_values("t")
    D["sgn"] = np.where(D.trd_side.astype(str).str.contains("BUY"), 1, -1)
    D["cash"] = -D.sgn * D.qty * D.price * 100

    # 1. Check multi-round-trip merging bug in groupby("code")
    merged_codes = 0
    split_rows = []
    orig_rows = []
    for code, g in D.groupby("code"):
        if g.sgn.iloc[0] != 1 or abs((g.sgn * g.qty).sum()) > 1e-9:
            continue
        cost = (g[g.sgn > 0].qty * g[g.sgn > 0].price * 100).sum()
        dr = 1 if code.split("US.")[1].rstrip("0123456789")[-1] == "C" else -1
        orig_rows.append(dict(code=code, et=g.t.iloc[0], xt=g.t.iloc[-1], dr=dr, hold=(g.t.iloc[-1]-g.t.iloc[0]).total_seconds()/60, pnl=g.cash.sum()))
        # Proper flat-to-flat position splitting
        pos = 0.0
        chunk = []
        n_rt = 0
        for r in g.itertuples():
            if pos == 0 and r.sgn < 0:
                break
            chunk.append(r)
            pos += r.sgn * r.qty
            if abs(pos) < 1e-9:
                n_rt += 1
                cdf = pd.DataFrame([c._asdict() for c in chunk])
                split_rows.append(dict(code=code, et=cdf.t.iloc[0], xt=cdf.t.iloc[-1], dr=dr,
                                       hold=(cdf.t.iloc[-1]-cdf.t.iloc[0]).total_seconds()/60, pnl=cdf.cash.sum()))
                chunk = []
        if n_rt > 1:
            merged_codes += 1

    Odf = pd.DataFrame(orig_rows)
    Sdf = pd.DataFrame(split_rows)
    print(f"moomoo code grouping audit: original groupby(code)={len(Odf)} positions | flat-to-flat split={len(Sdf)} positions | codes with >1 merged round-trip={merged_codes}")

    # Load clean moomoo SPY 1m
    MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
    tk = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
    S = pd.Series(MM.close.values, index=pd.MultiIndex.from_arrays([tk.dt.strftime("%Y-%m-%d"), tk.dt.hour * 60 + tk.dt.minute])).sort_index()
    S = S[~S.index.duplicated()]
    S_dict = S.to_dict()

    def mv(d, a, b):
        va = S_dict.get((d, a))
        vb = S_dict.get((d, b))
        if va is None or vb is None: return np.nan
        return (vb / va - 1.0) * 100.0

    # 2. Sub-minute pre-entry leakage check on owner_real_trades_decompose_v1.csv AND flat-to-flat split moomoo!
    IB_pos = pd.read_csv(os.path.join(AN, "owner_ibkr_positions_v1.csv"))
    ib_dups = IB_pos.duplicated(subset=["et", "contract"]).sum() if {"et", "contract"}.issubset(IB_pos.columns) else -1
    ib_dups_et_sym = IB_pos.duplicated(subset=["et", "sym"]).sum() if {"et", "sym"}.issubset(IB_pos.columns) else -1
    print(f"IBKR positions audit: rows={len(IB_pos)}, cols={list(IB_pos.columns)[:8]}, dup(et,contract)={ib_dups}, dup(et,sym)={ib_dups_et_sym}")

    P = pd.read_csv(os.path.join(AN, "owner_real_trades_decompose_v1.csv"))
    P["et_dt"] = pd.to_datetime(P["et"], format="ISO8601", utc=True).dt.tz_convert("America/New_York")
    P["sec"] = P["et_dt"].dt.second
    for label, sub in [("moomoo (orig 288)", P[P.src == "moomoo"]), ("IBKR US (86)", P[(P.src == "IBKR") & (P.zone == "US hours")])]:
        # Original: mv(m - 1, exm - 1) [entry priced at m:00 BEFORE entry second!]
        # Strict post-entry: mv(m, exm) [entry priced at m+1:00 strictly AFTER entry minute!]
        # Entry-minute-only move: mv(m - 1, m) * dr [move DURING the entry minute itself!]
        m_pre = np.array([mv(d, m - 1, m) * dr for d, m, dr in zip(sub.date, sub.m, sub.dr)])
        m_orig = sub["his"].to_numpy()
        m_post = np.array([mv(d, m, min(x, 959)) * dr for d, m, x, dr in zip(sub.date, sub.m, sub.exm, sub.dr)])
        raw_spy_post = np.array([mv(d, m, min(x, 959)) for d, m, x in zip(sub.date, sub.m, sub.exm)])
        # Day drift control: check call vs put mix and raw SPY drift during his holds
        call_pct = (sub.dr > 0).mean()
        # Check same-minute shuffle on strictly post-entry m -> exm!
        rng = np.random.default_rng(11)
        ok = np.isfinite(m_post)
        sub_ok = sub.loc[ok]
        mp_ok = m_post[ok]
        sh_post = np.array([
            np.nanmean([mv(d, m, min(m + int(hh), 959)) * dr for d, m, dr, hh in zip(sub_ok.date, sub_ok.m, sub_ok.dr, rng.permutation(sub_ok.hold.clip(1).round().values))])
            for _ in range(500)
        ])
        # Day-clustered SE of m_orig and m_post
        d_orig = sub.groupby("date")["his"].mean()
        d_post = pd.Series(mp_ok, index=sub_ok.date).groupby(level=0).mean()
        print(f"\n  {label}: n={len(sub)}, calls={call_pct:.1%}, median entry sec={sub.sec.median():.0f}s, raw SPY post-drift={np.nanmean(raw_spy_post):+.4f}%")
        print(f"    orig mv(m-1 -> exm-1): mean={np.nanmean(m_orig):+.4f}% (day_t={d_orig.mean()/(d_orig.std(ddof=1)/np.sqrt(len(d_orig))):.2f})")
        print(f"    entry-minute move mv(m-1 -> m): mean={np.nanmean(m_pre):+.4f}% (share of orig = {np.nanmean(m_pre)/max(abs(np.nanmean(m_orig)),1e-9)*100:.0f}%)")
        print(f"    STRICT post-entry mv(m -> exm): mean={np.nanmean(mp_ok):+.4f}% (day_t={d_post.mean()/(d_post.std(ddof=1)/np.sqrt(len(d_post))):.2f}) | shuffle mean={np.nanmean(sh_post):+.4f}% | beats shuffle={np.mean(np.nanmean(mp_ok) > sh_post):.1%}")

    # 3. Also test flat-to-flat split moomoo positions!
    Sdf["date"] = Sdf.et.dt.strftime("%Y-%m-%d")
    Sdf["m"] = Sdf.et.dt.hour * 60 + Sdf.et.dt.minute
    Sdf = Sdf[(Sdf.m >= 570) & (Sdf.m < 960) & (Sdf.hold <= 390)].copy()
    Sdf["exm"] = Sdf.m + np.maximum(Sdf.hold.round().astype(int), 1)
    Sdf["orig_mv"] = [mv(d, m - 1, min(x - 1, 959)) * dr for d, m, x, dr in zip(Sdf.date, Sdf.m, Sdf.exm, Sdf.dr)]
    Sdf["post_mv"] = [mv(d, m, min(x, 959)) * dr for d, m, x, dr in zip(Sdf.date, Sdf.m, Sdf.exm, Sdf.dr)]
    Sdf = Sdf.dropna(subset=["orig_mv", "post_mv"])
    rng = np.random.default_rng(11)
    sh_s_orig = np.array([np.nanmean([mv(d, m - 1, min(m - 1 + int(hh), 959)) * dr for d, m, dr, hh in zip(Sdf.date, Sdf.m, Sdf.dr, rng.permutation(Sdf.hold.clip(1).round().values))]) for _ in range(500)])
    sh_s_post = np.array([np.nanmean([mv(d, m, min(m + int(hh), 959)) * dr for d, m, dr, hh in zip(Sdf.date, Sdf.m, Sdf.dr, rng.permutation(Sdf.hold.clip(1).round().values))]) for _ in range(500)])
    print(f"\n  moomoo PROPER flat-to-flat split (n={len(Sdf)}, real P&L=${Sdf.pnl.sum():,.0f}):")
    print(f"    mv(m-1 -> exm-1): mean={Sdf.orig_mv.mean():+.4f}% vs shuffle={sh_s_orig.mean():+.4f}% (beats={np.mean(Sdf.orig_mv.mean()>sh_s_orig):.1%})")
    print(f"    mv(m   -> exm  ): mean={Sdf.post_mv.mean():+.4f}% vs shuffle={sh_s_post.mean():+.4f}% (beats={np.mean(Sdf.post_mv.mean()>sh_s_post):.1%})")


def audit_step8_diagnostic():
    print("\n================ STEP 8 DIAGNOSTIC (CALIBRATION FIX — DIAGNOSTIC ONLY) ================")
    MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
    tk = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
    X = pd.DataFrame(dict(date=tk.dt.strftime("%Y-%m-%d"), m=tk.dt.hour * 60 + tk.dt.minute, o=MM.open.values, h=MM.high.values, l=MM.low.values, c=MM.close.values))
    X = X[(X.m >= 570) & (X.m < 960)].drop_duplicates(["date", "m"])
    full = X.groupby("date").m.agg(["min", "max", "size"])
    full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] == 390)].index
    X = clean(X[X.date.isin(full)]).sort_values(["date", "m"]).reset_index(drop=True)
    days = sorted(X.date.unique())
    START = {d: i * 390 for i, d in enumerate(days)}
    C, O, H, L = X.c.values, X.o.values, X.h.values, X.l.values

    def sma_cn(x, n):
        y = np.empty(len(x)); p = np.nan
        for i, v in enumerate(x):
            if np.isfinite(v): p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
            y[i] = p
        return y

    MID = pd.Series(C).rolling(20).mean().values; SD = pd.Series(C).rolling(20).std(ddof=0).values
    d_ = np.r_[np.nan, np.diff(C)]; RSI = 100 * sma_cn(np.where(np.isfinite(d_), np.maximum(d_, 0), np.nan), 6) / sma_cn(np.abs(d_), 6)
    C5 = C[4::5]; MID5 = pd.Series(C5).rolling(20).mean().values; SD5 = pd.Series(C5).rolling(20).std(ddof=0).values
    NAMES = ["move", "best", "giveback", "logheld", "body", "band1", "rsi1", "against3", "band5", "logtto"]

    def feats(g0, dr, k):
        x = g0 + k; p0 = C[g0]; path = dr * (C[g0 + 1:x + 1] / p0 - 1) * 100; mv = path[-1]; best = max(path.max(), 0.0)
        rg = max(H[x] - L[x], 1e-9); m_x = 570 + (x % 390); j5 = (x + 1) // 5 - 1
        a3 = sum(dr * (C[x - i] - C[x - i - 1]) < 0 for i in range(3))
        return [mv, best, best - mv, np.log(k), dr * (C[x] - O[x]) / rg, dr * (C[x] - MID[x]) / max(2 * SD[x], 1e-9),
                dr * (RSI[x] - 50) / 50, a3, dr * (C5[j5] - MID5[j5]) / max(2 * SD5[j5], 1e-9), np.log(max(960 - m_x, 1))]

    T = pd.read_csv(os.path.join(AN, "owner_real_trades_decompose_v1.csv"))
    T = T[(T.zone == "US hours") & T.date.isin(START)].copy()
    T["g0"] = [START[d] + (m - 1 - 570) for d, m in zip(T.date, T.m)]
    T = T[T.m - 1 >= 570]
    T["kx"] = np.maximum(T.hold.round().astype(int), 1)
    tr, te = T[T.src == "moomoo"], T[T.src == "IBKR"]

    rows, ys = [], []
    for r in tr.itertuples():
        kmax = min(r.kx, 120, 959 - (570 + r.g0 % 390))
        for k in range(1, kmax + 1):
            rows.append(feats(r.g0, r.dr, k)); ys.append(1 if k == r.kx else 0)
    Xtr = np.array(rows, float); ytr = np.array(ys)

    def move(g0, dr, k): return dr * (C[g0 + k] / C[g0] - 1) * 100

    # Diagnostic D1: Drop logheld (idx 3) + L2=0.01, exact grid search tau to match train median 12 min
    keep = [0, 1, 2, 4, 5, 6, 7, 8, 9]
    mu1, sd1 = Xtr[:, keep].mean(0), Xtr[:, keep].std(0) + 1e-9
    Z1 = (Xtr[:, keep] - mu1) / sd1
    w1 = np.zeros(len(keep)); b1 = np.log(ytr.mean() / (1 - ytr.mean()))
    for _ in range(3000):
        p = 1 / (1 + np.exp(-(Z1 @ w1 + b1)))
        w1 -= 0.3 * (Z1.T @ (p - ytr) / len(ytr) + 0.01 * w1)
        b1 -= 0.3 * (p - ytr).mean()

    # Precompute p-paths for train & test
    def paths_p(R, mu, sd, w, b, cols):
        ps = []
        for r in R.itertuples():
            kmax = min(120, 959 - (570 + r.g0 % 390))
            arr = []
            for k in range(1, kmax + 1):
                fv = np.array(feats(r.g0, r.dr, k))[cols]
                arr.append(float(1 / (1 + np.exp(-(((fv - mu) / sd) @ w + b)))))
            ps.append(np.array(arr))
        return ps

    ptr1 = paths_p(tr, mu1, sd1, w1, b1, keep)
    pte1 = paths_p(te, mu1, sd1, w1, b1, keep)

    # Grid search tau on ptr1 to hit median == 12
    best_tau = None
    best_err = 1e9
    for tau in np.linspace(0.03, 0.12, 181):
        ks = [int(np.flatnonzero(p > tau)[0] + 1) if np.any(p > tau) else len(p) for p in ptr1]
        err = abs(np.median(ks) - tr.kx.median())
        if err < best_err:
            best_err = err; best_tau = tau
    ks_tr1 = [int(np.flatnonzero(p > best_tau)[0] + 1) if np.any(p > best_tau) else len(p) for p in ptr1]
    ks_te1 = [int(np.flatnonzero(p > best_tau)[0] + 1) if np.any(p > best_tau) else len(p) for p in pte1]

    # Diagnostic D2: Full 10-feature model (L2=0.01) with CUMULATIVE HAZARD exit: 1 - prod(1 - p_j) >= c
    mu2, sd2 = Xtr.mean(0), Xtr.std(0) + 1e-9
    Z2 = (Xtr - mu2) / sd2
    w2 = np.zeros(Xtr.shape[1]); b2 = np.log(ytr.mean() / (1 - ytr.mean()))
    for _ in range(3000):
        p = 1 / (1 + np.exp(-(Z2 @ w2 + b2)))
        w2 -= 0.3 * (Z2.T @ (p - ytr) / len(ytr) + 0.01 * w2)
        b2 -= 0.3 * (p - ytr).mean()
    ptr2 = paths_p(tr, mu2, sd2, w2, b2, list(range(10)))
    pte2 = paths_p(te, mu2, sd2, w2, b2, list(range(10)))
    best_c = None; best_err2 = 1e9
    for c_th in np.linspace(0.20, 0.80, 121):
        ks = [int(np.flatnonzero(1.0 - np.cumprod(1.0 - p) >= c_th)[0] + 1) if np.any(1.0 - np.cumprod(1.0 - p) >= c_th) else len(p) for p in ptr2]
        err = abs(np.median(ks) - tr.kx.median())
        if err < best_err2:
            best_err2 = err; best_c = c_th
    ks_tr2 = [int(np.flatnonzero(1.0 - np.cumprod(1.0 - p) >= best_c)[0] + 1) if np.any(1.0 - np.cumprod(1.0 - p) >= best_c) else len(p) for p in ptr2]
    ks_te2 = [int(np.flatnonzero(1.0 - np.cumprod(1.0 - p) >= best_c)[0] + 1) if np.any(1.0 - np.cumprod(1.0 - p) >= best_c) else len(p) for p in pte2]

    rng = np.random.default_rng(20261127)
    hk_te = np.minimum(te.kx.values, [959 - (570 + g % 390) for g in te.g0])
    sh_te = np.array([np.mean([move(g, d, min(k, 959 - (570 + g % 390))) for g, d, k in zip(te.g0, te.dr, rng.permutation(hk_te))]) for _ in range(500)])
    fx_te = np.array([move(g, d, min(int(np.median(hk_te)), 959 - (570 + g % 390))) for g, d in zip(te.g0, te.dr)])

    for nm, ktr, kte, param in [("D1 (no logheld, L2=0.01)", ks_tr1, ks_te1, f"tau={best_tau:.4f}"),
                                ("D2 (cum-hazard, L2=0.01)", ks_tr2, ks_te2, f"c={best_c:.3f}")]:
        m_tr = np.array([move(g, d, k) for g, d, k in zip(tr.g0, tr.dr, ktr)])
        m_te = np.array([move(g, d, k) for g, d, k in zip(te.g0, te.dr, kte)])
        beats = float(np.mean(m_te.mean() > sh_te))
        print(f"  {nm} ({param}): train_med={np.median(ktr):.1f}m mean={m_tr.mean():+.4f}% | test_IBKR_med={np.median(kte):.1f}m mean={m_te.mean():+.4f}% (fixed={fx_te.mean():+.4f}%, beats_shuf={beats:.1%}) -> PASS={bool(m_te.mean()>0 and m_te.mean()>fx_te.mean() and beats>=0.95)}")


def audit_step9():
    print("\n================ STEP 9 AUDIT (BLIND AGENT LEAKAGE & RE-SCORE) ================")
    # 1. Verify zero test IDs or dates leaked into agent_blind_trade/materials.json or OWNER_PROCESS.md
    mat = json.load(open(os.path.join(AN, "agent_blind_trade", "materials.json"), encoding="utf8"))
    proc = open(os.path.join(AN, "agent_blind_trade", "OWNER_PROCESS.md"), encoding="utf8").read()
    MAP = json.load(open(os.path.join(AN, "agent_blind_trade_MAPPING_do_not_share.json"), encoding="utf8"))
    K = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
    test_mids = set(MAP.values())
    test_dates = {K[m]["date"] for m in test_mids}
    mat_txt = json.dumps(mat)
    leaked_mids = [m for m in test_mids if m in mat_txt or m in proc]
    leaked_dates = [d for d in test_dates if d in mat_txt or d in proc]
    print(f"  Leakage check: test_mids in materials/process = {len(leaked_mids)} | test_dates in materials/process = {len(leaked_dates)}")
    # Check if any test moment overlaps a teaching_desk date!
    # We know teaching_desk is m000-m059, test is m060-m119
    teach_dates = {K[f"m{i:03d}"]["date"] for i in range(60)}
    overlap_dates = teach_dates & test_dates
    print(f"  Date overlap between m000-m059 (teaching) and m060-m119 (test): {len(overlap_dates)} dates")

    # 2. Re-score agent_calls.json independently
    G = json.load(open(os.path.join(AN, "agent_blind_trade", "agent_calls.json"), encoding="utf8"))
    A = {json.load(open(f, encoding="utf8"))["mid"]: json.load(open(f, encoding="utf8"))
         for f in glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json"))}
    rows = []
    for c in G["calls"]:
        mid = MAP[c["id"]]; a = A[mid]
        rows.append(dict(xid=c["id"], mid=mid, ag=c["call"], ag_h=c.get("hold_min"), own=a["dir"], own_h=a["horizon"],
                         ag_mv=(1 if c["call"]=="buy" else (-1 if c["call"]=="sell" else 0)) * a[f"m{int(c.get('hold_min') or 60)}"] if c["call"]!="hold" else np.nan,
                         own_mv=(1 if a["dir"]=="buy" else (-1 if a["dir"]=="sell" else 0)) * a[f"m{int(a['horizon'])}"] if a["dir"]!="hold" else np.nan))
    R = pd.DataFrame(rows)
    agree = (R.ag == R.own).mean()
    pa, po = R.ag.value_counts(normalize=True), R.own.value_counts(normalize=True)
    chance = sum(pa.get(k, 0) * po.get(k, 0) for k in ("buy", "hold", "sell"))
    kappa = (agree - chance) / (1 - chance)
    both = R[(R.ag != "hold") & (R.own != "hold")]
    print(f"  Re-scored n={len(R)}: agree={agree:.1%} vs chance={chance:.1%} (kappa={kappa:+.2f}) | both trade={len(both)}, same_dir={(both.ag==both.own).mean():.1%}")
    print(f"  SPY move: owner {int(R.own_mv.notna().sum())} trades, right={(R.own_mv.dropna()>0).mean():.1%}, mean={R.own_mv.dropna().mean():+.4f}% | agent {int(R.ag_mv.notna().sum())} trades, right={(R.ag_mv.dropna()>0).mean():.1%}, mean={R.ag_mv.dropna().mean():+.4f}%")
    # Also check m060-m068 (no 4h/D) vs m069-m119 (with 4h/D) inside these 30!
    print(f"  Of the 30 tested X01-X30: {int((R.mid < 'm069').sum())} are m060-m068 (pre-4h/D), {int((R.mid >= 'm069').sum())} are m069-m119 (with 4h/D)")


if __name__ == "__main__":
    audit_step1_and_2()
    audit_step3_4_5_6()
    audit_step7()
    audit_step8_diagnostic()
    audit_step9()
