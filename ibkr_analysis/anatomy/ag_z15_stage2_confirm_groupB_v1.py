"""Cycle 10 / Z15 Stage 2: ONE-SHOT SEALED CONFIRMATION on Group B (2024-01-02 .. 2026-07-09).
Frozen Addendum: PREREG_2026-12-01_cycle10-z15-spx-otm-credit-spreads_v1.md section 6 (filed 2026-12-01 10:28 AEST).
Single Primary Frozen Candidate: MOV(q50) CONF015 z=0.5 W=20 at 15:00 NY (fit ONCE on Group A 2017-2023).
Runs on train2: ~/mm/venv/bin/python -u ~/mm/z15/ag_z15_stage2_confirm_groupB_v1.py"""
import os, json
import numpy as np
import pandas as pd
import lightgbm as lgb

MM = os.path.expanduser("~/mm")
DIR = os.path.join(MM, "in", "spx_0dte_lasthour")
GROUP_B = os.path.join(DIR, "b_2024_2026_sealed")
OUT = os.path.join(MM, "z15")

M0, NS, LOOKBACK = 895, 70, 5
COMM = 0.013

FOMC_B = set("""2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18
2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10
2026-01-28 2026-03-18 2026-04-29 2026-06-17""".split())


def load_day(path):
    if not os.path.exists(path):
        return None
    d = pd.read_parquet(path, columns=["bid_px_00", "ask_px_00", "symbol"])
    if not len(d):
        return None
    ts = d.index.tz_convert("America/New_York")
    si = (ts.hour * 60 + ts.minute).values.astype(int) - M0
    sym = d["symbol"].astype(str)
    typ = np.where(sym.str[12].values == "C", 0, 1)
    k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 5000 == 0)
    if not ok.any():
        return None
    K = np.unique(k1000[ok] // 1000)
    ki = np.searchsorted(K, k1000[ok] // 1000)
    B = np.full((2, len(K), NS), np.nan)
    A = np.full((2, len(K), NS), np.nan)
    B[typ[ok], ki, si[ok]] = d["bid_px_00"].values[ok].astype(float)
    A[typ[ok], ki, si[ok]] = d["ask_px_00"].values[ok].astype(float)
    return dict(K=K, B=B, A=A)


def quote(D, ty, k, s, look=LOOKBACK):
    j = np.searchsorted(D["K"], k)
    if j >= len(D["K"]) or D["K"][j] != k:
        return None
    for q in range(s, max(s - look - 1, -1), -1):
        b, a = D["B"][ty, j, q], D["A"][ty, j, q]
        if np.isfinite(b) and np.isfinite(a) and a > 0 and a >= b and b >= 0:
            return float(b), float(a)
    return None


def forward_and_straddle(D, s):
    best = None
    for k in D["K"]:
        c, p = quote(D, 0, k, s, 0), quote(D, 1, k, s, 0)
        if c is None or p is None:
            continue
        cm, pm = 0.5 * (c[0] + c[1]), 0.5 * (p[0] + p[1])
        diff = abs(cm - pm)
        if best is None or diff < best[0]:
            best = (diff, float(k) + cm - pm, cm + pm, float(k))
    return None if best is None else (best[1], best[2], best[3])


def price_spread(D, s_fill, close_px, stype, ks_short, W, f=1.0):
    ty = 1 if stype == "PCS" else 0
    kl = ks_short - W if stype == "PCS" else ks_short + W
    qs = quote(D, ty, ks_short, s_fill, LOOKBACK)
    ql = quote(D, ty, kl, s_fill, LOOKBACK)
    if qs is None or ql is None:
        return None
    ps = 0.5 * (qs[0] + qs[1]) - f * 0.5 * (qs[1] - qs[0])
    pl = 0.5 * (ql[0] + ql[1]) + f * 0.5 * (ql[1] - ql[0])
    net_cr = ps - pl - 2 * COMM
    if not (0.25 <= net_cr <= W - 0.50):
        return None
    if stype == "PCS":
        payoff = max(ks_short - close_px, 0.0) - max(kl - close_px, 0.0)
    else:
        payoff = max(close_px - ks_short, 0.0) - max(close_px - kl, 0.0)
    net_pnl = net_cr - payoff
    risk = W - net_cr
    return dict(credit=net_cr, risk=risk, pnl_pts=net_pnl, ret_risk=net_pnl / risk * 100.0, usd=net_pnl * 100.0)


def eval_stage2(df, label):
    if len(df) < 5:
        return dict(label=label, n=int(len(df)))
    r = df["ret_risk"].values
    usd = df["usd"].values
    yrs = df["year"].values
    rng = np.random.default_rng(11)
    idx = rng.integers(0, len(r), size=(4000, len(r)))
    b95 = float(np.quantile(r[idx].mean(axis=1), 0.05))
    sr = np.sort(r)
    wo3 = float(sr[:-3].mean()) if len(sr) > 3 else float("nan")
    h1 = float(r[yrs == 2024].mean()) if (yrs == 2024).any() else float("nan")
    h2 = float(r[yrs >= 2025].mean()) if (yrs >= 2025).any() else float("nan")
    yr_dict = {int(y): round(float(g.ret_risk.mean()), 2) for y, g in df.groupby("year")}
    yr_n = {int(y): int(len(g)) for y, g in df.groupby("year")}
    pcs = df[df.stype == "PCS"]; ccs = df[df.stype == "CCS"]
    sd = float(r.std(ddof=1))
    tstat = float(r.mean() / (sd / np.sqrt(len(r)))) if sd > 0 else float("nan")
    cum = np.cumsum(usd)
    mdd = float((cum - np.maximum.accumulate(np.r_[0.0, cum])[1:]).min())
    return dict(
        label=label, n=int(len(df)), win=round(float((r > 0).mean() * 100), 1),
        mean=round(float(r.mean()), 2), b95=round(b95, 2), t=round(tstat, 2), wo3=round(wo3, 2),
        h1_2024=round(h1, 2), h2_2526=round(h2, 2), yrs=yr_dict, yr_n=yr_n,
        pcs_mean=round(float(pcs.ret_risk.mean()), 2) if len(pcs) else None, pcs_n=int(len(pcs)),
        ccs_mean=round(float(ccs.ret_risk.mean()), 2) if len(ccs) else None, ccs_n=int(len(ccs)),
        worst=round(float(r.min()), 1), usd_mean=round(float(usd.mean()), 1),
        usd_tot=round(float(usd.sum()), 0), mdd_usd=round(mdd, 0),
    )


def main():
    print("Stage 2 ONE-SHOT SEALED CONFIRMATION on Group B (2024-01-02 .. 2026-07-09)", flush=True)
    CLOSE = json.load(open(os.path.join(DIR, "spx_0dte_lasthour_plan_v1.json")))["spx_close"]

    # Unified VIX series 1990-2026 (strictly lagged 1 trading day!)
    vix = pd.read_csv(os.path.join(OUT, "VIX_daily.csv")).sort_values("date").reset_index(drop=True)
    vix["prev_vix"] = vix["close"].shift(1)
    vix_map = vix.set_index("date")["prev_vix"].to_dict()

    # Unified SqueezeMetrics GEX/DIX (strictly lagged 1 trading day!)
    gex = pd.read_csv(os.path.join(MM, "in", "squeezemetrics_dix_gex.csv")).sort_values("date").reset_index(drop=True)
    gex["gex_z"] = (gex["gex"] - gex["gex"].rolling(252, min_periods=60).mean()) / (gex["gex"].rolling(252, min_periods=60).std() + 1e-6)
    gex["prev_gex"] = gex["gex"].shift(1)
    gex["prev_gex_z"] = gex["gex_z"].shift(1)
    gex["prev_dix"] = gex["dix"].shift(1)
    gex_map = gex.set_index("date")[["prev_gex", "prev_gex_z", "prev_dix"]].to_dict("index")

    # Fit frozen move-risk model ONCE on ALL Group A 2017-2023 non-Fed rows (tm=900)
    DFA = pd.read_parquet(os.path.join(OUT, "z15_groupA_rows.parquet"))
    tr_tbl = DFA[(DFA.tm == 900) & (DFA.fill == "cross") & (~DFA.fomc) & (DFA.year >= 2017)].drop_duplicates("date").sort_values("date").reset_index(drop=True)
    # Replace prev_vix with unified VIX_daily.csv so train and confirm use identical VIX source
    tr_tbl["prev_vix"] = tr_tbl["date"].map(vix_map)
    tr_tbl["abs_gap"] = tr_tbl["L_gap"].abs()
    tr_tbl["abs_Dbody"] = tr_tbl["T_D_body"].abs()
    tr_tbl["abs_4hbody"] = tr_tbl["T_4h_body"].abs()
    tr_tbl["abs_conf"] = tr_tbl["conf_score"].abs()

    mfeats = ["prev_gex_z", "prev_dix", "prev_vix", "M_pct", "M_over_rv60", "L_rng_adr", "L_adr_rank",
              "L_vol60", "L_eff", "abs_gap", "abs_Dbody", "abs_4hbody", "abs_conf", "C_D_nr7", "C_D_wide", "wd"]
    par = dict(objective="regression", learning_rate=0.05, num_leaves=4, min_data_in_leaf=30,
               lambda_l2=20.0, feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, verbose=-1, seed=7)

    model_frozen = lgb.train(par, lgb.Dataset(tr_tbl[mfeats], np.clip(tr_tbl["y_move"].values, 0, 5.0)), 60)
    p_tr = model_frozen.predict(tr_tbl[mfeats])
    q50_frozen = float(np.quantile(p_tr, 0.50))
    print(f"Frozen Group A model fit on n={len(tr_tbl)} days (2017-2023) | frozen q50={q50_frozen:.4f}", flush=True)

    # Load causal confluence features for Group B (e=900 ONLY)
    f1_cols = ["date", "e", "T_agree", "T_15m_stack", "T_1h_stack", "T_D_body", "T_4h_body",
               "A_15m_macd", "A_1h_macd", "A_15m_bb", "A_5m_bb",
               "L_rng_adr", "L_adr_rank", "L_vol60", "L_eff", "L_gap"]
    F1 = pd.read_parquet(os.path.join(MM, "conf_v1", "confluence_v1_feats.parquet"), columns=f1_cols)
    F1 = F1[(F1.date >= "2024-01-01") & (F1.e == 900)].copy()
    f2_cols = ["date", "e", "M_15m_ma_align", "M_5m_ma_align", "M_15m_ema_net", "N_15m_bull", "N_15m_bear", "C_D_nr7", "C_D_wide"]
    F2 = pd.read_parquet(os.path.join(OUT, "confluence_v2_bookfeats.parquet"), columns=f2_cols)
    F2 = F2[(F2.date >= "2024-01-01") & (F2.e == 900)].copy()
    FM = F1.merge(F2, on=["date", "e"], how="left")
    trend_sig = (FM["T_agree"] + FM["T_15m_stack"] + FM["T_1h_stack"] + np.sign(FM["T_D_body"]) + np.sign(FM["T_4h_body"])) / 5.0
    ta_sig = (np.sign(FM["A_15m_macd"]) + np.sign(FM["A_1h_macd"]) + np.sign(FM["A_15m_bb"]) + np.sign(FM["A_5m_bb"])) / 4.0
    pat_sig = (FM["M_15m_ma_align"] + FM["M_5m_ma_align"] + np.sign(FM["M_15m_ema_net"]) + np.sign(FM["N_15m_bull"] - FM["N_15m_bear"])) / 4.0
    FM["conf_score"] = (trend_sig + ta_sig + pat_sig) / 3.0
    feat_map = FM.set_index("date").to_dict("index")

    # Read Group B files ONCE
    b_days = sorted(f[:-8] for f in os.listdir(GROUP_B) if f.endswith(".parquet"))
    print(f"Reading Group B sealed: {len(b_days)} files ({b_days[0]}..{b_days[-1]})", flush=True)

    rows = []
    skipped = dict(no_close=0, no_file=0, no_fs=0, fomc=0)
    for i, d in enumerate(b_days):
        if d in FOMC_B:
            skipped["fomc"] += 1
            continue
        if d not in CLOSE:
            skipped["no_close"] += 1
            continue
        D = load_day(os.path.join(GROUP_B, f"{d}.parquet"))
        if D is None:
            skipped["no_file"] += 1
            continue
        s_dec = 900 - M0
        s_fill = 901 - M0
        fs = forward_and_straddle(D, s_dec)
        if fs is None:
            skipped["no_fs"] += 1
            continue
        F, M, K_atm = fs
        if M <= 0.2:
            skipped["no_fs"] += 1
            continue
        close_px = float(CLOSE[d])
        yr = int(d[:4])
        wd = pd.Timestamp(d).day_of_week
        gm = gex_map.get(d, {})
        pvix = vix_map.get(d, np.nan)
        fm = feat_map.get(d, {})
        vol60 = fm.get("L_vol60", np.nan)
        rec_base = dict(
            date=d, year=yr, wd=wd, F=F, M=M, close=close_px, y_move=abs(close_px - F) / M,
            prev_gex=gm.get("prev_gex", np.nan), prev_gex_z=gm.get("prev_gex_z", np.nan),
            prev_dix=gm.get("prev_dix", np.nan), prev_vix=pvix,
            M_pct=M / F * 100.0,
            M_over_rv60=(M / F * 1e4) / max(vol60, 0.5) if np.isfinite(vol60) else np.nan,
            **{k: fm.get(k, np.nan) for k in ("conf_score", "L_rng_adr", "L_adr_rank", "L_vol60", "L_eff", "L_gap", "T_D_body", "T_4h_body", "C_D_nr7", "C_D_wide")}
        )
        rec_base["abs_gap"] = abs(rec_base["L_gap"]) if np.isfinite(rec_base["L_gap"]) else np.nan
        rec_base["abs_Dbody"] = abs(rec_base["T_D_body"]) if np.isfinite(rec_base["T_D_body"]) else np.nan
        rec_base["abs_4hbody"] = abs(rec_base["T_4h_body"]) if np.isfinite(rec_base["T_4h_body"]) else np.nan
        rec_base["abs_conf"] = abs(rec_base["conf_score"]) if np.isfinite(rec_base["conf_score"]) else np.nan

        z = 0.5
        for W in (20.0, 10.0):
            d_raw = max(5.0, round(z * M / 5.0) * 5.0)
            d_cap = min(d_raw, 35.0 - W)
            if d_cap < 5.0:
                continue
            k_atm5 = round(F / 5.0) * 5.0
            kp = k_atm5 - d_cap
            kc = k_atm5 + d_cap
            rp = price_spread(D, s_fill, close_px, "PCS", kp, W, f=1.0)
            rc = price_spread(D, s_fill, close_px, "CCS", kc, W, f=1.0)
            if rp is not None:
                rows.append(dict(**rec_base, W=W, stype="PCS", **rp))
            if rc is not None:
                rows.append(dict(**rec_base, W=W, stype="CCS", **rc))
            if rp is not None and rc is not None:
                ic_cr = rp["credit"] + rc["credit"]
                if 0.50 <= ic_cr <= W - 0.50:
                    ic_pnl = rp["pnl_pts"] + rc["pnl_pts"]
                    ic_risk = W - ic_cr
                    rows.append(dict(**rec_base, W=W, stype="IC",
                                     credit=ic_cr, risk=ic_risk, pnl_pts=ic_pnl,
                                     ret_risk=ic_pnl / ic_risk * 100.0, usd=ic_pnl * 100.0))

    DB = pd.DataFrame(rows)
    # Score frozen model on Group B day table
    b_day = DB.drop_duplicates("date").sort_values("date").reset_index(drop=True)
    b_day["pred_frozen"] = model_frozen.predict(b_day[mfeats])

    # Expanding-year diagnostic refit (strictly causal: 2024 uses <=2023, 2025 uses <=2024, 2026 uses <=2025)
    all_day = pd.concat([tr_tbl[["date", "year", "y_move"] + mfeats], b_day[["date", "year", "y_move"] + mfeats]], ignore_index=True).sort_values("date").reset_index(drop=True)
    b_day["pred_exp"] = np.nan; b_day["q50_exp"] = np.nan
    for yr in (2024, 2025, 2026):
        tr = all_day["year"] < yr
        te_mask = b_day["year"] == yr
        if te_mask.sum() == 0:
            continue
        m_exp = lgb.train(par, lgb.Dataset(all_day.loc[tr, mfeats], np.clip(all_day.loc[tr, "y_move"].values, 0, 5.0)), 60)
        p_t = m_exp.predict(all_day.loc[tr, mfeats])
        b_day.loc[te_mask, "pred_exp"] = m_exp.predict(b_day.loc[te_mask, mfeats])
        b_day.loc[te_mask, "q50_exp"] = float(np.quantile(p_t, 0.50))

    DB = DB.merge(b_day[["date", "pred_frozen", "pred_exp", "q50_exp"]], on="date", how="left")
    DB.to_parquet(os.path.join(OUT, "z15_groupB_confirm_rows.parquet"), index=False)

    print(f"Group B valid non-Fed days: {DB.date.nunique()} | skipped: {skipped}", flush=True)
    print(f"Share of Group B days with pred_frozen <= q50_frozen ({q50_frozen:.4f}): {(b_day.pred_frozen <= q50_frozen).mean() * 100:.1f}%", flush=True)

    out = dict(frozen_q50=q50_frozen, skipped=skipped, groupB_days=int(DB.date.nunique()), tables={})

    for W in (20.0, 10.0):
        Dw = DB[DB.W == W]
        tag = f"W{int(W)}"
        print(f"\n==================== GROUP B SEALED CONFIRMATION (15:00 NY, z=0.5, W={int(W)}) ====================")
        c_same = ((Dw.stype == "PCS") & (Dw.conf_score >= 0.15)) | ((Dw.stype == "CCS") & (Dw.conf_score <= -0.15))
        c_opp  = ((Dw.stype == "CCS") & (Dw.conf_score >= 0.15)) | ((Dw.stype == "PCS") & (Dw.conf_score <= -0.15))
        lo_frz = Dw.pred_frozen <= q50_frozen
        hi_frz = Dw.pred_frozen > q50_frozen
        lo_exp = Dw.pred_exp <= Dw.q50_exp
        gex_ok = Dw.date <= "2026-01-14"

        checks = [
            ("PRIMARY_FROZEN_FULL",       Dw[c_same & lo_frz]),
            ("DIAG_FROZEN_GEX_COMPLETE",  Dw[c_same & lo_frz & gex_ok]),
            ("DIAG_EXPANDING_FULL",       Dw[c_same & lo_exp]),
            ("DIAG_SKIPPED_HIGH_RISK",    Dw[c_same & hi_frz]),
            ("DIAG_OPP_SIDE_LOW_RISK",    Dw[c_opp & lo_frz]),
            ("DIAG_CONF015_ALL",          Dw[c_same]),
            ("DIAG_BASE_PCS",             Dw[Dw.stype == "PCS"]),
            ("DIAG_BASE_CCS",             Dw[Dw.stype == "CCS"]),
            ("DIAG_BASE_IC",              Dw[Dw.stype == "IC"]),
        ]
        out["tables"][tag] = {}
        for nm, df_sub in checks:
            s = eval_stage2(df_sub, nm)
            out["tables"][tag][nm] = s
            print(f"  {nm:26s} | n={s['n']:3d} win={s.get('win',0):4.1f}% mean={s.get('mean',0):+6.2f}% b95={s.get('b95',0):+6.2f}% t={s.get('t',0):+5.2f} "
                  f"wo3={s.get('wo3',0):+6.2f}% 2024/25-26={s.get('h1_2024',0):+5.2f}/{s.get('h2_2526',0):+5.2f} | "
                  f"PCS={s.get('pcs_mean')}({s.get('pcs_n')}) CCS={s.get('ccs_mean')}({s.get('ccs_n')}) | "
                  f"tot=${s.get('usd_tot',0):+,.0f} mdd=${s.get('mdd_usd',0):+,.0f} | yrs={s.get('yrs')}")

    # Explicit Pre-Set Stage 2 PASS Check on Primary W20 Frozen Full
    P = out["tables"]["W20"]["PRIMARY_FROZEN_FULL"]
    passed = bool(
        P.get("n", 0) >= 10
        and P.get("mean", -99) > 0
        and P.get("h1_2024", -99) > 0
        and P.get("h2_2526", -99) > 0
        and P.get("wo3", -99) > 0
        and P.get("b95", -99) > 0
    )
    out["STAGE2_VERDICT"] = "PASS" if passed else "FAIL"
    print(f"\n>>> PRE-SET STAGE 2 VERDICT (PRIMARY_FROZEN_FULL W=20): {out['STAGE2_VERDICT']} <<<", flush=True)
    with open(os.path.join(OUT, "z15_groupB_confirm_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("Saved z15_groupB_confirm_results.json", flush=True)


if __name__ == "__main__":
    main()
