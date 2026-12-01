"""Part 3 of Cycle 19 forensic audit (strictly <= 2026-04-30):
  1. Seed-by-seed (16 seeds) Top 5% tradable+1m consistency.
  2. Pure-numpy degree-2 polynomial proxy of `ens` fit on TR ONLY (using spr_600, sig_s, ret_5m, ret_10m, imb_600).
  3. Partial regression: does `ens` add ANYTHING over `spr_600` + `ret_5m` (fade) on Mar-Apr?
  4. Month-by-month check of 'BUY LONG when spr_600 >= 4.93c' across Nov-Feb (TR) and Mar-Apr (VA),
     plus 'FADE 5m drop (ret_5m <= -50c) when spr_600 >= 4c' benchmark.
  5. Check April 2026 daily spread vs vol & depth (bs/az) to explain why spr stayed 3.57c in April.
"""
import glob, math, os
import numpy as np
import pandas as pd

BASE = r"D:\0dte\ibkr_analysis\anatomy"
SEEDS_DIR = os.path.join(BASE, "colab_cycle8", "cycle17_seeds")
NPZ_PATH = os.path.join(BASE, "colab_cycle8", "cycle8_data.npz")
ENS_CSV = os.path.join(SEEDS_DIR, "cycle19_ens16_preds.csv")

def cl_t(vals, dates_arr):
    s = pd.Series(vals).groupby(dates_arr).sum()
    n = len(s)
    if n < 2:
        return np.nan
    sd = s.std(ddof=1)
    return float(s.mean() / (sd / math.sqrt(n))) if sd > 0 else np.nan

def pick_tradable(df_sub, min_e=585, max_e=914, hold=15):
    picks = []
    for d, g in df_sub.groupby("date", sort=True):
        g = g.sort_values("e")
        nxt = -1
        for idx, row in g.iterrows():
            ev = int(row["e"])
            if ev < min_e or ev > max_e or ev < nxt:
                continue
            picks.append(idx)
            nxt = ev + 1 + hold
    return df_sub.loc[picks]

def main():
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

    r1 = np.diff(mid_raw, axis=1, prepend=mid_raw[:, :1])
    c1 = np.cumsum(r1, axis=1)
    c2 = np.cumsum(r1 ** 2, axis=1)
    W = 300
    m1 = (c1 - np.pad(c1, ((0, 0), (W, 0)))[:, :S]) / W
    m2 = (c2 - np.pad(c2, ((0, 0), (W, 0)))[:, :S]) / W
    sig = np.maximum(np.sqrt(np.maximum(m2 - m1 ** 2, 0.0)), 0.004)
    bs = np.maximum(bs_raw, 1.0)
    az = np.maximum(az_raw, 1.0)
    imb = (bs - az) / (bs + az)
    spr_cs = np.cumsum(sprc, axis=1)
    imb_cs = np.cumsum(imb, axis=1)

    df = pd.read_csv(ENS_CSV)
    df = df[df["date"] <= "2026-04-30"].copy().reset_index(drop=True)
    n = len(df)
    d_arr = df["date"].map(di).to_numpy()
    s_arr = (df["e"].to_numpy() - 570) * 60

    spr_600 = np.empty(n); spr_60 = np.empty(n); sig_s = np.empty(n); imb_600 = np.empty(n)
    ret_1m = np.empty(n); ret_5m = np.empty(n); ret_10m = np.empty(n)
    mv15 = np.empty(n); mv_lag15 = np.empty(n)
    for k in range(n):
        i = d_arr[k]; s = s_arr[k]
        spr_600[k] = (spr_cs[i, s] - (spr_cs[i, s - 600] if s >= 600 else 0)) / 600.0
        spr_60[k] = (spr_cs[i, s] - spr_cs[i, s - 60]) / 60.0
        imb_600[k] = (imb_cs[i, s] - (imb_cs[i, s - 600] if s >= 600 else 0)) / 600.0
        sig_s[k] = sig[i, s] * 100.0
        m0 = mid_cl[i, s]
        ret_1m[k] = (m0 / mid_cl[i, s - 60] - 1.0) * 68000.0
        ret_5m[k] = (m0 / mid_cl[i, s - 300] - 1.0) * 68000.0
        ret_10m[k] = (m0 / mid_cl[i, s - 600] - 1.0) * 68000.0
        mv15[k] = (mid_cl[i, min(s + 900, S - 1)] / m0 - 1.0) * 68000.0
        m1m = mid_cl[i, min(s + 60, S - 1)]
        mv_lag15[k] = (mid_cl[i, min(s + 960, S - 1)] / m1m - 1.0) * 68000.0

    df["spr_600"] = spr_600; df["spr_60"] = spr_60; df["sig_s"] = sig_s; df["imb_600"] = imb_600
    df["ret_1m"] = ret_1m; df["ret_5m"] = ret_5m; df["ret_10m"] = ret_10m
    df["mv15"] = mv15; df["mv_lag15"] = mv_lag15; df["ym"] = df["date"].str.slice(0, 7)

    tr = df[df["date"] <= "2026-02-28"].copy()
    va = df[df["date"] >= "2026-03-01"].copy()

    # 1. SEED-BY-SEED ON TOP 5% TRADABLE+1m
    print("=== 1. ALL 16 INDIVIDUAL SEEDS ON TOP 5% TRADABLE+1m (Mar-Apr) ===")
    seed_files = sorted(glob.glob(os.path.join(SEEDS_DIR, "cycle17_preds_seed*.csv")))
    pos_all = 0; pos_trd = 0
    for sf in seed_files:
        sd = int(os.path.basename(sf).replace("cycle17_preds_seed", "").replace(".csv", ""))
        sdf = pd.read_csv(sf)
        sdf = sdf[sdf["date"] <= "2026-04-30"].copy()
        tr_m = sdf["date"] <= "2026-02-28"
        st = sdf.loc[tr_m, "flow_900"].std()
        sdf["z"] = sdf["flow_900"] / st
        c5 = float(sdf.loc[tr_m, "z"].abs().quantile(0.95))
        va_s = sdf[sdf["date"] >= "2026-03-01"].merge(va[["date", "e", "mv15", "mv_lag15"]], on=["date", "e"], how="inner")
        top5 = va_s[va_s["z"].abs() >= c5]
        m_all = (np.sign(top5["z"]) * top5["mv15"]).mean()
        t_all = cl_t(np.sign(top5["z"]) * top5["mv15"], top5["date"])
        tk = pick_tradable(top5)
        m_lag = (np.sign(tk["z"]) * tk["mv_lag15"]).mean()
        t_lag = cl_t(np.sign(tk["z"]) * tk["mv_lag15"], tk["date"])
        if m_all > 0: pos_all += 1
        if m_lag > 0: pos_trd += 1
        print(f"  seed {sd:2d}: TR_mu={sdf.loc[tr_m,'z'].mean():+.3f} VA_mu={va_s['z'].mean():+.3f} | "
              f"all5%={m_all:+5.1f}c(t{t_all:+4.2f}) | trd+1m n={len(tk):3d}(%L={(tk.z>0).mean()*100:3.0f}%) {m_lag:+5.1f}c(t{t_lag:+4.2f})")
    print(f"  Summary: all-min top5% positive = {pos_all}/16 | tradable+1m top5% positive = {pos_trd}/16")

    # 2. SIMPLE RULE MONTH-BY-MONTH (Nov-Feb TR AND Mar-Apr VA): 'BUY LONG when spr_600 >= 4.93c' & 'FADE 5m drop'
    c_spr05 = float(tr["spr_600"].quantile(0.95))
    print(f"\n=== 2. TRIVIAL RULES MONTH-BY-MONTH (cut spr_600={c_spr05:.2f}c from TR) ===")
    for ym, g in df.groupby("ym"):
        s_spr = g[g["spr_600"] >= c_spr05]
        tk_spr = pick_tradable(s_spr)
        # Also fade 5m return (top 5% |ret_5m| from TR)
        c_r5 = float(tr["ret_5m"].abs().quantile(0.95))
        s_r5 = g[g["ret_5m"].abs() >= c_r5]
        tk_r5 = pick_tradable(s_r5)
        # Combined: spr_600 >= 4c AND ret_5m <= -30c (buy wide-spread dip)
        s_dip = g[(g["spr_600"] >= 4.0) & (g["ret_5m"] <= -30.0)]
        tk_dip = pick_tradable(s_dip)
        print(f"  {ym}: spr>=4.93c trd+1m n={len(tk_spr):2d} {tk_spr.mv_lag15.mean() if len(tk_spr) else np.nan:+6.1f}c | "
              f"fade5m trd+1m n={len(tk_r5):2d} {(-np.sign(tk_r5.ret_5m)*tk_r5.mv_lag15).mean() if len(tk_r5) else np.nan:+6.1f}c | "
              f"wide-dip(spr>=4,r5<=-30) n={len(tk_dip):2d} {tk_dip.mv_lag15.mean() if len(tk_dip) else np.nan:+6.1f}c")

    # Pooled TR vs VA for these trivial rules:
    for lbl, sub in [("TR (Nov-Feb)", tr), ("VA (Mar-Apr)", va)]:
        tk_spr = pick_tradable(sub[sub["spr_600"] >= c_spr05])
        c_r5 = float(tr["ret_5m"].abs().quantile(0.95))
        tk_r5 = pick_tradable(sub[sub["ret_5m"].abs() >= c_r5])
        tk_dip = pick_tradable(sub[(sub["spr_600"] >= 4.0) & (sub["ret_5m"] <= -30.0)])
        print(f"  POOLED {lbl}: spr>=4.93c n={len(tk_spr):3d} {tk_spr.mv_lag15.mean():+5.1f}c(t{cl_t(tk_spr.mv_lag15, tk_spr.date):+4.2f}) | "
              f"fade5m n={len(tk_r5):3d} {(-np.sign(tk_r5.ret_5m)*tk_r5.mv_lag15).mean():+5.1f}c(t{cl_t(-np.sign(tk_r5.ret_5m)*tk_r5.mv_lag15, tk_r5.date):+4.2f}) | "
              f"wide-dip n={len(tk_dip):3d} {tk_dip.mv_lag15.mean():+5.1f}c(t{cl_t(tk_dip.mv_lag15, tk_dip.date):+4.2f})")

    # 3. PARTIAL REGRESSION ON MAR-APR: DOES `ens` ADD ANYTHING ABOVE `spr_600` AND `ret_5m`?
    print("\n=== 3. INCREMENTAL ALPHA TEST ON MAR-APR (ALL MINUTES, mv15 & mv_lag15) ===")
    # Regress ens on [1, spr_600, spr_60, sig_s, ret_1m, ret_5m, ret_10m] ON MAR-APR (in-sample upper bound of simple-rule overlap!)
    # AND regress mv_lag15 on [1, ens, spr_600, ret_5m, ret_10m] (day-clustered SE via daily cross-products)
    X_cols = ["spr_600", "spr_60", "sig_s", "ret_1m", "ret_5m", "ret_10m"]
    # Standardize on VA for clear beta comparison
    Xv = np.column_stack([np.ones(len(va))] + [(va[c].to_numpy() - va[c].mean()) / va[c].std() for c in X_cols])
    ev = (va["ens"].to_numpy() - va["ens"].mean()) / va["ens"].std()
    b_ev, *_ = np.linalg.lstsq(Xv, ev, rcond=None)
    ev_hat = Xv @ b_ev
    ev_res = ev - ev_hat
    r2_va_in = 1.0 - np.var(ev_res) / np.var(ev)
    print(f"  In-sample VA linear R^2 explaining `ens` from 6 simple features ({','.join(X_cols)}): R^2={r2_va_in*100:.1f}%, corr={np.corrcoef(ev_hat, ev)[0,1]:+.3f}")
    # Compare raw ens vs orthogonalized residual (ens orthogonal to spr_600 + ret_5m + sig_s!)
    va["ens_orth"] = ev_res
    va["ens_simp"] = ev_hat
    for nm, col in [("Raw `ens` (z)", "ens"), ("6-feat linear combo in VA (`ens_simp`)", "ens_simp"), ("Orthogonal residual (`ens` perp 6-feat)", "ens_orth")]:
        c05 = float(va[col].abs().quantile(0.95))
        s = va[va[col].abs() >= c05]
        tk = pick_tradable(s)
        m_a = (np.sign(s[col]) * s["mv15"]).mean(); t_a = cl_t(np.sign(s[col]) * s["mv15"], s["date"])
        m_t = (np.sign(tk[col]) * tk["mv_lag15"]).mean(); t_t = cl_t(np.sign(tk[col]) * tk["mv_lag15"], tk["date"])
        print(f"  {nm:40s} top5%(VA) | all: n={len(s):3d} {m_a:+5.1f}c(t{t_a:+4.2f}) | trd+1m: n={len(tk):3d} {m_t:+5.1f}c(t{t_t:+4.2f})")

    # 4. CHECK APRIL 2026 DAILY SPREAD vs DEPTH (why did spread stay 3.57c when vol dropped?)
    print("\n=== 4. APRIL 2026 SPREAD vs DEPTH AUDIT (comparing Jan vs Apr) ===")
    for ym in ["2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04"]:
        idxs = [i for i, d in enumerate(dates) if d.startswith(ym)]
        sc = sprc[idxs, 900:22500]
        b_s = bs_raw[idxs, 900:22500]
        a_s = az_raw[idxs, 900:22500]
        # Quantiles of sprc
        q25, q50, q75, q90, q95 = np.percentile(sc, [25, 50, 75, 90, 95])
        print(f"  {ym}: spr quantiles [25/50/75/90/95]={q25:.0f}/{q50:.0f}/{q75:.0f}/{q90:.0f}/{q95:.0f}c | "
              f"med_bs={np.median(b_s):.0f} med_az={np.median(a_s):.0f} | %zero_size={((b_s==0)|(a_s==0)).mean()*100:.2f}%")

if __name__ == "__main__":
    main()
