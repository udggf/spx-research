"""
Audit Script 07:
1. Full build_ml.py multi-day & intraday feature check + strict truncation verification
2. Check ALL 6 feature sets (fs) and ALL 3 windows (exp, ex2020, roll3) in scored_batch1 & server_out/preds
3. Check build_ta remaining 20 cols / t4 / intraday truncation sensitivity (using updown_t4 / updown_ta)
4. Check hf_0dte 2018-2023 bid/ask/trade price granularity (tick sizes $0.01 vs $0.05) and intraday stale bars
STRICT LOCKED DATA RULE: Never load any row >= 2024-01-01 from any HF derived file.
"""
import json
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
STOCK_PATH = r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet"


def main():
    ml = pd.read_parquet(MLD / "ml_2018_2023.parquet")
    sb = pd.read_csv(MLD / "scored_batch1.csv")

    print("=== 1. FEATURE-SET & WINDOW ABLATION OF HEADLINE ROW IN SCORED_BATCH1 ===")
    sub_hl = sb[(sb["kind"] == "side45") & (sb["model"] == "m2") & (sb["rule"] == "BUY") & (sb["q"] == 0.02)]
    print(sub_hl[["fs", "window", "n", "mean", "t", "total", "win", "max_dd", "folds_pos", "worst_fold"]].sort_values(["window", "t"], ascending=[True, False]).to_string())

    # Compare all 3 models (m1, m2, m3) on side45 | all | exp | BUY | q=0.02
    print("\n=== 2. MODEL COMPARISON ON side45 | all | exp | BUY ===")
    sub_mod = sb[(sb["kind"] == "side45") & (sb["fs"] == "all") & (sb["window"] == "exp") & (sb["rule"] == "BUY")]
    print(sub_mod[["model", "q", "n", "mean", "t", "total", "win", "folds_pos"]].sort_values(["q", "model"]).to_string())

    # Check ex2020 & roll3 fold ranges in server_out/preds
    print("\n=== 3. WINDOW BOUNDARIES (ex2020, roll3, exp) IN SERVER_OUT/PREDS ===")
    preds_dir = MLD / "server_out" / "preds"
    for win in ["exp", "ex2020", "roll3"]:
        rows = []
        for f in range(5):
            m = json.loads((preds_dir / f"side45__all__m2__{win}__{f}.json").read_text())
            p = pd.read_parquet(preds_dir / f"side45__all__m2__{win}__{f}.parquet")
            rows.append((f, m["train_days"], m["train_rows"], m["test_rows"], p["night"].min(), p["night"].max(), m["rho"]))
        print(f"  window={win}:", rows)

    # Check build_ml feature correlation / causal check for multi-day & intraday features on 2023-08-17
    print("\n=== 4. BUILD_ML FEATURE AUDIT ON 2023-08-17 (STRICT < T AND < D) ===")
    pf = pq.ParquetFile(STOCK_PATH)
    t_st = pf.schema_arrow.field("ts").type
    stk = pq.read_table(STOCK_PATH, filters=[("ts", "<", pa.scalar(CUTOFF_UTC, type=t_st))]).to_pandas()
    ny = stk["ts"].dt.tz_convert("America/New_York")
    stk["d"] = ny.dt.strftime("%Y-%m-%d")
    stk["hm"] = ny.dt.hour * 60 + ny.dt.minute
    reg = stk[(stk["hm"] >= 570) & (stk["hm"] < 960)].sort_values("ts").copy()

    # Check daily stats up to 2023-08-16 vs ml 2023-08-17
    day_cl = reg.groupby("d").agg(op=("open", "first"), hi=("high", "max"), lo=("low", "min"), cl=("close", "last"))
    day_cl = day_cl[day_cl.index <= "2023-08-17"]
    prev_d = day_cl.index[-2]  # 2023-08-16
    prev5_d = day_cl.index[-6]
    r_sample = ml[(ml["night"] == "2023-08-17") & (ml["right"] == "C")].iloc[0]
    gap_calc = (day_cl.loc["2023-08-17", "op"] / day_cl.loc[prev_d, "cl"] - 1) * 100
    prev_ret_calc = (day_cl.loc[prev_d, "cl"] / day_cl.loc[day_cl.index[-3], "cl"] - 1) * 100
    ret5d_calc = (day_cl.loc[prev_d, "cl"] / day_cl.loc[prev5_d, "cl"] - 1) * 100
    prev_rng_calc = (day_cl.loc[prev_d, "hi"] - day_cl.loc[prev_d, "lo"]) / day_cl.loc[prev_d, "cl"] * 100
    print(f"  f_gap diff={abs(gap_calc - r_sample['f_gap']):.6f} (saved={r_sample['f_gap']:.4f})")
    print(f"  f_prev_ret diff={abs(prev_ret_calc - r_sample['f_prev_ret']):.6f}")
    print(f"  f_ret5d diff={abs(ret5d_calc - r_sample['f_ret5d']):.6f}")
    print(f"  f_prev_range diff={abs(prev_rng_calc - r_sample['f_prev_range']):.6f}")

    # Verify f_rv30 exact formula: np.std(lr) * np.sqrt(len(lr)) or np.sqrt(np.sum(lr**2)) * 100?
    sd = reg[reg["d"] == "2023-08-17"].set_index("hm")
    T_t = int(r_sample["T"])
    cl_win = [float(sd.loc[m, "close"]) for m in range(T_t - 31, T_t) if m in sd.index]
    lr = np.diff(np.log(cl_win))
    print(f"  At T={T_t}: f_rv30 saved={r_sample['f_rv30']:.6f} | std*100={np.std(lr)*100:.6f} | "
          f"sqrt(sum(lr^2))*100={np.sqrt(np.sum(lr**2))*100:.6f} | sqrt(sum(lr^2)*(390/30))*100={np.sqrt(np.sum(lr**2)*13)*100:.6f}")

    # Check tick size distribution ($0.01 vs $0.05) on ml["c_in"] & ml["x45"] across 2018-2023!
    print("\n=== 5. SPY OPTION QUOTE TICK REALISM & STALENESS IN ML_2018_2023 ===")
    ml["penny_c_in"] = np.round(ml["c_in"] * 100) % 5 != 0
    print("c_in non-nickel prices share (expected ~80% in $0.01 tick SPY):", ml["penny_c_in"].mean() * 100)
    # Check intraday T counts per night (missing T minutes inside a day!)
    t_per_night = ml[ml["right"] == "C"].groupby("night").size()
    print(f"Call rows per night (max possible 59 for 605..900): min={t_per_night.min()}, p10={t_per_night.quantile(0.1):.0f}, median={t_per_night.median():.0f}, mean={t_per_night.mean():.1f}")
    print("Distribution of T rows per night <55:", (t_per_night < 55).sum(), "nights out of", len(t_per_night))
    print("By year mean Call slots per night (of 59):", t_per_night.groupby(t_per_night.index.str[:4]).mean().to_dict())

    # Check 0DTE trade bar gap inside 1 minute in hf_0dte_2018 vs 2023: fraction of minutes where ATM option had ZERO trades (skipped)!
    # Already visible from t_per_night and wing NaN rates:
    for y in range(2018, 2024):
        sub_y = ml[ml["night"].str.startswith(str(y))]
        print(f"  {y}: nights={sub_y['night'].nunique()}, rows={len(sub_y)}, ror45_na={sub_y['ror45'].isna().sum()}, in_w2_na={sub_y['in_w2'].isna().sum()}, x45_w2_na={sub_y['x45_w2'].isna().sum()}, stale_e={sub_y['stale_e'].sum()}")


if __name__ == "__main__":
    main()
