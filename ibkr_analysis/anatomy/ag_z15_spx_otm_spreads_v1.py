"""Cycle 10 / Z15 Stage 1 (Group A: 2016-2023 ONLY; Group B sealed is NEVER touched here).
Pre-registration: PREREG_2026-12-01_cycle10-z15-spx-otm-credit-spreads_v1.md (filed 2026-12-01 10:20 AEST).
Runs on train2: ~/mm/venv/bin/python -u ~/mm/z15/ag_z15_spx_otm_spreads_v1.py"""
import os, json, math
import numpy as np
import pandas as pd
import lightgbm as lgb

MM = os.path.expanduser("~/mm")
DIR = os.path.join(MM, "in", "spx_0dte_lasthour")
GROUP_A = os.path.join(DIR, "a_2016_2023")
OUT = os.path.join(MM, "z15")
os.makedirs(OUT, exist_ok=True)

M0, NS, LOOKBACK = 895, 70, 5   # 14:55..16:04 NY
COMM = 0.013                    # $1.30/contract/leg in SPX points (x100)

FOMC = set("""2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13
2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13""".split())


def load_day(date):
    f = os.path.join(GROUP_A, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    d = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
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
    """
    stype: 'PCS' (sell put ks_short, buy put ks_short - W)
           'CCS' (sell call ks_short, buy call ks_short + W)
    f=1.0: full crossing (sell bid, buy ask); f=0.0: mid
    """
    ty = 1 if stype == "PCS" else 0
    kl = ks_short - W if stype == "PCS" else ks_short + W
    qs = quote(D, ty, ks_short, s_fill, LOOKBACK)
    ql = quote(D, ty, kl, s_fill, LOOKBACK)
    if qs is None or ql is None:
        return None
    ps = 0.5 * (qs[0] + qs[1]) - f * 0.5 * (qs[1] - qs[0])  # sell
    pl = 0.5 * (ql[0] + ql[1]) + f * 0.5 * (ql[1] - ql[0])  # buy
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


def eval_book(df, label, half_cut=2020, full_years=8):
    if len(df) < 10:
        return dict(label=label, n=int(len(df)))
    r = df["ret_risk"].values
    usd = df["usd"].values
    yrs = df["year"].values
    # Day bootstrap (4000 draws, seed 11)
    rng = np.random.default_rng(11)
    idx = rng.integers(0, len(r), size=(4000, len(r)))
    b95 = float(np.quantile(r[idx].mean(axis=1), 0.05))
    h1 = float(r[yrs < half_cut].mean()) if (yrs < half_cut).any() else float("nan")
    h2 = float(r[yrs >= half_cut].mean()) if (yrs >= half_cut).any() else float("nan")
    yr_means = df.groupby("year")["ret_risk"].mean()
    yrs_pos = int((yr_means > 0).sum())
    n_yrs = int(len(yr_means))
    # Without 2 best days per year
    wo2_parts = []
    for _, g in df.groupby("year"):
        sv = np.sort(g["ret_risk"].values)
        if len(sv) > 2:
            wo2_parts.append(sv[:-2])
    wo2 = float(np.concatenate(wo2_parts).mean()) if wo2_parts else float("nan")
    sd = float(r.std(ddof=1))
    sharpe = float(r.mean() / sd) if sd > 0 else float("nan")
    cum = np.cumsum(usd)
    mdd = float((cum - np.maximum.accumulate(np.r_[0.0, cum])[1:]).min())
    return dict(
        label=label, n=int(len(df)), win=round(float((r > 0).mean() * 100), 1),
        mean=round(float(r.mean()), 2), b95=round(b95, 2), wo2yr=round(wo2, 2),
        h1=round(h1, 2), h2=round(h2, 2), yrs_pos=f"{yrs_pos}/{n_yrs}",
        sharpe=round(sharpe, 3), worst=round(float(r.min()), 1),
        usd_mean=round(float(usd.mean()), 1), usd_tot=round(float(usd.sum()), 0),
        mdd_usd=round(mdd, 0),
    )


def main():
    print("Loading SPX close, GEX, VIX, and confluence features (Group A 2016-2023 ONLY)...", flush=True)
    CLOSE = json.load(open(os.path.join(DIR, "spx_0dte_lasthour_plan_v1.json")))["spx_close"]
    days = sorted(f[:-8] for f in os.listdir(GROUP_A) if f.endswith(".parquet"))
    print(f"Group A files: {len(days)} ({days[0]}..{days[-1]})", flush=True)

    # Prior-day GEX & DIX (lagged 1 trading day!)
    gex = pd.read_csv(os.path.join(MM, "in", "squeezemetrics_dix_gex.csv")).sort_values("date").reset_index(drop=True)
    gex["gex_z"] = (gex["gex"] - gex["gex"].rolling(252, min_periods=60).mean()) / (gex["gex"].rolling(252, min_periods=60).std() + 1e-6)
    gex["prev_gex"] = gex["gex"].shift(1)
    gex["prev_gex_z"] = gex["gex_z"].shift(1)
    gex["prev_dix"] = gex["dix"].shift(1)
    gex_map = gex.set_index("date")[["prev_gex", "prev_gex_z", "prev_dix"]].to_dict("index")

    # Prior-day VIX (lagged 1 trading day!)
    vix = pd.read_csv(os.path.join(MM, "in", "VIX_History_to2023.csv"))
    vix["date"] = pd.to_datetime(vix["DATE"]).dt.strftime("%Y-%m-%d")
    vix = vix.sort_values("date").reset_index(drop=True)
    vix["prev_vix"] = vix["CLOSE"].shift(1)
    vix_map = vix.set_index("date")["prev_vix"].to_dict()

    # Confluence v1 + v2 book features at e in (900, 930)
    f1_cols = ["date", "e", "T_agree", "T_15m_stack", "T_1h_stack", "T_D_body", "T_4h_body",
               "A_15m_macd", "A_1h_macd", "A_15m_bb", "A_5m_bb",
               "L_rng_adr", "L_adr_rank", "L_vol60", "L_eff", "L_gap"]
    F1 = pd.read_parquet(os.path.join(MM, "conf_v1", "confluence_v1_feats.parquet"), columns=f1_cols)
    F1 = F1[(F1.date <= "2023-12-31") & (F1.e.isin([900, 930]))].copy()
    f2_cols = ["date", "e", "M_15m_ma_align", "M_5m_ma_align", "M_15m_ema_net", "N_15m_bull", "N_15m_bear", "C_D_nr7", "C_D_wide"]
    F2 = pd.read_parquet(os.path.join(OUT, "confluence_v2_bookfeats.parquet"), columns=f2_cols)
    F2 = F2[(F2.date <= "2023-12-31") & (F2.e.isin([900, 930]))].copy()
    FM = F1.merge(F2, on=["date", "e"], how="left")
    # Pre-registered deterministic multi-TA + trend + pattern confluence score
    trend_sig = (FM["T_agree"] + FM["T_15m_stack"] + FM["T_1h_stack"] + np.sign(FM["T_D_body"]) + np.sign(FM["T_4h_body"])) / 5.0
    ta_sig = (np.sign(FM["A_15m_macd"]) + np.sign(FM["A_1h_macd"]) + np.sign(FM["A_15m_bb"]) + np.sign(FM["A_5m_bb"])) / 4.0
    pat_sig = (FM["M_15m_ma_align"] + FM["M_5m_ma_align"] + np.sign(FM["M_15m_ema_net"]) + np.sign(FM["N_15m_bull"] - FM["N_15m_bear"])) / 4.0
    FM["conf_score"] = (trend_sig + ta_sig + pat_sig) / 3.0
    feat_map = FM.set_index(["date", "e"]).to_dict("index")

    rows = []
    for i, d in enumerate(days):
        if d not in CLOSE:
            continue
        close_px = float(CLOSE[d])
        D = load_day(d)
        if D is None:
            continue
        yr = int(d[:4])
        wd = pd.Timestamp(d).dayofweek
        fomc = d in FOMC
        gm = gex_map.get(d, {})
        pvix = vix_map.get(d, np.nan)

        for tm in (900, 930):
            s_dec = tm - M0
            s_fill = tm + 1 - M0
            fs = forward_and_straddle(D, s_dec)
            if fs is None:
                continue
            F, M, K_atm = fs
            if M <= 0.2:
                continue
            fm = feat_map.get((d, tm), {})
            y_move = abs(close_px - F) / M
            base_rec = dict(
                date=d, year=yr, tm=tm, wd=wd, fomc=fomc, F=F, M=M, close=close_px, y_move=y_move,
                prev_gex=gm.get("prev_gex", np.nan), prev_gex_z=gm.get("prev_gex_z", np.nan),
                prev_dix=gm.get("prev_dix", np.nan), prev_vix=pvix,
                M_pct=M / F * 100.0,
                **{k: fm.get(k, np.nan) for k in ("conf_score", "L_rng_adr", "L_adr_rank", "L_vol60", "L_eff", "L_gap", "T_D_body", "T_4h_body", "C_D_nr7", "C_D_wide")}
            )
            vol60 = base_rec["L_vol60"]
            base_rec["M_over_rv60"] = (M / F * 1e4) / max(vol60, 0.5) if np.isfinite(vol60) else np.nan

            for z in (0.5, 1.0):
                for W in (10.0, 20.0):
                    # Leak-free strike placement strictly within <= 35 pts of F (download band is +-40 pts)
                    d_raw = max(5.0, round(z * M / 5.0) * 5.0)
                    d_cap = min(d_raw, 35.0 - W)
                    if d_cap < 5.0:
                        continue
                    k_atm5 = round(F / 5.0) * 5.0
                    kp = k_atm5 - d_cap
                    kc = k_atm5 + d_cap
                    for f_cross, ftag in ((1.0, "cross"), (0.0, "mid")):
                        rp = price_spread(D, s_fill, close_px, "PCS", kp, W, f=f_cross)
                        rc = price_spread(D, s_fill, close_px, "CCS", kc, W, f=f_cross)
                        if rp is not None:
                            rows.append(dict(**base_rec, z=z, W=W, fill=ftag, stype="PCS", **rp))
                        if rc is not None:
                            rows.append(dict(**base_rec, z=z, W=W, fill=ftag, stype="CCS", **rc))
                        if rp is not None and rc is not None:
                            ic_cr = rp["credit"] + rc["credit"]
                            if 0.50 <= ic_cr <= W - 0.50:
                                ic_pnl = rp["pnl_pts"] + rc["pnl_pts"]
                                ic_risk = W - ic_cr
                                rows.append(dict(**base_rec, z=z, W=W, fill=ftag, stype="IC",
                                                 credit=ic_cr, risk=ic_risk, pnl_pts=ic_pnl,
                                                 ret_risk=ic_pnl / ic_risk * 100.0, usd=ic_pnl * 100.0))
        if (i + 1) % 300 == 0:
            print(f"  processed {i + 1}/{len(days)} days...", flush=True)

    DF = pd.DataFrame(rows)
    DF.to_parquet(os.path.join(OUT, "z15_groupA_rows.parquet"), index=False)
    print(f"Built z15_groupA_rows.parquet: {len(DF):,} rows, {DF.date.nunique()} days", flush=True)

    # ---- Build expanding-year OOF move-risk model (2018-2023) at tm=900 and tm=930
    day_tbl = DF[(DF.fill == "cross") & (~DF.fomc)].drop_duplicates(["date", "tm"]).sort_values(["date", "tm"]).reset_index(drop=True)
    day_tbl["abs_gap"] = day_tbl["L_gap"].abs()
    day_tbl["abs_Dbody"] = day_tbl["T_D_body"].abs()
    day_tbl["abs_4hbody"] = day_tbl["T_4h_body"].abs()
    day_tbl["abs_conf"] = day_tbl["conf_score"].abs()
    mfeats = ["prev_gex_z", "prev_dix", "prev_vix", "M_pct", "M_over_rv60", "L_rng_adr", "L_adr_rank",
              "L_vol60", "L_eff", "abs_gap", "abs_Dbody", "abs_4hbody", "abs_conf", "C_D_nr7", "C_D_wide", "wd"]
    par = dict(objective="regression", learning_rate=0.05, num_leaves=4, min_data_in_leaf=30,
               lambda_l2=20.0, feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, verbose=-1, seed=7)

    pred_rows = []
    for tm in (900, 930):
        sub = day_tbl[(day_tbl.tm == tm) & (day_tbl.year >= 2017)].copy().reset_index(drop=True)
        # Expanding median of M_over_rv60 (strictly causal)
        sub["rich_ok"] = sub["M_over_rv60"] > sub["M_over_rv60"].expanding(min_periods=40).median().shift(1)
        sub["pred_move"] = np.nan
        sub["q50"] = np.nan; sub["q65"] = np.nan; sub["q80"] = np.nan
        for yr in range(2018, 2024):
            tr = sub["year"] < yr
            te = sub["year"] == yr
            if tr.sum() < 80 or te.sum() == 0:
                continue
            Xtr = sub.loc[tr, mfeats]; ytr = np.clip(sub.loc[tr, "y_move"].values, 0, 5.0)
            m = lgb.train(par, lgb.Dataset(Xtr, ytr), 60)
            p_tr = m.predict(Xtr); p_te = m.predict(sub.loc[te, mfeats])
            sub.loc[te, "pred_move"] = p_te
            sub.loc[te, "q50"] = float(np.quantile(p_tr, 0.50))
            sub.loc[te, "q65"] = float(np.quantile(p_tr, 0.65))
            sub.loc[te, "q80"] = float(np.quantile(p_tr, 0.80))
        ok = sub["pred_move"].notna()
        corr = float(np.corrcoef(sub.loc[ok, "pred_move"], sub.loc[ok, "y_move"])[0, 1])
        print(f"Move-risk model OOF (tm={tm}, 2018-23 n={ok.sum()}): corr(pred, |close-F|/M) = {corr:+.3f}", flush=True)
        pred_rows.append(sub[["date", "tm", "rich_ok", "pred_move", "q50", "q65", "q80"]])

    PM = pd.concat(pred_rows, ignore_index=True)
    DF = DF.merge(PM, on=["date", "tm"], how="left")

    # ---- Report ALL pre-registered families (PRIMARY: tm=900, full crossing f=1.0)
    results = {}
    for tm, tlabel in ((900, "15:00"), (930, "15:30")):
        print(f"\n==================== ENTRY {tlabel} NY (NON-FED, FULL CROSSING + $1.30/LEG) ====================")
        D0 = DF[(DF.tm == tm) & (~DF.fomc) & (DF.fill == "cross")]
        D0_mid = DF[(DF.tm == tm) & (~DF.fomc) & (DF.fill == "mid")]
        results[tlabel] = []

        # 1. BASE_UNFILTERED (2016-2023)
        print("\n--- Family 1: BASE_UNFILTERED (2016-2023) ---")
        for stype in ("PCS", "CCS", "IC"):
            for z in (0.5, 1.0):
                for W in (10.0, 20.0):
                    sub = D0[(D0.stype == stype) & (D0.z == z) & (D0.W == W)]
                    subm = D0_mid[(D0_mid.stype == stype) & (D0_mid.z == z) & (D0_mid.W == W)]
                    s = eval_book(sub, f"BASE {stype} z={z} W={int(W)}", half_cut=2020)
                    s["mid_mean"] = round(float(subm.ret_risk.mean()), 2) if len(subm) else float("nan")
                    results[tlabel].append(s)
                    print(f"  {s['label']:24s} | n={s['n']:4d} win={s.get('win',0):4.1f}% mean={s.get('mean',0):+6.2f}% (mid {s['mid_mean']:+5.2f}%) "
                          f"b95={s.get('b95',0):+6.2f}% wo2yr={s.get('wo2yr',0):+6.2f}% H1/H2={s.get('h1',0):+5.2f}/{s.get('h2',0):+5.2f} "
                          f"yrs+={s.get('yrs_pos','-')} sh={s.get('sharpe',0):+.3f} worst={s.get('worst',0):+.0f}% $/tr={s.get('usd_mean',0):+5.1f} tot=${s.get('usd_tot',0):+,.0f}")

        # 2. CONFLUENCE_TREND_SIDED (2017-2023): sell PCS if conf>=thr, CCS if conf<=-thr
        print("\n--- Family 2: CONFLUENCE_TREND_SIDED (2017-2023, 2-leg) ---")
        D17 = D0[D0.year >= 2017]
        for thr in (0.15, 0.30):
            for z in (0.5, 1.0):
                for W in (10.0, 20.0):
                    sub = D17[(D17.z == z) & (D17.W == W) & (
                        ((D17.stype == "PCS") & (D17.conf_score >= thr)) |
                        ((D17.stype == "CCS") & (D17.conf_score <= -thr))
                    )]
                    s = eval_book(sub, f"CONF(t={thr:.2f}) z={z} W={int(W)}", half_cut=2020)
                    results[tlabel].append(s)
                    print(f"  {s['label']:24s} | n={s['n']:4d} win={s.get('win',0):4.1f}% mean={s.get('mean',0):+6.2f}% "
                          f"b95={s.get('b95',0):+6.2f}% wo2yr={s.get('wo2yr',0):+6.2f}% H1/H2={s.get('h1',0):+5.2f}/{s.get('h2',0):+5.2f} "
                          f"yrs+={s.get('yrs_pos','-')} sh={s.get('sharpe',0):+.3f} $/tr={s.get('usd_mean',0):+5.1f} tot=${s.get('usd_tot',0):+,.0f}")

        # 3. GEX_RICH_GATE (2017-2023, zero ML): prev_gex > 0 & rich_ok
        print("\n--- Family 3: GEX_RICH_GATE (2017-2023, prev_gex>0 & straddle rich vs RV60) ---")
        for mode in ("CONF015", "IC", "PCS"):
            for z in (0.5, 1.0):
                for W in (10.0, 20.0):
                    gate = (D17.prev_gex > 0) & (D17.rich_ok == True)
                    if mode == "CONF015":
                        sel = gate & (((D17.stype == "PCS") & (D17.conf_score >= 0.15)) | ((D17.stype == "CCS") & (D17.conf_score <= -0.15)))
                    else:
                        sel = gate & (D17.stype == mode)
                    sub = D17[sel & (D17.z == z) & (D17.W == W)]
                    s = eval_book(sub, f"GEXRICH {mode} z={z} W={int(W)}", half_cut=2020)
                    results[tlabel].append(s)
                    print(f"  {s['label']:26s} | n={s['n']:4d} win={s.get('win',0):4.1f}% mean={s.get('mean',0):+6.2f}% "
                          f"b95={s.get('b95',0):+6.2f}% wo2yr={s.get('wo2yr',0):+6.2f}% H1/H2={s.get('h1',0):+5.2f}/{s.get('h2',0):+5.2f} "
                          f"yrs+={s.get('yrs_pos','-')} sh={s.get('sharpe',0):+.3f} $/tr={s.get('usd_mean',0):+5.1f}")

        # 4. EXPANDING_MOVE_MODEL (2018-2023 strict OOF)
        print("\n--- Family 4: EXPANDING_MOVE_MODEL (2018-2023 strict expanding OOF) ---")
        D18 = D0[(D0.year >= 2018) & (D0.pred_move.notna())]
        for qcol in ("q50", "q65", "q80"):
            for mode in ("CONF015", "IC", "PCS"):
                for z in (0.5, 1.0):
                    for W in (10.0, 20.0):
                        gate = D18.pred_move <= D18[qcol]
                        if mode == "CONF015":
                            sel = gate & (((D18.stype == "PCS") & (D18.conf_score >= 0.15)) | ((D18.stype == "CCS") & (D18.conf_score <= -0.15)))
                        else:
                            sel = gate & (D18.stype == mode)
                        sub = D18[sel & (D18.z == z) & (D18.W == W)]
                        s = eval_book(sub, f"MOV({qcol}) {mode} z={z} W={int(W)}", half_cut=2021)
                        results[tlabel].append(s)
                        if s["n"] >= 100 and s.get("mean", -99) > 0:
                            print(f"  * {s['label']:28s} | n={s['n']:4d} win={s.get('win',0):4.1f}% mean={s.get('mean',0):+6.2f}% "
                                  f"b95={s.get('b95',0):+6.2f}% wo2yr={s.get('wo2yr',0):+6.2f}% H1/H2={s.get('h1',0):+5.2f}/{s.get('h2',0):+5.2f} "
                                  f"yrs+={s.get('yrs_pos','-')} sh={s.get('sharpe',0):+.3f} $/tr={s.get('usd_mean',0):+5.1f} tot=${s.get('usd_tot',0):+,.0f}")

    with open(os.path.join(OUT, "z15_groupA_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("\nDONE. Saved z15_groupA_results.json", flush=True)


if __name__ == "__main__":
    main()
