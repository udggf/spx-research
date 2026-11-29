"""
Audit Script 03:
- Question 6: Labels & costs (200 random rows vs raw bars + sweep/score_preds formulas + $1.00 IBKR min/leg)
- Question 10: Fill realism (option volume, price & wing availability across 2018-2023 vs hf_calibrate claims)
- Question 11: Data gaps, missing T=600, half-days, and NaN-exit survivorship bias (mv45 when x45 / x45_w2 is NaN!)
STRICT LOCKED DATA RULE: Never load any row >= 2024-01-01 from any HF derived file. Never open databento DBs.
"""
import pathlib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

CUTOFF_UTC = pd.Timestamp("2024-01-01", tz="UTC")
ML_PATH = r"D:\0dte\two_tier\ml\ml_2018_2023.parquet"
STOCK_PATH = r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet"
FEE_MOD = 0.65
FEE_REAL = 1.00


def load_pre2024_stock():
    pf = pq.ParquetFile(STOCK_PATH)
    t = pf.schema_arrow.field("ts").type
    df = pq.read_table(STOCK_PATH, filters=[("ts", "<", pa.scalar(CUTOFF_UTC, type=t))]).to_pandas()
    assert df["ts"].max() < CUTOFF_UTC
    ny = df["ts"].dt.tz_convert("America/New_York")
    df["d"] = ny.dt.strftime("%Y-%m-%d")
    df["hm"] = ny.dt.hour * 60 + ny.dt.minute
    return df[(df["d"] >= "2018-01-01") & (df["hm"] >= 570) & (df["hm"] < 960)].copy()


def load_0dte_year(y):
    assert 2018 <= y <= 2023
    p = rf"D:\0dte\two_tier\hf_0dte_{y}.parquet"
    pf = pq.ParquetFile(p)
    t = pf.schema_arrow.field("ts").type
    df = pq.read_table(p, filters=[("ts", "<", pa.scalar(CUTOFF_UTC, type=t))]).to_pandas()
    assert df["ts"].max() < CUTOFF_UTC
    ny = df["ts"].dt.tz_convert("America/New_York")
    df["hm"] = ny.dt.hour * 60 + ny.dt.minute
    return df


def main():
    ml = pd.read_parquet(ML_PATH)
    stk = load_pre2024_stock()
    print(f"ml rows={len(ml)}, nights={ml['night'].nunique()}")

    # ------------------------------------------------------------------
    # 1. QUESTION 6: 200 RANDOM ROW RECOMPUTATION OF LABELS & COSTS
    # ------------------------------------------------------------------
    print("\n=== Q6. 200 RANDOM ROWS LABEL & COST RECOMPUTATION ===")
    sample200 = ml.sample(200, random_state=42).copy()
    years_needed = sorted(sample200["night"].str[:4].astype(int).unique())
    stk_idx = stk.groupby("d").apply(lambda g: g.set_index("hm")["close"].to_dict(), include_groups=False).to_dict()

    opt_by_yr = {}
    for y in years_needed:
        odf = load_0dte_year(y)
        odf = odf[odf["d"].isin(set(sample200[sample200["night"].str.startswith(str(y))]["night"]))].copy()
        opt_by_yr[y] = odf.set_index(["d", "hm", "strike", "right"])["close"].to_dict()

    def raw_P(px_dict, d, T, k, rt, back=1):
        for j in range(1, back + 1):
            v = px_dict.get((d, T - j, float(k), rt))
            if v is not None:
                return float(v)
        return np.nan

    diffs = {}
    for _, r in sample200.iterrows():
        d, T, rt = r["night"], int(r["T"]), r["right"]
        y = int(d[:4])
        px = opt_by_yr[y]
        cl = stk_idx[d]
        sp = cl[T - 1]
        k = float(round(sp))
        c_in = raw_P(px, d, T, k, rt, 1)
        cost_calc = (c_in + 0.01) * 100.0 + FEE_MOD
        x45_calc = raw_P(px, d, T + 45, k, rt, 2)
        ror45_calc = ((max(0.0, x45_calc - 0.01) * 100.0 - FEE_MOD) - cost_calc) / cost_calc * 100.0 if pd.notna(x45_calc) else np.nan
        # wing 2
        kw2 = k + 2.0 if rt == "C" else k - 2.0
        in_w2_calc = raw_P(px, d, T, kw2, rt, 3)
        x45_w2_calc = raw_P(px, d, T + 45, kw2, rt, 5)
        # eod
        xe_calc = raw_P(px, d, 950, k, rt, 10)
        stale_calc = 0
        if pd.isna(xe_calc):
            for t in range(939, T - 1, -1):
                v = px.get((d, t, k, rt))
                if v is not None:
                    xe_calc = float(v)
                    stale_calc = 1
                    break

        checks = [
            ("spot", r["spot"], sp),
            ("strike", r["strike"], k),
            ("c_in", r["c_in"], c_in),
            ("cost", r["cost"], cost_calc),
            ("x45", r["x45"], x45_calc),
            ("ror45", r["ror45"], ror45_calc),
            ("in_w2", r["in_w2"], in_w2_calc),
            ("x45_w2", r["x45_w2"], x45_w2_calc),
            ("xe", r["xe"], xe_calc),
            ("stale_e", r["stale_e"], stale_calc),
        ]
        for nm, a, b in checks:
            if pd.isna(a) and pd.isna(b):
                continue
            if pd.isna(a) or pd.isna(b) or abs(float(a) - float(b)) > 1e-4:
                diffs[nm] = diffs.get(nm, 0) + 1

    print("200-row raw bar reconstruction diffs:", diffs if diffs else "ZERO MISMATCHES across all 10 checked fields!")

    # Check spread formula from sweep.py / score_preds.py AND real $1.00 IBKR fee impact across ALL ml rows
    print("\n=== Q6B. SPREAD FORMULA CHECK & $1.00 PER-LEG FEE IMPACT ===")
    # Single option BUY 45m: score_preds uses buy45 = ror45 / 100 * cost
    buy45_mod = ml["ror45"] / 100.0 * ml["cost"]
    # Exact expanded formula:
    buy45_exp = (np.maximum(0.0, ml["x45"] - 0.01) * 100.0 - FEE_MOD) - ((ml["c_in"] + 0.01) * 100.0 + FEE_MOD)
    diff_buy45 = np.nanmax(np.abs(buy45_mod - buy45_exp))
    print(f"Max |buy45 (ror45/100*cost) - explicit formula|: {diff_buy45:.8f}")
    print(f"Commission change for 1-contract BUY round-trip ($1.00 vs $0.65 per side): extra -$0.70/trade (so -$0.70*N on N trades)")

    # $2 credit spread sell2_45 check: score_preds formula vs true economic bounded spread!
    # score_preds.py: cr = c_in - 0.01 - (in_w2 + 0.01) - 1.30/100
    # deb = np.maximum(0, x45 + 0.01 - np.maximum(0, x45_w2 - 0.01)) + 1.30/100
    # pay = (cr - deb) * 100
    w = 2.0
    cr = ml["c_in"] - 0.01 - (ml["in_w2"] + 0.01) - 1.30 / 100.0
    deb_score_preds = np.maximum(0.0, ml["x45"] + 0.01 - np.maximum(0.0, ml["x45_w2"] - 0.01)) + 1.30 / 100.0
    sell2_45 = (cr - deb_score_preds) * 100.0
    print(f"sell2_45 non-null rows: {sell2_45.notna().sum()} / {len(ml)} (missing {sell2_45.isna().mean()*100:.2f}%)")
    print(f"sell2_45 min={sell2_45.min():.2f}, max={sell2_45.max():.2f}, rows < -$200: {(sell2_45 < -200).sum()}, rows > +$200: {(sell2_45 > 200).sum()}")
    # Check cases where cr <= 0 (paying debit on a credit spread!) or x45 < x45_w2 - 0.02 (deb floored at 0 + 0.013!)
    print(f"sell2_45 cases where credit <= 0: {(cr <= 0).sum()} | cases where x45 + 0.01 < x45_w2 - 0.01: {((ml['x45'] + 0.01) < np.maximum(0, ml['x45_w2'] - 0.01)).sum()}")
    print(f"2-leg spread commission difference ($1.00/leg => $4.00 RT vs $2.60 modeled): -$1.40/trade")

    # ------------------------------------------------------------------
    # 2. QUESTION 11: DATA GAPS, T=600, SURVIVORSHIP BIAS ON MISSING EXITS
    # ------------------------------------------------------------------
    print("\n=== Q11. DATA GAPS, T=600 & MISSING EXIT SURVIVORSHIP BIAS ===")
    # Check why T=600 is absent!
    print("Distinct T values in ml:", sorted(ml["T"].unique()))
    # Check missing rates across columns
    for col in ["ror30", "ror45", "ror60", "x45", "in_w1", "in_w2", "in_w3", "x45_w1", "x45_w2", "x45_w3", "xe", "xe_w2"]:
        n_na = ml[col].isna().sum()
        print(f"  {col:8s}: NaN={n_na:6d} ({n_na/len(ml)*100:5.2f}%)")

    # Check mv45 distribution when ror45 IS NaN vs non-NaN, separately by Call and Put!
    print("\nCRITICAL TEST: Spot move mv45 when ror45/x45 is NaN vs valid:")
    for rt in ["C", "P"]:
        sub = ml[ml["right"] == rt].copy()
        sub["miss_x45"] = sub["x45"].isna()
        sub["signed_mv45"] = sub["mv45"] if rt == "C" else -sub["mv45"]
        g = sub.groupby("miss_x45").agg(
            n=("mv45", "size"),
            mean_mv45=("mv45", "mean"),
            med_mv45=("mv45", "median"),
            mean_signed_mv=("signed_mv45", "mean"),
            med_signed_mv=("signed_mv45", "median"),
            mean_c_in=("c_in", "mean"),
            med_c_in=("c_in", "median"),
            pct_favorable=("signed_mv45", lambda s: (s > 0).mean() * 100),
            mean_ror45=("ror45", "mean"),
        )
        print(f"  Right={rt}:")
        print(g.to_string())

    # Same check for wing x45_w2 NaN (when x45 itself IS valid, i.e., what breaks sell2_45!)
    sub_v = ml[ml["x45"].notna()].copy()
    sub_v["miss_w2"] = sub_v["x45_w2"].isna()
    sub_v["signed_mv45"] = np.where(sub_v["right"] == "C", sub_v["mv45"], -sub_v["mv45"])
    print("\nWhen ATM x45 IS valid, what happens when wing x45_w2 is NaN vs valid?")
    gw2 = sub_v.groupby("miss_w2").agg(
        n=("mv45", "size"),
        mean_signed_mv=("signed_mv45", "mean"),
        med_signed_mv=("signed_mv45", "median"),
        mean_ror45=("ror45", "mean"),
        med_ror45=("ror45", "median"),
        mean_x45=("x45", "mean"),
        pct_ror45_lt_neg50=("ror45", lambda s: (s < -50).mean() * 100),
    )
    print(gw2.to_string())

    # Check stale_e==1 on xe and mv_eod
    ml["mv_eod_pct"] = (ml["spot_close"] / ml["spot"] - 1.0) * 100.0
    ml["signed_mv_eod"] = np.where(ml["right"] == "C", ml["mv_eod_pct"], -ml["mv_eod_pct"])
    print("\nstale_e==1 vs stale_e==0 (xe EOD exit check):")
    ge = ml.groupby("stale_e").agg(
        n=("xe", "size"),
        mean_c_in=("c_in", "mean"),
        mean_xe=("xe", "mean"),
        mean_signed_mv_eod=("signed_mv_eod", "mean"),
        mean_buy_eod=("xe", lambda s: (((np.maximum(0, s - 0.01)*100 - 0.65) - ml.loc[s.index, "cost"])).mean()),
    )
    print(ge.to_string())

    # ------------------------------------------------------------------
    # 3. QUESTION 10: FILL REALISM ACROSS YEARS & STRIKES (2018-2023)
    # ------------------------------------------------------------------
    print("\n=== Q10. 2018-2023 OPTION VOLUME, CADENCE, WING LIQUIDITY ===")
    stk_by_d_hm = stk.groupby(["d", "hm"])["close"].first().to_dict()
    for y in range(2018, 2024):
        odf = load_0dte_year(y)
        n_days = odf["d"].nunique()
        ml_y = ml[ml["night"].str.startswith(str(y))]
        # Map ATM strike per bar roughly via nearest round spot at T-1 for sampled 10:00..15:00 minutes
        odf_win = odf[odf["hm"].isin(range(604, 900, 5))].copy()
        odf_win["spot"] = [stk_by_d_hm.get((d, hm), np.nan) for d, hm in zip(odf_win["d"], odf_win["hm"])]
        odf_win = odf_win.dropna(subset=["spot"])
        odf_win["dist"] = (odf_win["strike"] - odf_win["spot"].round()).abs()
        atm = odf_win[odf_win["dist"] == 0]
        w2 = odf_win[odf_win["dist"] == 2]
        print(
            f"  {y}: 0DTE days={n_days} | ML nights={ml_y['night'].nunique()} | "
            f"ATM(dist=0) med_vol={atm['volume'].median():.0f} mean_vol={atm['volume'].mean():.1f} p10_vol={atm['volume'].quantile(0.1):.0f} | "
            f"Wing(dist=2) med_vol={w2['volume'].median():.0f} mean_vol={w2['volume'].mean():.1f} p10_vol={w2['volume'].quantile(0.1):.0f} med_px=${w2['close'].median():.2f}"
        )


if __name__ == "__main__":
    main()
