"""Independent Forensic Red-Team Audit of Cycle 19 (16-seed order-flow transformer).
STRICT SEALED GUARD: NEVER loads, slices, or scores any date >= '2026-05-01'.
Checks all 6 items requested by Claude + extra forensic traps:
  1. Config, seed, SHA-256, normalization, and causality audit.
  2. Stub quotes, wide spreads, locked/zero spreads, and bad-second sensitivity.
  3. Cutoff honesty (TR-only, e<=915 vs e<=930) & TR vs Mar-Apr distribution shift.
  4. X-ray reverse-engineering: simple rules & R^2 explaining `ens` + residual alpha.
  5. Long-bias / between-day drift vs true within-day timing skill (explains later-only p=0.14).
  6. Day concentration (w/o best 1, 2, 3, 5 days; weekly & pre/post-DST stability; top days vs SPY daily return).
Runs on laptop CPU only (zero GPU use; zero writes to ~/mm/conf_v1).
"""
import glob
import json
import os
import re
import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
SEED_DIR = os.path.join(AN, "colab_cycle8", "cycle17_seeds")
NPZ_PATH = os.path.join(AN, "colab_cycle8", "cycle8_data.npz")
PREDS_PARQ = os.path.join(AN, "confluence_v1_preds.parquet")
ENS_CSV = os.path.join(SEED_DIR, "cycle19_ens16_preds.csv")
OUT_JSON = os.path.join(AN, "ag_audit_cycle19_results_v1.json")


def clt(x, d):
    x = np.asarray(x, float)
    d = np.asarray(d)
    if len(x) < 5:
        return float("nan"), float("nan")
    mu = float(x.mean())
    r = pd.Series(x - mu).groupby(d).sum().values
    G = len(r)
    if G < 3:
        return mu, float("nan")
    se = float(np.sqrt(G / (G - 1) * (r ** 2).sum() / (len(x) ** 2)))
    return mu, (mu / se if se > 0 else float("nan"))


def tradable_mask(df, sel_mask, hold=15):
    """Non-overlapping 1-position-at-a-time mask matching cycle19_tradeable_v1.py."""
    keep = np.zeros(len(df), dtype=bool)
    dates = df["date"].values
    es = df["e"].values
    idxs = np.nonzero(sel_mask)[0]
    last_d = ""
    busy = -1
    for i in idxs:
        d = dates[i]
        e = int(es[i])
        if d != last_d:
            last_d = d
            busy = -1
        if e <= busy:
            continue
        keep[i] = True
        busy = e + 1 + hold  # entered at e+1, held `hold` minutes
    return keep


def main():
    out = {}

    # =========================================================================
    # 1. CONFIG, SEED, SHA-256 & REPRODUCIBILITY CHECK
    # =========================================================================
    print("=== 1. CONFIG, SEED & REPRODUCIBILITY AUDIT ===")
    cfgs = sorted(glob.glob(os.path.join(SEED_DIR, "cycle17_config_seed*.json")))
    assert len(cfgs) == 16, f"Expected 16 configs, found {len(cfgs)}"
    shas, seeds, params = set(), [], set()
    for f in cfgs:
        c = json.load(open(f))
        shas.add(c["data_sha256"])
        seeds.append(c["seed"])
        params.add((c["train_until"], c["window_seconds"], c["d_model"], c["epochs"], c["steps_per_epoch"], c["batch"]))
    print(f"  16 configs checked: seeds={sorted(seeds)} | unique SHA256={len(shas)} ({list(shas)[0][:16]}...) | unique params={params}")
    assert len(shas) == 1 and len(params) == 1 and sorted(seeds) == list(range(11, 27))

    # Rebuild ensemble from scratch strictly for date <= 2026-04-30
    pred_files = sorted(glob.glob(os.path.join(SEED_DIR, "cycle17_preds_seed*.csv")))
    assert len(pred_files) == 16
    Z_df = None
    seed_stds = {}
    for f in pred_files:
        k = "z" + re.search(r"seed(\d+)", f).group(1)
        A = pd.read_csv(f, usecols=["date", "e", "flow_900"])
        A = A[A["date"] <= "2026-04-30"].copy()
        assert A["date"].max() <= "2026-04-30", "SEALED LEAK GUARD!"
        sd_tr = float(A.loc[A["date"] <= "2026-02-28", "flow_900"].std())
        seed_stds[k] = sd_tr
        A[k] = A["flow_900"] / sd_tr
        Z_df = A[["date", "e", k]] if Z_df is None else Z_df.merge(A[["date", "e", k]], on=["date", "e"])
    zcols = [c for c in Z_df.columns if c.startswith("z")]
    Z_df["ens_rebuilt"] = Z_df[zcols].mean(1)

    E_file = pd.read_csv(ENS_CSV)
    E_file = E_file[E_file["date"] <= "2026-04-30"].copy()
    Z_df = Z_df.merge(E_file, on=["date", "e"])
    max_diff = float((Z_df["ens_rebuilt"] - Z_df["ens"]).abs().max())
    print(f"  Rebuilt 16-seed ens vs cycle19_ens16_preds.csv max abs diff = {max_diff:.2e} (rows={len(Z_df)}, max_date={Z_df.date.max()})")
    assert max_diff < 2e-5

    # Check TR e<=930 vs e<=915 cutoff difference
    tr_all = Z_df[Z_df["date"] <= "2026-02-28"]
    tr_915 = tr_all[tr_all["e"] <= 915]
    for q in (0.10, 0.05, 0.02):
        c1 = float(tr_all["ens"].abs().quantile(1 - q))
        c2 = float(tr_915["ens"].abs().quantile(1 - q))
        print(f"  Cutoff q={q*100:4.1f}%: TR(e<=930)={c1:.5f} vs TR(e<=915)={c2:.5f} (diff={c1-c2:+.5f})")

    # =========================================================================
    # 2. LOAD RAW 1-SECOND NPZ STRICTLY <= 2026-04-30 & BUILD CHANNEL DIAGNOSTICS
    # =========================================================================
    print("\n=== 2. RAW 1-SECOND DATA INTEGRITY, STUB QUOTES & CHANNEL SHIFT (Nov-Feb vs Mar-Apr) ===")
    Z = np.load(NPZ_PATH, allow_pickle=False)
    dates_all = np.array([str(x) for x in Z["dates"]])
    keep_idx = np.nonzero(dates_all <= "2026-04-30")[0]
    dates = dates_all[keep_idx]
    assert max(dates) <= "2026-04-30"
    di = {d: i for i, d in enumerate(dates)}

    dbid = Z["dbid"][keep_idx].astype(np.int64)
    sprc = Z["sprc"][keep_idx].astype(np.int64)
    bs_raw = Z["bs"][keep_idx].astype(np.float64)
    az_raw = Z["az"][keep_idx].astype(np.float64)

    bid_raw = np.cumsum(dbid, axis=1) / 100.0
    ask_raw = bid_raw + sprc / 100.0
    mid_raw = 0.5 * (bid_raw + ask_raw)
    D, S = bid_raw.shape

    # Exact model channels from cycle17_flow_seeds.py (WITHOUT stub cleaning — exact training inputs!)
    bs = np.maximum(bs_raw, 1.0)
    az = np.maximum(az_raw, 1.0)
    r1 = np.diff(mid_raw, axis=1, prepend=mid_raw[:, :1])
    c1 = np.cumsum(r1, axis=1)
    c2 = np.cumsum(r1 ** 2, axis=1)
    W = 300
    m1 = (c1 - np.pad(c1, ((0, 0), (W, 0)))[:, :S]) / W
    m2 = (c2 - np.pad(c2, ((0, 0), (W, 0)))[:, :S]) / W
    sig = np.maximum(np.sqrt(np.maximum(m2 - m1 ** 2, 0.0)), 0.004)
    spr_ch = np.clip((ask_raw - bid_raw) * 100.0 / 5.0, 0.0, 6.0)
    imb = (bs - az) / (bs + az)
    mdev = np.clip(((ask_raw * bs + bid_raw * az) / (bs + az) - mid_raw) / np.maximum(ask_raw - bid_raw, 0.01), -1.0, 1.0)
    lbs = np.log1p(bs) / 8.0
    laz = np.log1p(az) / 8.0

    # Clean mid (carrying forward over spr > $0.20, for clean outcome measurement)
    bid_cl = bid_raw.copy()
    spr_cl = sprc / 100.0
    for d_i in range(D):
        bad = spr_cl[d_i] > 0.20
        if bad.any():
            idx = np.where(~bad, np.arange(S), 0)
            np.maximum.accumulate(idx, out=idx)
            bid_cl[d_i] = bid_cl[d_i][idx]
            spr_cl[d_i] = spr_cl[d_i][idx]
    mid_cl = bid_cl + 0.5 * spr_cl

    # Check raw spread anomalies in Nov-Feb vs Mar-Apr (inside 09:35..15:30 = s in 300..21600)
    tr_days = np.nonzero(dates <= "2026-02-28")[0]
    va_days = np.nonzero(dates >= "2026-03-01")[0]
    for nm, sl in (("Nov-Feb (TR)", tr_days), ("Mar-Apr (VA)", va_days)):
        sp_s = sprc[sl, 300:21601]
        print(
            f"  {nm}: days={len(sl)} | sprc==0 {(sp_s==0).mean()*100:.3f}%, ==1c {(sp_s==1).mean()*100:.1f}%, "
            f">5c {(sp_s>5).mean()*100:.3f}%, >20c {(sp_s>20).mean()*100:.4f}%, >=100c {(sp_s>=100).sum()} secs | "
            f"mean sig=${sig[sl,900:21601].mean():.4f}/s, mean lbs={lbs[sl,900:21601].mean():.3f}, mean laz={laz[sl,900:21601].mean():.3f}, "
            f"mean imb={imb[sl,900:21601].mean():+.4f}"
        )

    # Merge minute price `c` and compute rich window features for every row of Z_df
    P = pd.read_parquet(PREDS_PARQ, columns=["date", "e", "c"])
    P = P[(P["date"] >= "2025-11-03") & (P["date"] <= "2026-04-30")].copy()
    C_idx = P.set_index(["date", "e"])["c"]
    DF = Z_df.merge(P, on=["date", "e"]).copy()
    DF["di"] = DF["date"].map(di).astype(int)
    DF["s"] = ((DF["e"] - 570) * 60).astype(int)
    dd = DF["di"].values
    ss = DF["s"].values

    # Forward returns: minute c (15m), clean mid (15m), 1-minute delayed clean mid (15m, 30m, 60m), and 0s->1s jump check
    DF["mv_c15"] = (C_idx.reindex(pd.MultiIndex.from_arrays([DF["date"], DF["e"] + 15])).values / DF["c"].values - 1.0) * 100.0
    DF["mv_m15"] = np.where(ss + 900 < S, (mid_cl[dd, np.minimum(ss + 900, S - 1)] / mid_cl[dd, ss] - 1.0) * 100.0, np.nan)
    DF["mv_lag15"] = np.where(ss + 960 < S, (mid_cl[dd, np.minimum(ss + 960, S - 1)] / mid_cl[dd, np.minimum(ss + 60, S - 1)] - 1.0) * 100.0, np.nan)
    DF["mv_lag30"] = np.where(ss + 1860 < S, (mid_cl[dd, np.minimum(ss + 1860, S - 1)] / mid_cl[dd, np.minimum(ss + 60, S - 1)] - 1.0) * 100.0, np.nan)
    DF["mv_lag60"] = np.where(ss + 3660 < S, (mid_cl[dd, np.minimum(ss + 3660, S - 1)] / mid_cl[dd, np.minimum(ss + 60, S - 1)] - 1.0) * 100.0, np.nan)
    DF["mv_0to1s"] = (mid_cl[dd, np.minimum(ss + 1, S - 1)] / mid_cl[dd, ss] - 1.0) * 100.0
    DF["mv_0to60s"] = (mid_cl[dd, np.minimum(ss + 60, S - 1)] / mid_cl[dd, ss] - 1.0) * 100.0

    # Window diagnostics & simple channel summaries over [s-599 .. s]
    max_spr, cnt_spr20, cnt_spr5, cnt_spr0, max_abs_r1 = [], [], [], [], []
    feat_rows = []
    for d_i, s_i in zip(dd, ss):
        w0 = s_i - 599
        w1 = s_i + 1
        spw = sprc[d_i, w0:w1]
        r1w = r1[d_i, w0:w1]
        sg = sig[d_i, s_i]
        m0 = mid_raw[d_i, s_i]
        max_spr.append(int(spw.max()))
        cnt_spr20.append(int((spw > 20).sum()))
        cnt_spr5.append(int((spw > 5).sum()))
        cnt_spr0.append(int((spw == 0).sum()))
        max_abs_r1.append(float(np.abs(r1w).max()))

        # Simple causal summaries of the exact 7 model channels + volatility + clock
        path_w = np.clip((mid_raw[d_i, w0:w1] - m0) / (sg * np.sqrt(600.0)), -8.0, 8.0)
        r1n_w = np.clip(r1w / sg, -8.0, 8.0)
        feat_rows.append((
            float(r1n_w[-10:].mean()),
            float(r1n_w[-60:].mean()),
            float(r1n_w[-300:].mean()),
            float(r1n_w.mean()),
            float(path_w.mean()),
            float(path_w[:100].mean()),
            float(spr_ch[d_i, s_i - 59:w1].mean()),
            float(spr_ch[d_i, w0:w1].mean()),
            float(spr_ch[d_i, w0:w1].max()),
            float(imb[d_i, s_i - 9:w1].mean()),
            float(imb[d_i, s_i - 59:w1].mean()),
            float(imb[d_i, s_i - 299:w1].mean()),
            float(imb[d_i, w0:w1].mean()),
            float(mdev[d_i, s_i - 59:w1].mean()),
            float(mdev[d_i, w0:w1].mean()),
            float(lbs[d_i, s_i - 59:w1].mean()),
            float(lbs[d_i, w0:w1].mean()),
            float(laz[d_i, s_i - 59:w1].mean()),
            float(laz[d_i, w0:w1].mean()),
            float((lbs[d_i, w0:w1] - laz[d_i, w0:w1]).mean()),
            float((lbs[d_i, w0:w1] + laz[d_i, w0:w1]).mean()),
            float(np.log(sg)),
            float((mid_cl[d_i, s_i] / mid_cl[d_i, s_i - 60] - 1.0) * 100.0),
            float((mid_cl[d_i, s_i] / mid_cl[d_i, s_i - 300] - 1.0) * 100.0),
            float((mid_cl[d_i, s_i] / mid_cl[d_i, s_i - 600] - 1.0) * 100.0),
            float((mid_cl[d_i, s_i] / mid_cl[d_i, 0] - 1.0) * 100.0),
        ))

    fnames = [
        "r1n_10s", "r1n_60s", "r1n_300s", "r1n_600s", "path_mean", "path_early",
        "spr_60s", "spr_600s", "spr_max", "imb_10s", "imb_60s", "imb_300s", "imb_600s",
        "mdev_60s", "mdev_600s", "lbs_60s", "lbs_600s", "laz_60s", "laz_600s",
        "depth_diff", "depth_sum", "log_sig", "ret_1m", "ret_5m", "ret_10m", "ret_open",
    ]
    F_df = pd.DataFrame(feat_rows, columns=fnames)
    for col in fnames:
        DF[col] = F_df[col].values
    DF["max_spr"] = max_spr
    DF["cnt_spr20"] = cnt_spr20
    DF["cnt_spr5"] = cnt_spr5
    DF["cnt_spr0"] = cnt_spr0
    DF["max_abs_r1"] = max_abs_r1
    DF["tod"] = (DF["e"] - 585.0) / 345.0

    # Split TR (Nov-Feb) and VA (Mar-Apr), valid 15m outcome
    TR = DF[(DF["date"] <= "2026-02-28") & DF["mv_c15"].notna()].copy().reset_index(drop=True)
    VA = DF[(DF["date"] >= "2026-03-01") & DF["mv_c15"].notna()].copy().reset_index(drop=True)
    cut10 = float(DF.loc[DF["date"] <= "2026-02-28", "ens"].abs().quantile(0.90))
    cut05 = float(DF.loc[DF["date"] <= "2026-02-28", "ens"].abs().quantile(0.95))
    cut02 = float(DF.loc[DF["date"] <= "2026-02-28", "ens"].abs().quantile(0.98))

    # Check 0->1s and 0->60s jump
    s10_va = (VA["ens"].abs() >= cut10).values
    s05_va = (VA["ens"].abs() >= cut05).values
    s02_va = (VA["ens"].abs() >= cut02).values
    print(
        f"  Immediate 0->1s signed move (top10/top5): "
        f"{(np.sign(VA.ens[s10_va])*VA.mv_0to1s[s10_va]).mean()*680:+.3f}c / {(np.sign(VA.ens[s05_va])*VA.mv_0to1s[s05_va]).mean()*680:+.3f}c | "
        f"0->60s signed move (top10/top5): "
        f"{(np.sign(VA.ens[s10_va])*VA.mv_0to60s[s10_va]).mean()*680:+.2f}c / {(np.sign(VA.ens[s05_va])*VA.mv_0to60s[s05_va]).mean()*680:+.2f}c"
    )

    # =========================================================================
    # 2b. STUB-QUOTE / WIDE-SPREAD SENSITIVITY ON TOP 10%, 5%, 2%
    # =========================================================================
    print("\n=== 2b. STUB-QUOTE / BAD-SECOND AUDIT ON STRONGEST FORECASTS (Mar-Apr 2026) ===")
    for nm, msk in (("Top 10%", s10_va), ("Top 5%", s05_va), ("Top 2%", s02_va)):
        sub = VA[msk]
        print(
            f"  {nm:7s} (n={len(sub):4d}): max_spr>5c {(sub.max_spr>5).mean()*100:4.1f}% ({(sub.max_spr>5).sum()}), "
            f">20c {(sub.max_spr>20).mean()*100:4.1f}% ({(sub.max_spr>20).sum()}), "
            f">=100c {(sub.max_spr>=100).sum()}, sprc==0 {(sub.cnt_spr0>0).sum()}, max|r1|>$0.50 {(sub.max_abs_r1>0.50).sum()}"
        )
        for flt_nm, flt in (
            ("ALL", np.ones(len(VA), dtype=bool)),
            ("clean max_spr<=20c", (VA["max_spr"] <= 20).values),
            ("strict max_spr<=5c", (VA["max_spr"] <= 5).values),
            ("strict max_spr<=5c & |r1|<=0.50", ((VA["max_spr"] <= 5) & (VA["max_abs_r1"] <= 0.50)).values),
        ):
            m_all = msk & flt
            m_trd = tradable_mask(VA, m_all, 15)
            mu_a, t_a = clt((np.sign(VA["ens"]) * VA["mv_c15"])[m_all], VA["date"][m_all])
            mu_t, t_t = clt((np.sign(VA["ens"]) * VA["mv_lag15"])[m_trd], VA["date"][m_trd])
            print(
                f"     {flt_nm:32s} | all-min n={m_all.sum():4d} {mu_a*680:+5.1f}c (t {t_a:+5.2f}) | "
                f"tradable+1m n={m_trd.sum():3d} {mu_t*680:+5.1f}c (t {t_t:+5.2f})"
            )

    # =========================================================================
    # 3. DISTRIBUTION SHIFT & LONG-BIAS / WITHIN-DAY TIMING DECOMPOSITION
    # =========================================================================
    print("\n=== 3. DISTRIBUTION SHIFT (Nov-Feb vs Mar-Apr) & WITHIN-DAY TIMING vs UP-DAY BIAS ===")
    for nm, df_ in (("Nov-Feb (TR)", TR), ("Mar-Apr (VA)", VA)):
        t10 = df_["ens"].abs() >= cut10
        t05 = df_["ens"].abs() >= cut05
        t02 = df_["ens"].abs() >= cut02
        print(
            f"  {nm}: mean={df_.ens.mean():+.4f} std={df_.ens.std():.4f} %long={((df_.ens>0).mean()*100):.1f}% | "
            f"share>=cut10/05/02: {t10.mean()*100:.1f}%/{t05.mean()*100:.1f}%/{t02.mean()*100:.1f}% | "
            f"%long in top10/05/02: {(df_.ens[t10]>0).mean()*100:.1f}% / {(df_.ens[t05]>0).mean()*100:.1f}% / {(df_.ens[t02]>0).mean()*100:.1f}%"
        )

    # Decompose VA mv_c15 and mv_lag15 into: (A) raw, (B) within-day demeaned (strips "long on up days"!),
    # (C) balanced 50/50 TR upper/lower quantiles, (D) TR-demeaned ens, (E) VA-demeaned ens!
    VA["day_mv_c15"] = VA.groupby("date")["mv_c15"].transform("mean")
    VA["day_mv_lag15"] = VA.groupby("date")["mv_lag15"].transform("mean")
    VA["mv_c15_wd"] = VA["mv_c15"] - VA["day_mv_c15"]
    VA["mv_lag15_wd"] = VA["mv_lag15"] - VA["day_mv_lag15"]

    print("\n  --- Decomposition: RAW vs WITHIN-DAY (strips 'long on up-days') vs BALANCED L/S vs DEMEANED ---")
    for q_nm, q, cut in (("Top 10%", 0.10, cut10), ("Top 5%", 0.05, cut05), ("Top 2%", 0.02, cut02)):
        # (A) Raw
        m_raw = (VA["ens"].abs() >= cut).values
        mt_raw = tradable_mask(VA, m_raw, 15)
        r_a, ta_a = clt((np.sign(VA["ens"]) * VA["mv_c15"])[m_raw], VA["date"][m_raw])
        r_t, ta_t = clt((np.sign(VA["ens"]) * VA["mv_lag15"])[mt_raw], VA["date"][mt_raw])
        # (B) Within-day demeaned outcome (ZERO credit for picking longs on up days!)
        w_a, tw_a = clt((np.sign(VA["ens"]) * VA["mv_c15_wd"])[m_raw], VA["date"][m_raw])
        w_t, tw_t = clt((np.sign(VA["ens"]) * VA["mv_lag15_wd"])[mt_raw], VA["date"][mt_raw])
        # (B2) Pure day-drift component (raw - within-day)
        d_a = r_a - w_a
        d_t = r_t - w_t
        # (C) Balanced 50/50 upper/lower TR quantiles
        q_hi = float(TR["ens"].quantile(1.0 - q / 2.0))
        q_lo = float(TR["ens"].quantile(q / 2.0))
        m_bal = ((VA["ens"] >= q_hi) | (VA["ens"] <= q_lo)).values
        mt_bal = tradable_mask(VA, m_bal, 15)
        b_a, tb_a = clt((np.sign(VA["ens"]) * VA["mv_c15"])[m_bal], VA["date"][m_bal])
        b_t, tb_t = clt((np.sign(VA["ens"]) * VA["mv_lag15"])[mt_bal], VA["date"][mt_bal])
        # (D) TR-demeaned ens
        e_tr = VA["ens"] - float(TR["ens"].mean())
        c_tr = float((TR["ens"] - float(TR["ens"].mean())).abs().quantile(1.0 - q))
        m_dtr = (e_tr.abs() >= c_tr).values
        mt_dtr = tradable_mask(VA, m_dtr, 15)
        dt_a, tdt_a = clt((np.sign(e_tr) * VA["mv_c15"])[m_dtr], VA["date"][m_dtr])
        dt_t, tdt_t = clt((np.sign(e_tr) * VA["mv_lag15"])[mt_dtr], VA["date"][mt_dtr])
        # (E) VA-demeaned ens (diagnostic: removes Mar-Apr mean shift completely)
        e_va = VA["ens"] - float(VA["ens"].mean())
        c_va = float(e_va.abs().quantile(1.0 - q))
        m_dva = (e_va.abs() >= c_va).values
        mt_dva = tradable_mask(VA, m_dva, 15)
        dv_a, tdv_a = clt((np.sign(e_va) * VA["mv_c15"])[m_dva], VA["date"][m_dva])
        dv_t, tdv_t = clt((np.sign(e_va) * VA["mv_lag15"])[mt_dva], VA["date"][mt_dva])

        print(f"  [{q_nm}]")
        print(f"    RAW (as filed)          | all: {r_a*680:+5.1f}c (t {ta_a:+5.2f}, n={m_raw.sum():4d}) | trd+1m: {r_t*680:+5.1f}c (t {ta_t:+5.2f}, n={mt_raw.sum():3d})")
        print(f"    WITHIN-DAY timing ONLY  | all: {w_a*680:+5.1f}c (t {tw_a:+5.2f}) [up-day bias: {d_a*680:+5.1f}c] | trd+1m: {w_t*680:+5.1f}c (t {tw_t:+5.2f}) [up-day bias: {d_t*680:+5.1f}c]")
        print(f"    BALANCED TR hi/lo ({(VA.ens[m_bal]>0).mean()*100:.0f}%L)| all: {b_a*680:+5.1f}c (t {tb_a:+5.2f}, n={m_bal.sum():4d}) | trd+1m: {b_t*680:+5.1f}c (t {tb_t:+5.2f}, n={mt_bal.sum():3d})")
        print(f"    TR-DEMEANED ({(e_tr[m_dtr]>0).mean()*100:.0f}%L)       | all: {dt_a*680:+5.1f}c (t {tdt_a:+5.2f}, n={m_dtr.sum():4d}) | trd+1m: {dt_t*680:+5.1f}c (t {tdt_t:+5.2f}, n={mt_dtr.sum():3d})")
        print(f"    VA-DEMEANED ({(e_va[m_dva]>0).mean()*100:.0f}%L)       | all: {dv_a*680:+5.1f}c (t {tdv_a:+5.2f}, n={m_dva.sum():4d}) | trd+1m: {dv_t*680:+5.1f}c (t {tdv_t:+5.2f}, n={mt_dva.sum():3d})")

    # =========================================================================
    # 4. X-RAY REVERSE-ENGINEERING: WHAT DRIVES `ens` & CAN SIMPLE RULES MATCH IT?
    # =========================================================================
    print("\n=== 4. X-RAY: CORRELATIONS WITH `ens` & SIMPLE-RULE PROXY (fit on TR ONLY!) ===")
    corrs = []
    for col in fnames + ["tod"]:
        c_tr = float(TR["ens"].corr(TR[col]))
        c_va = float(VA["ens"].corr(VA[col]))
        cm_tr = float(TR["mv_c15"].corr(TR[col]))
        cm_va = float(VA["mv_c15"].corr(VA[col]))
        corrs.append((abs(c_va), col, c_tr, c_va, cm_tr, cm_va))
    corrs.sort(reverse=True)
    print("  Top 12 features correlated with `ens` (and their own corr with future 15m SPY move):")
    for _, col, c_tr, c_va, cm_tr, cm_va in corrs[:12]:
        print(f"    {col:12s} | corr(ens) TR={c_tr:+.3f} VA={c_va:+.3f} | corr(mv15) TR={cm_tr:+.4f} VA={cm_va:+.4f}")

    # Fit simple linear regression (Ridge, alpha=100) on TR ONLY to explain `ens` from the 27 simple channel summaries
    xcols = fnames + ["tod"]
    Xtr = TR[xcols].values.astype(float)
    Xva = VA[xcols].values.astype(float)
    mu_x = Xtr.mean(0)
    sd_x = Xtr.std(0) + 1e-8
    Xtr_s = np.clip((Xtr - mu_x) / sd_x, -8, 8)
    Xva_s = np.clip((Xva - mu_x) / sd_x, -8, 8)
    Xtr_b = np.column_stack([np.ones(len(Xtr_s)), Xtr_s])
    Xva_b = np.column_stack([np.ones(len(Xva_s)), Xva_s])
    reg = np.eye(Xtr_b.shape[1]) * 100.0
    reg[0, 0] = 0.0
    beta = np.linalg.solve(Xtr_b.T @ Xtr_b + reg, Xtr_b.T @ TR["ens"].values)
    tr_hat = Xtr_b @ beta
    va_hat = Xva_b @ beta
    tr_res = TR["ens"].values - tr_hat
    va_res = VA["ens"].values - va_hat
    r2_tr = 1.0 - tr_res.var() / TR["ens"].var()
    r2_va = 1.0 - va_res.var() / VA["ens"].var()
    print(f"\n  Simple linear model (27 summary stats fit on TR ONLY) explaining `ens`:")
    print(f"    R^2 on TR = {r2_tr*100:.1f}% | R^2 on Mar-Apr = {r2_va*100:.1f}% | corr(ens_hat, ens) on VA = {np.corrcoef(va_hat, VA.ens)[0,1]:+.3f}")
    # Top linear weights
    w_list = sorted([(abs(b), nm, b) for nm, b in zip(xcols, beta[1:])], reverse=True)
    print("    Top 8 standardized weights predicting `ens`: " + ", ".join(f"{nm}:{b:+.3f}" for _, nm, b in w_list[:8]))

    # Compare: Full `ens` vs Simple linear proxy `ens_hat` vs Orthogonal Residual `ens - ens_hat` on Mar-Apr!
    for label, v_tr, v_va in (
        ("Full 16-seed `ens`", TR["ens"].values, VA["ens"].values),
        ("Simple linear proxy `ens_hat`", tr_hat, va_hat),
        ("Neural residual `ens - ens_hat`", tr_res, va_res),
    ):
        print(f"  [{label}] corr(mv15)={np.corrcoef(v_va, VA.mv_c15)[0,1]:+.4f}")
        for q_nm, q in (("all", 1.0), ("top10%", 0.10), ("top5%", 0.05)):
            sel = (np.abs(v_va) >= np.quantile(np.abs(v_tr), 1.0 - q)) if q < 1.0 else np.ones(len(VA), dtype=bool)
            mt = tradable_mask(VA, sel, 15)
            ma, ta = clt((np.sign(v_va) * VA["mv_c15"].values)[sel], VA["date"].values[sel])
            m_t, t_t = clt((np.sign(v_va) * VA["mv_lag15"].values)[mt], VA["date"].values[mt])
            print(f"    {q_nm:6s} | all: n={sel.sum():5d} {ma*680:+5.1f}c (t {ta:+5.2f}) | trd+1m: n={mt.sum():3d} {m_t*680:+5.1f}c (t {t_t:+5.2f})")

    # Standalone simple rules on Mar-Apr (sign fixed by TR correlation with mv_c15!)
    print("\n  Standalone simple rules (sign learned on TR, cutoffs from TR, tested on Mar-Apr):")
    for col in ("ret_1m", "ret_5m", "ret_10m", "path_mean", "imb_60s", "imb_600s", "mdev_60s", "depth_diff", "spr_600s", "log_sig"):
        sgn = 1.0 if TR[col].corr(TR["mv_c15"]) >= 0 else -1.0
        sig_va = sgn * VA[col].values
        sig_tr = sgn * TR[col].values
        sel10 = np.abs(sig_va) >= np.quantile(np.abs(sig_tr), 0.90)
        sel05 = np.abs(sig_va) >= np.quantile(np.abs(sig_tr), 0.95)
        m_all, t_all = clt(np.sign(sig_va) * VA["mv_c15"].values, VA["date"].values)
        m10, t10 = clt((np.sign(sig_va) * VA["mv_c15"].values)[sel10], VA["date"].values[sel10])
        m05, t05 = clt((np.sign(sig_va) * VA["mv_c15"].values)[sel05], VA["date"].values[sel05])
        print(f"    {col:11s} ({'+' if sgn>0 else '-'}TR) | all {m_all*680:+5.1f}c (t {t_all:+5.2f}) | top10% {m10*680:+5.1f}c (t {t10:+5.2f}) | top5% {m05*680:+5.1f}c (t {t05:+5.2f})")

    # =========================================================================
    # 5. DAY CONCENTRATION, BEST-3-DAYS FRAGILITY, WEEKLY & PRE/POST-DST
    # =========================================================================
    print("\n=== 5. DAY CONCENTRATION & FRAGILITY AUDIT (Mar-Apr 2026, 43 days) ===")
    # Daily SPY open-to-close return on VA days for context
    day_oc = {}
    for d in VA["date"].unique():
        d_i = di[d]
        day_oc[d] = (mid_cl[d_i, 21600] / mid_cl[d_i, 0] - 1.0) * 100.0

    for q_nm, cut in (("Top 10%", cut10), ("Top 5%", cut05), ("Top 2%", cut02)):
        m_all = (VA["ens"].abs() >= cut).values
        m_trd = tradable_mask(VA, m_all, 15)
        print(f"\n  --- {q_nm} (cut={cut:.4f}) ---")
        for mode_nm, msk, col_y in (("ALL-MINUTES (mv_c15)", m_all, "mv_c15"), ("TRADABLE+1m (mv_lag15)", m_trd, "mv_lag15")):
            sub = VA[msk].copy()
            sub["sret"] = np.sign(sub["ens"]) * sub[col_y]
            # Per-day weighted contribution (sum of sret per day) and per-day mean
            by_d = sub.groupby("date").agg(
                n=("sret", "size"),
                sum_r=("sret", "sum"),
                mean_r=("sret", "mean"),
                pct_long=("ens", lambda s: (s > 0).mean() * 100.0),
            ).reset_index()
            by_d["spy_day_pct"] = by_d["date"].map(day_oc)
            by_d = by_d.sort_values("sum_r", ascending=False).reset_index(drop=True)
            tot_n = len(sub)
            mu0, t0 = clt(sub["sret"], sub["date"])
            pos_d = int((by_d["mean_r"] > 0).sum())
            print(f"    {mode_nm}: n={tot_n}, days={len(by_d)} ({pos_d}/{len(by_d)} = {pos_d/len(by_d)*100:.0f}% days > 0), med_day={by_d.mean_r.median()*680:+.1f}c")
            for drop_k in (0, 1, 2, 3, 5):
                drop_dates = set(by_d["date"].iloc[:drop_k])
                s_k = sub[~sub["date"].isin(drop_dates)]
                mk, tk = clt(s_k["sret"], s_k["date"])
                share = (1.0 - s_k["sret"].sum() / sub["sret"].sum()) * 100.0 if drop_k > 0 and sub["sret"].sum() != 0 else 0.0
                print(f"      w/o best {drop_k} day(s): {mk*680:+5.1f}c ({mk:+.4f}%, t {tk:+5.2f}, n={len(s_k):4d}) [removed {share:4.1f}% of total sum]")
            print("      Top 5 contributing days:")
            for r in by_d.head(5).itertuples():
                print(f"        {r.date}: n={r.n:3d} mean={r.mean_r*680:+5.1f}c sum={r.sum_r*680:+7.1f}c %L={r.pct_long:4.0f}% | SPY day={r.spy_day_pct:+.2f}%")
            print("      Worst 3 contributing days:")
            for r in by_d.tail(3).itertuples():
                print(f"        {r.date}: n={r.n:3d} mean={r.mean_r*680:+5.1f}c sum={r.sum_r*680:+7.1f}c %L={r.pct_long:4.0f}% | SPY day={r.spy_day_pct:+.2f}%")

        # Weekly & pre/post-DST (2026-03-08) on tradable+1m
        sub_t = VA[m_trd].copy()
        sub_t["sret"] = np.sign(sub_t["ens"]) * sub_t["mv_lag15"]
        sub_t["wk"] = pd.to_datetime(sub_t["date"]).dt.isocalendar().week.astype(int)
        wk_str = ", ".join(f"W{w}:{g.sret.mean()*680:+.1f}c(n={len(g)})" for w, g in sub_t.groupby("wk"))
        pre_dst = sub_t[sub_t["date"] < "2026-03-09"]["sret"].mean() * 680.0
        post_dst = sub_t[sub_t["date"] >= "2026-03-09"]["sret"].mean() * 680.0
        print(f"    Weekly (trd+1m): {wk_str}")
        print(f"    Pre-DST (<Mar 9, n={(sub_t.date<'2026-03-09').sum()}): {pre_dst:+.1f}c | Post-DST (>=Mar 9, n={(sub_t.date>='2026-03-09').sum()}): {post_dst:+.1f}c")

    # =========================================================================
    # 6. CHECK 2026-03/04 VOLATILITY / LEVEL SHIFT vs NOV-FEB
    # =========================================================================
    print("\n=== 6. REGIME CONTEXT: NOV-FEB vs MAR-APR SPY LEVEL, VOL & DRIFT ===")
    for nm, sl in (("Nov-Feb (TR)", tr_days), ("Mar-Apr (VA)", va_days)):
        oc_rets = [(mid_cl[i, 21600] / mid_cl[i, 0] - 1.0) * 100.0 for i in sl]
        cc_rets = [(mid_cl[sl[j], 21600] / mid_cl[sl[j-1], 21600] - 1.0) * 100.0 for j in range(1, len(sl))]
        print(
            f"  {nm}: SPY open..close mean={np.mean(oc_rets):+.3f}%/d, SD={np.std(oc_rets):.2f}%/d, "
            f"%up_days={(np.array(oc_rets)>0).mean()*100:.1f}%, big_up(>1%)={(np.array(oc_rets)>1.0).sum()}, "
            f"big_dn(<-1%)={(np.array(oc_rets)<-1.0).sum()}, range={mid_cl[sl,0].min():.1f}..{mid_cl[sl,0].max():.1f}"
        )


if __name__ == "__main__":
    main()
