"""
Audit Script 10: Quick clean verification of remaining details:
1. Exact reconstruction of build_ml.py stateful features (f_stockvol_rel, f_optvol_rel, f_strad_vs_hist, f_rvday) strictly < T & < D
2. Check how many trades in #2 headline rule (sideEOD | base_extra | m2 | roll3 | BUY | q=0.02) have stale_e==1 or xe <= 0.02 mismatches
3. Check sweep.py / score_preds.py BUY vs SELL debit/credit bugs on scored_batch1_trades (SELL2/SELL3 max-loss breaches in real trades)
4. Verify sweep2.py / sweep3.py / sweep4.py test/cal overlap checks across ALL folds 0..4
STRICT LOCKED DATA RULE: Never load any row >= 2024-01-01 from any HF derived file.
"""
import json
import math
import pathlib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

CUTOFF_UTC = pd.Timestamp("2024-01-01", tz="UTC")
MLD = pathlib.Path(r"D:\0dte\two_tier\ml")
STOCK_PATH = r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet"


def main():
    ml = pd.read_parquet(MLD / "ml_2018_2023.parquet")
    pf = pq.ParquetFile(STOCK_PATH)
    t_st = pf.schema_arrow.field("ts").type
    stk = pq.read_table(STOCK_PATH, filters=[("ts", "<", pa.scalar(CUTOFF_UTC, type=t_st))]).to_pandas()
    stk["et"] = stk.ts.dt.tz_convert("America/New_York")
    stk = stk[(stk.et >= "2018-01-01") & (stk.et < "2024-01-01")]
    stk["d"] = stk.et.dt.strftime("%Y-%m-%d")
    stk["m"] = stk.et.dt.hour * 60 + stk.et.dt.minute
    stk = stk[(stk.m >= 570) & (stk.m < 960)]
    stock = {d: g.set_index("m") for d, g in stk.groupby("d")}

    # 1. Recompute f_stockvol_rel, f_strad_vs_hist, f_rvday for 10 sample rows of ml (year 2023) strictly < D & < T
    print("=== 1. BUILD_ML STATEFUL FEATURES EXACT CAUSAL MATCH (2023) ===")
    ml_nights = sorted(ml["night"].unique())
    test_rows = ml[(ml["night"] >= "2023-06-01") & (ml["right"] == "C")].sample(10, random_state=7)
    diffs = {}
    for _, r in test_rows.iterrows():
        d, T = r["night"], int(r["T"])
        idx_d = ml_nights.index(d)
        prev10_ml_nights = [n for n in ml_nights[max(0, idx_d - 10):idx_d]]
        # Note: build_ml computes absmove / volhist over processed nights (even if T missing on some night, look back last 10 processed nights in ml)
        # Recompute sv30 strictly m in [T-30..T-1]
        sv_today = sum(float(stock[d].volume.get(T - j, 0.0)) for j in range(1, 31))
        sv_hist = [sum(float(stock[pn].volume.get(T - j, 0.0)) for j in range(1, 31)) for pn in prev10_ml_nights if all((T - j) in stock[pn].index for j in range(1, 32))]
        f_sv_hand = sv_today / np.mean(sv_hist)
        # f_rvday strictly m < T
        allc = [float(stock[d].close.loc[m]) for m in sorted(stock[d].index) if m < T]
        rvday_hand = float(np.diff(np.log(allc)).std()) * math.sqrt(252 * 390)
        # f_strad_vs_hist
        absm_hist = [abs(float(stock[pn].close.loc[T + 44]) / float(stock[pn].close.loc[T - 1]) - 1) * 100
                     for pn in prev10_ml_nights if ((T + 44) in stock[pn].index and (T - 1) in stock[pn].index)]
        f_sh_hand = r["f_strad_pct"] / np.mean(absm_hist)
        diffs["f_stockvol_rel"] = max(diffs.get("f_stockvol_rel", 0.0), abs(f_sv_hand - r["f_stockvol_rel"]))
        diffs["f_rvday"] = max(diffs.get("f_rvday", 0.0), abs(rvday_hand - r["f_rvday"]))
        diffs["f_strad_vs_hist"] = max(diffs.get("f_strad_vs_hist", 0.0), abs(f_sh_hand - r["f_strad_vs_hist"]))
    print("Max causal diffs on 10 random 2023 rows:", {k: round(v, 6) for k, v in diffs.items()})

    # 2. Check #2 rule overall: sideEOD | base_extra | m2 | roll3 | BUY | q=0.02
    print("\n=== 2. #2 OVERALL RULE (sideEOD | base_extra | m2 | roll3 | BUY | q=0.02) STALE_E CHECK ===")
    preds_dir = MLD / "server_out" / "preds"
    ok_e = (ml["T"] <= 870) & ml["xe"].notna()
    ml["ror_eod"] = np.where(ok_e, np.where(ml["xe"] <= 0.02, -100.0, ((ml["xe"] - 0.01) * 100 - 0.65 - ml["cost"]) / ml["cost"] * 100), np.nan)
    ml["buy_eod"] = ml["ror_eod"] / 100.0 * ml["cost"]
    sg = np.where(ml["right"] == "C", 1.0, -1.0)
    ml["intr_eod"] = np.maximum(0.0, (ml["spot_close"] - ml["strike"]) * sg)
    ml["true_eod_intr"] = ml["intr_eod"] * 100.0 - 0.65 - ml["cost"]

    p_eod = []
    for f in range(5):
        m = json.loads((preds_dir / f"sideEOD__base_extra__m2__roll3__{f}.json").read_text())
        p = pd.read_parquet(preds_dir / f"sideEOD__base_extra__m2__roll3__{f}.parquet")
        p_eod.append(p[p["score"] >= m["cal_q"]["0.98"]].assign(fold=f))
    pe = pd.concat(p_eod).merge(ml[["night", "T", "right", "stale_e", "xe", "buy_eod", "true_eod_intr"]], on=["night", "T", "right"], how="left")
    tr_e = pe[pe["buy_eod"].notna()].sort_values(["night", "T", "score"], ascending=[True, True, False]).groupby("night", as_index=False).first()
    print(f"n={len(tr_e)}, mean buy_eod=${tr_e['buy_eod'].mean():.2f}, stale_e==1 count={(tr_e['stale_e']==1).sum()} | mean true EOD intrinsic=${tr_e['true_eod_intr'].mean():.2f}")

    # 3. Check negative debit bugs in sweep.py (deb < 0 when x45 + 0.01 < max(0, x45_w - 0.01))
    print("\n=== 3. NEGATIVE DEBIT BUG IN SWEEP.PY LINE 35 ===")
    for h in (45, 60):
        for w in (2, 3):
            deb = (ml[f"x{h}"] + 0.01) - (ml[f"x{h}_w{w}"] - 0.01).clip(lower=0)
            neg = (deb < 0).sum()
            if neg:
                ex_r = ml[deb < 0].iloc[0]
                print(f"  sell{w}_{h}: deb < 0 count={neg}, min deb=${deb.min():.2f} (e.g. {ex_r['night']} T={ex_r['T']} {ex_r['right']}{int(ex_r['strike'])} x{h}={ex_r[f'x{h}']:.2f}, x{h}_w{w}={ex_r[f'x{h}_w{w}']:.2f})")

    # 4. Check fly45 targets & scored_batch1 BUG in FLY2 / FLY3!!
    print("\n=== 4. CHECK FLY45 / FLY2 / FLY3 FORMULAS IN SWEEP.PY / SCORE_PREDS.PY ===")
    sb = pd.read_csv(MLD / "scored_batch1.csv")
    print("Any BUYSTRAD / FLY2 / FLY3 summary:", sb[sb["kind"] == "fly45"].groupby("rule")[["mean", "t", "max_dd"]].mean().round(2).to_string())


if __name__ == "__main__":
    main()
