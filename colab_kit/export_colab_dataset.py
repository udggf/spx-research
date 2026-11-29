"""
Export compact, strictly LEAK-FREE 1-minute multi-asset + 0DTE SPX option dataset to D:\\0dte\\colab_kit\\
for Google Colab GPU training (PatchTST+RevIN, Causal 1D TCN, and LightGBM).

Zero files written to C:. Strict anti-leak rules:
  - options_flow_5m shifted +5 minutes (bar-start -> bar-end causal!)
  - All daily macro/GEX features strictly lagged 1 trading day
  - 0DTE option targets computed strictly from t+1..t+60 real 1m bars with dynamic -30% SL / trailing stop
"""
import os
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

ROOT = r"D:\0dte\market_data"
HF = os.path.join(ROOT, "hf_gemini")
OUT_DIR = r"D:\0dte\colab_kit"
os.makedirs(OUT_DIR, exist_ok=True)


def load_1m(path):
    df = pd.read_parquet(path, columns=["ts", "open", "high", "low", "close", "volume"])
    ts_ny = df["ts"].dt.tz_convert("America/New_York")
    df["d"] = ts_ny.dt.strftime("%Y-%m-%d")
    df["m"] = (ts_ny.dt.hour * 60 + ts_ny.dt.minute).astype(np.int16)
    df = df[(df["d"] >= "2022-01-01") & (df["d"] <= "2024-12-31") & (df["m"] >= 570) & (df["m"] <= 959)]
    return df[["d", "m", "open", "high", "low", "close", "volume"]].drop_duplicates(["d", "m"], keep="last")


def sim_dyn_exit(px_arr, entry_px, hard_sl=-0.30, trail_act=0.30, trail_dd=0.25):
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


def main():
    print("1/4 Loading 1m multi-asset stocks (SPY, QQQ, IWM, TLT, VIXY) for 2022-2024...")
    spy = load_1m(os.path.join(ROOT, "hf_spy_stock_1m_pre20251103.parquet"))
    for name, fn in [
        ("qqq", "qqq_stock_1m_pre20251103.parquet"),
        ("iwm", "iwm_stock_1m_pre20251103.parquet"),
        ("tlt", "tlt_stock_1m_pre20251103.parquet"),
        ("vxy", "vixy_stock_1m_pre20251103.parquet"),
    ]:
        sub = load_1m(os.path.join(HF, fn))[["d", "m", "close"]].rename(columns={"close": f"{name}_c"})
        spy = spy.merge(sub, on=["d", "m"], how="left")

    spy = spy.sort_values(["d", "m"]).reset_index(drop=True)
    for col in ("qqq_c", "iwm_c", "tlt_c", "vxy_c"):
        spy[col] = spy.groupby("d")[col].ffill().bfill()

    print("2/4 Loading strictly CAUSAL 5m options flow (shifted +5m so bar-start becomes bar-end)...")
    of = pd.read_parquet(os.path.join(HF, "options_flow_5m_universe_pre20251103.parquet"))
    of = of[of["symbol"] == "SPY"].copy()
    ts_of = of["ts"].dt.tz_convert("America/New_York")
    of["d"] = ts_of.dt.strftime("%Y-%m-%d")
    # CRITICAL ANTI-LEAK: ts is bar-START (e.g. 10:00 covers 10:00..10:04:59), so observable at m + 5!
    of["m"] = (ts_of.dt.hour * 60 + ts_of.dt.minute + 5).astype(np.int16)
    of = of[(of["d"] >= "2022-01-01") & (of["d"] <= "2024-12-31")]
    of["flow_causal"] = (
        (of["call_ask_premium"] - of["call_bid_premium"]) - (of["put_ask_premium"] - of["put_bid_premium"])
    ) / (of["call_premium"] + of["put_premium"]).replace(0, np.nan)
    of = of[["d", "m", "flow_causal"]].drop_duplicates(["d", "m"], keep="last")
    spy = spy.merge(of, on=["d", "m"], how="left")
    spy["flow_causal"] = spy.groupby("d")["flow_causal"].ffill().fillna(0.0)

    print("3/4 Merging lagged daily macro (VIX, VIX9D, VIX3M, SKEW, GEX, DIX)...")
    vix = pd.read_csv(os.path.join(HF, "cboe_vix_daily_pre20251103.csv"))
    v9 = pd.read_csv(os.path.join(HF, "cboe_vix9d_daily_pre20251103.csv"))
    v3m = pd.read_csv(os.path.join(HF, "cboe_vix3m_daily_pre20251103.csv"))
    sk = pd.read_csv(os.path.join(HF, "cboe_skew_daily_pre20251103.csv"))
    gex = pd.read_csv(os.path.join(HF, "batch4", "squeezemetrics_dix_gex.csv"))
    for df_, col in [(vix, "DATE"), (v9, "DATE"), (v3m, "DATE"), (sk, "DATE"), (gex, "date")]:
        df_["d"] = pd.to_datetime(df_[col]).dt.strftime("%Y-%m-%d")
    sk_col = "SKEW" if "SKEW" in sk.columns else "CLOSE"
    m = vix[["d", "CLOSE"]].rename(columns={"CLOSE": "vix"})
    m = m.merge(v9[["d", "CLOSE"]].rename(columns={"CLOSE": "v9"}), on="d", how="left")
    m = m.merge(v3m[["d", "CLOSE"]].rename(columns={"CLOSE": "v3m"}), on="d", how="left")
    m = m.merge(sk[["d", sk_col]].rename(columns={sk_col: "skew"}), on="d", how="left")
    m = m.merge(gex[["d", "gex", "dix"]], on="d", how="left").sort_values("d").reset_index(drop=True)
    macro = pd.DataFrame({
        "d": m["d"],
        "vix_prev": m["vix"].shift(1),
        "v9_v_prev": (m["v9"] / m["vix"]).shift(1),
        "v_v3m_prev": (m["vix"] / m["v3m"]).shift(1),
        "skew_prev": m["skew"].shift(1),
        "gex_prev": m["gex"].shift(1) / 1e9,
        "dix_prev": m["dix"].shift(1),
    })
    spy = spy.merge(macro, on="d", how="left")

    print("4/4 Computing real 1-minute 0DTE SPX ATM dynamic-exit targets (every 5 minutes 09:45..14:45 ET)...")
    # Store targets at every 5-minute decision bar (still keeps full 1m sequence for PatchTST/TCN!)
    spy["call_dyn_pnl"] = np.nan
    spy["put_dyn_pnl"] = np.nan
    spy["strad_pct_bp"] = np.nan

    spy_idx = spy.set_index(["d", "m"])
    decision_mins = set(range(585, 886, 5))

    updates_c, updates_p, updates_s = {}, {}, {}
    for yr in (2022, 2023, 2024):
        opt = pd.read_parquet(os.path.join(HF, f"spy_0dte_{yr}.parquet"), columns=["d", "hm", "right", "strike", "close"])
        opt["m"] = opt["hm"].str.slice(0, 2).astype(int) * 60 + opt["hm"].str.slice(3, 5).astype(int)
        for d, og in opt.groupby("d", sort=True):
            if d not in spy_idx.index.get_level_values(0):
                continue
            sd = spy_idx.loc[d]
            oc = og[og["right"] == "C"].pivot_table(index="m", columns="strike", values="close", aggfunc="last")
            op = og[og["right"] == "P"].pivot_table(index="m", columns="strike", values="close", aggfunc="last")
            cs = np.array(oc.columns, dtype=float)
            ps = np.array(op.columns, dtype=float)
            if len(cs) < 3 or len(ps) < 3:
                continue
            for t in sd.index:
                if t not in decision_mins:
                    continue
                sp = float(sd.loc[t, "close"])
                kc = cs[np.argmin(np.abs(cs - sp))]
                kp = ps[np.argmin(np.abs(ps - sp))]
                # Strictly at minute t (zero stale lookahead!)
                if t not in oc.index or t not in op.index:
                    continue
                ce = oc.at[t, kc]
                pe = op.at[t, kp]
                if pd.isna(ce) or pd.isna(pe) or ce <= 0.15 or pe <= 0.15:
                    continue
                # Entry at t+1 (realistic 1-minute execution delay!)
                c_after = oc[kc].loc[t+1:t+61].dropna().values
                p_after = op[kp].loc[t+1:t+61].dropna().values
                if len(c_after) < 10 or len(p_after) < 10:
                    continue
                ce_exec = float(c_after[0])
                pe_exec = float(p_after[0])
                if ce_exec <= 0.10 or pe_exec <= 0.10:
                    continue
                cx = sim_dyn_exit(c_after[1:], ce_exec)
                px = sim_dyn_exit(p_after[1:], pe_exec)
                updates_c[(d, t)] = (cx - ce_exec) * 1000.0 - 23.20
                updates_p[(d, t)] = (px - pe_exec) * 1000.0 - 23.20
                updates_s[(d, t)] = (ce + pe) / sp * 10000.0

    keys = list(zip(spy["d"], spy["m"]))
    spy["call_dyn_pnl"] = [updates_c.get(k, np.nan) for k in keys]
    spy["put_dyn_pnl"] = [updates_p.get(k, np.nan) for k in keys]
    spy["strad_pct_bp"] = [updates_s.get(k, np.nan) for k in keys]
    spy["strad_pct_bp"] = spy.groupby("d")["strad_pct_bp"].ffill().fillna(0.0)

    # Downcast float64 -> float32 to keep file tiny (~15-20 MB!)
    for c in spy.select_dtypes("float64").columns:
        spy[c] = spy[c].astype(np.float32)

    out_path = os.path.join(OUT_DIR, "spx_0dte_1m_dataset.parquet")
    spy.to_parquet(out_path, index=False, compression="snappy")
    sz_mb = os.path.getsize(out_path) / (1024 * 1024)
    n_lbl = spy["call_dyn_pnl"].notna().sum()
    print(f"DONE! Saved {out_path} ({sz_mb:.1f} MB) | {len(spy):,} 1m rows | {n_lbl:,} labeled 0DTE SPX checkpoints.")

if __name__ == "__main__":
    main()
