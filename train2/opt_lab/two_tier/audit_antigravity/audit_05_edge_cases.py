"""
Audit Script 05: Edge cases noticed during audit_01..audit_04
1. Inspect the exact reason for stale_e differences on 200 random rows & distribution of ALL 10,671 stale_e==1 lag minutes
2. Inspect the impossible sell2_45 < -$200 rows (max spread loss exceeded!)
3. Check why T=600 is excluded from ml_2018_2023
4. Check Option trade-bar staleness / missing minutes & EOD cash settlement error vs spot_close
5. Check whether any scored_preview / preds4 / ev / gx models exist and how batch3 broker_fees compares
STRICT LOCKED DATA RULE: Never load any row >= 2024-01-01 from any HF derived file.
"""
import pathlib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

CUTOFF_UTC = pd.Timestamp("2024-01-01", tz="UTC")
MLD = pathlib.Path(r"D:\0dte\two_tier\ml")
STOCK_PATH = r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet"


def load_0dte_year(y):
    p = rf"D:\0dte\two_tier\hf_0dte_{y}.parquet"
    pf = pq.ParquetFile(p)
    t = pf.schema_arrow.field("ts").type
    df = pq.read_table(p, filters=[("ts", "<", pa.scalar(CUTOFF_UTC, type=t))]).to_pandas()
    ny = df["ts"].dt.tz_convert("America/New_York")
    df["hm"] = ny.dt.hour * 60 + ny.dt.minute
    return df


def main():
    ml = pd.read_parquet(MLD / "ml_2018_2023.parquet")
    assert ml["night"].max() < "2024-01-01"

    # 1. Inspect the 200-sample stale_e mismatch rows from audit_03
    sample200 = ml.sample(200, random_state=42).copy()
    yr_opts = {}
    for y in sorted(sample200["night"].str[:4].astype(int).unique()):
        sub_n = set(sample200[sample200["night"].str.startswith(str(y))]["night"])
        odf = load_0dte_year(y)
        odf = odf[odf["d"].isin(sub_n)].copy()
        yr_opts[y] = odf.set_index(["d", "hm", "strike", "right"])["close"].to_dict()

    print("=== 1. INSPECT STALE_E MISMATCHES ===")
    n_diff = 0
    for _, r in sample200.iterrows():
        d, T, k, rt = r["night"], int(r["T"]), float(r["strike"]), r["right"]
        px = yr_opts[int(d[:4])]
        found_940_949 = [(hm, px.get((d, hm, k, rt))) for hm in range(949, 939, -1) if px.get((d, hm, k, rt)) is not None]
        # Note: audit_03 matched stale_calc=0 when found_940_949 was non-empty! Check when ml["stale_e"]==1!
        calc_stale = 0 if len(found_940_949) > 0 else 1
        if calc_stale != r["stale_e"]:
            n_diff += 1
            if n_diff <= 10:
                print(f"  {d} T={T} {rt}{int(k)}: saved stale_e={r['stale_e']}, xe={r['xe']}, xe_w1={r['xe_w1']}, xe_w2={r['xe_w2']}, xe_w3={r['xe_w3']} | "
                      f"ATM bars in [940..949]={found_940_949[:2]}")
    print(f"Total stale_e diff count in 200: {n_diff} (Notice: stale_e tracks ANY leg—ATM or wings w1/w2/w3—hitting fallback!)")

    # 2. Check ALL years: distribution of stale_e==1 fallback delay across 2018-2023 (using 2018 & 2023)
    print("\n=== 2. STALE_E==1 FALLBACK LAG MINUTES & INTRINSIC SETTLEMENT VS XE (2018 & 2022) ===")
    for y in [2018, 2022]:
        odf = load_0dte_year(y)
        px = odf.set_index(["d", "hm", "strike", "right"])["close"].to_dict()
        sub = ml[(ml["night"].str.startswith(str(y))) & (ml["stale_e"] == 1)].copy()
        atm_stale_lags = []
        intrinsic_vals = []
        xe_vals = []
        for _, r in sub.iterrows():
            d, T, k, rt = r["night"], int(r["T"]), float(r["strike"]), r["right"]
            if any(px.get((d, hm, k, rt)) is not None for hm in range(949, 939, -1)):
                continue  # ATM wasn't stale, only a wing was
            for hm in range(939, T - 2, -1):
                v = px.get((d, hm, k, rt))
                if v is not None:
                    atm_stale_lags.append(949 - hm)
                    intr = max(0.0, r["spot_close"] - k) if rt == "C" else max(0.0, k - r["spot_close"])
                    intrinsic_vals.append(intr)
                    xe_vals.append(r["xe"])
                    break
        s_lags = pd.Series(atm_stale_lags)
        print(f"  {y}: ATM fallback rows={len(s_lags)} | lag from 15:49 (min): median={s_lags.median():.0f}, p75={s_lags.quantile(0.75):.0f}, p90={s_lags.quantile(0.9):.0f}, max={s_lags.max():.0f} | "
              f"mean xe=${np.mean(xe_vals):.3f} vs mean EOD intrinsic=${np.mean(intrinsic_vals):.3f}")

    # 3. Inspect sell2_45 < -$200 impossible spread loss rows!
    print("\n=== 3. CREDIT SPREAD LOSSES EXCEEDING MAX SPREAD WIDTH ($200) ===")
    for w in [1, 2, 3]:
        cr = ml["c_in"] - 0.01 - (ml[f"in_w{w}"] + 0.01) - 1.30 / 100.0
        deb45 = np.maximum(0.0, ml["x45"] + 0.01 - np.maximum(0.0, ml[f"x45_w{w}"] - 0.01)) + 1.30 / 100.0
        sell_w_45 = (cr - deb45) * 100.0
        bad = ml[sell_w_45 < -(w * 100.0)]
        debeod = np.maximum(0.0, ml["xe"] + 0.01 - np.maximum(0.0, ml[f"xe_w{w}"] - 0.01)) + 1.30 / 100.0
        sell_w_eod = (cr - debeod) * 100.0
        bad_eod = ml[sell_w_eod < -(w * 100.0)]
        print(f"  w=${w}: sell{w}_45 < -${w*100}: {len(bad)} rows (min=${sell_w_45.min():.2f}) | "
              f"sell{w}_eod < -${w*100}: {len(bad_eod)} rows (min=${sell_w_eod.min():.2f})")
        if len(bad) > 0:
            ex_row = bad.iloc[0]
            print(f"    sample 45m breach: {ex_row['night']} T={ex_row['T']} {ex_row['right']}{int(ex_row['strike'])} "
                  f"c_in={ex_row['c_in']:.2f} in_w{w}={ex_row[f'in_w{w}']:.2f} x45={ex_row['x45']:.2f} x45_w{w}={ex_row[f'x45_w{w}']:.2f} pay=${sell_w_45.loc[bad.index[0]]:.2f}")
        if len(bad_eod) > 0:
            ex_row = bad_eod.iloc[0]
            print(f"    sample EOD breach: {ex_row['night']} T={ex_row['T']} {ex_row['right']}{int(ex_row['strike'])} "
                  f"c_in={ex_row['c_in']:.2f} in_w{w}={ex_row[f'in_w{w}']:.2f} xe={ex_row['xe']:.2f} xe_w{w}={ex_row[f'xe_w{w}']:.2f} pay=${sell_w_eod.loc[bad_eod.index[0]]:.2f}")

    # 4. Why is T=600 completely missing in ml_2018_2023?
    print("\n=== 4. WHY T=600 IS ABSENT IN ML_2018_2023 ===")
    pf = pq.ParquetFile(STOCK_PATH)
    t_st = pf.schema_arrow.field("ts").type
    stk = pq.read_table(STOCK_PATH, filters=[("ts", "<", pa.scalar(CUTOFF_UTC, type=t_st))]).to_pandas()
    ny = stk["ts"].dt.tz_convert("America/New_York")
    stk["d"] = ny.dt.strftime("%Y-%m-%d")
    stk["hm"] = ny.dt.hour * 60 + ny.dt.minute
    stk_23 = stk[(stk["d"] == "2023-08-17") & (stk["hm"] >= 570) & (stk["hm"] < 960)]
    hms = sorted(stk_23["hm"].unique())
    print(f"On 2023-08-17 stock regular hm count={len(hms)}, T=600 -> range(570..599) present={sum(m in hms for m in range(570,600))}, (T-31=569 present={569 in hms}!)")

    # 5. Inspect scored_preview & preview_out vs server_out
    prev_csv = MLD / "scored_preview.csv"
    if prev_csv.exists():
        sp_df = pd.read_csv(prev_csv)
        print(f"\nscored_preview.csv rows={len(sp_df)}, max_t={sp_df['t'].max():.2f}, rules t>=2: {(sp_df['t']>=2).sum()}")


if __name__ == "__main__":
    main()
