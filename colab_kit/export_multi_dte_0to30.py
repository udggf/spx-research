"""
Export COMPLETE Multi-DTE (0DTE, 2-5 DTE, 14-30 DTE) x 16-Action Auto-Exit Dataset
to D:\\0dte\\colab_kit\\spx_multi_dte_0to30_2022_2025.parquet.

Zero files written to C:. Strictly < 2025-11-01 (79 sealed nights untouched).
Reuses all 37 rich ALL-DATA 1m columns from spx_0dte_1m_2022_2025.parquet and adds 16 strictly causal
(t+1 entry delay) real option targets spanning 0DTE, 2-5 DTE, and 14-30 DTE with multiple TP/SL horizons!
"""
import os
import warnings
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

warnings.filterwarnings("ignore")

ROOT = r"D:\0dte\market_data"
HF = os.path.join(ROOT, "hf_gemini")
OUT_DIR = r"D:\0dte\colab_kit"


def sim_long_tpsl(px_arr, entry_px, tp, sl):
    """1m bar-by-bar fixed TP / SL / time-stop exit."""
    for px in px_arr:
        if np.isnan(px) or px <= 0:
            continue
        r = px / entry_px - 1.0
        if r >= tp or r <= sl:
            return float(px)
    v = px_arr[~np.isnan(px_arr)]
    return float(v[-1]) if len(v) else float(entry_px)


def sim_credit_tpsl(s_arr, l_arr, init_cred, width, s_end, k_s, k_l, is_put, tp_frac=0.50, sl_mult=1.50):
    last_deb = None
    for ps, pl in zip(s_arr, l_arr):
        if np.isnan(ps):
            continue
        pl_v = 0.0 if np.isnan(pl) else float(pl)
        deb = max(0.0, min(width, float(ps) - pl_v))
        last_deb = deb
        if deb <= (1.0 - tp_frac) * init_cred:
            return init_cred - deb
        if deb >= (1.0 + sl_mult) * init_cred:
            return init_cred - deb
    intr = (max(0.0, k_s - s_end) - max(0.0, k_l - s_end)) if is_put else (max(0.0, s_end - k_s) - max(0.0, s_end - k_l))
    eod_deb = max(intr, last_deb) if (last_deb is not None and abs(last_deb - intr) < 0.5) else intr
    return init_cred - min(width, max(0.0, eod_deb))


def compute_14_30_dte_daily_targets():
    """
    Compute 4 daily real-bid/ask 14-30 DTE SPX-scaled targets (2022-01..2025-10) from spy_oi_by_strike_kaggle.parquet:
      a12_21d_call_deb_5d : 60d/30d Call Debit (+40% TP / -30% SL / 5 trading days)
      a13_21d_put_deb_5d  : 60d/30d Put Debit  (+40% TP / -30% SL / 5 trading days)
      a14_21d_sell_pcs_7d : 25d/5d Wide Put Credit (+50% TP / -150% SL / 7 trading days)
      a15_21d_sell_ccs_7d : 25d/5d Wide Call Credit (+50% TP / -150% SL / 7 trading days)
    Uses 50% bid/ask spread crossing + IBKR SPX 2-leg comm ($6.40) scaled 10x from SPY!
    """
    print("1/3 Computing real bid/ask 14-30 DTE targets from 21M-row SPY OI chain (2022-2025-10)...")
    pf = pq.ParquetFile(os.path.join(HF, "batch4", "spy_oi_by_strike_kaggle.parquet"))
    chunks = []
    for rg in range(pf.num_row_groups):
        t = pf.read_row_group(rg, columns=["date", "expiry", "strike", "right", "bid", "ask", "delta"]).to_pandas()
        t = t[(t["date"] >= "2022-01-01") & (t["date"] <= "2025-10-31")]
        if len(t) == 0:
            continue
        dte = (pd.to_datetime(t["expiry"]) - pd.to_datetime(t["date"])).dt.days
        t["dte"] = dte.astype(np.int16)
        t = t[(t["dte"] >= 5) & (t["dte"] <= 35) & (t["ask"] >= t["bid"]) & (t["bid"] >= 0)]
        if len(t):
            chunks.append(t)
    opt = pd.concat(chunks, ignore_index=True)
    dates = sorted(opt["date"].unique())
    exps_d = {}
    for d, e, dt_ in opt[["date", "expiry", "dte"]].drop_duplicates().itertuples(index=False):
        exps_d.setdefault(d, []).append((e, int(dt_)))
    ql = {}
    for (d, e), g in opt.groupby(["date", "expiry"], sort=False):
        ql[(d, e)] = {(r, float(k)): (float(b), float(a), float(dl))
                      for r, k, b, a, dl in zip(g["right"], g["strike"], g["bid"], g["ask"], g["delta"])}

    def pick_d(sub, right, tgt_d):
        bk, bd = None, 999.0
        for (r, k), (b, a, dl) in sub.items():
            if r == right and a > 0:
                df_ = abs(abs(dl) - tgt_d)
                if df_ < bd:
                    bd, bk = df_, k
        return bk

    def fpx(b, a, side):
        m = 0.5 * (b + a); h = 0.5 * (a - b)
        return m + 0.5 * h if side == "buy" else max(0.0, m - 0.5 * h)

    res = {}
    for i, d in enumerate(dates):
        if d not in exps_d or i + 1 >= len(dates):
            continue
        cands = sorted([(abs(dt_ - 21), dt_, e) for e, dt_ in exps_d[d] if 14 <= dt_ <= 30])
        if not cands:
            continue
        exp = cands[0][2]
        sub0 = ql.get((d, exp), {})

        def sim_2leg(legs, is_credit, max_days, tp, sl):
            e_cf = 0.0
            for r, k, sgn in legs:
                q = sub0.get((r, k))
                if q is None or q[1] <= 0 or (sgn < 0 and q[0] <= 0):
                    return np.nan
                e_cf += (-sgn) * fpx(q[0], q[1], "buy" if sgn > 0 else "sell")
            init_val = e_cf if is_credit else -e_cf
            if init_val <= 0.10:
                return np.nan
            last_pnl = np.nan
            for step in range(1, min(max_days, len(dates) - 1 - i) + 1):
                dj = dates[i + step]
                subj = ql.get((dj, exp), {})
                x_cf = 0.0
                ok = True
                for r, k, sgn in legs:
                    q = subj.get((r, k))
                    if q is None:
                        ok = False; break
                    x_cf += sgn * fpx(q[0], q[1], "sell" if sgn > 0 else "buy")
                if not ok:
                    continue
                raw = e_cf + x_cf
                last_pnl = raw * 1000.0 - 6.40  # 10x SPY->SPX, $6.40 IBKR 2-leg SPX comm (real bid/ask already in fpx!)
                if is_credit:
                    if raw >= tp * init_val or raw <= -sl * init_val:
                        return last_pnl
                else:
                    if raw >= tp * init_val or raw <= -sl * init_val:
                        return last_pnl
            return last_pnl

        kc1, kc2 = pick_d(sub0, "call", 0.60), pick_d(sub0, "call", 0.30)
        kp1, kp2 = pick_d(sub0, "put", 0.60), pick_d(sub0, "put", 0.30)
        sp1, sp2 = pick_d(sub0, "put", 0.25), pick_d(sub0, "put", 0.05)
        sc1, sc2 = pick_d(sub0, "call", 0.25), pick_d(sub0, "call", 0.05)

        a12 = sim_2leg([("call", kc1, +1), ("call", kc2, -1)], False, 5, 0.40, 0.30) if (kc1 and kc2 and kc2 > kc1) else np.nan
        a13 = sim_2leg([("put", kp1, +1), ("put", kp2, -1)], False, 5, 0.40, 0.30) if (kp1 and kp2 and kp2 < kp1) else np.nan
        a14 = sim_2leg([("put", sp1, -1), ("put", sp2, +1)], True, 7, 0.50, 1.50) if (sp1 and sp2 and sp2 < sp1) else np.nan
        a15 = sim_2leg([("call", sc1, -1), ("call", sc2, +1)], True, 7, 0.50, 1.50) if (sc1 and sc2 and sc2 > sc1) else np.nan
        res[d] = (a12, a13, a14, a15)
    return res


def main():
    base_path = os.path.join(OUT_DIR, "spx_0dte_1m_2022_2025.parquet")
    print(f"Loading existing ALL-DATA 1m panel from {base_path}...")
    spy = pd.read_parquet(base_path)
    all_dates = sorted(spy["d"].unique())
    next_d_map = {all_dates[i]: all_dates[i + 1] for i in range(len(all_dates) - 1)}
    next2_d_map = {all_dates[i]: all_dates[i + 2] for i in range(len(all_dates) - 2)}
    spy_by_d = {d: g.set_index("m")["close"] for d, g in spy.groupby("d", sort=False)}
    s1545_by_d = {d: float(s.loc[s.index <= 945].iloc[-1]) for d, s in spy_by_d.items() if len(s.loc[s.index <= 945])}

    # 1) 14-30 DTE targets (mapped to daily; entered at any 15m bar using EOD real bid/ask proxy)
    dte21_map = compute_14_30_dte_daily_targets()

    # 2) Stream 0DTE AND 2-5 DTE 1m options across 2022-2025-10 for 15-min checkpoints 09:45..15:30 ET (585..930)
    print("2/3 Computing 0DTE (6 actions) + 2-5 DTE (6 actions) at 15-min checkpoints (09:45..15:30 ET)...")
    decision_mins = list(range(585, 931, 15))  # 24 checkpoints/day all day!
    dec_set = set(decision_mins)

    acts = {f"a{k}": {} for k in range(12)}

    for yr in (2022, 2023, 2024, 2025):
        print(f"  Streaming hf_spy_options_{yr}.parquet (DTE 0..6)...")
        pf = pq.ParquetFile(os.path.join(ROOT, f"hf_spy_options_{yr}.parquet"))
        chunks = []
        for rg in range(pf.num_row_groups):
            t = pf.read_row_group(rg, columns=["ts", "expiry", "right", "strike", "close"]).to_pandas()
            ts_ny = t["ts"].dt.tz_convert("America/New_York")
            t["d"] = ts_ny.dt.strftime("%Y-%m-%d")
            t = t[(t["d"] >= f"{yr}-01-01") & (t["d"] <= "2025-10-31")]
            if len(t) == 0:
                continue
            t["exp_s"] = pd.to_datetime(t["expiry"]).dt.strftime("%Y-%m-%d")
            dte = (pd.to_datetime(t["exp_s"]) - pd.to_datetime(t["d"])).dt.days
            t["dte"] = dte.astype(np.int16)
            t = t[(t["dte"] >= 0) & (t["dte"] <= 6)]
            if len(t) == 0:
                continue
            t["m"] = (ts_ny.loc[t.index].dt.hour * 60 + ts_ny.loc[t.index].dt.minute).astype(np.int16)
            t = t[(t["m"] >= 570) & (t["m"] <= 955)]
            chunks.append(t[["d", "exp_s", "dte", "m", "right", "strike", "close"]])
        opt = pd.concat(chunks, ignore_index=True)

        # Build fast lookup by (d, exp_s, right) -> pivoted close DataFrame (only for dates in this year)
        yr_dates = sorted(opt["d"].unique())
        piv_cache = {}
        exps_by_d = {}
        for (d, exp_s), g in opt.groupby(["d", "exp_s"], sort=False):
            dte_v = int(g["dte"].iloc[0])
            exps_by_d.setdefault(d, []).append((dte_v, exp_s))
            oc = g[g["right"] == "C"].pivot_table(index="m", columns="strike", values="close", aggfunc="last").ffill(limit=3)
            op = g[g["right"] == "P"].pivot_table(index="m", columns="strike", values="close", aggfunc="last").ffill(limit=3)
            piv_cache[(d, exp_s)] = (oc, op)

        for d in yr_dates:
            if d not in spy_by_d or d not in exps_by_d or d not in s1545_by_d:
                continue
            sd = spy_by_d[d]
            s1545 = s1545_by_d[d]
            exps = sorted(exps_by_d[d])

            # Pick 0DTE expiry & shortest 2-5 DTE expiry
            exp0 = next((e for dt_, e in exps if dt_ == 0), None)
            exp5 = next((e for dt_, e in exps if 2 <= dt_ <= 6), None)

            nd = next_d_map.get(d)
            nd2 = next2_d_map.get(d)

            # --- 0DTE (6 actions: a0..a5) ---
            if exp0 is not None and (d, exp0) in piv_cache:
                oc, op = piv_cache[(d, exp0)]
                cs, ps = np.array(oc.columns, dtype=float), np.array(op.columns, dtype=float)
                if len(cs) >= 5 and len(ps) >= 5:
                    for t in decision_mins:
                        if t not in sd.index or (t + 1) not in oc.index or (t + 1) not in op.index:
                            continue
                        sp = float(sd.loc[t])
                        kc = cs[np.argmin(np.abs(cs - sp))]
                        kp = ps[np.argmin(np.abs(ps - sp))]
                        ce, pe = oc.at[t + 1, kc], op.at[t + 1, kp]
                        if pd.notna(ce) and ce >= 0.12:
                            c20 = oc[kc].loc[t+2:min(945, t+21)].values
                            c90 = oc[kc].loc[t+2:min(945, t+91)].values
                            if len(c20) >= 3:
                                acts["a0"][(d, t)] = (sim_long_tpsl(c20, ce, 0.25, -0.20) - ce) * 1000.0 - 23.20
                            if len(c90) >= 5:
                                acts["a2"][(d, t)] = (sim_long_tpsl(c90, ce, 0.60, -0.30) - ce) * 1000.0 - 23.20
                        if pd.notna(pe) and pe >= 0.12:
                            p20 = op[kp].loc[t+2:min(945, t+21)].values
                            p90 = op[kp].loc[t+2:min(945, t+91)].values
                            if len(p20) >= 3:
                                acts["a1"][(d, t)] = (sim_long_tpsl(p20, pe, 0.25, -0.20) - pe) * 1000.0 - 23.20
                            if len(p90) >= 5:
                                acts["a3"][(d, t)] = (sim_long_tpsl(p90, pe, 0.60, -0.30) - pe) * 1000.0 - 23.20

                        # 0DTE Credit Spreads (only up to 14:45)
                        if t <= 885:
                            kp1 = ps[np.argmin(np.abs(ps - sp * 0.995))]
                            kp2 = ps[np.argmin(np.abs(ps - (kp1 - 5.0)))]
                            if kp1 > kp2 and (kp1 - kp2) <= 6.0:
                                p_s, p_l = op.at[t+1, kp1], op.at[t+1, kp2]
                                if pd.notna(p_s):
                                    cred = float(p_s) - (0.0 if pd.isna(p_l) else float(p_l))
                                    if cred >= 0.12:
                                        acts["a4"][(d, t)] = sim_credit_tpsl(op[kp1].loc[t+2:945].values, op[kp2].loc[t+2:945].values, cred, kp1-kp2, s1545, kp1, kp2, True) * 1000.0 - 46.40
                            kc1 = cs[np.argmin(np.abs(cs - sp * 1.005))]
                            kc2 = cs[np.argmin(np.abs(cs - (kc1 + 5.0)))]
                            if kc2 > kc1 and (kc2 - kc1) <= 6.0:
                                c_s, c_l = oc.at[t+1, kc1], oc.at[t+1, kc2]
                                if pd.notna(c_s):
                                    cred = float(c_s) - (0.0 if pd.isna(c_l) else float(c_l))
                                    if cred >= 0.12:
                                        acts["a5"][(d, t)] = sim_credit_tpsl(oc[kc1].loc[t+2:945].values, oc[kc2].loc[t+2:945].values, cred, kc2-kc1, s1545, kc1, kc2, False) * 1000.0 - 46.40

            # --- 2-5 DTE (6 actions: a6..a11) ---
            if exp5 is not None and (d, exp5) in piv_cache:
                oc5, op5 = piv_cache[(d, exp5)]
                oc5_n, op5_n = piv_cache.get((nd, exp5), (None, None)) if nd else (None, None)
                oc5_n2, op5_n2 = piv_cache.get((nd2, exp5), (None, None)) if nd2 else (None, None)
                cs5, ps5 = np.array(oc5.columns, dtype=float), np.array(op5.columns, dtype=float)
                if len(cs5) >= 5 and len(ps5) >= 5:
                    for t in decision_mins:
                        if t not in sd.index or (t + 1) not in oc5.index or (t + 1) not in op5.index:
                            continue
                        sp = float(sd.loc[t])
                        kc = cs5[np.argmin(np.abs(cs5 - sp))]
                        kp = ps5[np.argmin(np.abs(ps5 - sp))]
                        ce, pe = oc5.at[t + 1, kc], op5.at[t + 1, kp]
                        if pd.notna(ce) and ce >= 0.25:
                            c_intra = oc5[kc].loc[t+2:945].values
                            if len(c_intra) >= 3:
                                acts["a6"][(d, t)] = (sim_long_tpsl(c_intra, ce, 0.25, -0.15) - ce) * 1000.0 - 23.20
                            if oc5_n is not None and kc in oc5_n.columns:
                                c_1d = np.concatenate([c_intra, oc5_n[kc].loc[:945].values])
                                acts["a8"][(d, t)] = (sim_long_tpsl(c_1d, ce, 0.35, -0.20) - ce) * 1000.0 - 23.20
                        if pd.notna(pe) and pe >= 0.25:
                            p_intra = op5[kp].loc[t+2:945].values
                            if len(p_intra) >= 3:
                                acts["a7"][(d, t)] = (sim_long_tpsl(p_intra, pe, 0.25, -0.15) - pe) * 1000.0 - 23.20
                            if op5_n is not None and kp in op5_n.columns:
                                p_1d = np.concatenate([p_intra, op5_n[kp].loc[:945].values])
                                acts["a9"][(d, t)] = (sim_long_tpsl(p_1d, pe, 0.35, -0.20) - pe) * 1000.0 - 23.20

                        # 2-5 DTE 2-day Credit Spreads (0.75% OTM, $5 SPY = $50 SPX wide)
                        if op5_n is not None and nd in s1545_by_d:
                            kp1 = ps5[np.argmin(np.abs(ps5 - sp * 0.9925))]
                            kp2 = ps5[np.argmin(np.abs(ps5 - (kp1 - 5.0)))]
                            if kp1 > kp2 and (kp1 - kp2) <= 6.0 and kp1 in op5_n.columns and kp2 in op5_n.columns:
                                p_s, p_l = op5.at[t+1, kp1], op5.at[t+1, kp2]
                                if pd.notna(p_s):
                                    cred = float(p_s) - (0.0 if pd.isna(p_l) else float(p_l))
                                    if cred >= 0.20:
                                        s_p = np.concatenate([op5[kp1].loc[t+2:945].values, op5_n[kp1].loc[:945].values])
                                        l_p = np.concatenate([op5[kp2].loc[t+2:945].values, op5_n[kp2].loc[:945].values])
                                        s_end = s1545_by_d[nd]
                                        if op5_n2 is not None and nd2 in s1545_by_d and kp1 in op5_n2.columns and kp2 in op5_n2.columns:
                                            s_p = np.concatenate([s_p, op5_n2[kp1].loc[:945].values])
                                            l_p = np.concatenate([l_p, op5_n2[kp2].loc[:945].values])
                                            s_end = s1545_by_d[nd2]
                                        acts["a10"][(d, t)] = sim_credit_tpsl(s_p, l_p, cred, kp1-kp2, s_end, kp1, kp2, True) * 1000.0 - 46.40

                        if oc5_n is not None and nd in s1545_by_d:
                            kc1 = cs5[np.argmin(np.abs(cs5 - sp * 1.0075))]
                            kc2 = cs5[np.argmin(np.abs(cs5 - (kc1 + 5.0)))]
                            if kc2 > kc1 and (kc2 - kc1) <= 6.0 and kc1 in oc5_n.columns and kc2 in oc5_n.columns:
                                c_s, c_l = oc5.at[t+1, kc1], oc5.at[t+1, kc2]
                                if pd.notna(c_s):
                                    cred = float(c_s) - (0.0 if pd.isna(c_l) else float(c_l))
                                    if cred >= 0.20:
                                        s_c = np.concatenate([oc5[kc1].loc[t+2:945].values, oc5_n[kc1].loc[:945].values])
                                        l_c = np.concatenate([oc5[kc2].loc[t+2:945].values, oc5_n[kc2].loc[:945].values])
                                        s_end = s1545_by_d[nd]
                                        if oc5_n2 is not None and nd2 in s1545_by_d and kc1 in oc5_n2.columns and kc2 in oc5_n2.columns:
                                            s_c = np.concatenate([s_c, oc5_n2[kc1].loc[:945].values])
                                            l_c = np.concatenate([l_c, oc5_n2[kc2].loc[:945].values])
                                            s_end = s1545_by_d[nd2]
                                        acts["a11"][(d, t)] = sim_credit_tpsl(s_c, l_c, cred, kc2-kc1, s_end, kc1, kc2, False) * 1000.0 - 46.40

    print("3/3 Merging all 16 multi-DTE targets onto 1m ALL-DATA panel...")
    keys = list(zip(spy["d"], spy["m"]))
    # Drop old 4 target cols and attach all 16 clean multi-DTE targets
    spy.drop(columns=[c for c in ("call_dyn_pnl", "put_dyn_pnl", "pcs_dyn_pnl", "ccs_dyn_pnl") if c in spy.columns], inplace=True)
    col_names = [
        "a0_0d_call_scalp", "a1_0d_put_scalp", "a2_0d_call_swing", "a3_0d_put_swing",
        "a4_0d_sell_pcs", "a5_0d_sell_ccs",
        "a6_5d_call_intra", "a7_5d_put_intra", "a8_5d_call_1d", "a9_5d_put_1d",
        "a10_5d_sell_pcs_2d", "a11_5d_sell_ccs_2d",
    ]
    for k, cname in enumerate(col_names):
        mp = acts[f"a{k}"]
        spy[cname] = np.array([mp.get(xy, np.nan) for xy in keys], dtype=np.float32)

    # Attach 14-30 DTE daily targets ONLY at the 15-min checkpoints (so alignment matches cleanly)
    is_chk = spy["m"].isin(dec_set).values
    for idx_21, cname in enumerate(["a12_21d_call_deb_5d", "a13_21d_put_deb_5d", "a14_21d_sell_pcs_7d", "a15_21d_sell_ccs_7d"]):
        arr = np.full(len(spy), np.nan, dtype=np.float32)
        for i_row, (d_v, ok_c) in enumerate(zip(spy["d"].values, is_chk)):
            if ok_c and d_v in dte21_map:
                arr[i_row] = dte21_map[d_v][idx_21]
        spy[cname] = arr

    out_path = os.path.join(OUT_DIR, "spx_multi_dte_0to30_2022_2025.parquet")
    spy.to_parquet(out_path, index=False, compression="snappy")
    sz_mb = os.path.getsize(out_path) / (1024 * 1024)
    counts = {c: int(spy[c].notna().sum()) for c in col_names + ["a12_21d_call_deb_5d", "a14_21d_sell_pcs_7d"]}
    print(f"DONE! Saved {out_path} ({sz_mb:.1f} MB, {spy.shape[1]} cols)")
    print("Labeled checkpoints sample:", counts)


if __name__ == "__main__":
    main()
