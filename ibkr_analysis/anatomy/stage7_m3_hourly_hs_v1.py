"""Stage 7 Model #3 (hourly_hs_v1): Deribit-IV + UTC-Seasonality + RV Hybrid Volatility
& Calibrated Fair-Value Pricing Model for Hourly Chainlink-TWAP Head Start Markets.

Strict chronological split matching review_20261125/out/h1/hourly_hs_sim_rows.parquet:
  - Dev (Train/Calib):   2026-08-01 .. 2026-09-30 (2,928 BTC+ETH hours)
  - Sealed Confirmation: 2026-10-01 .. 2026-11-13 (2,112 BTC+ETH hours)

All external features strictly causal (ts <= t0 - 60s):
  - deribit_shortiv_{BTC,ETH} (short-dated ATM IV scaled to 1h bp)
  - dvol_{BTC,ETH}_1h (Deribit 30d DVOL scaled to 1h bp)
  - klines_1m (1h/6h/24h realized vol, returns, taker buy imbalance, vol-of-vol)
  - fut_prem2 (perp-spot basis & 6h z-score)
  - fut_metrics (1h OI change, futures taker ratio)
  - UTC hour-of-day diurnal volatility seasonality (fit strictly on Dev)
"""
from __future__ import annotations

import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.special import ndtr
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.preprocessing import StandardScaler

DATA = Path("/home/replay/ctouch/data")
H1_PATH = Path("/home/replay/ctouch/review_20261125/out/h1/hourly_hs_sim_rows.parquet")
OUT_DIR = Path("/home/replay/ctouch/ag_v4_models_20261125")


def norm_cdf(x):
    return ndtr(np.clip(x, -10.0, 10.0))


def ece_score(y_true, p_pred, n_bins=10):
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = len(y_true)
    for lo, hi in zip(bins[:-1], bins[1:]):
        m = (p_pred >= lo) & (p_pred < hi if hi < 1.0 else p_pred <= hi)
        if m.sum() > 0:
            ece += (m.sum() / n) * abs(y_true[m].mean() - p_pred[m].mean())
    return float(ece)


def build_causal_hourly_features(h1: pd.DataFrame) -> pd.DataFrame:
    t_min = int(h1["t0"].min()) - 48 * 3600
    t_max = int(h1["t0"].max()) + 3600
    out_parts = []

    for coin in ("BTC", "ETH"):
        sub = h1[h1["coin"] == coin].sort_values("t0").copy()
        sym = f"{coin}USDT"
        # Causal lookup timestamp = t0 - 60 (1m before hour open, exact match to h55 causal boundary)
        sub["t_feat"] = sub["t0"] - 60

        # 1. Binance 1m klines: 1h, 6h, 24h RV, returns, taker buy ratio
        k1 = pd.read_parquet(
            DATA / f"klines_{sym}_1m.parquet",
            columns=["ts", "close", "volume", "taker_base"],
        )
        k1 = k1[(k1["ts"] >= t_min) & (k1["ts"] <= t_max)].sort_values("ts").reset_index(drop=True)
        lc = np.log(k1["close"].to_numpy(dtype=np.float64))
        r1 = np.diff(lc, prepend=lc[0])
        r2 = r1 * r1
        cs_r2 = np.cumsum(r2)
        tk_r = np.where(k1["volume"].values > 0, k1["taker_base"].values / np.maximum(k1["volume"].values, 1e-12), 0.5)
        cs_tk = np.cumsum(tk_r)

        def win_rv_bp(n_min: int) -> np.ndarray:
            s2 = cs_r2 - np.concatenate([np.zeros(n_min), cs_r2[:-n_min]])
            # Scale to 1-hour (60m) bp
            return np.sqrt(np.maximum(s2 / n_min, 1e-12) * 60.0) * 1e4

        k1["rv1h_bp"] = win_rv_bp(60)
        k1["rv6h_bp"] = win_rv_bp(360)
        k1["rv24h_bp"] = win_rv_bp(1440)
        k1["r6h_bp"] = (lc - np.concatenate([np.full(360, lc[0]), lc[:-360]])) * 1e4
        k1["r24h_bp"] = (lc - np.concatenate([np.full(1440, lc[0]), lc[:-1440]])) * 1e4
        k1["tk1h"] = (cs_tk - np.concatenate([np.zeros(60), cs_tk[:-60]])) / 60.0
        k1_join = k1[["ts", "rv1h_bp", "rv6h_bp", "rv24h_bp", "r6h_bp", "r24h_bp", "tk1h"]].rename(columns={"ts": "t_feat"})
        sub = pd.merge_asof(sub, k1_join, on="t_feat", direction="backward", tolerance=120)

        # 2. Deribit short-dated IV (annualized -> 1h bp = iv * 1e4 / sqrt(8760))
        iv_df = pd.read_parquet(DATA / f"deribit_shortiv_{coin}.parquet").sort_values("ts")
        iv_df = iv_df[(iv_df["ts"] >= t_min) & (iv_df["ts"] <= t_max)].copy()
        iv_v = iv_df["iv"].to_numpy(dtype=np.float64)
        if np.nanmedian(iv_v) > 5.0:
            iv_v = iv_v / 100.0
        iv_df["iv_1h_bp"] = iv_v * 1e4 / math.sqrt(8760.0)
        iv_df = iv_df[["ts", "iv_1h_bp", "tte_h"]].rename(columns={"ts": "t_feat"})
        sub = pd.merge_asof(sub, iv_df, on="t_feat", direction="backward", tolerance=1800)

        # 3. Deribit DVOL 1h (percent -> 1h bp; lag by +3600s so bar close is strictly causal!)
        dv_df = pd.read_parquet(DATA / f"dvol_{coin}_1h.parquet").sort_values("ts")
        dv_df = dv_df[(dv_df["ts"] >= t_min - 7200) & (dv_df["ts"] <= t_max)].copy()
        dv_df["t_feat"] = dv_df["ts"] + 3600
        dv_df["dvol_1h_bp"] = (dv_df["close"] / 100.0) * 1e4 / math.sqrt(8760.0)
        dv_df = dv_df[["t_feat", "dvol_1h_bp"]]
        sub = pd.merge_asof(sub, dv_df, on="t_feat", direction="backward", tolerance=7200)

        # 4. Perp-Spot Basis (fut_prem2: column is 'prem')
        pr = pd.read_parquet(DATA / f"fut_prem2_{sym}.parquet").sort_values("ts")
        pr = pr[(pr["ts"] >= t_min) & (pr["ts"] <= t_max)].copy()
        pr["prem_bp"] = pr["prem"] * 1e4
        pr["prem_z6h"] = (pr["prem_bp"] - pr["prem_bp"].rolling(360, min_periods=60).mean()) / (
            pr["prem_bp"].rolling(360, min_periods=60).std() + 1e-6
        )
        pr = pr[["ts", "prem_bp", "prem_z6h"]].rename(columns={"ts": "t_feat"})
        sub = pd.merge_asof(sub, pr, on="t_feat", direction="backward", tolerance=600)

        # 5. Futures OI & Taker (fut_metrics)
        fm = pd.read_parquet(DATA / f"fut_metrics_{sym}.parquet").sort_values("ts")
        fm = fm[(fm["ts"] >= t_min) & (fm["ts"] <= t_max)].copy()
        fm["oi_chg1h"] = np.log(fm["oi"].replace(0, np.nan) / fm["oi"].shift(12).replace(0, np.nan)) * 1e4
        fm["ftk_imb"] = (fm["taker"] - 1.0) / (fm["taker"] + 1.0)
        fm = fm[["ts", "oi_chg1h", "ftk_imb"]].rename(columns={"ts": "t_feat"})
        sub = pd.merge_asof(sub, fm, on="t_feat", direction="backward", tolerance=1200)

        out_parts.append(sub)

    df = pd.concat(out_parts, ignore_index=True).sort_values(["t0", "coin"]).reset_index(drop=True)
    # UTC hour-of-day features (exact, zero lookahead)
    hrs = np.array([datetime.fromtimestamp(int(t), timezone.utc).hour for t in df["t0"]])
    dows = np.array([datetime.fromtimestamp(int(t), timezone.utc).weekday() for t in df["t0"]])
    df["utc_hr"] = hrs
    df["is_wknd"] = (dows >= 5).astype(float)
    df["hr_sin1"] = np.sin(2.0 * np.pi * hrs / 24.0)
    df["hr_cos1"] = np.cos(2.0 * np.pi * hrs / 24.0)
    df["hr_sin2"] = np.sin(4.0 * np.pi * hrs / 24.0)
    df["hr_cos2"] = np.cos(4.0 * np.pi * hrs / 24.0)
    df["is_us"] = ((hrs >= 13) & (hrs <= 21) & (dows < 5)).astype(float)
    df["is_eth"] = (df["coin"] == "ETH").astype(float)

    # Fill rare missing IV/DVOL strictly with causal v6*1.40 fallback
    df["iv_1h_bp"] = df["iv_1h_bp"].fillna(df["sig"])
    df["dvol_1h_bp"] = df["dvol_1h_bp"].fillna(df["sig"])
    df["iv_to_rv6h"] = df["iv_1h_bp"] / np.maximum(df["rv6h_bp"], 1.0)
    df["rv1_to_rv24"] = df["rv1h_bp"] / np.maximum(df["rv24h_bp"], 1.0)
    return df


def eval_vol(name: str, move: np.ndarray, sig_hat: np.ndarray) -> dict:
    # Target: realized 1h TWAP move magnitude. For N(0, sigma^2), E[|X|] = sigma * sqrt(2/pi) = 0.7979 * sigma
    # And E[X^2] = sigma^2. Standardized residual z = move / sig_hat should have std ~= 1.00!
    sig_hat = np.maximum(sig_hat, 1.0)
    abs_m = np.abs(move)
    z = move / sig_hat
    # QLIKE on variance proxy (move^2 / sig^2 - log(move^2 / sig^2) - 1, clipped at 1bp^2 floor for stability)
    v_real = np.maximum(move ** 2, 1.0)
    v_hat = sig_hat ** 2
    qlike = float(np.mean(v_real / v_hat - np.log(v_real / v_hat) - 1.0))
    mae_abs = float(np.mean(np.abs(abs_m - sig_hat * math.sqrt(2.0 / math.pi))))
    rmse_abs = float(np.sqrt(np.mean((abs_m - sig_hat * math.sqrt(2.0 / math.pi)) ** 2)))
    std_z = float(np.std(z))
    iqr_z = float((np.quantile(z, 0.75) - np.quantile(z, 0.25)) / 1.349)  # robust sigma of z (ideal = 1.00)
    p_gt2 = float(np.mean(np.abs(z) > 2.0))  # Normal ideal = 0.0455
    print(f"  {name:24s} | QLIKE={qlike:6.3f} | MAE(|m|)={mae_abs:5.2f}bp | RMSE={rmse_abs:5.2f}bp | "
          f"std(z)={std_z:.3f} | robSD(z)={iqr_z:.3f} | P(|z|>2)={p_gt2:.3f}")
    return dict(qlike=qlike, mae_abs=mae_abs, rmse_abs=rmse_abs, std_z=std_z, iqr_z=iqr_z, p_gt2=p_gt2)


def main():
    t0 = time.time()
    print("=== Stage 7 Model #3: hourly_hs_v1 (Deribit-IV + UTC-Seasonality + RV Hybrid) ===")
    h1 = pd.read_parquet(H1_PATH)
    df = build_causal_hourly_features(h1)

    m_dev = df["per"] == "Dev"
    m_cnf = df["per"] == "Conf"
    print(f"Loaded {len(df):,} coin-hours (Dev={m_dev.sum():,}, Sealed Conf={m_cnf.sum():,}) in {time.time()-t0:.1f}s")
    print(f"Deribit Short-IV coverage: {(~df['iv_1h_bp'].isna()).mean():.1%} | "
          f"Dev mean sig={df.loc[m_dev,'sig'].mean():.1f}bp, iv_1h={df.loc[m_dev,'iv_1h_bp'].mean():.1f}bp, "
          f"std(move)={df.loc[m_dev,'move'].std():.1f}bp")
    print(f"Conf mean sig={df.loc[m_cnf,'sig'].mean():.1f}bp, iv_1h={df.loc[m_cnf,'iv_1h_bp'].mean():.1f}bp, "
          f"std(move)={df.loc[m_cnf,'move'].std():.1f}bp")

    # =========================================================================
    # PART 3A: 1-HOUR TWAP VOLATILITY MODEL (fit strictly on Dev)
    # =========================================================================
    print("\n--- PART 3A: 1-Hour Volatility Forecast (Target: |move| & calibrated sigma_1h) ---")
    # Note: In hourly_hs_sim_rows.parquet, 'move' is the TWAP move in bp (t0..t0+1h).
    # Note: Let's verify relation between 'move' and 'h55' and 'won'!
    dev_df = df[m_dev].copy()
    cnf_df = df[m_cnf].copy()

    # Check empirical residual move (move_post = move - h55? Or is move already total 1h move?)
    corr_mh = np.corrcoef(dev_df["h55"], dev_df["move"])[0, 1]
    print(f"  Check corr(h55, move)={corr_mh:+.4f} | mean(|move|) Dev={np.abs(dev_df['move']).mean():.2f}bp, Conf={np.abs(cnf_df['move']).mean():.2f}bp")

    # Fit log-volatility target: log(max(|move|, 1.0)) -> E[log(|Z|)] for N(0,1) is -0.6352, so sigma = exp(pred + c_scale)
    # We calibrate multiplicative scale c_scale strictly on Dev so that RMS(move / sigma_hat) == 1.00 (or robust IQR == 1.00)!
    y_log_dev = np.log(np.maximum(np.abs(dev_df["move"].values), 1.0))

    # 1. Baseline: current 'sig' (= 1.40 * sigma_L1 in hourly_hs_sim.py)
    df["sig_base"] = df["sig"].values

    # 2. Pure Deribit Short-IV scaled on Dev
    k_iv = float(np.sqrt(np.mean((dev_df["move"] / dev_df["iv_1h_bp"]) ** 2)))
    df["sig_iv_only"] = df["iv_1h_bp"] * k_iv

    # 3. RV6h * UTC-hour + weekend diurnal multiplier (fit strictly on Dev)
    ratio_dev = np.abs(dev_df["move"]) / np.maximum(dev_df["rv6h_bp"], 1.0)
    hr_mult = dev_df.assign(rat=ratio_dev).groupby("utc_hr")["rat"].median()
    hr_mult = hr_mult / hr_mult.mean()
    wknd_mult = float(ratio_dev[dev_df["is_wknd"] == 1].median() / ratio_dev[dev_df["is_wknd"] == 0].median())
    raw_rv_utc = df["rv6h_bp"] * df["utc_hr"].map(hr_mult) * np.where(df["is_wknd"] == 1, wknd_mult, 1.0)
    k_rv_utc = float(np.sqrt(np.mean((dev_df["move"].values / raw_rv_utc[m_dev].values) ** 2)))
    df["sig_rv_utc"] = raw_rv_utc * k_rv_utc

    # 4. Hybrid Ridge Log-Vol Model: log(rv1h), log(rv6h), log(rv24h), log(iv_1h), log(dvol_1h), UTC harmonics, is_us, is_wknd, is_eth
    VOL_FEATS = ["log_rv1h", "log_rv6h", "log_rv24h", "log_iv1h", "log_dvol1h",
                 "hr_sin1", "hr_cos1", "hr_sin2", "hr_cos2", "is_us", "is_wknd", "is_eth"]
    for c_src, c_dst in [("rv1h_bp", "log_rv1h"), ("rv6h_bp", "log_rv6h"), ("rv24h_bp", "log_rv24h"),
                         ("iv_1h_bp", "log_iv1h"), ("dvol_1h_bp", "log_dvol1h")]:
        df[c_dst] = np.log(np.maximum(df[c_src].values, 1.0))

    sc_v = StandardScaler().fit(df.loc[m_dev, VOL_FEATS].values)
    ridge_v = Ridge(alpha=50.0).fit(sc_v.transform(df.loc[m_dev, VOL_FEATS].values), y_log_dev)
    raw_hyb = np.exp(ridge_v.predict(sc_v.transform(df[VOL_FEATS].values)))
    # Calibrate RMS scale strictly on Dev (clip extreme 1% outliers for stable variance estimate)
    z_dev_raw = df.loc[m_dev, "move"].values / raw_hyb[m_dev]
    k_hyb = float(np.sqrt(np.mean(np.clip(z_dev_raw, -5.0, 5.0) ** 2)))
    df["sig_hybrid_ridge"] = raw_hyb * k_hyb
    print("  Hybrid Vol Ridge coefs:",
          sorted(zip(VOL_FEATS, np.round(ridge_v.coef_, 4)), key=lambda x: -abs(x[1]))[:8])

    # 5. Also test simple interpretable blend: 0.5*rv6h + 0.5*iv_1h with UTC+wknd mult
    raw_blend = np.sqrt(df["rv6h_bp"] * df["iv_1h_bp"]) * df["utc_hr"].map(hr_mult) * np.where(df["is_wknd"] == 1, wknd_mult, 1.0)
    k_bl = float(np.sqrt(np.mean(np.clip(df.loc[m_dev, "move"].values / raw_blend[m_dev].values, -5.0, 5.0) ** 2)))
    df["sig_iv_rv_utc"] = raw_blend * k_bl

    for per_lbl, mask in [("DEV (Aug-Sep)", m_dev), ("SEALED CONF (Oct-Nov)", m_cnf)]:
        print(f"\n  [{per_lbl}]")
        mv = df.loc[mask, "move"].values
        for vcol in ("sig_base", "sig_iv_only", "sig_rv_utc", "sig_iv_rv_utc", "sig_hybrid_ridge"):
            eval_vol(vcol, mv, df.loc[mask, vcol].values)

    # =========================================================================
    # PART 3B: HOURLY HEAD START FAIR-VALUE PROBABILITY MODEL (fit strictly on Dev)
    # =========================================================================
    print("\n--- PART 3B: Hourly Head Start Fair-Value Probability P(won | h55, vol, micro) ---")
    # Note: 'won' is whether the h55 favoured direction won the hourly TWAP!
    # Check what z_h formula hourly_hs_sim.py used:
    # z_h_base = df["z_h"], p_hat_base = df["p_hat"]
    # Build causal directional features aligned to sign(h55)
    sg = np.where(df["h55"].values >= 0, 1.0, -1.0)
    df["abs_h55"] = np.abs(df["h55"].values)
    df["z_base"] = np.abs(df["z_h"].values)
    df["z_hybrid"] = df["abs_h55"] / np.maximum(df["sig_hybrid_ridge"].values, 1.0)
    df["z_iv_rv_utc"] = df["abs_h55"] / np.maximum(df["sig_iv_rv_utc"].values, 1.0)
    df["xcoin_dir"] = df["xcoin"].values * sg
    df["r1h_dir"] = df["r1h"].values * sg
    df["r6h_dir"] = df["r6h_bp"].fillna(0.0).values * sg
    df["tk1h_dir"] = (df["tk1h"].fillna(0.5).values - 0.5) * sg
    df["prem_dir"] = df["prem_z6h"].fillna(0.0).values * sg
    df["ftk_dir"] = df["ftk_imb"].fillna(0.0).values * sg
    df["oi_chg1h"] = df["oi_chg1h"].replace([np.inf, -np.inf], np.nan).fillna(0.0).values
    df["lf"] = df["lf"].replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-5.0, 5.0).values

    y_all = df["won"].values.astype(int)
    y_dev = y_all[m_dev]
    y_cnf = y_all[m_cnf]

    # Model P0: Existing p_hat in parquet
    df["p_base"] = df["p_hat"].values

    # Model P1: Calibrated 1-param logistic on z_base (checking if baseline Phi(z_h) was miscalibrated)
    lr_zb = LogisticRegression(C=10.0).fit(df.loc[m_dev, ["z_base"]].values, y_dev)
    df["p_cal_zbase"] = lr_zb.predict_proba(df[["z_base"]].values)[:, 1]

    # Model P2: Calibrated 1-param logistic on z_hybrid (Deribit-IV + UTC + RV vol!)
    lr_zh = LogisticRegression(C=10.0).fit(df.loc[m_dev, ["z_hybrid"]].values, y_dev)
    df["p_cal_zhyb"] = lr_zh.predict_proba(df[["z_hybrid"]].values)[:, 1]

    # Model P3: Calibrated 1-param logistic on z_iv_rv_utc (simple interpretable IV*RV*UTC vol!)
    lr_z2 = LogisticRegression(C=10.0).fit(df.loc[m_dev, ["z_iv_rv_utc"]].values, y_dev)
    df["p_cal_zivrv"] = lr_z2.predict_proba(df[["z_iv_rv_utc"]].values)[:, 1]

    # Model P4: Multi-feature L2 Logistic (z_hybrid + lf + xcoin + derivatives + session)
    P_FEATS = ["z_hybrid", "lf", "xcoin_dir", "r1h_dir", "r6h_dir", "tk1h_dir",
               "prem_dir", "ftk_dir", "oi_chg1h", "iv_to_rv6h", "is_us", "is_wknd", "is_eth"]
    sc_p = StandardScaler().fit(df.loc[m_dev, P_FEATS].fillna(0.0).values)
    lr_full = LogisticRegression(C=0.05, max_iter=500).fit(sc_p.transform(df.loc[m_dev, P_FEATS].fillna(0.0).values), y_dev)
    df["p_logit_full"] = lr_full.predict_proba(sc_p.transform(df[P_FEATS].fillna(0.0).values))[:, 1]
    print("  P4 Multi-feature Logit coefs:",
          sorted(zip(P_FEATS, np.round(lr_full.coef_[0], 4)), key=lambda x: -abs(x[1]))[:8])

    # Evaluate ALL probability models on ALL Conf hours AND on H1a, H1b, H1c subsets!
    p_models = ["p_base", "p_cal_zbase", "p_cal_zhyb", "p_cal_zivrv", "p_logit_full"]
    for subset_name, sub_mask in [
        ("ALL Conf (N=2,112)", m_cnf),
        ("Conf H1a", m_cnf & df["H1a"]),
        ("Conf H1b", m_cnf & df["H1b"]),
        ("Conf H1c", m_cnf & df["H1c"]),
        ("Conf |h55|>=5bp", m_cnf & (df["abs_h55"] >= 5.0)),
    ]:
        sub = df[sub_mask]
        y = sub["won"].values
        print(f"\n  [{subset_name:18s}] N={len(sub):4d} | actual win={y.mean():.4f}")
        for pm in p_models:
            p = np.clip(sub[pm].values, 1e-4, 1 - 1e-4)
            auc = roc_auc_score(y, p) if len(np.unique(y)) > 1 else float("nan")
            br = brier_score_loss(y, p)
            ll = log_loss(y, p)
            ec = ece_score(y, p, n_bins=5 if len(sub) < 300 else 10)
            bias = float(p.mean() - y.mean())
            print(f"    {pm:15s} | AUC={auc:.4f} | Brier={br:.5f} | LL={ll:.5f} | ECE={ec:.4f} | meanP={p.mean():.4f} (bias={bias:+.4f})")

    # Economic check on Sealed Conf: if we require p_model >= 0.56 (or 0.58) vs baseline p_base >= 0.56 (or 0.58)
    print("\n--- PART 3C: Economic Selection Check on Sealed Conf (Assuming Entry q=0.53, fee=0.015) ---")
    for cut in (0.55, 0.57, 0.59, 0.61):
        print(f"  [Threshold p_hat >= {cut:.2f}]")
        for pm in ("p_base", "p_cal_zhyb", "p_cal_zivrv", "p_logit_full"):
            sub_d = df[m_dev & (df[pm] >= cut)]
            sub_c = df[m_cnf & (df[pm] >= cut)]
            wd = sub_d["won"].mean() if len(sub_d) else float("nan")
            wc = sub_c["won"].mean() if len(sub_c) else float("nan")
            # Net EV per $50 trade at q=0.53 (win pays +(1-0.53)/0.53*50 - fee, loss pays -50 - fee; fee ~ 0.015*50/0.53*0.53*0.47 ~ $0.35)
            # Simpler exact: sh = 50/0.53, fee = 0.03*sh*0.53*0.47 (avg BTC 0.05 / ETH 0.01 = 0.03)
            ev_c = (wc * (50.0 / 0.53) - 50.0 - 0.03 * (50.0 / 0.53) * 0.53 * 0.47) * len(sub_c) if len(sub_c) else 0.0
            print(f"    {pm:15s} | Dev: N={len(sub_d):4d} Win={wd:.3f} | "
                  f"Conf: N={len(sub_c):4d} Win={wc:.3f} (pred={sub_c[pm].mean() if len(sub_c) else float('nan'):.3f}) | EstPnL@53c=${ev_c:+7.1f}")

    # Save coefficients for drop-in use
    art = dict(
        vol_ridge_feats=VOL_FEATS,
        vol_ridge_mean=sc_v.mean_.tolist(),
        vol_ridge_scale=sc_v.scale_.tolist(),
        vol_ridge_coef=ridge_v.coef_.tolist(),
        vol_ridge_intercept=float(ridge_v.intercept_),
        vol_ridge_k_scale=k_hyb,
        hr_mult={int(k): float(v) for k, v in hr_mult.items()},
        wknd_mult=wknd_mult,
        k_iv_rv_utc=k_bl,
        p_cal_zhyb_coef=float(lr_zh.coef_[0][0]),
        p_cal_zhyb_intercept=float(lr_zh.intercept_[0]),
        p_cal_zivrv_coef=float(lr_z2.coef_[0][0]),
        p_cal_zivrv_intercept=float(lr_z2.intercept_[0]),
    )
    (OUT_DIR / "hourly_hs_v1_params.json").write_text(json.dumps(art, indent=2))
    print(f"\nSaved Model #3 params to {OUT_DIR / 'hourly_hs_v1_params.json'} in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
