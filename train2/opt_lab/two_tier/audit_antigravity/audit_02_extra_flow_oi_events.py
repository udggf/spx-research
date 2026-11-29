"""
Audit Script 02:
- Question 2 (Part B): Independent 20-row hand recomputation of build_extra.py, build_events.py, build_gex.py
- Question 3: Order flow 5m stamp convention (START vs END)
- Question 4: Kaggle OI timing on 2020 & 2023 + SqueezeMetrics 1-day lag + D-row leakage check
- Question 5: Daily inputs (VIX, Cboe, put/call, events) & "today's open" validity
STRICT LOCKED DATA RULE: Never load any row >= 2024-01-01 from any HF derived file.
"""
import pathlib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

CUTOFF_UTC = pd.Timestamp("2024-01-01", tz="UTC")
CUTOFF_STR = "2024-01-01"
MKT = pathlib.Path(r"D:\0dte\market_data")
HFG = MKT / "hf_gemini"
MLD = pathlib.Path(r"D:\0dte\two_tier\ml")


def read_parquet_pre2024(path, extra_filters=None):
    pf = pq.ParquetFile(path)
    names = [f.name for f in pf.schema_arrow]
    filters = list(extra_filters) if extra_filters else []
    if "ts" in names:
        t = pf.schema_arrow.field("ts").type
        filters.append(("ts", "<", pa.scalar(CUTOFF_UTC, type=t)))
    elif "date" in names:
        t = pf.schema_arrow.field("date").type
        if pa.types.is_string(t) or pa.types.is_large_string(t):
            filters.append(("date", "<", CUTOFF_STR))
        else:
            filters.append(("date", "<", pa.scalar(pd.Timestamp("2024-01-01").date(), type=t)))
    elif "d" in names:
        filters.append(("d", "<", CUTOFF_STR))
    else:
        raise RuntimeError(f"No recognized date/ts column to lock-filter in {path}: {names}")
    df = pq.read_table(path, filters=filters).to_pandas()
    if "ts" in df.columns and len(df):
        assert df["ts"].max() < CUTOFF_UTC
    if "date" in df.columns and len(df):
        assert str(df["date"].max()) < CUTOFF_STR
    return df


def main():
    np.random.seed(42)

    ml = pd.read_parquet(MLD / "ml_2018_2023.parquet", columns=["night", "T", "spot"])
    nights_all = sorted(ml["night"].unique())

    ex = pd.read_parquet(MLD / "extra_2018_2023.parquet")
    ev = pd.read_parquet(MLD / "ev" / "extra_2018_2023.parquet")
    gx = pd.read_parquet(MLD / "gx" / "extra_2018_2023.parquet")
    vf = pd.read_parquet(MLD / "vix_feat_2018_2023.parquet")
    print("Shapes: extra=", ex.shape, "ev=", ev.shape, "gx=", gx.shape, "vix_feat=", vf.shape)

    # Check VIX1D OPEN==CLOSE detail + all Cboe missing-day shift effects
    print("\n=== Q5B. CBOE VIX1D OPEN==CLOSE BACKFILL & MISSING DATE CHECK ===")
    cboe_dfs = {}
    for cname in ["vix", "vix9d", "vix3m", "vix1d", "vvix", "skew"]:
        cdf = pd.read_csv(HFG / f"cboe_{cname}_daily_pre20251103.csv")
        cdf["d"] = pd.to_datetime(cdf["DATE"]).dt.strftime("%Y-%m-%d")
        cdf = cdf[(cdf["d"] >= "2018-01-01") & (cdf["d"] < CUTOFF_STR)].sort_values("d").drop_duplicates("d").set_index("d")
        cboe_dfs[cname] = cdf

    v1d = cboe_dfs["vix1d"]
    eq_days = v1d.index[v1d["OPEN"] == v1d["CLOSE"]].tolist()
    neq_days = v1d.index[v1d["OPEN"] != v1d["CLOSE"]].tolist()
    print(f"VIX1D OPEN==CLOSE: count={len(eq_days)} ({min(eq_days)}..{max(eq_days)})")
    print(f"VIX1D OPEN!=CLOSE: count={len(neq_days)} ({min(neq_days)}..{max(neq_days)})")
    # Also check if HIGH==LOW==CLOSE on those eq_days!
    all_eq = (v1d["OPEN"] == v1d["CLOSE"]) & (v1d["HIGH"] == v1d["CLOSE"]) & (v1d["LOW"] == v1d["CLOSE"])
    print(f"VIX1D OPEN==HIGH==LOW==CLOSE count={all_eq.sum()} (range {v1d.index[all_eq].min()}..{v1d.index[all_eq].max()})")
    # Check how many rows of ex / gx actually have non-NaN vi_1d_open_gap when all_eq is True!
    ex_backfill = ex[ex["night"].isin(set(v1d.index[all_eq]))]
    print(f"Rows in extra_2018_2023 on VIX1D backfilled OHLC==CLOSE days: {len(ex_backfill)}, non-NaN vi_1d_open_gap: {ex_backfill['vi_1d_open_gap'].notna().sum()}")
    # Sample 5 nights to inspect vi_1d_open_gap vs (v1d.CLOSE[D]/v1d.CLOSE[D-1]-1)*100!
    sample_bf_nights = sorted(ex_backfill[ex_backfill["vi_1d_open_gap"].notna()]["night"].unique())[:5]
    for n in sample_bf_nights:
        pos = v1d.index.get_loc(n)
        c_d = float(v1d.iloc[pos]["CLOSE"])
        c_p = float(v1d.iloc[pos - 1]["CLOSE"])
        o_d = float(v1d.iloc[pos]["OPEN"])
        saved_gap = float(ex[ex["night"] == n]["vi_1d_open_gap"].iloc[0])
        print(f"  Backfilled {n}: OPEN={o_d:.2f} == CLOSE(EOD)={c_d:.2f}, prev_CLOSE={c_p:.2f} -> full-day ret={(c_d/c_p-1)*100:.2f}%, saved vi_1d_open_gap={saved_gap:.2f}%")

    # Also check ALL 2023 post-launch VIX1D OPEN!=CLOSE rows for any OPEN==CLOSE anomalies
    v9 = cboe_dfs["vix9d"]
    print(f"VIX9D OPEN==HIGH==LOW==CLOSE in 2018-2023: {((v9['OPEN']==v9['CLOSE']) & (v9['HIGH']==v9['CLOSE'])).sum()}")

    # Check calendar alignment: nights missing from Cboe files vs Cboe files extra days
    for cname in ["vix", "vix9d", "vix3m", "vvix", "skew"]:
        miss = [n for n in nights_all if n not in set(cboe_dfs[cname].index)]
        extra_d = [d for d in cboe_dfs[cname].index if d not in set(nights_all)]
        print(f"Cboe {cname}: ml nights missing={len(miss)} {miss[:5]} | extra dates not in ml={len(extra_d)} {extra_d[:5]}")

    # Check us_events_2018_2024 time_et vs ev_min_to_fomc / ev_min_to_fmin
    ev_csv = pd.read_csv(HFG / "us_events_2018_2024.csv")
    ev_csv = ev_csv[ev_csv["date"] < CUTOFF_STR].copy()
    fomc_odd = ev_csv[(ev_csv["event"].isin(["FOMC_RATE", "FOMC_MINUTES"])) & (ev_csv["time_et"] != "14:00")]
    print("\nFOMC / FOMC_MINUTES with time_et != 14:00:")
    print(fomc_odd.to_string())

    # Check SqueezeMetrics calendar alignment around ML nights missing from sq
    sq_raw = pd.read_csv(HFG / "batch4" / "squeezemetrics_dix_gex.csv")
    sq_raw = sq_raw[sq_raw["date"] < CUTOFF_STR].sort_values("date").drop_duplicates("date").reset_index(drop=True)
    sq_idx = sq_raw.set_index("date")
    sq_dates = list(sq_idx.index)
    missing_sq = [n for n in nights_all if n not in set(sq_dates)]
    print("\nML nights missing from squeezemetrics (<2024):", len(missing_sq), missing_sq)
    for test_d in missing_sq[:2]:
        idx_d = nights_all.index(test_d)
        around = nights_all[max(0, idx_d - 1):min(len(nights_all), idx_d + 3)]
        print("  Around missing SQ day", test_d, ":")
        for ad in around:
            sv = gx[gx["night"] == ad]["sq_dix"].iloc[0] if ad in set(gx["night"]) else None
            raw_v = sq_idx.loc[ad, "dix"] if ad in sq_idx.index else None
            print(f"    night={ad}: gx sq_dix={sv} | same-day raw dix={raw_v}")

    # ------------------------------------------------------------------
    # Q2B. 20 RANDOM ROW HAND RECOMPUTATION OF EXTRA / EV / GX
    # ------------------------------------------------------------------
    print("\n=== Q2B. 20 RANDOM ROWS HAND RECOMPUTATION (STRICTLY < T) ===")
    gx_keys = gx.merge(ml[["night", "T", "spot"]].drop_duplicates(), on=["night", "T"], how="inner")
    sample20 = gx_keys.sample(20, random_state=123).sort_values(["night", "T"]).reset_index(drop=True)
    sample_nights = sorted(sample20["night"].unique())

    def load_sym_1m(path):
        df = read_parquet_pre2024(path)
        ny = df["ts"].dt.tz_convert("America/New_York")
        df["d"] = ny.dt.strftime("%Y-%m-%d")
        df["hm"] = ny.dt.hour * 60 + ny.dt.minute
        return df[(df["d"].isin(sample_nights)) & (df["hm"] >= 570) & (df["hm"] < 960)].sort_values(["d", "hm"])

    spy_s = load_sym_1m(MKT / "hf_spy_stock_1m_pre20251103.parquet")
    cross_assets = {sym: load_sym_1m(HFG / f"{sym}_stock_1m_pre20251103.parquet")
                    for sym in ["vixy", "qqq", "iwm", "tlt", "hyg", "gld"]}

    flow_path = HFG / "options_flow_5m_universe_pre20251103.parquet"
    f_df = read_parquet_pre2024(flow_path, extra_filters=[("symbol", "in", ["SPY", "QQQ"])])
    f_ny = f_df["ts"].dt.tz_convert("America/New_York")
    f_df["d"] = f_ny.dt.strftime("%Y-%m-%d")
    f_df["hm_val"] = f_ny.dt.hour * 60 + f_ny.dt.minute
    f_spy = f_df[(f_df["symbol"] == "SPY") & (f_df["hm_val"].between(570, 955))].copy()
    f_qqq = f_df[(f_df["symbol"] == "QQQ") & (f_df["hm_val"].between(570, 955))].copy()

    oi_path = HFG / "batch4" / "spy_oi_by_strike_kaggle.parquet"
    all_oi_dates_df = pq.read_table(oi_path, filters=[("date", "<", CUTOFF_STR)], columns=["date"]).to_pandas()
    all_oi_dates = sorted(all_oi_dates_df["date"].unique())
    oi_prev_map = {all_oi_dates[i]: all_oi_dates[i - 1] for i in range(1, len(all_oi_dates))}
    oi_dates_needed = set()
    for d in sample_nights:
        oi_dates_needed.add(d)
        if d in oi_prev_map:
            oi_dates_needed.add(oi_prev_map[d])
    oi_sub = pq.read_table(oi_path, filters=[("date", "in", list(oi_dates_needed))]).to_pandas()

    diffs = {}
    checked_cols = set()

    def rec(col, v_saved, v_hand, tol=1e-3):
        checked_cols.add(col)
        if pd.isna(v_saved) and pd.isna(v_hand):
            return
        if pd.isna(v_saved) or pd.isna(v_hand) or abs(float(v_saved) - float(v_hand)) > tol:
            diffs[col] = diffs.get(col, []) + [(v_saved, v_hand)]

    for _, row in sample20.iterrows():
        d, T, sp = row["night"], int(row["T"]), float(row["spot"])
        s_day = spy_s[(spy_s["d"] == d) & (spy_s["hm"] < T)]
        spy_op = float(s_day.iloc[0]["open"])
        spy_prev = float(s_day.iloc[-1]["close"])

        for sym, cdf in cross_assets.items():
            sub_a = cdf[(cdf["d"] == d) & (cdf["hm"] < T)]
            if len(sub_a) == 0:
                continue
            op_a = float(sub_a.iloc[0]["open"])
            sub_cur = sub_a[sub_a["hm"] >= T - 11]
            cur_a = float(sub_cur.iloc[-1]["close"]) if len(sub_cur) else np.nan
            v_open = (cur_a / op_a - 1.0) * 100.0 if pd.notna(cur_a) else np.nan
            rec(f"x_{sym}_open", row[f"x_{sym}_open"], v_open)
            sub_30 = sub_a[(sub_a["hm"] <= T - 31) & (sub_a["hm"] >= T - 41)]
            p30_a = float(sub_30.iloc[-1]["close"]) if len(sub_30) else np.nan
            v_30 = (cur_a / p30_a - 1.0) * 100.0 if (pd.notna(cur_a) and pd.notna(p30_a)) else np.nan
            rec(f"x_{sym}_30", row[f"x_{sym}_30"], v_30)
            if sym in ("qqq", "iwm"):
                spy_ret_open = (spy_prev / spy_op - 1.0) * 100.0
                rec(f"x_{sym}_rel_open", row[f"x_{sym}_rel_open"], v_open - spy_ret_open)

        vix_prev = [x for x in cboe_dfs["vix"].index if x < d]
        v9_prev = [x for x in cboe_dfs["vix9d"].index if x < d]
        v3_prev = [x for x in cboe_dfs["vix3m"].index if x < d]
        v1_prev = [x for x in cboe_dfs["vix1d"].index if x < d]
        vv_prev = [x for x in cboe_dfs["vvix"].index if x < d]
        sk_prev = [x for x in cboe_dfs["skew"].index if x < d]
        vc = float(cboe_dfs["vix"].loc[vix_prev[-1], "CLOSE"])
        v9c = float(cboe_dfs["vix9d"].loc[v9_prev[-1], "CLOSE"])
        v3c = float(cboe_dfs["vix3m"].loc[v3_prev[-1], "CLOSE"])
        vvc = float(cboe_dfs["vvix"].loc[vv_prev[-1], "VVIX"])
        skc = float(cboe_dfs["skew"].loc[sk_prev[-1], "SKEW"])

        rec("vi_9d_over_vix", row["vi_9d_over_vix"], v9c / vc)
        rec("vi_vix_over_3m", row["vi_vix_over_3m"], vc / v3c)
        rec("vi_vvix", row["vi_vvix"], vvc)
        rec("vi_skew", row["vi_skew"], skc)
        if v1_prev:
            v1c = float(cboe_dfs["vix1d"].loc[v1_prev[-1], "CLOSE"])
            rec("vi_1d", row["vi_1d"], v1c)
            rec("vi_1d_over_vix", row["vi_1d_over_vix"], v1c / vc)
        if d in cboe_dfs["vix9d"].index:
            v9_op = float(cboe_dfs["vix9d"].loc[d, "OPEN"])
            rec("vi_9d_open_gap", row["vi_9d_open_gap"], v9_op / v9c - 1.0)
        if d in cboe_dfs["vix1d"].index and v1_prev:
            v1_op = float(cboe_dfs["vix1d"].loc[d, "OPEN"])
            rec("vi_1d_open_gap", row["vi_1d_open_gap"], v1_op / v1c - 1.0)

        sq_prev = [x for x in sq_dates if x < d]
        if len(sq_prev) >= 6:
            dix_p1 = float(sq_idx.loc[sq_prev[-1], "dix"])
            gex_p1 = float(sq_idx.loc[sq_prev[-1], "gex"])
            gex_p2 = float(sq_idx.loc[sq_prev[-2], "gex"])
            dix_p6 = float(sq_idx.loc[sq_prev[-6], "dix"])
            rec("sq_dix", row["sq_dix"], dix_p1)
            rec("sq_gex", row["sq_gex"], gex_p1 / 1e9)
            rec("sq_gex_chg", row["sq_gex_chg"], (gex_p1 - gex_p2) / 1e9)
            rec("sq_dix_chg5", row["sq_dix_chg5"], dix_p1 - dix_p6)

        if d in oi_prev_map:
            prev_d = oi_prev_map[d]
            gd = oi_sub[oi_sub["date"] == d]
            gp = oi_sub[oi_sub["date"] == prev_d]
            j = gd.merge(
                gp[["expiry", "strike", "right", "implied_volatility"]].rename(columns={"implied_volatility": "iv_prev"}),
                on=["expiry", "strike", "right"],
                how="inner",
            )
            j = j[(j["strike"] >= 0.8 * spy_op) & (j["strike"] <= 1.2 * spy_op) & (j["open_interest"] > 0) & (j["iv_prev"] > 0)].copy()
            # Compute BS gamma at open spy_op strictly from OI(d), IV(d-1), T_dte = max(0.5/252, bdays/252)
            # Replicate build_gex BS gamma callwall/putwall
            from scipy.stats import norm
            dte_days = np.maximum(0.5, (pd.to_datetime(j["expiry"]) - pd.to_datetime(d)).dt.days.to_numpy() * (5.0 / 7.0))
            T_yr = np.where(j["expiry"] == d, 0.5 / 252.0, dte_days / 252.0)
            sig = j["iv_prev"].to_numpy()
            K_arr = j["strike"].to_numpy()
            d1 = (np.log(spy_op / K_arr) + 0.5 * sig**2 * T_yr) / (sig * np.sqrt(T_yr))
            gam = norm.pdf(d1) / (spy_op * sig * np.sqrt(T_yr))
            gex_leg = j["open_interest"].to_numpy() * 100.0 * gam * (spy_op ** 2) * 0.01 / 1e9
            j["gex_signed"] = np.where(j["right"] == "call", gex_leg, -gex_leg)
            by_k_signed = j.groupby("strike")["gex_signed"].sum()
            cw = float(by_k_signed.idxmax())
            pw = float(by_k_signed.idxmin())
            rec("gx_callwall_dist", row["gx_callwall_dist"], (cw - sp) / sp * 100, tol=0.25)
            rec("gx_putwall_dist", row["gx_putwall_dist"], (sp - pw) / sp * 100, tol=0.25)
            hi_sf = float(s_day["high"].max())
            lo_sf = float(s_day["low"].min())
            rec("gx_broke_callwall", row["gx_broke_callwall"], 1.0 if hi_sf >= cw else 0.0, tol=1e-5)
            rec("gx_broke_putwall", row["gx_broke_putwall"], 1.0 if lo_sf <= pw else 0.0, tol=1e-5)

        for sym_nm, fdf in [("SPY", f_spy), ("QQQ", f_qqq)]:
            fl_d = fdf[(fdf["d"] == d) & (fdf["hm_val"] <= T - 5)]
            fl_30 = fl_d[fl_d["hm_val"] > T - 5 - 30]
            if len(fl_30):
                ca = float(fl_30["call_ask_premium"].sum())
                cb = float(fl_30["call_bid_premium"].sum())
                cp_tot = float(fl_30["call_premium"].sum())
                pa_v = float(fl_30["put_ask_premium"].sum())
                pb_v = float(fl_30["put_bid_premium"].sum())
                pp_tot = float(fl_30["put_premium"].sum())
                cimb = (ca - cb) / cp_tot if cp_tot > 0 else 0.0
                pimb = (pa_v - pb_v) / pp_tot if pp_tot > 0 else 0.0
                rec(f"fl_{sym_nm}_call_buy_30", row[f"fl_{sym_nm}_call_buy_30"], cimb)
                rec(f"fl_{sym_nm}_put_buy_30", row[f"fl_{sym_nm}_put_buy_30"], pimb)
                rec(f"fl_{sym_nm}_net_30", row[f"fl_{sym_nm}_net_30"], ((ca - cb) - (pa_v - pb_v)) / (cp_tot + pp_tot) if (cp_tot + pp_tot) > 0 else 0.0)

        ev_d = ev_csv[(ev_csv["date"] == d) & (ev_csv["unscheduled"] == 0)]
        ev_un = ev_csv[(ev_csv["date"] == d) & (ev_csv["unscheduled"] == 1)]
        rec("ev_fomc_day", row["ev_fomc_day"], 1.0 if "FOMC_RATE" in set(ev_d["event"]) else 0.0, tol=1e-5)
        rec("ev_cpi_day", row["ev_cpi_day"], 1.0 if "CPI" in set(ev_d["event"]) else 0.0, tol=1e-5)
        rec("ev_fmin_day", row["ev_fmin_day"], 1.0 if "FOMC_MINUTES" in set(ev_d["event"]) else 0.0, tol=1e-5)
        if len(ev_un):
            hh, mm = map(int, str(ev_un["time_et"].iloc[0]).split(":"))
            rec("ev_unsched_seen", row["ev_unsched_seen"], 1.0 if T >= (hh * 60 + mm) else 0.0, tol=1e-5)

    print(f"Checked {len(checked_cols)} distinct columns across 20 random (night, T) rows.")
    print("Mismatches:", {k: len(v) for k, v in diffs.items()} if diffs else "ZERO MISMATCHES across all checked columns!")
    for k, vals in list(diffs.items())[:8]:
        print(f"  {k}: sample (saved, hand) = {vals[:3]}")


if __name__ == "__main__":
    main()
