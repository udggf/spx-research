"""Deep forensic follow-up on Cycle 19 (Mar-Apr 2026 ONLY — strictly <= 2026-04-30).
Investigates:
  1. Monthly & daily SPY 1-second spread (sprc) & vol (sig) regime shift (Nov 2025 - Apr 2026).
  2. EXACT mechanism of `ens`: 2D surface of ens(ret_5m, spr_600s) and ens(ret_5m, log_sig) on TR vs VA;
     non-linear (GBR / RF / poly) R^2 explaining `ens` fit on TR only;
     what `ens` does on long vs short signals (and why %long jumped from 47% on TR to 75% on VA).
  3. Exact breakdown of spr_600s alone, fade-5m alone, and (spr_600s + fade-5m) on Mar-Apr tradable+1m
     and at the exact 1m, 5m, 15m, 30m, 60m horizons (to test the reviewer's horizon-growth clue).
  4. Seed-by-seed consistency on Top 5% tradable+1m (all 16 seeds individually) + training log audit.
  5. Stub-quote / spread-at-decision-second vs spread-in-600s-window audit, plus time-of-day breakdown.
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

    # Clean mid (carrying forward spr > $0.20)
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

    # 1. MONTHLY & BOUNDARY SPREAD REGIME AUDIT
    print("=== 1. MONTHLY SPREAD (sprc) & VOLATILITY REGIME AUDIT (Nov 2025 - Apr 2026) ===")
    r1 = np.diff(mid_raw, axis=1, prepend=mid_raw[:, :1])
    c1 = np.cumsum(r1, axis=1)
    c2 = np.cumsum(r1 ** 2, axis=1)
    W = 300
    m1 = (c1 - np.pad(c1, ((0, 0), (W, 0)))[:, :S]) / W
    m2 = (c2 - np.pad(c2, ((0, 0), (W, 0)))[:, :S]) / W
    sig = np.maximum(np.sqrt(np.maximum(m2 - m1 ** 2, 0.0)), 0.004)

    day_rows = []
    for i, d in enumerate(dates):
        sc = sprc[i, 900:22500]  # 09:45..15:45
        day_rows.append({
            "date": d, "ym": d[:7],
            "mean_spr": sc.mean(), "med_spr": np.median(sc),
            "p1c": (sc == 1).mean() * 100, "p2_5c": ((sc >= 2) & (sc <= 5)).mean() * 100,
            "pgt5c": (sc > 5).mean() * 100, "pgt20c": (sc > 20).mean() * 100,
            "mean_sig": sig[i, 900:22500].mean() * 100,  # cents/s
            "day_ret": (mid_cl[i, 22500] / mid_cl[i, 900] - 1.0) * 100.0,
        })
    ddf = pd.DataFrame(day_rows)
    for ym, g in ddf.groupby("ym"):
        print(f"  {ym} (days={len(g):2d}): mean_spr={g.mean_spr.mean():.2f}c, med={g.med_spr.median():.1f}c | "
              f"==1c:{g.p1c.mean():5.1f}%, 2-5c:{g.p2_5c.mean():5.1f}%, >5c:{g.pgt5c.mean():5.2f}%, >20c:{g.pgt20c.mean():.3f}% | "
              f"sig={g.mean_sig.mean():.2f}c/s | SPY_day={g.day_ret.mean():+.3f}%/d")

    print("\n  Check exact transition dates around Feb-Mar 2026 (daily mean_spr, ==1c%, >5c%):")
    sub_trans = ddf[(ddf["date"] >= "2026-02-10") & (ddf["date"] <= "2026-03-20")]
    for _, r in sub_trans.iterrows():
        print(f"    {r['date']}: mean_spr={r['mean_spr']:5.2f}c, ==1c:{r['p1c']:5.1f}%, >5c:{r['pgt5c']:5.2f}%, sig={r['mean_sig']:.2f}c/s, SPY={r['day_ret']:+.2f}%")

    # Load ensemble predictions strictly <= 2026-04-30
    df = pd.read_csv(ENS_CSV)
    df = df[df["date"] <= "2026-04-30"].copy().reset_index(drop=True)
    assert df["date"].max() <= "2026-04-30"

    # Compute features & multi-horizon clean outcomes
    n = len(df)
    d_arr = df["date"].map(di).to_numpy()
    s_arr = (df["e"].to_numpy() - 570) * 60

    spr_at_s = np.empty(n)
    spr_600 = np.empty(n)
    spr_60 = np.empty(n)
    sig_s = np.empty(n)
    ret_1m = np.empty(n)
    ret_5m = np.empty(n)
    ret_10m = np.empty(n)
    mv1 = np.empty(n)
    mv5 = np.empty(n)
    mv15 = np.empty(n)
    mv30 = np.empty(n)
    mv60 = np.empty(n)
    mv_lag15 = np.empty(n)
    mv_lag60 = np.empty(n)
    imb_600 = np.empty(n)
    bs = np.maximum(bs_raw, 1.0)
    az = np.maximum(az_raw, 1.0)
    imb = (bs - az) / (bs + az)
    spr_cs = np.cumsum(sprc, axis=1)
    imb_cs = np.cumsum(imb, axis=1)

    for k in range(n):
        i = d_arr[k]
        s = s_arr[k]
        spr_at_s[k] = sprc[i, s]
        spr_600[k] = (spr_cs[i, s] - (spr_cs[i, s - 600] if s >= 600 else 0)) / 600.0
        spr_60[k] = (spr_cs[i, s] - spr_cs[i, s - 60]) / 60.0
        imb_600[k] = (imb_cs[i, s] - (imb_cs[i, s - 600] if s >= 600 else 0)) / 600.0
        sig_s[k] = sig[i, s] * 100.0  # cents/s
        m0 = mid_cl[i, s]
        ret_1m[k] = (m0 / mid_cl[i, s - 60] - 1.0) * 68000.0
        ret_5m[k] = (m0 / mid_cl[i, s - 300] - 1.0) * 68000.0
        ret_10m[k] = (m0 / mid_cl[i, s - 600] - 1.0) * 68000.0
        mv1[k] = (mid_cl[i, min(s + 60, S - 1)] / m0 - 1.0) * 68000.0
        mv5[k] = (mid_cl[i, min(s + 300, S - 1)] / m0 - 1.0) * 68000.0
        mv15[k] = (mid_cl[i, min(s + 900, S - 1)] / m0 - 1.0) * 68000.0
        mv30[k] = (mid_cl[i, min(s + 1800, S - 1)] / m0 - 1.0) * 68000.0
        mv60[k] = (mid_cl[i, min(s + 3600, S - 1)] / m0 - 1.0) * 68000.0
        m1m = mid_cl[i, min(s + 60, S - 1)]
        mv_lag15[k] = (mid_cl[i, min(s + 960, S - 1)] / m1m - 1.0) * 68000.0
        mv_lag60[k] = (mid_cl[i, min(s + 3660, S - 1)] / m1m - 1.0) * 68000.0

    df["spr_at_s"] = spr_at_s
    df["spr_600"] = spr_600
    df["spr_60"] = spr_60
    df["imb_600"] = imb_600
    df["sig_s"] = sig_s
    df["ret_1m"] = ret_1m
    df["ret_5m"] = ret_5m
    df["ret_10m"] = ret_10m
    df["mv1"] = mv1
    df["mv5"] = mv5
    df["mv15"] = mv15
    df["mv30"] = mv30
    df["mv60"] = mv60
    df["mv_lag15"] = mv_lag15
    df["mv_lag60"] = mv_lag60
    df["ym"] = df["date"].str.slice(0, 7)

    tr = df[df["date"] <= "2026-02-28"].copy()
    va = df[df["date"] >= "2026-03-01"].copy()
    cut10 = float(tr["ens"].abs().quantile(0.90))
    cut05 = float(tr["ens"].abs().quantile(0.95))

    # 2. WHY DID `ens` SHIFT +0.18 IN MAR-APR AND FLIP corr(ret_5m)?
    print("\n=== 2. MECHANISM OF `ens`: MONTHLY `ens` MEAN & 2D SURFACE OF ens(ret_5m, spr_600) ===")
    for ym, g in df.groupby("ym"):
        t5 = g[g["ens"].abs() >= cut05]
        print(f"  {ym}: ens_mean={g.ens.mean():+.4f} sd={g.ens.std():.4f} %L={(g.ens>0).mean()*100:5.1f}% | "
              f"top5% share={len(t5)/len(g)*100:4.2f}% (%L={(t5.ens>0).mean()*100 if len(t5) else 0:5.1f}%) | "
              f"mean_spr600={g.spr_600.mean():.2f}c | corr(ens,ret5m)={g.ens.corr(g.ret_5m):+.3f} corr(ens,spr600)={g.ens.corr(g.spr_600):+.3f}")

    # 2D surface: mean(ens) by spr_600 bucket x ret_5m bucket on TR and VA
    for lbl, sub in [("TR (Nov-Feb)", tr), ("VA (Mar-Apr)", va)]:
        print(f"\n  Mean `ens` on {lbl} by spr_600 bucket x ret_5m sign/magnitude:")
        sb = pd.cut(sub["spr_600"], [0, 2.0, 3.0, 4.0, 6.0, 100.0])
        rb = pd.cut(sub["ret_5m"], [-1e9, -50, -10, 10, 50, 1e9])
        piv = sub.pivot_table(index=sb, columns=rb, values="ens", aggfunc="mean", observed=False)
        cnt = sub.pivot_table(index=sb, columns=rb, values="ens", aggfunc="count", observed=False)
        for idx in piv.index:
            cells = []
            for col in piv.columns:
                v = piv.loc[idx, col]
                c = cnt.loc[idx, col]
                cells.append(f"{v:+.2f}({c:4d})" if pd.notna(v) and c > 0 else "   -  (   0)")
            print(f"    spr {str(idx):14s} | " + " | ".join(cells))

    # 3. NON-LINEAR EXPLAINABILITY OF `ens` (Decision Tree / GBR fit on TR ONLY vs VA!)
    print("\n=== 3. NON-LINEAR EXPLAINABILITY OF `ens` (fit on TR ONLY, evaluated on Mar-Apr) ===")
    try:
        from sklearn.ensemble import HistGradientBoostingRegressor
        fcols = ["spr_at_s", "spr_600", "spr_60", "sig_s", "ret_1m", "ret_5m", "ret_10m", "imb_600", "e"]
        gbr = HistGradientBoostingRegressor(max_depth=4, max_iter=150, learning_rate=0.05, random_state=42)
        gbr.fit(tr[fcols], tr["ens"])
        p_tr = gbr.predict(tr[fcols])
        p_va = gbr.predict(va[fcols])
        r2_tr = 1.0 - np.var(tr["ens"] - p_tr) / np.var(tr["ens"])
        r2_va = 1.0 - np.var(va["ens"] - p_va) / np.var(va["ens"])
        corr_va = np.corrcoef(p_va, va["ens"])[0, 1]
        print(f"  9-feature GBR explaining `ens` (fit TR only): R^2(TR)={r2_tr*100:.1f}%, R^2(VA)={r2_va*100:.1f}%, corr(VA)={corr_va:+.3f}")
        print(f"  GBR predicted VA mean={p_va.mean():+.4f} vs actual ens VA mean={va['ens'].mean():+.4f}")

        # Test GBR proxy vs residual on VA!
        va["gbr_hat"] = p_va
        va["gbr_res"] = va["ens"] - p_va
        tr["gbr_hat"] = p_tr
        tr["gbr_res"] = tr["ens"] - p_tr
        for name, col in [("Full `ens`", "ens"), ("9-feat GBR proxy", "gbr_hat"), ("Residual `ens - gbr`", "gbr_res")]:
            c05 = float(tr[col].abs().quantile(0.95))
            c10 = float(tr[col].abs().quantile(0.90))
            for qn, c in [("top10%", c10), ("top5%", c05)]:
                s = va[va[col].abs() >= c]
                sgn = np.sign(s[col])
                am = (sgn * s["mv15"]).mean()
                at = cl_t(sgn * s["mv15"], s["date"])
                tk = pick_tradable(s)
                tsgn = np.sign(tk[col])
                tm = (tsgn * tk["mv_lag15"]).mean()
                tt = cl_t(tsgn * tk["mv_lag15"], tk["date"])
                print(f"    {name:22s} {qn:6s} | all: n={len(s):4d} {am:+5.1f}c (t {at:+5.2f}) | trd+1m: n={len(tk):3d} {tm:+5.1f}c (t {tt:+5.2f}) | %L={(s[col]>0).mean()*100:4.1f}%")
    except Exception as ex:
        print(f"  sklearn skipped: {ex}")

    # 4. HORIZON CURVE (1m, 5m, 15m, 30m, 60m) & LONG vs SHORT SPLIT
    print("\n=== 4. HORIZON CURVE (1m -> 60m) & LONG vs SHORT SPLIT ON MAR-APR ===")
    va5 = va[va["ens"].abs() >= cut05].copy()
    va5_trd = pick_tradable(va5)
    for lbl, sub in [("Top 5% ALL-MIN", va5), ("Top 5% TRADABLE+1m", va5_trd),
                     ("Top 5% TRADABLE LONG only", va5_trd[va5_trd["ens"] > 0]),
                     ("Top 5% TRADABLE SHORT only", va5_trd[va5_trd["ens"] < 0])]:
        sgn = np.sign(sub["ens"])
        vals = [f"{h}:{(sgn*sub[col]).mean():+5.1f}c(t{cl_t(sgn*sub[col], sub['date']):+4.2f})"
                for h, col in [("1m","mv1"),("5m","mv5"),("15m","mv15"),("lag15","mv_lag15"),("30m","mv30"),("60m","mv60")]]
        print(f"  {lbl:28s} (n={len(sub):3d}): " + " | ".join(vals))

    # Also check spr_600 ALONE (always LONG when spr_600 >= TR 95th pctile!)
    c_spr05 = float(tr["spr_600"].quantile(0.95))
    c_spr10 = float(tr["spr_600"].quantile(0.90))
    print(f"\n  SIMPLE BENCHMARK: 'GO LONG WHENEVER spr_600 >= TR pctile' (cut10={c_spr10:.2f}c, cut05={c_spr05:.2f}c):")
    for qn, c in [("top10%", c_spr10), ("top5%", c_spr05)]:
        s = va[va["spr_600"] >= c]
        tk = pick_tradable(s)
        print(f"    spr_600 {qn:6s} | all: n={len(s):4d} {s.mv15.mean():+5.1f}c (t {cl_t(s.mv15, s['date']):+5.2f}) | "
              f"trd+1m: n={len(tk):3d} {tk.mv_lag15.mean():+5.1f}c (t {cl_t(tk.mv_lag15, tk['date']):+5.2f}) | "
              f"1m:{tk.mv1.mean():+4.1f}c 5m:{tk.mv5.mean():+4.1f}c 30m:{tk.mv30.mean():+5.1f}c 60m:{tk.mv60.mean():+5.1f}c")

    # And check spr_600 residualized OUT of ens (does ens work inside tight-spread vs wide-spread minutes?)
    print("\n  STRATIFIED BY DECISION-SECOND & 600s SPREAD (Top 5% tradable+1m):")
    for desc, m in [
        ("spr_at_s <= 2c", va5_trd["spr_at_s"] <= 2),
        ("spr_at_s 3-5c", (va5_trd["spr_at_s"] >= 3) & (va5_trd["spr_at_s"] <= 5)),
        ("spr_at_s > 5c", va5_trd["spr_at_s"] > 5),
        ("spr_600 <= 3.5c", va5_trd["spr_600"] <= 3.5),
        ("spr_600 3.5-5.0c", (va5_trd["spr_600"] > 3.5) & (va5_trd["spr_600"] <= 5.0)),
        ("spr_600 > 5.0c", va5_trd["spr_600"] > 5.0),
    ]:
        s = va5_trd[m]
        if len(s) == 0:
            print(f"    {desc:18s}: n=0")
            continue
        sgn = np.sign(s["ens"])
        print(f"    {desc:18s}: n={len(s):3d} (%L={(s.ens>0).mean()*100:4.0f}%) | mv_lag15={(sgn*s.mv_lag15).mean():+6.1f}c (t {cl_t(sgn*s.mv_lag15, s['date']):+5.2f})")

    # 5. TIME OF DAY BREAKDOWN (Top 5% tradable+1m)
    print("\n=== 5. TIME-OF-DAY BREAKDOWN (Top 5% tradable+1m, NY time) ===")
    bins = [(585, 630, "09:45-10:29"), (630, 690, "10:30-11:29"), (690, 750, "11:30-12:29"),
            (750, 810, "12:30-13:29"), (810, 870, "13:30-14:29"), (870, 915, "14:30-15:14")]
    for lo, hi, lbl in bins:
        s = va5_trd[(va5_trd["e"] >= lo) & (va5_trd["e"] < hi)]
        sgn = np.sign(s["ens"])
        print(f"  {lbl}: n={len(s):3d} (%L={(s.ens>0).mean()*100:4.0f}%) | mv_lag15={(sgn*s.mv_lag15).mean():+6.1f}c (t {cl_t(sgn*s.mv_lag15, s['date']):+5.2f}) | mean_spr600={s.spr_600.mean():.2f}c")

    # 6. ALL 16 INDIVIDUAL SEEDS ON TOP 5% TRADABLE+1m (Mar-Apr)
    print("\n=== 6. SEED-BY-SEED AUDIT ON TOP 5% TRADABLE+1m (Mar-Apr, each seed standardized on TR) ===")
    seed_files = sorted(glob.glob(os.path.join(SEEDS_DIR, "cycle17_preds_seed*.csv")))
    pos_seeds = 0
    for sf in seed_files:
        sd = int(os.path.basename(sf).replace("cycle17_preds_seed", "").replace(".csv", ""))
        sdf = pd.read_csv(sf)
        sdf = sdf[sdf["date"] <= "2026-04-30"].copy()
        tr_m = sdf["date"] <= "2026-02-28"
        st = sdf.loc[tr_m, "pred15"].std()
        sdf["z"] = sdf["pred15"] / st
        c5 = float(sdf.loc[tr_m, "z"].abs().quantile(0.95))
        va_s = sdf[sdf["date"] >= "2026-03-01"].merge(va[["date", "e", "mv15", "mv_lag15"]], on=["date", "e"], how="inner")
        top5 = va_s[va_s["z"].abs() >= c5]
        tk = pick_tradable(top5)
        sgn = np.sign(tk["z"])
        m_lag = (sgn * tk["mv_lag15"]).mean()
        t_lag = cl_t(sgn * tk["mv_lag15"], tk["date"])
        if m_lag > 0:
            pos_seeds += 1
        print(f"  seed {sd:2d}: TR_mean={sdf.loc[tr_m,'z'].mean():+.3f} VA_mean={va_s['z'].mean():+.3f} | "
              f"top5% trd+1m n={len(tk):3d} (%L={(tk.z>0).mean()*100:4.0f}%) | {m_lag:+5.1f}c (t {t_lag:+5.2f})")
    print(f"  Summary: {pos_seeds}/16 individual seeds positive on Top 5% tradable+1m")

if __name__ == "__main__":
    main()
