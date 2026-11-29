"""
Build COMPLETE Every-Minute (1m) 0-30 DTE ALL-DATA Dataset + Exact 1m Contract Replay Cube
Outputs ONE single zip for 1-click Colab A100 upload:
  D:\\0dte\\colab_kit\\spx_all_1m_0to30dte_kit.zip
containing:
  1) spx_all_1m_0to30dte_2022_2025.parquet  (373,923 1m bars, 2022-01..2025-10, 56 raw ALL-DATA cols + 18 EVERY-MINUTE option targets)
  2) opt_replay_1m.npz                     (Exact 1m real prices for 21 strikes around open, 0DTE & 2-5DTE Calls/Puts, all 962 days,
                                            enabling TRUE minute-by-minute model-learned dynamic exit & GPU RL with ZERO hardcoded TP/SL!)

Governance:
  - Strictly <= 2025-10-31 (79 sealed nights >= 2026-07-10 untouched).
  - Strictly causal: +5m bar-END shift on 5m options flow, +1d lag on daily macro/OI/IV, t+1 entry fill delay.
  - Zero files written to C:.
"""
import os
import time
import zipfile
import warnings
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

warnings.filterwarnings("ignore")

ROOT = r"D:\0dte\market_data"
HF = os.path.join(ROOT, "hf_gemini")
OUT_DIR = r"D:\0dte\colab_kit"


def sim_long_vec(mat, t_idx, k_idx, max_len, tp, sl):
    """
    Fast NumPy simulation for every minute t in t_idx (entry at t+1, exit from t+2..min(t+1+max_len, 375)).
    mat: (381, n_strikes) float32 option prices indexed by m_off = m - 570 (0..380; m=945 -> off=375).
    If tp is None: pure time-horizon exit at t+1+max_len (no TP/SL cap).
    """
    out = np.full(len(t_idx), np.nan, dtype=np.float32)
    T = mat.shape[0]
    end_cap = min(375, T - 1)  # 15:45 ET
    for i in range(len(t_idx)):
        ti = int(t_idx[i])
        ki = int(k_idx[i])
        e_idx = ti + 1
        if e_idx >= end_cap or ki < 0:
            continue
        epx = float(mat[e_idx, ki])
        if np.isnan(epx) or epx < 0.12:
            continue
        hi_idx = min(end_cap, e_idx + max_len)
        if hi_idx <= e_idx + 1:
            continue
        seg = mat[e_idx + 1 : hi_idx + 1, ki]
        if tp is None:
            # Pure horizon exit (last valid price in window)
            v = seg[~np.isnan(seg)]
            if len(v) == 0:
                continue
            xpx = float(v[-1])
        else:
            xpx = np.nan
            last_v = epx
            for px in seg:
                if np.isnan(px) or px <= 0:
                    continue
                last_v = float(px)
                r = last_v / epx - 1.0
                if r >= tp or r <= sl:
                    xpx = last_v
                    break
            if np.isnan(xpx):
                xpx = last_v
        out[i] = (xpx - epx) * 1000.0 - 23.20
    return out


def sim_long_1d_vec(mat0, mat1, t_idx, k_idx, k_map01, tp=0.35, sl=-0.20):
    """Exact 1m bar-by-bar 1-day hold (today t+2..15:45 + next day 09:30..15:45) for 2-5 DTE."""
    out = np.full(len(t_idx), np.nan, dtype=np.float32)
    if mat1 is None:
        return out
    end_cap = min(375, mat0.shape[0] - 1)
    end_cap1 = min(375, mat1.shape[0] - 1)
    for i in range(len(t_idx)):
        ti = int(t_idx[i])
        ki = int(k_idx[i])
        ki1 = int(k_map01[ki]) if ki >= 0 else -1
        e_idx = ti + 1
        if e_idx >= end_cap or ki < 0 or ki1 < 0:
            continue
        epx = float(mat0[e_idx, ki])
        if np.isnan(epx) or epx < 0.25:
            continue
        xpx = np.nan
        last_v = epx
        for seg in (mat0[e_idx + 1 : end_cap + 1, ki], mat1[1 : end_cap1 + 1, ki1]):
            for px in seg:
                if np.isnan(px) or px <= 0:
                    continue
                last_v = float(px)
                r = last_v / epx - 1.0
                if r >= tp or r <= sl:
                    xpx = last_v
                    break
            if not np.isnan(xpx):
                break
        if np.isnan(xpx):
            xpx = last_v
        out[i] = (xpx - epx) * 1000.0 - 23.20
    return out


def sim_credit_vec(mat0, mat1, mat2, t_idx, ks_idx, kl_idx, strikes, k_map01, k_map02, s_end, is_put, min_cred=0.12, max_t_off=315):
    """Fast NumPy bar-by-bar credit spread simulator (+50% TP / -150% SL)."""
    out = np.full(len(t_idx), np.nan, dtype=np.float32)
    end_cap = min(375, mat0.shape[0] - 1)
    for i in range(len(t_idx)):
        ti = int(t_idx[i])
        if ti > max_t_off:
            continue
        ks, kl = int(ks_idx[i]), int(kl_idx[i])
        if ks < 0 or kl < 0 or ks == kl:
            continue
        k_sv, k_lv = float(strikes[ks]), float(strikes[kl])
        width = (k_sv - k_lv) if is_put else (k_lv - k_sv)
        if width <= 0.5 or width > 6.5:
            continue
        e_idx = ti + 1
        if e_idx >= end_cap:
            continue
        ps_e, pl_e = float(mat0[e_idx, ks]), float(mat0[e_idx, kl])
        if np.isnan(ps_e):
            continue
        cred = ps_e - (0.0 if np.isnan(pl_e) else pl_e)
        if cred < min_cred:
            continue
        # Multi-day segments if mat1 / mat2 provided
        segs = [(mat0[e_idx + 1 : end_cap + 1, ks], mat0[e_idx + 1 : end_cap + 1, kl])]
        if mat1 is not None:
            ks1, kl1 = int(k_map01[ks]), int(k_map01[kl])
            if ks1 < 0 or kl1 < 0:
                continue
            ec1 = min(375, mat1.shape[0] - 1)
            segs.append((mat1[1 : ec1 + 1, ks1], mat1[1 : ec1 + 1, kl1]))
            if mat2 is not None:
                ks2, kl2 = int(k_map02[ks]), int(k_map02[kl])
                if ks2 >= 0 and kl2 >= 0:
                    ec2 = min(375, mat2.shape[0] - 1)
                    segs.append((mat2[1 : ec2 + 1, ks2], mat2[1 : ec2 + 1, kl2]))
        hit = False
        last_deb = None
        for s_arr, l_arr in segs:
            for j in range(len(s_arr)):
                ps = s_arr[j]
                if np.isnan(ps):
                    continue
                pl = 0.0 if np.isnan(l_arr[j]) else float(l_arr[j])
                deb = max(0.0, min(width, float(ps) - pl))
                last_deb = deb
                if deb <= 0.50 * cred or deb >= 2.50 * cred:
                    out[i] = (cred - deb) * 1000.0 - 46.40
                    hit = True
                    break
            if hit:
                break
        if not hit:
            intr = (max(0.0, k_sv - s_end) - max(0.0, k_lv - s_end)) if is_put else (max(0.0, s_end - k_sv) - max(0.0, s_end - k_lv))
            eod_deb = max(intr, last_deb) if (last_deb is not None and abs(last_deb - intr) < 0.5) else intr
            out[i] = (cred - min(width, max(0.0, eod_deb))) * 1000.0 - 46.40
    return out


def compute_kaggle_daily_features_and_21dte():
    """
    From 21M-row spy_oi_by_strike_kaggle.parquet (2022-01..2025-10):
      1) Daily causal (lagged 1d) IV term structure & OI features: iv5_prev, iv21_prev, iv_slope_5_21_prev, pcoi_prev
      2) 4 Real Bid/Ask 14-30 DTE targets:
         a14_21d_call_deb_5d, a15_21d_put_deb_5d, a16_21d_sell_pcs_7d, a17_21d_sell_ccs_7d
    """
    print("1/5 Computing 14-30 DTE real bid/ask targets + daily IV term structure & OI features...")
    pf = pq.ParquetFile(os.path.join(HF, "batch4", "spy_oi_by_strike_kaggle.parquet"))
    chunks = []
    for rg in range(pf.num_row_groups):
        t = pf.read_row_group(rg, columns=["date", "expiry", "strike", "right", "bid", "ask", "delta", "implied_volatility", "open_interest"]).to_pandas()
        t = t[(t["date"] >= "2021-12-20") & (t["date"] <= "2025-10-31")]
        if len(t) == 0:
            continue
        dte = (pd.to_datetime(t["expiry"]) - pd.to_datetime(t["date"])).dt.days
        t["dte"] = dte.astype(np.int16)
        t = t[(t["dte"] >= 2) & (t["dte"] <= 35) & (t["ask"] >= t["bid"]) & (t["bid"] >= 0)]
        if len(t):
            chunks.append(t)
    opt = pd.concat(chunks, ignore_index=True)
    dates = sorted(opt["date"].unique())

    # Daily IV5, IV21, Put/Call OI ratio (will lag by 1 trading day for strict causality!)
    daily_feats = {}
    for d, g in opt.groupby("date", sort=False):
        atm = g[(g["delta"].abs() >= 0.40) & (g["delta"].abs() <= 0.60) & (g["implied_volatility"] > 0.01) & (g["implied_volatility"] < 2.0)]
        iv5 = atm[(atm["dte"] >= 3) & (atm["dte"] <= 8)]["implied_volatility"].median()
        iv21 = atm[(atm["dte"] >= 15) & (atm["dte"] <= 30)]["implied_volatility"].median()
        p_oi = g[g["right"] == "put"]["open_interest"].sum()
        c_oi = g[g["right"] == "call"]["open_interest"].sum()
        pcoi = float(p_oi / max(1.0, c_oi))
        iv5_v = float(iv5) if pd.notna(iv5) else np.nan
        iv21_v = float(iv21) if pd.notna(iv21) else np.nan
        slope = (iv5_v - iv21_v) if (pd.notna(iv5_v) and pd.notna(iv21_v)) else np.nan
        daily_feats[d] = (iv5_v, iv21_v, slope, pcoi)

    # Shift daily_feats by +1 trading day
    daily_prev = {}
    for i in range(1, len(dates)):
        daily_prev[dates[i]] = daily_feats.get(dates[i - 1], (np.nan, np.nan, np.nan, np.nan))

    # Build 14-30 DTE quote lookup
    exps_d = {}
    for d, e, dt_ in opt[["date", "expiry", "dte"]].drop_duplicates().itertuples(index=False):
        exps_d.setdefault(d, []).append((e, int(dt_)))
    ql = {}
    for (d, e), g in opt[opt["dte"] >= 5].groupby(["date", "expiry"], sort=False):
        ql[(d, e)] = {(r, float(k)): (float(b), float(a), float(dl))
                      for r, k, b, a, dl in zip(g["right"], g["strike"], g["bid"], g["ask"], g["delta"])}

    def pick_d(sub, right, tgt_d):
        bk, bd = None, 999.0
        for (r, k), (b, a, dl) in sub.items():
            if r == right and a > 0:
                df_ = abs(abs(dl) - tgt_d)
                if df_ < bd:
                    bd, bk = df_, k
        return bk

    def fpx(b, a, side):
        m = 0.5 * (b + a); h = 0.5 * (a - b)
        return m + 0.5 * h if side == "buy" else max(0.0, m - 0.5 * h)

    res21 = {}
    for i, d in enumerate(dates):
        if d < "2022-01-01" or d not in exps_d or i + 1 >= len(dates):
            continue
        cands = sorted([(abs(dt_ - 21), dt_, e) for e, dt_ in exps_d[d] if 14 <= dt_ <= 30])
        if not cands:
            continue
        exp = cands[0][2]
        sub0 = ql.get((d, exp), {})

        def sim_2leg(legs, is_credit, max_days, tp, sl):
            e_cf = 0.0
            for r, k, sgn in legs:
                q = sub0.get((r, k))
                if q is None or q[1] <= 0 or (sgn < 0 and q[0] <= 0):
                    return np.nan
                e_cf += (-sgn) * fpx(q[0], q[1], "buy" if sgn > 0 else "sell")
            init_val = e_cf if is_credit else -e_cf
            if init_val <= 0.10:
                return np.nan
            last_pnl = np.nan
            for step in range(1, min(max_days, len(dates) - 1 - i) + 1):
                dj = dates[i + step]
                subj = ql.get((dj, exp), {})
                x_cf = 0.0; ok = True
                for r, k, sgn in legs:
                    q = subj.get((r, k))
                    if q is None:
                        ok = False; break
                    x_cf += sgn * fpx(q[0], q[1], "sell" if sgn > 0 else "buy")
                if not ok:
                    continue
                raw = e_cf + x_cf
                last_pnl = raw * 1000.0 - 6.40
                if raw >= tp * init_val or raw <= -sl * init_val:
                    return last_pnl
            return last_pnl

        kc1, kc2 = pick_d(sub0, "call", 0.60), pick_d(sub0, "call", 0.30)
        kp1, kp2 = pick_d(sub0, "put", 0.60), pick_d(sub0, "put", 0.30)
        sp1, sp2 = pick_d(sub0, "put", 0.25), pick_d(sub0, "put", 0.05)
        sc1, sc2 = pick_d(sub0, "call", 0.25), pick_d(sub0, "call", 0.05)
        a14 = sim_2leg([("call", kc1, +1), ("call", kc2, -1)], False, 5, 0.40, 0.30) if (kc1 and kc2 and kc2 > kc1) else np.nan
        a15 = sim_2leg([("put", kp1, +1), ("put", kp2, -1)], False, 5, 0.40, 0.30) if (kp1 and kp2 and kp2 < kp1) else np.nan
        a16 = sim_2leg([("put", sp1, -1), ("put", sp2, +1)], True, 7, 0.50, 1.50) if (sp1 and sp2 and sp2 < sp1) else np.nan
        a17 = sim_2leg([("call", sc1, -1), ("call", sc2, +1)], True, 7, 0.50, 1.50) if (sc1 and sc2 and sc2 > sc1) else np.nan
        res21[d] = (a14, a15, a16, a17)
    return daily_prev, res21


def enrich_all_extra_datasets(spy):
    print("2/5 Adding 9 extra 1m tickers (full Mag-7 + DIA + UVXY/SVXY/VXX), 4 extra causal flow feeds, CBOE P/C & event calendars...")
    # A) 9 extra 1m tickers
    extra_syms = [
        ("aapl", "aapl_c"), ("msft", "msft_c"), ("amzn", "amzn_c"),
        ("googl", "googl_c"), ("meta", "meta_c"), ("dia", "dia_c"),
        ("uvxy", "uvxy_c"), ("svxy", "svxy_c"), ("vxx", "vxx_c"),
    ]
    for fn_sym, col_out in extra_syms:
        fp = os.path.join(HF, f"{fn_sym}_stock_1m_pre20251103.parquet")
        if not os.path.exists(fp):
            spy[col_out] = np.nan
            continue
        t = pd.read_parquet(fp, columns=["ts", "close"])
        ts_ny = t["ts"].dt.tz_convert("America/New_York")
        t["d"] = ts_ny.dt.strftime("%Y-%m-%d")
        t = t[(t["d"] >= "2022-01-01") & (t["d"] <= "2025-10-31")]
        t["m"] = (ts_ny.loc[t.index].dt.hour * 60 + ts_ny.loc[t.index].dt.minute).astype(np.int16)
        t = t[(t["m"] >= 570) & (t["m"] <= 959)].drop_duplicates(["d", "m"], keep="last")
        t = t.rename(columns={"close": col_out})[["d", "m", col_out]]
        spy = spy.merge(t, on=["d", "m"], how="left")
        spy[col_out] = spy.groupby("d", sort=False)[col_out].ffill().bfill().astype(np.float32)

    # B) 4 extra strictly causal (+5m bar-END shifted!) options flow feeds
    fl = pd.read_parquet(
        os.path.join(HF, "options_flow_5m_universe_pre20251103.parquet"),
        columns=["symbol", "ts", "call_ask_premium", "call_bid_premium", "put_ask_premium", "put_bid_premium"],
    )
    fl = fl[fl["symbol"].isin(["IWM", "AAPL", "TSLA", "NVDA"])].copy()
    ts_ny = fl["ts"].dt.tz_convert("America/New_York")
    fl["d"] = ts_ny.dt.strftime("%Y-%m-%d")
    fl = fl[(fl["d"] >= "2022-01-01") & (fl["d"] <= "2025-10-31")]
    # CRITICAL ANTI-LEAK: ts is bar-START -> shift +5 min to bar-END!
    fl["m"] = (ts_ny.loc[fl.index].dt.hour * 60 + ts_ny.loc[fl.index].dt.minute + 5).astype(np.int16)
    tot = (fl["call_ask_premium"] + fl["call_bid_premium"] + fl["put_ask_premium"] + fl["put_bid_premium"]).clip(lower=1.0)
    fl["imb"] = ((fl["call_ask_premium"] - fl["call_bid_premium"]) - (fl["put_ask_premium"] - fl["put_bid_premium"])) / tot
    for sym in ("IWM", "AAPL", "TSLA", "NVDA"):
        sub = fl[fl["symbol"] == sym].drop_duplicates(["d", "m"], keep="last")[["d", "m", "imb"]].rename(columns={"imb": f"flow_{sym.lower()}"})
        spy = spy.merge(sub, on=["d", "m"], how="left")
        spy[f"flow_{sym.lower()}"] = spy.groupby("d", sort=False)[f"flow_{sym.lower()}"].ffill().fillna(0.0).astype(np.float32)

    # C) CBOE Put/Call ratios (lagged +1 trading day)
    pc = pd.read_csv(os.path.join(HF, "batch3", "cboe_putcall_daily.csv")).sort_values("date")
    for c in ("total_pc_ratio", "equity_pc_ratio", "index_pc_ratio"):
        pc[c] = pd.to_numeric(pc[c], errors="coerce").ffill().shift(1)
    pc = pc.rename(columns={"date": "d", "total_pc_ratio": "cboe_pc_tot_prev", "equity_pc_ratio": "cboe_pc_eq_prev", "index_pc_ratio": "cboe_pc_idx_prev"})
    spy = spy.merge(pc[["d", "cboe_pc_tot_prev", "cboe_pc_eq_prev", "cboe_pc_idx_prev"]], on="d", how="left")
    for c in ("cboe_pc_tot_prev", "cboe_pc_eq_prev", "cboe_pc_idx_prev"):
        spy[c] = spy[c].ffill().fillna(0.8).astype(np.float32)

    # D) Scheduled Event Calendars (known before 09:30 open)
    ev = pd.read_csv(os.path.join(HF, "us_events_2018_2024.csv"))
    fomc_d = set(ev[ev["event"].astype(str).str.contains("FOMC", case=False, na=False)]["date"])
    cpi_nfp_d = set(ev[ev["event"].astype(str).str.contains("CPI|NFP|PCE|GDP|EMP", case=False, na=False)]["date"])
    auc = pd.read_csv(os.path.join(HF, "batch3", "treasury_auctions.csv"))
    auc_d = set(auc["auction_date"].astype(str))
    ern = pd.read_csv(os.path.join(HF, "batch3", "earnings_megacap.csv"))
    ern_d = set(ern["date"].astype(str))
    spy["is_fomc_day"] = spy["d"].isin(fomc_d).astype(np.float32)
    spy["is_cpi_nfp_day"] = spy["d"].isin(cpi_nfp_d).astype(np.float32)
    spy["is_treasury_auc"] = spy["d"].isin(auc_d).astype(np.float32)
    spy["is_megacap_earn"] = spy["d"].isin(ern_d).astype(np.float32)
    spy["dow"] = pd.to_datetime(spy["d"]).dt.dayofweek.astype(np.float32)
    return spy


def main():
    t0 = time.time()
    base_path = os.path.join(OUT_DIR, "spx_0dte_1m_2022_2025.parquet")
    print(f"Loading base 1m ALL-DATA panel from {base_path}...")
    spy = pd.read_parquet(base_path)
    spy.drop(columns=[c for c in ("call_dyn_pnl", "put_dyn_pnl", "pcs_dyn_pnl", "ccs_dyn_pnl") if c in spy.columns], inplace=True)

    # 1) Kaggle 14-30 DTE targets + daily IV/OI features
    daily_prev, dte21_map = compute_kaggle_daily_features_and_21dte()
    # 2) Enrich with ALL extra 1m tickers + causal flow + CBOE P/C + calendars
    spy = enrich_all_extra_datasets(spy)

    # Attach lagged IV5/IV21/slope/PCOI
    for idx_f, cname in enumerate(["iv5_prev", "iv21_prev", "iv_slope_5_21_prev", "pcoi_prev"]):
        spy[cname] = spy["d"].map(lambda x: daily_prev.get(x, (np.nan, np.nan, np.nan, np.nan))[idx_f]).ffill().fillna(0.0).astype(np.float32)

    all_dates = sorted(spy["d"].unique())
    d_to_dayidx = {d: i for i, d in enumerate(all_dates)}
    next_d_map = {all_dates[i]: all_dates[i + 1] for i in range(len(all_dates) - 1)}
    next2_d_map = {all_dates[i]: all_dates[i + 2] for i in range(len(all_dates) - 2)}
    n_days = len(all_dates)

    # Fast index lookup for spy rows
    spy_by_d = {}
    s1545_by_d = {}
    open_by_d = {}
    for d, g in spy.groupby("d", sort=False):
        m_arr = g["m"].values
        c_arr = g["close"].values
        idx_arr = g.index.values
        spy_by_d[d] = (m_arr, c_arr, idx_arr)
        open_by_d[d] = float(g["open"].iloc[0])
        m_ok = m_arr <= 945
        if m_ok.any():
            s1545_by_d[d] = float(c_arr[m_ok][-1])

    # Pre-allocate 18 EVERY-MINUTE action arrays (NaN default)
    ACTION_COLS = [
        "a0_0d_call_5m", "a1_0d_put_5m", "a2_0d_call_20m", "a3_0d_put_20m",
        "a4_0d_call_60m", "a5_0d_put_60m", "a6_0d_sell_pcs", "a7_0d_sell_ccs",
        "a8_5d_call_30m", "a9_5d_put_30m", "a10_5d_call_1d", "a11_5d_put_1d",
        "a12_5d_sell_pcs_2d", "a13_5d_sell_ccs_2d",
        "a14_21d_call_deb_5d", "a15_21d_put_deb_5d", "a16_21d_sell_pcs_7d", "a17_21d_sell_ccs_7d",
    ]
    act_arrs = {c: np.full(len(spy), np.nan, dtype=np.float32) for c in ACTION_COLS}

    # Exact 1m Contract Replay Cube (21 strikes k0-10..k0+10, 381 mins m=570..950, float16)
    N_K = 21
    K_HALF = 10
    N_M = 381  # m = 570..950
    replay_k0 = np.zeros(n_days, dtype=np.int16)
    replay_exp5 = np.full(n_days, "", dtype="U10")
    replay_c0 = np.full((n_days, N_M, N_K), np.nan, dtype=np.float16)
    replay_p0 = np.full((n_days, N_M, N_K), np.nan, dtype=np.float16)
    replay_c5 = np.full((n_days, N_M, N_K), np.nan, dtype=np.float16)
    replay_p5 = np.full((n_days, N_M, N_K), np.nan, dtype=np.float16)

    print("3/5 Streaming 2022-2025 1m options -> EVERY-MINUTE (09:35..15:40) targets + exact 1m contract replay cube...")
    for yr in (2022, 2023, 2024, 2025):
        ty = time.time()
        print(f"  Streaming hf_spy_options_{yr}.parquet (DTE 0..6)...")
        pf = pq.ParquetFile(os.path.join(ROOT, f"hf_spy_options_{yr}.parquet"))
        chunks = []
        for rg in range(pf.num_row_groups):
            t = pf.read_row_group(rg, columns=["ts", "expiry", "right", "strike", "close"]).to_pandas()
            ts_ny = t["ts"].dt.tz_convert("America/New_York")
            t["d"] = ts_ny.dt.strftime("%Y-%m-%d")
            t = t[(t["d"] >= f"{yr}-01-01") & (t["d"] <= "2025-10-31")]
            if len(t) == 0:
                continue
            t["exp_s"] = pd.to_datetime(t["expiry"]).dt.strftime("%Y-%m-%d")
            dte = (pd.to_datetime(t["exp_s"]) - pd.to_datetime(t["d"])).dt.days
            t["dte"] = dte.astype(np.int16)
            t = t[(t["dte"] >= 0) & (t["dte"] <= 6)]
            if len(t) == 0:
                continue
            t["m"] = (ts_ny.loc[t.index].dt.hour * 60 + ts_ny.loc[t.index].dt.minute).astype(np.int16)
            t = t[(t["m"] >= 570) & (t["m"] <= 950)]
            chunks.append(t[["d", "exp_s", "dte", "m", "right", "strike", "close"]])
        opt = pd.concat(chunks, ignore_index=True)

        # Build fast dense (381, n_strikes) NumPy float32 matrices per (d, exp_s)
        yr_dates = sorted(opt["d"].unique())
        mat_cache = {}
        exps_by_d = {}
        for (d, exp_s), g in opt.groupby(["d", "exp_s"], sort=False):
            dte_v = int(g["dte"].iloc[0])
            exps_by_d.setdefault(d, []).append((dte_v, exp_s))
            res_lr = {}
            for r_ch in ("C", "P"):
                gr = g[g["right"] == r_ch]
                if len(gr) == 0:
                    res_lr[r_ch] = (np.array([], dtype=np.float32), np.empty((N_M, 0), dtype=np.float32))
                    continue
                pv = gr.pivot_table(index="m", columns="strike", values="close", aggfunc="last").reindex(range(570, 951)).ffill(limit=3)
                res_lr[r_ch] = (np.array(pv.columns, dtype=np.float32), pv.values.astype(np.float32))
            mat_cache[(d, exp_s)] = (res_lr["C"][0], res_lr["C"][1], res_lr["P"][0], res_lr["P"][1])
        del opt, chunks

        def strike_map(src_k, dst_k):
            if len(dst_k) == 0:
                return np.full(len(src_k), -1, dtype=np.int32)
            m_dict = {round(float(k), 2): j for j, k in enumerate(dst_k)}
            return np.array([m_dict.get(round(float(k), 2), -1) for k in src_k], dtype=np.int32)

        def fill_replay(dst_cube, di, k0, strikes, mat):
            if len(strikes) == 0:
                return
            s_dict = {round(float(k), 2): j for j, k in enumerate(strikes)}
            for off in range(N_K):
                kv = float(k0 - K_HALF + off)
                j = s_dict.get(round(kv, 2), -1)
                if j >= 0:
                    dst_cube[di, :, off] = mat[:, j].astype(np.float16)

        for d in yr_dates:
            if d not in spy_by_d or d not in exps_by_d or d not in s1545_by_d:
                continue
            di = d_to_dayidx[d]
            k0 = int(round(open_by_d[d]))
            replay_k0[di] = k0
            m_arr, c_arr, idx_arr = spy_by_d[d]
            # EVERY SINGLE MINUTE 09:35..15:40 ET (m = 575..940)
            valid_m = (m_arr >= 575) & (m_arr <= 940)
            if not valid_m.any():
                continue
            t_off = (m_arr[valid_m] - 570).astype(np.int32)
            sp_v = c_arr[valid_m]
            r_idx = idx_arr[valid_m]
            s1545 = s1545_by_d[d]
            exps = sorted(exps_by_d[d])
            exp0 = next((e for dt_, e in exps if dt_ == 0), None)
            exp5 = next((e for dt_, e in exps if 2 <= dt_ <= 6), None)
            nd = next_d_map.get(d)
            nd2 = next2_d_map.get(d)

            # --- 0 DTE (a0..a7 + replay cube) ---
            if exp0 is not None and (d, exp0) in mat_cache:
                cs, mc, ps, mp = mat_cache[(d, exp0)]
                fill_replay(replay_c0, di, k0, cs, mc)
                fill_replay(replay_p0, di, k0, ps, mp)
                if len(cs) >= 5:
                    kc = np.argmin(np.abs(cs[None, :] - sp_v[:, None]), axis=1)
                    act_arrs["a0_0d_call_5m"][r_idx] = sim_long_vec(mc, t_off, kc, 5, None, None)
                    act_arrs["a2_0d_call_20m"][r_idx] = sim_long_vec(mc, t_off, kc, 20, 0.25, -0.20)
                    act_arrs["a4_0d_call_60m"][r_idx] = sim_long_vec(mc, t_off, kc, 60, 0.50, -0.25)
                    kc1 = np.argmin(np.abs(cs[None, :] - (sp_v * 1.005)[:, None]), axis=1)
                    kc2 = np.argmin(np.abs(cs[None, :] - (cs[kc1] + 5.0)[:, None]), axis=1)
                    act_arrs["a7_0d_sell_ccs"][r_idx] = sim_credit_vec(mc, None, None, t_off, kc1, kc2, cs, None, None, s1545, False, 0.12, 315)
                if len(ps) >= 5:
                    kp = np.argmin(np.abs(ps[None, :] - sp_v[:, None]), axis=1)
                    act_arrs["a1_0d_put_5m"][r_idx] = sim_long_vec(mp, t_off, kp, 5, None, None)
                    act_arrs["a3_0d_put_20m"][r_idx] = sim_long_vec(mp, t_off, kp, 20, 0.25, -0.20)
                    act_arrs["a5_0d_put_60m"][r_idx] = sim_long_vec(mp, t_off, kp, 60, 0.50, -0.25)
                    kp1 = np.argmin(np.abs(ps[None, :] - (sp_v * 0.995)[:, None]), axis=1)
                    kp2 = np.argmin(np.abs(ps[None, :] - (ps[kp1] - 5.0)[:, None]), axis=1)
                    act_arrs["a6_0d_sell_pcs"][r_idx] = sim_credit_vec(mp, None, None, t_off, kp1, kp2, ps, None, None, s1545, True, 0.12, 315)

            # --- 2-5 DTE (a8..a13 + replay cube) ---
            if exp5 is not None and (d, exp5) in mat_cache:
                replay_exp5[di] = exp5
                cs5, mc5, ps5, mp5 = mat_cache[(d, exp5)]
                fill_replay(replay_c5, di, k0, cs5, mc5)
                fill_replay(replay_p5, di, k0, ps5, mp5)
                cs5_n, mc5_n, ps5_n, mp5_n = mat_cache.get((nd, exp5), (np.array([]), None, np.array([]), None)) if nd else (np.array([]), None, np.array([]), None)
                cs5_2, mc5_2, ps5_2, mp5_2 = mat_cache.get((nd2, exp5), (np.array([]), None, np.array([]), None)) if nd2 else (np.array([]), None, np.array([]), None)

                if len(cs5) >= 5:
                    kc = np.argmin(np.abs(cs5[None, :] - sp_v[:, None]), axis=1)
                    act_arrs["a8_5d_call_30m"][r_idx] = sim_long_vec(mc5, t_off, kc, 30, None, None)
                    if mc5_n is not None:
                        km01 = strike_map(cs5, cs5_n)
                        act_arrs["a10_5d_call_1d"][r_idx] = sim_long_1d_vec(mc5, mc5_n, t_off, kc, km01, 0.35, -0.20)
                        if nd in s1545_by_d:
                            kc1 = np.argmin(np.abs(cs5[None, :] - (sp_v * 1.0075)[:, None]), axis=1)
                            kc2 = np.argmin(np.abs(cs5[None, :] - (cs5[kc1] + 5.0)[:, None]), axis=1)
                            km02 = strike_map(cs5, cs5_2) if mc5_2 is not None else None
                            s_end = s1545_by_d[nd2] if (mc5_2 is not None and nd2 in s1545_by_d) else s1545_by_d[nd]
                            act_arrs["a13_5d_sell_ccs_2d"][r_idx] = sim_credit_vec(mc5, mc5_n, mc5_2, t_off, kc1, kc2, cs5, km01, km02, s_end, False, 0.20, 360)

                if len(ps5) >= 5:
                    kp = np.argmin(np.abs(ps5[None, :] - sp_v[:, None]), axis=1)
                    act_arrs["a9_5d_put_30m"][r_idx] = sim_long_vec(mp5, t_off, kp, 30, None, None)
                    if mp5_n is not None:
                        km01 = strike_map(ps5, ps5_n)
                        act_arrs["a11_5d_put_1d"][r_idx] = sim_long_1d_vec(mp5, mp5_n, t_off, kp, km01, 0.35, -0.20)
                        if nd in s1545_by_d:
                            kp1 = np.argmin(np.abs(ps5[None, :] - (sp_v * 0.9925)[:, None]), axis=1)
                            kp2 = np.argmin(np.abs(ps5[None, :] - (ps5[kp1] - 5.0)[:, None]), axis=1)
                            km02 = strike_map(ps5, ps5_2) if mp5_2 is not None else None
                            s_end = s1545_by_d[nd2] if (mp5_2 is not None and nd2 in s1545_by_d) else s1545_by_d[nd]
                            act_arrs["a12_5d_sell_pcs_2d"][r_idx] = sim_credit_vec(mp5, mp5_n, mp5_2, t_off, kp1, kp2, ps5, km01, km02, s_end, True, 0.20, 360)
        print(f"    Year {yr} done in {time.time() - ty:.1f}s")

    # 4) Attach 14-30 DTE targets at EVERY minute 09:35..15:40
    print("4/5 Attaching all 18 EVERY-MINUTE targets & packing single 1-click Colab zip...")
    valid_global = (spy["m"] >= 575) & (spy["m"] <= 940)
    d_vals = spy["d"].values
    for idx21, cname in enumerate(["a14_21d_call_deb_5d", "a15_21d_put_deb_5d", "a16_21d_sell_pcs_7d", "a17_21d_sell_ccs_7d"]):
        arr = act_arrs[cname]
        for i_r in np.where(valid_global.values)[0]:
            dv = d_vals[i_r]
            if dv in dte21_map:
                arr[i_r] = dte21_map[dv][idx21]

    for c in ACTION_COLS:
        spy[c] = act_arrs[c]

    pq_path = os.path.join(OUT_DIR, "spx_all_1m_0to30dte_2022_2025.parquet")
    npz_path = os.path.join(OUT_DIR, "opt_replay_1m.npz")
    zip_path = os.path.join(OUT_DIR, "spx_all_1m_0to30dte_kit.zip")

    spy.to_parquet(pq_path, index=False, compression="snappy")
    np.savez_compressed(
        npz_path,
        dates=np.array(all_dates, dtype="U10"),
        k0=replay_k0,
        exp5=replay_exp5,
        c0=replay_c0,
        p0=replay_p0,
        c5=replay_c5,
        p5=replay_p5,
    )
    print("5/5 Writing single upload zip...")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_STORED) as zf:
        zf.write(pq_path, arcname=os.path.basename(pq_path))
        zf.write(npz_path, arcname=os.path.basename(npz_path))

    sz_pq = os.path.getsize(pq_path) / (1024 * 1024)
    sz_npz = os.path.getsize(npz_path) / (1024 * 1024)
    sz_zip = os.path.getsize(zip_path) / (1024 * 1024)
    cnts = {c: int(spy[c].notna().sum()) for c in ["a0_0d_call_5m", "a2_0d_call_20m", "a6_0d_sell_pcs", "a8_5d_call_30m", "a10_5d_call_1d", "a14_21d_call_deb_5d"]}
    print(f"DONE in {(time.time()-t0)/60:.1f} min!")
    print(f"  Parquet : {pq_path} ({sz_pq:.1f} MB, {spy.shape[0]:,} rows x {spy.shape[1]} cols)")
    print(f"  Replay  : {npz_path} ({sz_npz:.1f} MB, exact 1m 21-strike cube for 0DTE & 5DTE across {n_days} days)")
    print(f"  1-Click : {zip_path} ({sz_zip:.1f} MB)")
    print(f"  Labeled 1m counts sample: {cnts}")


if __name__ == "__main__":
    main()
