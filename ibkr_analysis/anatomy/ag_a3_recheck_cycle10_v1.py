"""Cycle A3 (part 2): Exact missing-bid pricing re-check of Cycle 10 / Z15 SPX OTM Credit Spreads
(Group A 2016-2023 Stage 1 AND Group B 2024-2026 Stage 2; both already scored and closed).
Matches ag_z15_spx_otm_spreads_v1.py and ag_z15_stage2_confirm_groupB_v1.py exactly on features,
strikes, and MOV(q50) model; compares 'as_filed' vs 'fixed' (missing bid = $0; bought OTM long wing
requires finite ask > 0 only) and counts every dropped trade by cause.
Runs on train2 in ~/mm/ag_work:
  ~/mm/venv/bin/python -u ~/mm/ag_work/ag_a3_recheck_cycle10_v1.py
"""
import json
import os
import numpy as np
import pandas as pd
import lightgbm as lgb

MM = os.path.expanduser("~/mm")
DIR = os.path.join(MM, "in", "spx_0dte_lasthour")
GROUP_A = os.path.join(DIR, "a_2016_2023")
GROUP_B = os.path.join(DIR, "b_2024_2026_sealed")
Z15 = os.path.join(MM, "z15")
OUT = os.path.join(MM, "ag_work")
os.makedirs(OUT, exist_ok=True)

M0, NS, LOOKBACK = 895, 70, 5
COMM = 0.013

FOMC_A = set("""2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13
2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13""".split())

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


def quote_old(D, ty, k, s, look=LOOKBACK):
    j = np.searchsorted(D["K"], k)
    if j >= len(D["K"]) or D["K"][j] != k:
        return None, "strike_missing"
    for q in range(s, max(s - look - 1, -1), -1):
        b, a = D["B"][ty, j, q], D["A"][ty, j, q]
        if np.isfinite(b) and np.isfinite(a) and a > 0 and a >= b and b >= 0:
            return (float(b), float(a)), "ok"
    return None, "no_bid_and_ask"


def quote_new(D, ty, k, s, is_buy, look=LOOKBACK):
    j = np.searchsorted(D["K"], k)
    if j >= len(D["K"]) or D["K"][j] != k:
        return None, "strike_missing"
    for q in range(s, max(s - look - 1, -1), -1):
        b, a = D["B"][ty, j, q], D["A"][ty, j, q]
        b0 = float(b) if np.isfinite(b) else 0.0
        if is_buy:
            if np.isfinite(a) and a > 0 and b0 >= 0 and a >= b0:
                return (b0, float(a)), "ok"
        else:
            if np.isfinite(a) and a > 0 and b0 >= 0 and a >= b0:
                return (b0, float(a)), "ok"
            if np.isnan(a) and np.isfinite(b) and b >= 0:
                return (float(b), np.nan), "ok"
    return None, ("no_ask" if is_buy else "no_sell_quote")


def forward_and_straddle(D, s, fixed=False):
    best = None
    for k in D["K"]:
        if fixed:
            c, _ = quote_new(D, 0, k, s, is_buy=True, look=0)
            p, _ = quote_new(D, 1, k, s, is_buy=True, look=0)
        else:
            c, _ = quote_old(D, 0, k, s, 0)
            p, _ = quote_old(D, 1, k, s, 0)
        if c is None or p is None:
            continue
        cm, pm = 0.5 * (c[0] + c[1]), 0.5 * (p[0] + p[1])
        diff = abs(cm - pm)
        if best is None or diff < best[0]:
            best = (diff, float(k) + cm - pm, cm + pm, float(k))
    return None if best is None else (best[1], best[2], best[3])


def price_spread(D, s_fill, close_px, stype, ks_short, W, fixed=False):
    ty = 1 if stype == "PCS" else 0
    kl = ks_short - W if stype == "PCS" else ks_short + W
    if fixed:
        qs, rs = quote_new(D, ty, ks_short, s_fill, is_buy=False)
        ql, rl = quote_new(D, ty, kl, s_fill, is_buy=True)
    else:
        qs, rs = quote_old(D, ty, ks_short, s_fill)
        ql, rl = quote_old(D, ty, kl, s_fill)
    if qs is None:
        return None, f"short_{rs}"
    if ql is None:
        return None, f"long_{rl}"
    ps = qs[0]
    pl = ql[1]
    net_cr = ps - pl - 2 * COMM
    if net_cr < 0.25:
        return None, "credit_lt_0.25"
    if net_cr > W - 0.50:
        return None, "credit_gt_max"
    if stype == "PCS":
        payoff = max(ks_short - close_px, 0.0) - max(kl - close_px, 0.0)
    else:
        payoff = max(close_px - ks_short, 0.0) - max(close_px - kl, 0.0)
    net_pnl = net_cr - payoff
    risk = W - net_cr
    return dict(credit=net_cr, risk=risk, pnl_pts=net_pnl, ret_risk=net_pnl / risk * 100.0, usd=net_pnl * 100.0), "ok"


def eval_book(df):
    if len(df) < 5:
        return dict(n=int(len(df)))
    r = df["ret_risk"].values
    usd = df["usd"].values
    rng = np.random.default_rng(11)
    idx = rng.integers(0, len(r), size=(4000, len(r)))
    b95 = float(np.quantile(r[idx].mean(axis=1), 0.05))
    sd = float(r.std(ddof=1))
    tstat = float(r.mean() / (sd / np.sqrt(len(r)))) if sd > 0 else float("nan")
    yr_means = df.groupby("year")["ret_risk"].mean()
    return dict(
        n=int(len(df)),
        win=round(float((r > 0).mean() * 100.0), 1),
        mean=round(float(r.mean()), 2),
        t=round(tstat, 2),
        b95=round(b95, 2),
        usd_mean=round(float(usd.mean()), 1),
        usd_tot=round(float(usd.sum()), 0),
        yrs_pos=f"{int((yr_means > 0).sum())}/{len(yr_means)}",
    )


def main():
    CLOSE = json.load(open(os.path.join(DIR, "spx_0dte_lasthour_plan_v1.json")))["spx_close"]
    days_a = sorted(f[:-8] for f in os.listdir(GROUP_A) if f.endswith(".parquet"))
    days_b = sorted(f[:-8] for f in os.listdir(GROUP_B) if f.endswith(".parquet"))

    # Features identical to ag_z15_spx_otm_spreads_v1.py
    gex = pd.read_csv(os.path.join(MM, "in", "squeezemetrics_dix_gex.csv")).sort_values("date").reset_index(drop=True)
    gex["gex_z"] = (gex["gex"] - gex["gex"].rolling(252, min_periods=60).mean()) / (gex["gex"].rolling(252, min_periods=60).std() + 1e-6)
    gex["prev_gex_z"] = gex["gex_z"].shift(1)
    gex["prev_dix"] = gex["dix"].shift(1)
    gex_map = gex.set_index("date")[["prev_gex_z", "prev_dix"]].to_dict("index")

    v1 = pd.read_csv(os.path.join(MM, "in", "VIX_History_to2023.csv"))
    v1["date"] = pd.to_datetime(v1["DATE"]).dt.strftime("%Y-%m-%d")
    v1 = v1[["date", "CLOSE"]].rename(columns={"CLOSE": "vix"})
    v2 = pd.read_csv(os.path.join(MM, "in", "cboe_vix_daily_pre20251103.csv"))
    dcol = "DATE" if "DATE" in v2.columns else "date"
    ccol = "CLOSE" if "CLOSE" in v2.columns else ("vix" if "vix" in v2.columns else "close")
    v2["date"] = pd.to_datetime(v2[dcol]).dt.strftime("%Y-%m-%d")
    v2 = v2[["date", ccol]].rename(columns={ccol: "vix"})
    vix = pd.concat([v1, v2], ignore_index=True).drop_duplicates("date", keep="last").sort_values("date").reset_index(drop=True)
    vix["prev_vix"] = vix["vix"].shift(1)
    vix_map = vix.set_index("date")["prev_vix"].to_dict()

    f1_cols = ["date", "e", "T_agree", "T_15m_stack", "T_1h_stack", "T_D_body", "T_4h_body",
               "A_15m_macd", "A_1h_macd", "A_15m_bb", "A_5m_bb",
               "L_rng_adr", "L_adr_rank", "L_vol60", "L_eff", "L_gap"]
    F1 = pd.read_parquet(os.path.join(MM, "conf_v1", "confluence_v1_feats.parquet"), columns=f1_cols)
    F1 = F1[F1.e.isin([900, 930])].copy()
    f2_cols = ["date", "e", "M_15m_ma_align", "M_5m_ma_align", "M_15m_ema_net", "N_15m_bull", "N_15m_bear", "C_D_nr7", "C_D_wide"]
    F2 = pd.read_parquet(os.path.join(Z15, "confluence_v2_bookfeats.parquet"), columns=f2_cols)
    F2 = F2[F2.e.isin([900, 930])].copy()
    FM = F1.merge(F2, on=["date", "e"], how="left")
    trend_sig = (FM["T_agree"] + FM["T_15m_stack"] + FM["T_1h_stack"] + np.sign(FM["T_D_body"]) + np.sign(FM["T_4h_body"])) / 5.0
    ta_sig = (np.sign(FM["A_15m_macd"]) + np.sign(FM["A_1h_macd"]) + np.sign(FM["A_15m_bb"]) + np.sign(FM["A_5m_bb"])) / 4.0
    pat_sig = (FM["M_15m_ma_align"] + FM["M_5m_ma_align"] + np.sign(FM["M_15m_ema_net"]) + np.sign(FM["N_15m_bull"] - FM["N_15m_bear"])) / 4.0
    FM["conf_score"] = (trend_sig + ta_sig + pat_sig) / 3.0
    feat_map = FM.set_index(["date", "e"]).to_dict("index")

    # Preload day_tbl for Group A and Group B (tm=900) to reproduce EXACT MOV(q50) scores
    def build_day_tbl(days_list, group_dir, fomc):
        rows = []
        cache = {}
        for d in days_list:
            if d in fomc or d not in CLOSE:
                continue
            D = load_day(os.path.join(group_dir, f"{d}.parquet"))
            if D is None:
                continue
            cache[d] = D
            fs = forward_and_straddle(D, 900 - M0, fixed=False)
            if fs is None or fs[1] <= 0.2:
                continue
            F, M, _ = fs
            fm = feat_map.get((d, 900), {})
            gm = gex_map.get(d, {})
            vol60 = fm.get("L_vol60", np.nan)
            rows.append(dict(
                date=d, year=int(d[:4]), wd=pd.Timestamp(d).dayofweek,
                y_move=abs(float(CLOSE[d]) - F) / M,
                prev_gex_z=gm.get("prev_gex_z", np.nan), prev_dix=gm.get("prev_dix", np.nan),
                prev_vix=vix_map.get(d, np.nan), M_pct=M / F * 100.0,
                M_over_rv60=(M / F * 1e4) / max(vol60, 0.5) if np.isfinite(vol60) else np.nan,
                L_rng_adr=fm.get("L_rng_adr", np.nan), L_adr_rank=fm.get("L_adr_rank", np.nan),
                L_vol60=vol60, L_eff=fm.get("L_eff", np.nan),
                abs_gap=abs(fm.get("L_gap", np.nan)) if pd.notna(fm.get("L_gap")) else np.nan,
                abs_Dbody=abs(fm.get("T_D_body", np.nan)) if pd.notna(fm.get("T_D_body")) else np.nan,
                abs_4hbody=abs(fm.get("T_4h_body", np.nan)) if pd.notna(fm.get("T_4h_body")) else np.nan,
                abs_conf=abs(fm.get("conf_score", np.nan)) if pd.notna(fm.get("conf_score")) else np.nan,
                conf_score=fm.get("conf_score", np.nan),
                C_D_nr7=fm.get("C_D_nr7", np.nan), C_D_wide=fm.get("C_D_wide", np.nan),
            ))
        return pd.DataFrame(rows), cache

    print("Loading Group A (2016-2023) & Group B (2024-2026)...", flush=True)
    mA, cacheA = build_day_tbl(days_a, GROUP_A, FOMC_A)
    mB, cacheB = build_day_tbl(days_b, GROUP_B, FOMC_B)

    mfeats = ["prev_gex_z", "prev_dix", "prev_vix", "M_pct", "M_over_rv60", "L_rng_adr", "L_adr_rank",
              "L_vol60", "L_eff", "abs_gap", "abs_Dbody", "abs_4hbody", "abs_conf", "C_D_nr7", "C_D_wide", "wd"]
    par = dict(objective="regression", learning_rate=0.05, num_leaves=4, min_data_in_leaf=30,
               lambda_l2=20.0, feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, verbose=-1, seed=7)

    # Exact expanding Group A OOF (2019-2023) — matches ag_z15_spx_otm_spreads_v1.py
    movA, q50A = {}, {}
    subA = mA[mA.year >= 2017].copy().reset_index(drop=True)
    for yr in range(2018, 2024):
        tr = subA["year"] < yr
        te = subA["year"] == yr
        if tr.sum() < 80 or te.sum() == 0:
            continue
        Xtr = subA.loc[tr, mfeats]
        ytr = np.clip(subA.loc[tr, "y_move"].values, 0, 5.0)
        mod = lgb.train(par, lgb.Dataset(Xtr, ytr), 60)
        p_tr = mod.predict(Xtr)
        p_te = mod.predict(subA.loc[te, mfeats])
        q50 = float(np.quantile(p_tr, 0.50))
        if yr >= 2019:
            for d, p in zip(subA.loc[te, "date"].values, p_te):
                movA[d] = float(p)
                q50A[d] = q50

    # Frozen Group B model fit on Group A 2017-2023
    XtrA = subA[mfeats]
    ytrA = np.clip(subA["y_move"].values, 0, 5.0)
    modB = lgb.train(par, lgb.Dataset(XtrA, ytrA), 60)
    q50_frozen = float(np.quantile(modB.predict(XtrA), 0.50))
    predsB = modB.predict(mB[mfeats])
    movB = {d: float(p) for d, p in zip(mB["date"].values, predsB)}
    q50B = {d: q50_frozen for d in mB["date"].values}
    print(f"Frozen Group B q50 = {q50_frozen:.4f}", flush=True)

    def run_audit(days_list, cache, fomc, mov_map, q50_map, label):
        cfgs = [
            "15:00|PCS|z0.5|W20", "15:00|CCS|z0.5|W20", "15:00|PCS|z0.5|W10", "15:00|CCS|z0.5|W10",
            "15:00|PCS|z1.0|W20", "15:00|CCS|z1.0|W20",
            "15:00|CONF|z0.5|W20", "15:00|CONF|z0.5|W10",
            "15:30|PCS|z0.5|W20", "15:30|CCS|z0.5|W20",
        ]
        recs = {m: {c: [] for c in cfgs} for m in ("as_filed", "fixed")}
        drops = {m: {c: dict(total=0, no_fwd=0, kept=0, reasons={}) for c in cfgs} for m in ("as_filed", "fixed")}

        for d in days_list:
            if d in fomc or d not in CLOSE or d not in cache:
                continue
            D = cache[d]
            close_px = float(CLOSE[d])
            yr = int(d[:4])

            for tm, tstr in ((900, "15:00"), (930, "15:30")):
                s_dec = tm - M0
                s_fill = tm + 1 - M0
                for mode, fx in (("as_filed", False), ("fixed", True)):
                    fs = forward_and_straddle(D, s_dec, fixed=fx)
                    tm_cfgs = [c for c in cfgs if c.startswith(tstr) and "CONF" not in c]
                    if fs is None or fs[1] <= 0.2:
                        for c in tm_cfgs:
                            drops[mode][c]["total"] += 1
                            drops[mode][c]["no_fwd"] += 1
                        continue
                    F, M, _ = fs
                    k_atm5 = round(F / 5.0) * 5.0
                    abs_mv = abs(close_px - F) / F * 100.0

                    for c in tm_cfgs:
                        _, stype, zstr, wstr = c.split("|")
                        z = float(zstr[1:])
                        W = float(wstr[1:])
                        d_raw = max(5.0, round(z * M / 5.0) * 5.0)
                        d_cap = min(d_raw, 35.0 - W)
                        if d_cap < 5.0:
                            continue
                        ks = k_atm5 - d_cap if stype == "PCS" else k_atm5 + d_cap
                        dr = drops[mode][c]
                        dr["total"] += 1
                        res, why = price_spread(D, s_fill, close_px, stype, ks, W, fixed=fx)
                        if res is None:
                            dr["reasons"][why] = dr["reasons"].get(why, 0) + 1
                        else:
                            dr["kept"] += 1
                            res.update(date=d, year=yr, stype=stype, abs_mv=abs_mv)
                            recs[mode][c].append(res)

                    if tm == 900 and d in mov_map and (d, 900) in feat_map:
                        cscore = feat_map[(d, 900)].get("conf_score", np.nan)
                        if np.isfinite(cscore) and mov_map[d] <= q50_map[d] and abs(cscore) >= 0.15:
                            stype = "PCS" if cscore > 0 else "CCS"
                            for W in (20.0, 10.0):
                                c = f"15:00|CONF|z0.5|W{int(W)}"
                                d_raw = max(5.0, round(0.5 * M / 5.0) * 5.0)
                                d_cap = min(d_raw, 35.0 - W)
                                ks = k_atm5 - d_cap if stype == "PCS" else k_atm5 + d_cap
                                dr = drops[mode][c]
                                dr["total"] += 1
                                res, why = price_spread(D, s_fill, close_px, stype, ks, W, fixed=fx)
                                if res is None:
                                    dr["reasons"][why] = dr["reasons"].get(why, 0) + 1
                                else:
                                    dr["kept"] += 1
                                    res.update(date=d, year=yr, stype=stype, abs_mv=abs_mv)
                                    recs[mode][c].append(res)

        print(f"\n================ CYCLE 10 / Z15 RE-CHECK: {label} ================")
        out = {}
        for c in cfgs:
            df_old = pd.DataFrame(recs["as_filed"][c])
            df_new = pd.DataFrame(recs["fixed"][c])
            s_old = eval_book(df_old)
            s_new = eval_book(df_new)
            old_d = set(df_old["date"]) if len(df_old) else set()
            rec = df_new[~df_new["date"].isin(old_d)] if len(df_new) else pd.DataFrame()
            dr_old, dr_new = drops["as_filed"][c], drops["fixed"][c]
            out[c] = dict(
                as_filed=s_old, fixed=s_new,
                recovered_n=int(len(rec)),
                recovered_mean=round(float(rec["ret_risk"].mean()), 2) if len(rec) else None,
                drops_old=dr_old["reasons"], drops_new=dr_new["reasons"],
                total=dr_new["total"], no_fwd=dr_new["no_fwd"],
            )
            print(f"  {c:20s} | OLD: n={s_old.get('n',0):4d} mean={s_old.get('mean',float('nan')):+6.2f}% b95={s_old.get('b95',float('nan')):+6.2f}% yrs={s_old.get('yrs_pos','-')} drops={dr_old['reasons']}")
            print(f"  {'':20s} | FIX: n={s_new.get('n',0):4d} mean={s_new.get('mean',float('nan')):+6.2f}% b95={s_new.get('b95',float('nan')):+6.2f}% yrs={s_new.get('yrs_pos','-')} drops={dr_new['reasons']}")
            if len(rec):
                print(f"  {'':20s} | RECOVERED ({len(rec):3d} trades): mean={rec['ret_risk'].mean():+.2f}%, win={(rec['ret_risk']>0).mean()*100:.1f}%, avg_cr={rec['credit'].mean():.2f}, avg|mv|={rec['abs_mv'].mean():.2f}%")
        return out

    resA = run_audit(days_a, cacheA, FOMC_A, movA, q50A, "Group A (2016-2023 Stage 1)")
    resB = run_audit(days_b, cacheB, FOMC_B, movB, q50B, "Group B (2024-2026 Stage 2)")
    out_json = os.path.join(OUT, "ag_a3_cycle10_recheck_results.json")
    json.dump(dict(group_a=resA, group_b=resB), open(out_json, "w"), indent=1)
    print(f"\nSaved {out_json}", flush=True)


if __name__ == "__main__":
    main()
