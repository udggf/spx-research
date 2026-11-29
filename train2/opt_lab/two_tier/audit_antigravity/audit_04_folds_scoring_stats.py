"""
Audit Script 04:
- Question 7: Fold, calibration, clipping, feature-set & seed-averaging audit of sweep/sweep2/sweep3/sweep4
- Question 8: Exact headline reproduction from server_out/preds + score_preds.py audit + IBKR $1.00/leg fee impact
- Question 9: Statistics (clustering, leave-out top-2/5, fold shares, Call/Put split, 3,418-variant multiple testing)
STRICT LOCKED DATA RULE: Never load any row >= 2024-01-01 from any HF derived file.
"""
import json
import pathlib
import tarfile
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from math import erfc, sqrt

MLD = pathlib.Path(r"D:\0dte\two_tier\ml")
PREDS_DIR = MLD / "server_out" / "preds"


def main():
    ml = pd.read_parquet(MLD / "ml_2018_2023.parquet")
    assert ml["night"].max() < "2024-01-01"
    ex = pd.read_parquet(MLD / "extra_2018_2023.parquet", columns=["night", "T", "vi_1d_open_gap"])

    # ------------------------------------------------------------------
    # 1. INSPECT SAVED PREDICTIONS METADATA & FOLD BOUNDARIES (Q7)
    # ------------------------------------------------------------------
    print("=== Q7. SERVER_OUT/PREDS & SWEEP AUDIT ===")
    json_files = sorted(PREDS_DIR.glob("*.json"))
    pq_files = sorted(PREDS_DIR.glob("*.parquet"))
    print(f"server_out/preds count: {len(json_files)} json, {len(pq_files)} parquet")

    metas = [json.loads(jf.read_text()) for jf in json_files]
    meta_df = pd.DataFrame(metas)
    print("Kinds in preds:", meta_df["kind"].value_counts().to_dict())
    print("Feature sets (fs) in preds:", meta_df["fs"].value_counts().to_dict())
    print("Models in preds:", meta_df["model"].value_counts().to_dict())
    print("Windows in preds:", meta_df["window"].value_counts().to_dict())
    print("Folds in preds:", meta_df["fold"].value_counts().to_dict())

    # Check train_rows of side45__all vs ml_2018_2023 rows before fold test starts!
    # Also inspect preds34_snapshot.tgz and preview_out
    for tgz_name in ["preds34_snapshot.tgz", "preview_snapshot.tgz", "preds_snapshot.tgz"]:
        p = MLD / tgz_name
        if p.exists():
            with tarfile.open(p, "r:gz") as tf:
                names = tf.getnames()
                js = [n for n in names if n.endswith(".json")]
                print(f"{tgz_name}: total entries={len(names)}, jsons={len(js)}, sample={js[:4]}")

    # Check server_out/sweep2.log if present
    s2log = MLD / "server_out" / "sweep2.log"
    if s2log.exists():
        lines = s2log.read_text(errors="replace").splitlines()
        print("sweep2.log lines:", len(lines), "first 5:", lines[:5])

    # Fold boundaries in ml_2018_2023 & side45__all__m2__exp__{0..4}
    # Expected half-year fold starts from sweep.py
    fold_bounds = [
        ("2021-07-01", "2021-12-31"),
        ("2022-01-01", "2022-06-30"),
        ("2022-07-01", "2022-12-31"),
        ("2023-01-01", "2023-06-30"),
        ("2023-07-01", "2023-12-31"),
    ]
    print("\nFold boundary check for side45__all__m2__exp:")
    for fidx in range(5):
        jf = PREDS_DIR / f"side45__all__m2__exp__{fidx}.json"
        pf = PREDS_DIR / f"side45__all__m2__exp__{fidx}.parquet"
        m = json.loads(jf.read_text())
        p = pd.read_parquet(pf)
        ts_start, ts_end = fold_bounds[fidx]
        tr_ml = ml[(ml["night"] < ts_start) & ml["ror45"].notna()]
        te_ml = ml[(ml["night"] >= ts_start) & (ml["night"] <= ts_end) & ml["ror45"].notna()]
        # Check calibration 80/20 split inside tr_ml
        tr_days = sorted(tr_ml["night"].unique())
        cut_day = tr_days[int(len(tr_days) * 0.8)]
        print(
            f"  fold{fidx}: te=[{p['night'].min()}..{p['night'].max()}] | "
            f"json train_rows={m['train_rows']} (ml non-NaN < {ts_start}: {len(tr_ml)}) | "
            f"json train_days={m['train_days']} (cal cut={cut_day}) | "
            f"json test_rows={m['test_rows']} (actual pq={len(p)}, ml non-NaN={len(te_ml)}) | "
            f"rho={m['rho']:.4f} | cal_q[0.98]={m['cal_q']['0.98']:.4f}"
        )
        assert p["night"].min() >= ts_start and p["night"].max() <= ts_end

    # Check clip [-100, 150] distortion on targets in sweep/sweep3
    w = 2
    cr = ml["c_in"] - 0.01 - (ml[f"in_w{w}"] + 0.01) - 1.30 / 100.0
    deb45 = np.maximum(0.0, ml["x45"] + 0.01 - np.maximum(0.0, ml[f"x45_w{w}"] - 0.01)) + 1.30 / 100.0
    debeod = np.maximum(0.0, ml["xe"] + 0.01 - np.maximum(0.0, ml[f"xe_w{w}"] - 0.01)) + 1.30 / 100.0
    sell2_45 = (cr - deb45) * 100.0
    sell2_eod = (cr - debeod) * 100.0
    buy45 = ml["ror45"] / 100.0 * ml["cost"]
    print("\nTarget clipping [-100, 150] impact on ml_2018_2023:")
    for nm, s in [("ror45 (%)", ml["ror45"]), ("buy45 ($)", buy45), ("sell2_45 ($)", sell2_45), ("sell2_eod ($)", sell2_eod)]:
        sd = s.dropna()
        print(f"  {nm:13s}: min={sd.min():7.1f} max={sd.max():7.1f} | <-100: {(sd<-100).sum():6d} ({(sd<-100).mean()*100:5.2f}%) | >150: {(sd>150).sum():6d} ({(sd>150).mean()*100:5.2f}%)")

    # ------------------------------------------------------------------
    # 2. QUESTION 8: EXACT REPRODUCTION OF HEADLINE ROW + FIRST() ORDERING CHECK
    # ------------------------------------------------------------------
    print("\n=== Q8. REPRODUCTION OF HEADLINE ROW (side45 | all | m2 | exp | BUY | q=0.02) ===")
    ml["buy45"] = ml["ror45"] / 100.0 * ml["cost"]
    ml["buy45_real_fee"] = ((np.maximum(0.0, ml["x45"] - 0.01) * 100.0 - 1.00) - ((ml["c_in"] + 0.01) * 100.0 + 1.00))

    fold_dfs = []
    for fidx in range(5):
        jf = PREDS_DIR / f"side45__all__m2__exp__{fidx}.json"
        pf = PREDS_DIR / f"side45__all__m2__exp__{fidx}.parquet"
        m = json.loads(jf.read_text())
        p = pd.read_parquet(pf)
        thr = float(m["cal_q"]["0.98"])
        p["fold"] = fidx
        p["thr_98"] = thr
        p["pass_thr"] = p["score"] >= thr
        fold_dfs.append(p)
    all_p = pd.concat(fold_dfs, ignore_index=True)

    # Check correlation of model scores with leaky vi_1d_open_gap on backfilled days!
    all_p_vi = all_p.merge(ex, on=["night", "T"], how="left")
    bf_win = all_p_vi[(all_p_vi["night"] >= "2022-05-13") & (all_p_vi["night"] <= "2023-03-31")].dropna(subset=["vi_1d_open_gap"])
    print(f"VIX1D backfilled test rows in side45__all__m2__exp: n={len(bf_win)}, corr(score, vi_1d_open_gap)={bf_win['score'].corr(bf_win['vi_1d_open_gap']):.4f}, corr(|score|, |vi_1d_open_gap|)={bf_win['score'].abs().corr(bf_win['vi_1d_open_gap'].abs()):.4f}")

    # Notice: what if ml has test rows where ror45 is NaN? Did sweep drop NaN before saving test parquet?
    te_ml_all = ml[ml["night"] >= "2021-07-01"]
    print(f"ML rows >= 2021-07-01 total={len(te_ml_all)}, ror45 non-NaN={te_ml_all['ror45'].notna().sum()}, saved test rows in preds={len(all_p)}")

    merged = all_p.merge(
        ml[["night", "T", "right", "spot", "strike", "c_in", "cost", "x45", "ror45", "mv45", "buy45", "buy45_real_fee"]],
        on=["night", "T", "right"],
        how="left",
    )

    # Method A: score_preds exact logic (~isnan(pay) BEFORE groupby('night').first())
    qual_a = merged[merged["pass_thr"] & merged["buy45"].notna()].sort_values(["night", "T", "score"], ascending=[True, True, False])
    trades_a = qual_a.groupby("night", as_index=False).first()

    # Method B: True real-time chronological logic (pick first T where score>=thr BEFORE knowing exit!)
    qual_b = merged[merged["pass_thr"]].sort_values(["night", "T", "score"], ascending=[True, True, False])
    trades_b = qual_b.groupby("night", as_index=False).first()

    def summarize(tr, pay_col="buy45", label="Method"):
        pay = tr[pay_col].dropna().to_numpy()
        n = len(pay)
        tot = pay.sum()
        mu = pay.mean()
        sd = pay.std(ddof=1)
        t_stat = mu / (sd / np.sqrt(n))
        win = (pay > 0).mean()
        worst = pay.min()
        cum = np.cumsum(pay)
        peak = np.maximum.accumulate(np.insert(cum, 0, 0.0))[1:]
        dd = np.max(np.maximum(0.0, peak - cum))
        fp = tr.groupby("fold")[pay_col].mean()
        print(f"  {label}: n={n} | mean=${mu:.2f} | total=${tot:.2f} | t={t_stat:.2f} | "
              f"win={win:.2f} ({(pay>0).mean()*100:.1f}%) | worst=${worst:.2f} | max_dd=${dd:.2f} | "
              f"folds_pos={(fp>0).sum()}/5 | worst_fold=${fp.min():.2f}")

    summarize(trades_a, "buy45", "Reproduced score_preds ($0.65/leg)")
    summarize(trades_a, "buy45_real_fee", "Reproduced ($1.00/leg real IBKR)")
    diff_days = trades_a.merge(trades_b[["night", "T", "buy45"]], on="night", suffixes=("_a", "_b"))
    changed = diff_days[diff_days["T_a"] != diff_days["T_b"]]
    print(f"  Real-time first qualifying signal vs hindsight ~isnan skip: changed days={len(changed)}")

    # Compare against scored_batch1.csv & scored_batch1_trades.parquet
    sb_csv = pd.read_csv(MLD / "scored_batch1.csv")
    sb_tr = pd.read_parquet(MLD / "scored_batch1_trades.parquet")
    hl_row = sb_csv[(sb_csv["kind"] == "side45") & (sb_csv["fs"] == "all") & (sb_csv["model"] == "m2") &
                    (sb_csv["window"] == "exp") & (sb_csv["rule"] == "BUY") & (sb_csv["q"] == 0.02)]
    print("Headline row from scored_batch1.csv:\n", hl_row.to_string())

    sb_hl = sb_tr[(sb_tr["kind"] == "side45") & (sb_tr["fs"] == "all") & (sb_tr["model"] == "m2") &
                  (sb_tr["window"] == "exp") & (sb_tr["rule"] == "BUY") & (sb_tr["q"] == 0.02)].sort_values("night").reset_index(drop=True)
    print(f"scored_batch1_trades headline count={len(sb_hl)} vs ours={len(trades_a)}")
    if len(sb_hl) == len(trades_a):
        max_pay_diff = np.max(np.abs(sb_hl["usd"].to_numpy() - trades_a.sort_values("night")["buy45"].to_numpy()))
        print(f"Exact trade-by-trade max payoff diff vs scored_batch1_trades: ${max_pay_diff:.8f}")

    # Test hindsight NaN-skipping on SELL2_45 in score_preds!
    print("\n=== Q8B. HINDSIGHT NAN SKIPPING TEST ON CREDIT SPREAD RULES (sell2_45) ===")
    ml["sell2_45"] = (
        (ml["c_in"] - 0.01 - (ml["in_w2"] + 0.01) - 1.30 / 100.0)
        - (np.maximum(0.0, ml["x45"] + 0.01 - np.maximum(0.0, ml["x45_w2"] - 0.01)) + 1.30 / 100.0)
    ) * 100.0
    m_s2 = all_p.merge(ml[["night", "T", "right", "sell2_45", "ror45"]], on=["night", "T", "right"], how="left")
    s2_pass = []
    for fidx in range(5):
        m = json.loads((PREDS_DIR / f"side45__all__m2__exp__{fidx}.json").read_text())
        thr_lo = float(m["cal_q"]["0.05"])
        sub = m_s2[(m_s2["fold"] == fidx) & (m_s2["score"] <= thr_lo)].copy()
        s2_pass.append(sub)
    s2p = pd.concat(s2_pass).sort_values(["night", "T", "score"])
    tr_s2_skip = s2p[s2p["sell2_45"].notna()].groupby("night", as_index=False).first()
    tr_s2_real = s2p.groupby("night", as_index=False).first()
    comp_s2 = tr_s2_skip[["night", "T", "sell2_45"]].merge(
        tr_s2_real[["night", "T", "sell2_45", "ror45"]], on="night", suffixes=("_skip", "_real"), how="outer"
    )
    shifted = comp_s2[comp_s2["T_skip"] != comp_s2["T_real"]]
    print(f"SELL2 (side45__all__m2__exp q=0.05): score_preds n={len(tr_s2_skip)} (mean=${tr_s2_skip['sell2_45'].mean():.2f}) | "
          f"real-time first qualifying signal n={len(tr_s2_real)} ({tr_s2_real['sell2_45'].isna().sum()} missing exit) | "
          f"days where hindsight skipped NaN T1 to take T2>T1: {len(shifted)}")

    # ------------------------------------------------------------------
    # 3. QUESTION 9: STATISTICAL RIGOR, CLUSTERING, OUTLIERS, MULTIPLE TESTING
    # ------------------------------------------------------------------
    print("\n=== Q9. STATISTICAL DEEP DIVE ON 112 HEADLINE TRADES ===")
    tr = trades_a.sort_values("night").reset_index(drop=True).copy()
    tr["dt"] = pd.to_datetime(tr["night"])
    tr["yw"] = tr["dt"].dt.strftime("%G-W%V")
    tr["ym"] = tr["dt"].dt.strftime("%Y-%m")
    tr["backfill_v1d"] = ((tr["night"] >= "2022-05-13") & (tr["night"] <= "2023-03-31")).astype(int)

    print("1) By Fold (0..4):")
    print(tr.groupby("fold").agg(
        n=("buy45", "size"),
        min_d=("night", "min"),
        max_d=("night", "max"),
        mean=("buy45", "mean"),
        tot=("buy45", "sum"),
        win=("buy45", lambda s: (s > 0).mean()),
    ).assign(share_of_total_pct=lambda d: d["tot"] / tr["buy45"].sum() * 100).to_string())

    print("\n2) Call vs Put split:")
    print(tr.groupby("right").agg(
        n=("buy45", "size"),
        mean=("buy45", "mean"),
        std=("buy45", "std"),
        tot=("buy45", "sum"),
        win=("buy45", lambda s: (s > 0).mean()),
        med_mv45=("mv45", "median"),
    ).assign(share_of_total_pct=lambda d: d["tot"] / tr["buy45"].sum() * 100).to_string())

    print("\n2B) Headline trades inside vs outside VIX1D backfill window (2022-05-13..2023-03-31):")
    print(tr.groupby("backfill_v1d").agg(
        n=("buy45", "size"), mean=("buy45", "mean"), tot=("buy45", "sum"), win=("buy45", lambda s: (s > 0).mean())
    ).to_string())

    print("\n3) Clustering by ISO Week & Month:")
    wk_counts = tr.groupby("yw").size()
    print(f"Total trades={len(tr)} across {len(wk_counts)} distinct weeks; "
          f"max trades in 1 week={wk_counts.max()}, weeks with >=3 trades={(wk_counts>=3).sum()}, "
          f"weeks with >=4 trades={(wk_counts>=4).sum()}")
    print("Top 8 busiest weeks:\n", tr.groupby("yw").agg(n=("buy45", "size"), mean=("buy45", "mean"), tot=("buy45", "sum")).sort_values("n", ascending=False).head(8).to_string())
    print("Top 5 months:\n", tr.groupby("ym").agg(n=("buy45", "size"), mean=("buy45", "mean"), tot=("buy45", "sum")).sort_values("n", ascending=False).head(5).to_string())

    def cluster_t(df, gcol, val="buy45"):
        x = df[val].to_numpy()
        mu = x.mean()
        e = x - mu
        g_sums = pd.Series(e).groupby(df[gcol].values).sum().to_numpy()
        G = len(g_sums)
        N = len(x)
        v = (G / (G - 1)) * np.sum(g_sums ** 2) / (N ** 2)
        se = np.sqrt(v)
        return mu / se, se

    t_wk, se_wk = cluster_t(tr, "yw")
    t_mo, se_mo = cluster_t(tr, "ym")
    print(f"Naive i.i.d. SE=${tr['buy45'].std(ddof=1)/np.sqrt(len(tr)):.2f}, t={tr['buy45'].mean()/(tr['buy45'].std(ddof=1)/np.sqrt(len(tr))):.2f}")
    print(f"Week-clustered SE=${se_wk:.2f}, t={t_wk:.2f} | Month-clustered SE=${se_mo:.2f}, t={t_mo:.2f}")
    gaps = tr["dt"].diff().dt.days.dropna()
    print(f"Calendar day gaps between trades: gap<=3d (adjacent trading days): {(gaps<=3).sum()}/{len(gaps)} | gap==1d: {(gaps==1).sum()}")

    print("\n4) Outlier sensitivity (remove top 1, 2, 5 best trades):")
    tr_sorted = tr.sort_values("buy45", ascending=False).reset_index(drop=True)
    print("Top 6 single trades:\n", tr_sorted[["night", "T", "right", "spot", "strike", "c_in", "x45", "mv45", "buy45"]].head(6).to_string())
    for k_rem in [1, 2, 5]:
        rem = tr_sorted.iloc[k_rem:]["buy45"].to_numpy()
        mu_r = rem.mean()
        sd_r = rem.std(ddof=1)
        t_r = mu_r / (sd_r / np.sqrt(len(rem)))
        share_rem = tr_sorted.iloc[:k_rem]["buy45"].sum() / tr["buy45"].sum() * 100
        print(f"  Drop top {k_rem}: n={len(rem)} | dropped=${tr_sorted.iloc[:k_rem]['buy45'].sum():.2f} ({share_rem:.1f}% of profit!) | "
              f"mean=${mu_r:.2f} | total=${rem.sum():.2f} | t={t_r:.2f}")
    rem_real_2 = tr_sorted.iloc[2:]["buy45_real_fee"].to_numpy()
    print(f"  With $1.00/leg fee & drop top 2: mean=${rem_real_2.mean():.2f}, total=${rem_real_2.sum():.2f}, t={rem_real_2.mean()/(rem_real_2.std(ddof=1)/np.sqrt(len(rem_real_2))):.2f}")

    print("\n5) Multiple-testing analysis across scored_batch1.csv:")
    n_var = len(sb_csv)
    t_vals = sb_csv["t"].dropna().to_numpy()
    print(f"Total variants={n_var}, finite t={len(t_vals)}, max t={t_vals.max():.2f}, min t={t_vals.min():.2f}")
    print(f"Variants with t >= 2.0: {(t_vals >= 2.0).sum()} ({(t_vals >= 2.0).mean()*100:.2f}%) | t >= 1.96: {(t_vals >= 1.96).sum()}")
    print(f"Variants with t <= -2.0: {(t_vals <= -2.0).sum()} | median t: {np.median(t_vals):.3f}, mean t: {np.mean(t_vals):.3f}")
    print("Top 12 variants by t in scored_batch1.csv:")
    print(sb_csv.sort_values("t", ascending=False)[["kind", "fs", "model", "window", "rule", "q", "n", "mean", "t", "folds_pos", "max_dd"]].head(12).to_string())

    rng = np.random.default_rng(77)
    for m_eff in [n_var, 500, 100, 50]:
        sim_max = np.max(rng.standard_normal((10000, m_eff)), axis=1)
        print(f"  Expected max Z across {m_eff:4d} independent null tests: mean={sim_max.mean():.2f}, P(Z_max>=2.08)={(sim_max >= 2.08).mean()*100:.1f}%")
    p_one = 0.5 * erfc(2.0 / sqrt(2.0))
    print(f"  At M={n_var} independent null tests: expected false positives with t >= +2.0 is {n_var * p_one:.1f} (observed: {(t_vals >= 2.0).sum()}!)")

    print("\n6) scored_batch1 summary by kind & rule:")
    print(sb_csv.groupby(["kind", "rule"]).agg(n_rules=("t", "size"), max_t=("t", "max"), med_t=("t", "median"), n_t_ge_2=("t", lambda s: (s >= 2.0).sum())).to_string())


if __name__ == "__main__":
    main()
