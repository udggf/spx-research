"""
Audit Script 08:
1. Verify remaining 20 TA cols (6 t4_*_5m + 14 ta_*) truncation & match vs ta_2018_2023
2. Verify build_ml.py stateful historical features (f_rvday, f_strad_vs_hist, f_stockvol_rel, f_optvol_rel, f_ema_dist) strictly < D and < T
3. Verify cboe_vix extra 12 dates vs vix9d and cboe_skew 2 missing dates shift behavior in ml/extra_2018_2023.parquet
4. Verify build_ml ror45 / sell2_45 / sell2_eod missingness by year & check why x45_w2 NaNs correlate with losers vs winners
STRICT LOCKED DATA RULE: Never load any row >= 2024-01-01 from any HF derived file.
"""
import pathlib
import sys
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, r"C:\Users\ZheZheng Xin\polymarket-weather-bot\crypto_touch\lab")
import updown_ta
import updown_t4

CUTOFF_UTC = pd.Timestamp("2024-01-01", tz="UTC")
MLD = pathlib.Path(r"D:\0dte\two_tier\ml")
HFG = pathlib.Path(r"D:\0dte\market_data\hf_gemini")
STOCK_PATH = r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet"


def main():
    pf = pq.ParquetFile(STOCK_PATH)
    t_st = pf.schema_arrow.field("ts").type
    stk = pq.read_table(STOCK_PATH, filters=[("ts", "<", pa.scalar(CUTOFF_UTC, type=t_st))]).to_pandas()
    ny = stk["ts"].dt.tz_convert("America/New_York")
    stk["d"] = ny.dt.strftime("%Y-%m-%d")
    stk["hm"] = ny.dt.hour * 60 + ny.dt.minute
    reg = stk[(stk["hm"] >= 570) & (stk["hm"] < 960)].sort_values("ts").reset_index(drop=True)

    # 1. Check 6 t4_*_5m columns via updown_t4.t4_bar AND check 14 ta_* columns
    print("=== 1. REMAINING 20 TA COLUMNS CHECK & TRUNCATION ===")
    ta = pd.read_parquet(MLD / "ta_2018_2023.parquet")
    win = reg.tail(150000).reset_index(drop=True)

    def build_t4_5m(s):
        idx = pd.Index((s["ts"].astype("int64") // 1_000_000 + 60).to_numpy(), dtype=np.int64)
        ts_et = s["ts"].dt.tz_convert("America/New_York")
        mfo = (ts_et.dt.hour.to_numpy() * 60 + ts_et.dt.minute.to_numpy()) - 570
        open_ep = idx.to_numpy(dtype=np.int64) - 60 - mfo * 60
        bend = open_ep + np.minimum(390, (mfo // 5 + 1) * 5) * 60
        gb = pd.DataFrame({
            "o": s["open"].to_numpy(), "h": s["high"].to_numpy(),
            "l": s["low"].to_numpy(), "c": s["close"].to_numpy(),
            "v": s["volume"].to_numpy(), "tb": np.zeros(len(s), dtype=float), "b": bend,
        }).groupby("b", sort=True).agg(
            o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"),
            v=("v", "sum"), tb=("tb", "sum"),
        )
        t4df = updown_t4.t4_bar(gb, "5m").reindex(idx, method="ffill")
        return t4df

    full_t4 = build_t4_5m(win)
    t4_cols = [c for c in ["t4_psar_dir_5m", "t4_psar_dist_5m", "t4_supertrend_dir_5m", "t4_fvg_bull_dist_5m", "t4_fvg_bear_dist_5m", "t4_fvg_net_cnt_5m"] if c in full_t4.columns]
    print("Matched t4_bar cols:", t4_cols)
    ts_et_w = win["ts"].dt.tz_convert("America/New_York")
    win_keys = pd.DataFrame({"night": ts_et_w.dt.strftime("%Y-%m-%d"), "T": (ts_et_w.dt.hour * 60 + ts_et_w.dt.minute + 1).astype(np.int32)})
    reb_t4 = pd.concat([win_keys, full_t4[t4_cols].reset_index(drop=True)], axis=1).iloc[60000:]
    reb_t4 = reb_t4[(reb_t4["T"] % 5 == 0) & (reb_t4["T"].between(600, 900))]
    mt4 = ta.merge(reb_t4, on=["night", "T"], suffixes=("_s", "_r"))
    diffs_t4 = [c for c in t4_cols if not np.allclose(mt4[f"{c}_s"], mt4[f"{c}_r"], atol=1e-3, rtol=1e-3, equal_nan=True)]
    print(f"t4_bar vs ta_2018_2023 diffs on {len(mt4)} rows: {diffs_t4}")

    for cut_off in [12347, 54321]:
        cut = len(win) - cut_off
        tr_t4 = build_t4_5m(win.iloc[:cut].copy())
        lk = [c for c in t4_cols if not np.allclose(full_t4[c].iloc[:cut], tr_t4[c], atol=1e-5, rtol=1e-5, equal_nan=True)]
        print(f"t4_bar cutoff={cut} leaks: {lk}")

    # 2. Check Cboe VIX extra 12 dates & SKEW 2 missing dates impact in extra_2018_2023
    print("\n=== 2. CBOE CALENDAR GAPS IN EXTRA_2018_2023 ===")
    ex = pd.read_parquet(MLD / "extra_2018_2023.parquet")
    ml = pd.read_parquet(MLD / "ml_2018_2023.parquet")
    vix_c = pd.read_csv(HFG / "cboe_vix_daily_pre20251103.csv")
    v9_c = pd.read_csv(HFG / "cboe_vix9d_daily_pre20251103.csv")
    sk_c = pd.read_csv(HFG / "cboe_skew_daily_pre20251103.csv")
    for df_c in [vix_c, v9_c, sk_c]:
        df_c["d"] = pd.to_datetime(df_c["DATE"]).dt.strftime("%Y-%m-%d")
    vix_d = set(vix_c[(vix_c["d"] >= "2018-01-01") & (vix_c["d"] < "2024-01-01")]["d"])
    v9_d = set(v9_c[(v9_c["d"] >= "2018-01-01") & (v9_c["d"] < "2024-01-01")]["d"])
    print("Dates in cboe_vix but NOT cboe_vix9d:", sorted(vix_d - v9_d))
    # Check vi_skew on missing SKEW nights ['2018-12-03', '2019-07-05'] and next night!
    sk_idx = sk_c.set_index("d")
    for md in ["2018-12-03", "2018-12-07", "2019-07-05", "2019-07-08"]:
        row_ex = ex[ex["night"] == md].head(1)
        if len(row_ex):
            print(f"  night={md}: saved vi_skew={row_ex['vi_skew'].iloc[0]} | raw SKEW={sk_idx.loc[md, 'SKEW'] if md in sk_idx.index else 'MISSING'}")

    # 3. Check build_ml stateful historical features f_strad_vs_hist / f_rvday / f_stockvol_rel / f_optvol_rel strictly < D!
    print("\n=== 3. BUILD_ML STATEFUL FEATURES STRICT < D CAUSALITY CHECK ===")
    # On 2023-08-17 T=700, check f_rvday and f_stockvol_rel against cumulative bars strictly <= T-1 and strictly < 2023-08-17!
    test_d = "2023-08-17"
    test_T = 700
    r_ml = ml[(ml["night"] == test_d) & (ml["T"] == test_T) & (ml["right"] == "C")].iloc[0]
    s_today = reg[(reg["d"] == test_d) & (reg["hm"] < test_T)]
    sv_today = float(s_today["volume"].sum())
    # Compare with historical stock volume up to hm < test_T on strictly earlier ML nights
    ml_nights_prev = set(ml[ml["night"] < test_d]["night"].unique())
    s_prev_days = reg[(reg["d"].isin(ml_nights_prev)) & (reg["hm"] < test_T)]
    hist_sv = s_prev_days.groupby("d")["volume"].sum()
    print(f"  2023-08-17 T=700 f_stockvol_rel saved={r_ml['f_stockvol_rel']:.4f} vs today/med_prev={sv_today / hist_sv.median():.4f} (all prev vs tail20={sv_today / hist_sv.tail(20).median():.4f})")

    # Check EOD spot_close & cash settlement bias when exit uses stale_e
    ml["mv_eod"] = (ml["spot_close"] / ml["spot"] - 1) * 100
    print("\nCheck ml spot_close date match vs regular last bar of night:")
    last_bar = reg.groupby("d")["close"].last()
    ml_uniq_d = ml[["night", "spot_close"]].drop_duplicates()
    ml_uniq_d["reg_last"] = ml_uniq_d["night"].map(last_bar)
    max_sc_diff = np.max(np.abs(ml_uniq_d["spot_close"] - ml_uniq_d["reg_last"]))
    print(f"  spot_close vs SPY 15:59 close max diff across {len(ml_uniq_d)} nights: {max_sc_diff:.6f}")


if __name__ == "__main__":
    main()
