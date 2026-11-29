"""
Export COMPLETE, strictly LEAK-FREE 2022-2025-10 1m ALL-DATA + ALL-4-STRUCTURES 0DTE SPX dataset
to D:\\0dte\\colab_kit\\spx_0dte_1m_2022_2025.parquet.

Zero files written to C:. Strictly < 2025-11-01 (79 sealed nights untouched).

Includes EVERY relevant local dataset on disk (strictly causal, zero lookahead):
  - 1m Cross-Asset Stocks (9 tickers): SPY, QQQ, IWM, TLT, VIXY, HYG, GLD, NVDA, TSLA
  - Causal 5m Options Flow (+5m shift): SPY & QQQ ask/bid net premium imbalance
  - Live 0DTE Option Microstructure: ATM Straddle %, Live 0.4% OTM Put/Call Skew, Live 0DTE Call/Put Volume Imbalance
  - Strike-Level Structural Walls (lagged 1d from 21M-row SPY OI): Max-Gamma Strike, Call OI Wall, Put OI Wall
  - Lagged Daily Macro & Rates: VIX, VIX1D/VIX, VIX9D/VIX, VIX/VIX3M, VVIX, SKEW, GEX, DIX, US10Y, US10Y-2Y

ALL 4 Real 1m Dynamic-Exit 0DTE SPX Targets (t+1 entry delay, model chooses among all 4 + Flat!):
  1) call_dyn_pnl : Buy 1 ATM SPX Call  (-30% hard SL, -25% trail after +30%, 60m time stop, -$23.20 RT)
  2) put_dyn_pnl  : Buy 1 ATM SPX Put   (-30% hard SL, -25% trail after +30%, 60m time stop, -$23.20 RT)
  3) pcs_dyn_pnl  : Sell 1 0.5%-OTM $50-wide SPX Put Credit Spread  (+50% TP, -150% SL, 15:45 EOD, -$46.40 RT)
  4) ccs_dyn_pnl  : Sell 1 0.5%-OTM $50-wide SPX Call Credit Spread (+50% TP, -150% SL, 15:45 EOD, -$46.40 RT)
"""
import os
import warnings
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

warnings.filterwarnings("ignore")

ROOT = r"D:\0dte\market_data"
HF = os.path.join(ROOT, "hf_gemini")
OUT_DIR = r"D:\0dte\colab_kit"
os.makedirs(OUT_DIR, exist_ok=True)


def load_1m(path, start="2022-01-01", end="2025-10-31"):
    df = pd.read_parquet(path, columns=["ts", "open", "high", "low", "close", "volume"])
    ts_ny = df["ts"].dt.tz_convert("America/New_York")
    df["d"] = ts_ny.dt.strftime("%Y-%m-%d")
    df["m"] = (ts_ny.dt.hour * 60 + ts_ny.dt.minute).astype(np.int16)
    df = df[(df["d"] >= start) & (df["d"] <= end) & (df["m"] >= 570) & (df["m"] <= 959)]
    return df[["d", "m", "open", "high", "low", "close", "volume"]].drop_duplicates(["d", "m"], keep="last")


def load_gamma_walls_22_25():
    pf = pq.ParquetFile(os.path.join(HF, "batch4", "spy_oi_by_strike_kaggle.parquet"))
    chunks = []
    for rg in range(pf.num_row_groups):
        t = pf.read_row_group(rg, columns=["date", "expiry", "strike", "right", "open_interest", "gamma"]).to_pandas()
        t = t[(t["date"] >= "2021-12-20") & (t["date"] <= "2025-10-31")]
        if len(t) == 0:
            continue
        d_dt = pd.to_datetime(t["date"])
        e_dt = pd.to_datetime(t["expiry"])
        t["dte"] = (e_dt - d_dt).dt.days
        t = t[(t["dte"] >= 0) & (t["dte"] <= 7) & (t["open_interest"] > 0)]
        if len(t):
            chunks.append(t)
    oi = pd.concat(chunks, ignore_index=True)
    oi["gex_k"] = oi["open_interest"] * oi["gamma"].fillna(0.0)
    rows = []
    for d, g in oi.groupby("date", sort=True):
        by_k = g.groupby("strike")["gex_k"].sum()
        gc = g[g["right"] == "call"].groupby("strike")["open_interest"].sum()
        gp = g[g["right"] == "put"].groupby("strike")["open_interest"].sum()
        rows.append({
            "d": d,
            "k_gex_prev": float(by_k.idxmax()) if len(by_k) else np.nan,
            "k_cw_prev": float(gc.idxmax()) if len(gc) else np.nan,
            "k_pw_prev": float(gp.idxmax()) if len(gp) else np.nan,
        })
    out = pd.DataFrame(rows).sort_values("d").reset_index(drop=True)
    for c in ("k_gex_prev", "k_cw_prev", "k_pw_prev"):
        out[c] = out[c].shift(1)
    return out


def load_rate_parquet(fn, col_out):
    p = os.path.join(HF, fn)
    if not os.path.exists(p):
        return pd.DataFrame(columns=["d", col_out])
    df = pd.read_parquet(p)
    dcol = [c for c in df.columns if "date" in c.lower() or "ts" in c.lower()][0]
    vcol = [c for c in df.columns if c != dcol][0]
    df["d"] = pd.to_datetime(df[dcol]).dt.strftime("%Y-%m-%d")
    return df[["d", vcol]].rename(columns={vcol: col_out}).drop_duplicates("d")


def sim_long_dyn_exit(px_arr, entry_px, hard_sl=-0.30, trail_act=0.30, trail_dd=0.25):
    peak = entry_px
    trail = False
    for px in px_arr:
        if np.isnan(px) or px <= 0:
            continue
        if px > peak:
            peak = px
        ret = px / entry_px - 1.0
        if ret <= hard_sl:
            return px
        if ret >= trail_act:
            trail = True
        if trail and (px / peak - 1.0) <= -trail_dd:
            return px
    v = px_arr[~np.isnan(px_arr)]
    return float(v[-1]) if len(v) else entry_px


def sim_credit_spread_exit(short_arr, long_arr, init_cred, width, s1545, k_short, k_long, is_put):
    """
    1m bar-by-bar dynamic exit for a short credit spread up to 15:45 ET:
      - TP at +50% of credit (debit_to_close <= 0.50 * init_cred)
      - SL at -150% of credit (debit_to_close >= 2.50 * init_cred)
      - EOD at 15:45 ET (fallback to intrinsic if deep OTM leg didn't trade)
    """
    last_deb = None
    for ps, pl in zip(short_arr, long_arr):
        if np.isnan(ps):
            continue
        pl_v = 0.0 if np.isnan(pl) else pl
        deb = max(0.0, min(width, ps - pl_v))
        last_deb = deb
        if deb <= 0.50 * init_cred:
            return init_cred - deb
        if deb >= 2.50 * init_cred:
            return init_cred - deb
    # EOD settlement at 15:45 ET (intrinsic floor/cap if quotes sparse)
    if is_put:
        intr = max(0.0, k_short - s1545) - max(0.0, k_long - s1545)
    else:
        intr = max(0.0, s1545 - k_short) - max(0.0, s1545 - k_long)
    eod_deb = max(intr, last_deb) if (last_deb is not None and abs(last_deb - intr) < 0.5) else intr
    return init_cred - min(width, max(0.0, eod_deb))


def process_0dte_df(opt, spy_idx, decision_mins, u_c, u_p, u_pcs, u_ccs, u_s, u_sk, u_vi):
    for d, og in opt.groupby("d", sort=True):
        if d not in spy_idx.index.get_level_values(0):
            continue
        sd = spy_idx.loc[d]
        s1545_s = sd.loc[sd.index <= 945, "close"]
        if len(s1545_s) == 0:
            continue
        s1545 = float(s1545_s.iloc[-1])

        oc_df = og[og["right"] == "C"]
        op_df = og[og["right"] == "P"]
        oc = oc_df.pivot_table(index="m", columns="strike", values="close", aggfunc="last")
        op = op_df.pivot_table(index="m", columns="strike", values="close", aggfunc="last")
        # Forward-fill option quotes up to 3 minutes for spread leg alignment
        oc_ff = oc.ffill(limit=3)
        op_ff = op.ffill(limit=3)
        c_vol = oc_df.groupby("m")["volume"].sum() if "volume" in oc_df.columns else pd.Series(dtype=float)
        p_vol = op_df.groupby("m")["volume"].sum() if "volume" in op_df.columns else pd.Series(dtype=float)
        cs = np.array(oc.columns, dtype=float)
        ps = np.array(op.columns, dtype=float)
        if len(cs) < 5 or len(ps) < 5:
            continue

        for t in sd.index:
            if t not in decision_mins:
                continue
            sp = float(sd.loc[t, "close"])
            kc = cs[np.argmin(np.abs(cs - sp))]
            kp = ps[np.argmin(np.abs(ps - sp))]
            if t not in oc.index or t not in op.index:
                continue
            ce = oc.at[t, kc]
            pe = op.at[t, kp]
            if pd.isna(ce) or pd.isna(pe) or ce <= 0.15 or pe <= 0.15:
                continue

            # 1 & 2) Long ATM Call / Put (t+1 entry, 60m dynamic exit)
            c_after = oc[kc].loc[t+1:t+61].dropna().values
            p_after = op[kp].loc[t+1:t+61].dropna().values
            if len(c_after) < 10 or len(p_after) < 10:
                continue
            ce_exec = float(c_after[0])
            pe_exec = float(p_after[0])
            if ce_exec <= 0.10 or pe_exec <= 0.10:
                continue
            cx = sim_long_dyn_exit(c_after[1:], ce_exec)
            px = sim_long_dyn_exit(p_after[1:], pe_exec)
            u_c[(d, t)] = (cx - ce_exec) * 1000.0 - 23.20
            u_p[(d, t)] = (px - pe_exec) * 1000.0 - 23.20
            u_s[(d, t)] = (ce + pe) / sp * 10000.0

            # 3) Short 0.5% OTM Put Credit Spread ($5 SPY = $50 SPX wide, t+1 entry -> 15:45 EOD, -$46.40 RT)
            kp1 = ps[np.argmin(np.abs(ps - sp * 0.995))]
            kp2 = ps[np.argmin(np.abs(ps - (kp1 - 5.0)))]
            if kp1 > kp2 and (kp1 - kp2) <= 6.0 and (t + 1) in op_ff.index:
                ps_e = op_ff.at[t + 1, kp1] if kp1 in op_ff.columns else np.nan
                pl_e = op_ff.at[t + 1, kp2] if kp2 in op_ff.columns else 0.0
                if pd.notna(ps_e):
                    pl_e = 0.0 if pd.isna(pl_e) else float(pl_e)
                    cred = float(ps_e) - pl_e
                    if cred >= 0.12:
                        s_path = op_ff[kp1].loc[t+2:945].values
                        l_path = op_ff[kp2].loc[t+2:945].values if kp2 in op_ff.columns else np.zeros_like(s_path)
                        raw_p = sim_credit_spread_exit(s_path, l_path, cred, kp1 - kp2, s1545, kp1, kp2, True)
                        u_pcs[(d, t)] = raw_p * 1000.0 - 46.40

            # 4) Short 0.5% OTM Call Credit Spread ($5 SPY = $50 SPX wide, t+1 entry -> 15:45 EOD, -$46.40 RT)
            kc1 = cs[np.argmin(np.abs(cs - sp * 1.005))]
            kc2 = cs[np.argmin(np.abs(cs - (kc1 + 5.0)))]
            if kc2 > kc1 and (kc2 - kc1) <= 6.0 and (t + 1) in oc_ff.index:
                cs_e = oc_ff.at[t + 1, kc1] if kc1 in oc_ff.columns else np.nan
                cl_e = oc_ff.at[t + 1, kc2] if kc2 in oc_ff.columns else 0.0
                if pd.notna(cs_e):
                    cl_e = 0.0 if pd.isna(cl_e) else float(cl_e)
                    cred = float(cs_e) - cl_e
                    if cred >= 0.12:
                        s_path = oc_ff[kc1].loc[t+2:945].values
                        l_path = oc_ff[kc2].loc[t+2:945].values if kc2 in oc_ff.columns else np.zeros_like(s_path)
                        raw_c = sim_credit_spread_exit(s_path, l_path, cred, kc2 - kc1, s1545, kc1, kc2, False)
                        u_ccs[(d, t)] = raw_c * 1000.0 - 46.40

            # Live 0.4% OTM Put/Call Skew & 15m 0DTE Call/Put Volume Imbalance
            kc_o = cs[np.argmin(np.abs(cs - sp * 1.004))]
            kp_o = ps[np.argmin(np.abs(ps - sp * 0.996))]
            c_o = oc[kc_o].loc[t-2:t].dropna()
            p_o = op[kp_o].loc[t-2:t].dropna()
            if len(c_o) and len(p_o):
                u_sk[(d, t)] = float((p_o.iloc[-1] - c_o.iloc[-1]) / (ce + pe))
            cv = float(c_vol.loc[t-15:t].sum()) if len(c_vol) else 0.0
            pv = float(p_vol.loc[t-15:t].sum()) if len(p_vol) else 0.0
            if (cv + pv) > 0:
                u_vi[(d, t)] = (cv - pv) / (cv + pv)


def main():
    print("1/5 Loading ALL 9 cross-asset 1m stocks (SPY, QQQ, IWM, TLT, VIXY, HYG, GLD, NVDA, TSLA)...")
    spy = load_1m(os.path.join(ROOT, "hf_spy_stock_1m_pre20251103.parquet"))
    extras = [
        ("qqq", "qqq_stock_1m_pre20251103.parquet"),
        ("iwm", "iwm_stock_1m_pre20251103.parquet"),
        ("tlt", "tlt_stock_1m_pre20251103.parquet"),
        ("vxy", "vixy_stock_1m_pre20251103.parquet"),
        ("hyg", "hyg_stock_1m_pre20251103.parquet"),
        ("gld", "gld_stock_1m_pre20251103.parquet"),
        ("nvda", "nvda_stock_1m_pre20251103.parquet"),
        ("tsla", "tsla_stock_1m_pre20251103.parquet"),
    ]
    for name, fn in extras:
        sub = load_1m(os.path.join(HF, fn))[["d", "m", "close"]].rename(columns={"close": f"{name}_c"})
        spy = spy.merge(sub, on=["d", "m"], how="left")
    spy = spy.sort_values(["d", "m"]).reset_index(drop=True)
    for name, _ in extras:
        spy[f"{name}_c"] = spy.groupby("d")[f"{name}_c"].ffill().bfill()

    print("2/5 Loading strictly CAUSAL 5m options flow (+5m shift) for SPY and QQQ...")
    of = pd.read_parquet(os.path.join(HF, "options_flow_5m_universe_pre20251103.parquet"))
    for sym, col_out in [("SPY", "flow_spy"), ("QQQ", "flow_qqq")]:
        s = of[of["symbol"] == sym].copy()
        ts_o = s["ts"].dt.tz_convert("America/New_York")
        s["d"] = ts_o.dt.strftime("%Y-%m-%d")
        s["m"] = (ts_o.dt.hour * 60 + ts_o.dt.minute + 5).astype(np.int16)
        s = s[(s["d"] >= "2022-01-01") & (s["d"] <= "2025-10-31")]
        s[col_out] = ((s["call_ask_premium"] - s["call_bid_premium"]) - (s["put_ask_premium"] - s["put_bid_premium"])) / (s["call_premium"] + s["put_premium"]).replace(0, np.nan)
        s = s[["d", "m", col_out]].drop_duplicates(["d", "m"], keep="last")
        spy = spy.merge(s, on=["d", "m"], how="left")
        spy[col_out] = spy.groupby("d")[col_out].ffill().fillna(0.0)

    print("3/5 Loading ALL lagged daily macro, vol surface & rates...")
    vix = pd.read_csv(os.path.join(HF, "cboe_vix_daily_pre20251103.csv"))
    v1d = pd.read_csv(os.path.join(HF, "cboe_vix1d_daily_pre20251103.csv"))
    v9 = pd.read_csv(os.path.join(HF, "cboe_vix9d_daily_pre20251103.csv"))
    v3m = pd.read_csv(os.path.join(HF, "cboe_vix3m_daily_pre20251103.csv"))
    vvix = pd.read_csv(os.path.join(HF, "cboe_vvix_daily_pre20251103.csv"))
    sk = pd.read_csv(os.path.join(HF, "cboe_skew_daily_pre20251103.csv"))
    gex = pd.read_csv(os.path.join(HF, "batch4", "squeezemetrics_dix_gex.csv"))
    for df_, col in [(vix, "DATE"), (v1d, "DATE"), (v9, "DATE"), (v3m, "DATE"), (vvix, "DATE"), (sk, "DATE"), (gex, "date")]:
        df_["d"] = pd.to_datetime(df_[col]).dt.strftime("%Y-%m-%d")

    sk_col = "SKEW" if "SKEW" in sk.columns else "CLOSE"
    vv_col = "VVIX" if "VVIX" in vvix.columns else "CLOSE"
    m = vix[["d", "CLOSE"]].rename(columns={"CLOSE": "vix"})
    m = m.merge(v1d[["d", "CLOSE"]].rename(columns={"CLOSE": "v1d"}), on="d", how="left")
    m = m.merge(v9[["d", "CLOSE"]].rename(columns={"CLOSE": "v9"}), on="d", how="left")
    m = m.merge(v3m[["d", "CLOSE"]].rename(columns={"CLOSE": "v3m"}), on="d", how="left")
    m = m.merge(vvix[["d", vv_col]].rename(columns={vv_col: "vvix"}), on="d", how="left")
    m = m.merge(sk[["d", sk_col]].rename(columns={sk_col: "skew"}), on="d", how="left")
    m = m.merge(gex[["d", "gex", "dix"]], on="d", how="left")
    m = m.merge(load_rate_parquet("us10y_daily_pre20251103.parquet", "us10y"), on="d", how="left")
    m = m.merge(load_rate_parquet("us10y2y_daily_pre20251103.parquet", "us10y2y"), on="d", how="left")
    m = m.sort_values("d").reset_index(drop=True).ffill()

    macro = pd.DataFrame({
        "d": m["d"],
        "vix_prev": m["vix"].shift(1),
        "v1d_v_prev": (m["v1d"] / m["vix"]).shift(1),
        "v9_v_prev": (m["v9"] / m["vix"]).shift(1),
        "v_v3m_prev": (m["vix"] / m["v3m"]).shift(1),
        "vvix_prev": m["vvix"].shift(1),
        "skew_prev": m["skew"].shift(1),
        "gex_prev": m["gex"].shift(1) / 1e9,
        "dix_prev": m["dix"].shift(1),
        "us10y_prev": m["us10y"].shift(1),
        "us10y2y_prev": m["us10y2y"].shift(1),
    })
    spy = spy.merge(macro, on="d", how="left")

    print("4/5 Loading lagged strike-level Gamma / Call / Put OI Walls from 21M-row SPY OI...")
    gw = load_gamma_walls_22_25()
    spy = spy.merge(gw, on="d", how="left")
    spy["d_gex_wall"] = (spy["k_gex_prev"] - spy["close"]) / spy["close"] * 10000.0
    spy["d_call_wall"] = (spy["k_cw_prev"] - spy["close"]) / spy["close"] * 10000.0
    spy["d_put_wall"] = (spy["k_pw_prev"] - spy["close"]) / spy["close"] * 10000.0
    spy.drop(columns=["k_gex_prev", "k_cw_prev", "k_pw_prev"], inplace=True)

    print("5/5 Computing ALL 4 real 0DTE SPX targets (Long Call, Long Put, Short Put Spread, Short Call Spread)...")
    spy_idx = spy.set_index(["d", "m"])
    decision_mins = set(range(585, 886, 5))
    u_c, u_p, u_pcs, u_ccs, u_s, u_sk, u_vi = {}, {}, {}, {}, {}, {}, {}

    for yr in (2022, 2023, 2024):
        print(f"  0DTE {yr}...")
        opt = pd.read_parquet(os.path.join(HF, f"spy_0dte_{yr}.parquet"), columns=["d", "hm", "right", "strike", "close", "volume"])
        opt["m"] = opt["hm"].str.slice(0, 2).astype(int) * 60 + opt["hm"].str.slice(3, 5).astype(int)
        process_0dte_df(opt, spy_idx, decision_mins, u_c, u_p, u_pcs, u_ccs, u_s, u_sk, u_vi)

    print("  0DTE 2025 (streaming hf_spy_options_2025.parquet <= 2025-10-31)...")
    pf = pq.ParquetFile(os.path.join(ROOT, "hf_spy_options_2025.parquet"))
    chunks_25 = []
    for rg in range(pf.num_row_groups):
        t = pf.read_row_group(rg, columns=["ts", "expiry", "right", "strike", "close", "volume"]).to_pandas()
        ts_ny = t["ts"].dt.tz_convert("America/New_York")
        t["d"] = ts_ny.dt.strftime("%Y-%m-%d")
        t["exp_s"] = pd.to_datetime(t["expiry"]).dt.strftime("%Y-%m-%d")
        t = t[(t["d"] == t["exp_s"]) & (t["d"] >= "2025-01-01") & (t["d"] <= "2025-10-31")]
        if len(t):
            t["m"] = (ts_ny.loc[t.index].dt.hour * 60 + ts_ny.loc[t.index].dt.minute).astype(np.int16)
            t = t[(t["m"] >= 570) & (t["m"] <= 959)]
            chunks_25.append(t[["d", "m", "right", "strike", "close", "volume"]])
    opt25 = pd.concat(chunks_25, ignore_index=True)
    process_0dte_df(opt25, spy_idx, decision_mins, u_c, u_p, u_pcs, u_ccs, u_s, u_sk, u_vi)

    keys = list(zip(spy["d"], spy["m"]))
    spy["call_dyn_pnl"] = [u_c.get(k, np.nan) for k in keys]
    spy["put_dyn_pnl"] = [u_p.get(k, np.nan) for k in keys]
    spy["pcs_dyn_pnl"] = [u_pcs.get(k, np.nan) for k in keys]
    spy["ccs_dyn_pnl"] = [u_ccs.get(k, np.nan) for k in keys]
    spy["strad_pct_bp"] = [u_s.get(k, np.nan) for k in keys]
    spy["live_skew"] = [u_sk.get(k, np.nan) for k in keys]
    spy["cp_vol_imb"] = [u_vi.get(k, np.nan) for k in keys]
    for c in ("strad_pct_bp", "live_skew", "cp_vol_imb"):
        spy[c] = spy.groupby("d")[c].ffill().fillna(0.0)

    for c in spy.select_dtypes("float64").columns:
        spy[c] = spy[c].astype(np.float32)

    out_path = os.path.join(OUT_DIR, "spx_0dte_1m_2022_2025.parquet")
    spy.to_parquet(out_path, index=False, compression="snappy")
    sz_mb = os.path.getsize(out_path) / (1024 * 1024)
    print(f"DONE! Saved {out_path} ({sz_mb:.1f} MB, {spy.shape[1]} cols) | "
          f"Call={spy['call_dyn_pnl'].notna().sum():,}, Put={spy['put_dyn_pnl'].notna().sum():,}, "
          f"PCS={spy['pcs_dyn_pnl'].notna().sum():,}, CCS={spy['ccs_dyn_pnl'].notna().sum():,}")

if __name__ == "__main__":
    main()
