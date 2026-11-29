"""
Audit Script 01:
- Question 1: Bar timing (START-stamped stock & option bars) & build_ml.py trace
- Question 2 (Part A): Truncation tests & alignment checks for build_ml.py & build_ta.py
- Question 11 (Part A): Missing minutes, gaps, half-days in hf_spy_stock_1m & ml_2018_2023
STRICT LOCKED DATA RULE: Never load any row >= 2024-01-01 from any HF derived file.
"""
import sys
import pathlib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, r"C:\Users\ZheZheng Xin\polymarket-weather-bot\crypto_touch\lab")
import updown_ta
import updown_t4
import updown_pat

CUTOFF_UTC = pd.Timestamp("2024-01-01", tz="UTC")
STOCK_PATH = r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet"
ML_PATH = r"D:\0dte\two_tier\ml\ml_2018_2023.parquet"
TA_PATH = r"D:\0dte\two_tier\ml\ta_2018_2023.parquet"
YEARS = list(range(2018, 2024))


def load_pre2024_stock():
    pf = pq.ParquetFile(STOCK_PATH)
    ts_type = pf.schema_arrow.field("ts").type
    cutoff_scalar = pa.scalar(CUTOFF_UTC.tz_convert("UTC"), type=ts_type)
    tbl = pq.read_table(STOCK_PATH, filters=[("ts", "<", cutoff_scalar)])
    df = tbl.to_pandas()
    assert df["ts"].max() < CUTOFF_UTC, f"LOCK VIOLATION: {df['ts'].max()}"
    return df


def load_0dte_year(y):
    assert 2018 <= y <= 2023, f"LOCK VIOLATION YEAR: {y}"
    p = rf"D:\0dte\two_tier\hf_0dte_{y}.parquet"
    pf = pq.ParquetFile(p)
    ts_type = pf.schema_arrow.field("ts").type
    cutoff_scalar = pa.scalar(CUTOFF_UTC.tz_convert("UTC"), type=ts_type)
    tbl = pq.read_table(p, filters=[("ts", "<", cutoff_scalar)])
    df = tbl.to_pandas()
    assert df["ts"].max() < CUTOFF_UTC
    return df


def main():
    print("=== 1. STOCK 1M BAR TIMING & SCHEMA ===")
    stk = load_pre2024_stock()
    print("stock rows <2024:", len(stk), "ts dtype:", stk["ts"].dtype)
    ts_ny = stk["ts"].dt.tz_convert("America/New_York")
    stk["d"] = ts_ny.dt.strftime("%Y-%m-%d")
    stk["hm_val"] = ts_ny.dt.hour * 60 + ts_ny.dt.minute
    print("first ts:", stk["ts"].min(), "| last ts:", stk["ts"].max())
    print("min hm_val:", stk["hm_val"].min(), "max hm_val:", stk["hm_val"].max())
    reg = stk[(stk["hm_val"] >= 570) & (stk["hm_val"] < 960)].copy()
    first_bars = reg.groupby("d")["hm_val"].min().value_counts().head(5)
    last_bars = reg.groupby("d")["hm_val"].max().value_counts().head(10)
    has_960 = (stk["hm_val"] == 960).sum()
    has_569 = (stk["hm_val"] == 569).sum()
    has_570 = (stk["hm_val"] == 570).sum()
    has_959 = (stk["hm_val"] == 959).sum()
    print(f"count at hm=569(09:29): {has_569}, 570(09:30): {has_570}, 959(15:59): {has_959}, 960(16:00): {has_960}")
    print("regular session min hm distribution:\n", first_bars.to_string())
    print("regular session max hm distribution:\n", last_bars.to_string())

    # Check half days (< 380 bars in reg session)
    counts = reg.groupby("d").size()
    short_days = counts[counts < 380]
    print(f"Total stock days: {len(counts)}, days with <380 reg bars: {len(short_days)}")
    print("Short days summary (count & max hm):")
    if len(short_days) > 0:
        sd_df = reg[reg["d"].isin(short_days.index)].groupby("d").agg(
            n=("hm_val", "size"), min_hm=("hm_val", "min"), max_hm=("hm_val", "max")
        )
        print(sd_df.to_string())

    # Check option bar timing on sample years 2018 & 2023
    print("\n=== 2. OPTION 1M BAR TIMING ===")
    for y in [2018, 2023]:
        opt = load_0dte_year(y)
        opt_ny = opt["ts"].dt.tz_convert("America/New_York")
        opt["hm_val"] = opt_ny.dt.hour * 60 + opt_ny.dt.minute
        print(f"hf_0dte_{y}: rows={len(opt)}, days={opt['d'].nunique()}, "
              f"hm min={opt['hm_val'].min()}, hm max={opt['hm_val'].max()}, "
              f"count==570:{(opt['hm_val']==570).sum()}, count==959:{(opt['hm_val']==959).sum()}, "
              f"count==960:{(opt['hm_val']==960).sum()}, count==975:{(opt['hm_val']==975).sum()}")
        # Check correlation of option C-P put-call parity implied spot vs stock close vs next-bar open
        atm_check = opt[opt["hm_val"].between(600, 900)].copy()
        # Pivot by d, hm_val, strike, right
        c = atm_check[atm_check["right"] == "C"][["d", "hm_val", "strike", "close"]].rename(columns={"close": "c_cl"})
        p = atm_check[atm_check["right"] == "P"][["d", "hm_val", "strike", "close"]].rename(columns={"close": "p_cl"})
        cp = c.merge(p, on=["d", "hm_val", "strike"])
        cp["parity_s"] = cp["strike"] + cp["c_cl"] - cp["p_cl"]
        cp = cp.merge(
            reg[["d", "hm_val", "close"]].rename(columns={"close": "s_cl_same"}), on=["d", "hm_val"]
        )
        reg_next = reg[["d", "hm_val", "close", "open"]].copy()
        reg_next["hm_val"] = reg_next["hm_val"] - 1  # align stock bar t+1 to option bar t
        cp = cp.merge(
            reg_next.rename(columns={"close": "s_cl_next", "open": "s_op_next"}), on=["d", "hm_val"]
        )
        reg_prev = reg[["d", "hm_val", "close"]].copy()
        reg_prev["hm_val"] = reg_prev["hm_val"] + 1  # align stock bar t-1 to option bar t
        cp = cp.merge(
            reg_prev.rename(columns={"close": "s_cl_prev"}), on=["d", "hm_val"]
        )
        cp = cp[(cp["strike"] - cp["s_cl_same"]).abs() <= 2.0]
        print(
            f"  {y} Put-Call parity vs stock (n={len(cp)}): "
            f"MAE vs same-min close={np.abs(cp['parity_s'] - cp['s_cl_same']).median():.4f} (mean {np.abs(cp['parity_s'] - cp['s_cl_same']).mean():.4f}) | "
            f"vs prev-min close={np.abs(cp['parity_s'] - cp['s_cl_prev']).median():.4f} | "
            f"vs next-min open={np.abs(cp['parity_s'] - cp['s_op_next']).median():.4f} | "
            f"vs next-min close={np.abs(cp['parity_s'] - cp['s_cl_next']).median():.4f}"
        )

    # 3. Check ml_2018_2023.parquet against raw bars (entry, spot, P fallbacks, features)
    print("\n=== 3. BUILD_ML.PY VERIFICATION & ENTRY/EXIT TRACE ===")
    ml = pd.read_parquet(ML_PATH)
    print("ml_2018_2023 rows:", len(ml), "nights:", ml["night"].nunique(), "min night:", ml["night"].min(), "max night:", ml["night"].max())
    print("ml columns:", list(ml.columns))
    print("T min/max:", ml["T"].min(), ml["T"].max(), "T mod 5 unique:", (ml["T"] % 5).unique())
    print("First T per night value counts:\n", ml.groupby("night")["T"].min().value_counts().head(5).to_string())
    print("Last T per night value counts:\n", ml.groupby("night")["T"].max().value_counts().head(10).to_string())

    # Check if any half-day ended up in ml_2018_2023
    half_in_ml = set(short_days.index).intersection(set(ml["night"]))
    print("Short (<380 bar) stock days included in ml_2018_2023:", len(half_in_ml), sorted(half_in_ml))

    # Trace 10 sample days across 2018-2023: verify spot == close[T-1], c_in == close[T-1] (or check lag!), and recompute features strictly < T
    sample_nights = ["2018-06-15", "2019-10-16", "2020-03-16", "2021-07-14", "2022-09-21", "2023-11-15"]
    reg_idx = reg.set_index(["d", "hm_val"])["close"]
    mismatches_spot = 0
    mismatches_cin = 0
    cin_lag_counts = {}
    for d in sample_nights:
        y = int(d[:4])
        opt_d = load_0dte_year(y)
        opt_d = opt_d[opt_d["d"] == d].copy()
        opt_d["hm_val"] = opt_d["ts"].dt.tz_convert("America/New_York").dt.hour * 60 + opt_d["ts"].dt.tz_convert("America/New_York").dt.minute
        px = opt_d.set_index(["hm_val", "strike", "right"])["close"].to_dict()
        sub = ml[ml["night"] == d]
        for _, r in sub.iterrows():
            T = int(r["T"])
            sp_expected = reg_idx.get((d, T - 1), np.nan)
            if not np.isclose(r["spot"], sp_expected, atol=1e-6):
                mismatches_spot += 1
            # Check c_in against px at T-1 (only j=1 in build_ml P(T, K, rt))
            c_tminus1 = px.get((T - 1, float(r["strike"]), r["right"]), np.nan)
            c_t = px.get((T, float(r["strike"]), r["right"]), np.nan)
            if np.isclose(r["c_in"], c_tminus1, atol=1e-6):
                cin_lag_counts["T-1"] = cin_lag_counts.get("T-1", 0) + 1
            elif np.isclose(r["c_in"], c_t, atol=1e-6):
                cin_lag_counts["T(LEAK)"] = cin_lag_counts.get("T(LEAK)", 0) + 1
            else:
                mismatches_cin += 1
    print(f"Sample trace spot == close[T-1] mismatches: {mismatches_spot}")
    print(f"Sample trace c_in matches: {cin_lag_counts}, mismatches: {mismatches_cin}")

    # Check exit timing across ALL rows for year 2023
    print("\n=== 4. EXIT FALLBACK & STALE_E CHECK ON 2023 ===")
    opt23 = load_0dte_year(2023)
    opt23["hm_val"] = opt23["ts"].dt.tz_convert("America/New_York").dt.hour * 60 + opt23["ts"].dt.tz_convert("America/New_York").dt.minute
    px23 = opt23.set_index(["d", "hm_val", "strike", "right"])["close"].to_dict()
    ml23 = ml[ml["night"].str.startswith("2023-")].copy()
    print(f"2023 ml rows: {len(ml23)}, ror45 NaNs: {ml23['ror45'].isna().sum()}, stale_e==1: {(ml23['stale_e']==1).sum()}")
    # Reconstruct x45 source bar hm_val (-1 => T+44, -2 => T+43, >=0 => leak!)
    x45_src = {}
    for _, r in ml23.iterrows():
        d, T, k, rt, x45 = r["night"], int(r["T"]), float(r["strike"]), r["right"], r["x45"]
        if pd.isna(x45):
            x45_src["NaN"] = x45_src.get("NaN", 0) + 1
            continue
        found = "OTHER"
        for off in [-1, -2, 0, 1, -3]:
            val = px23.get((d, T + 45 + off, k, rt))
            if val is not None and np.isclose(x45, val, atol=1e-6):
                found = f"T+45{off:+d}"
                break
        x45_src[found] = x45_src.get(found, 0) + 1
    print("2023 x45 bar source offsets:", x45_src)

    # Also check where stale_e==1 xe came from (search range 939 down to T-1, i.e., build_ml fallback before 15:40!)
    stale_all = ml[ml["stale_e"] == 1]
    print(f"\nALL YEARS (2018-2023) stale_e==1 count: {len(stale_all)} / {len(ml)} ({len(stale_all)/len(ml)*100:.2f}%)")
    print("stale_e==1 by year:", stale_all["night"].str[:4].value_counts().sort_index().to_dict())
    stale_rows = ml23[ml23["stale_e"] == 1].head(10)
    if len(stale_rows) > 0:
        print("Sample stale_e==1 rows in 2023 (finding latest matching bar in [T-1..939] i.e. build_ml fallback):")
        for _, r in stale_rows.iterrows():
            d, T, k, rt, xe = r["night"], int(r["T"]), float(r["strike"]), r["right"], r["xe"]
            latest_t = None
            for t in range(939, T - 2, -1):
                val = px23.get((d, t, k, rt))
                if val is not None and np.isclose(xe, val, atol=1e-6):
                    latest_t = t
                    break
            print(f"  {d} T={T} {rt}{int(k)} xe={xe:.2f} matched_hm={latest_t} (delay={949 - latest_t if latest_t else 'NA'}m from 15:49)")

    # Truncation test for build_ml.py features on 2023-08-17 cut off at T=750
    print("\n=== 4B. BUILD_ML.PY FEATURE RECONSTRUCTION & TRUNCATION CHECK ===")
    # Recompute key intraday features for 2023-08-17 strictly using bars < T (and days < 2023-08-17), compare T<=750 on truncated day vs full ml_2018_2023
    test_d = "2023-08-17"
    cut_T = 750
    s_day = reg[reg["d"] == test_d].set_index("hm_val")
    s_day_trunc = s_day[s_day.index < cut_T]
    ml_day = ml[(ml["night"] == test_d) & (ml["T"] <= cut_T) & (ml["right"] == "C")].copy()
    feat_diffs = {}
    for _, r in ml_day.iterrows():
        T = int(r["T"])
        # Only use bars < T on test_d
        sd = s_day_trunc[s_day_trunc.index < T]
        sp = float(sd.loc[T - 1, "close"])
        k = float(round(sp))
        c0 = px23.get((test_d, T - 1, k, "C"))
        p0 = px23.get((test_d, T - 1, k, "P"))
        # f_ret5, f_ret15, f_ret30, f_ret60, f_ret_open, f_range_pct, f_pos_range, f_rv30
        if (T - 6) in sd.index:
            d5 = abs((sp / float(sd.loc[T - 6, "close"]) - 1) * 100 - r["f_ret5"])
            feat_diffs["f_ret5"] = max(feat_diffs.get("f_ret5", 0.0), d5)
        if (T - 16) in sd.index:
            d15 = abs((sp / float(sd.loc[T - 16, "close"]) - 1) * 100 - r["f_ret15"])
            feat_diffs["f_ret15"] = max(feat_diffs.get("f_ret15", 0.0), d15)
        if (T - 31) in sd.index:
            d30 = abs((sp / float(sd.loc[T - 31, "close"]) - 1) * 100 - r["f_ret30"])
            feat_diffs["f_ret30"] = max(feat_diffs.get("f_ret30", 0.0), d30)
        if (T - 61) in sd.index:
            d60 = abs((sp / float(sd.loc[T - 61, "close"]) - 1) * 100 - r["f_ret60"])
            feat_diffs["f_ret60"] = max(feat_diffs.get("f_ret60", 0.0), d60)
        hi = float(sd["high"].max())
        lo = float(sd["low"].min())
        op0 = float(sd.iloc[0]["open"])
        feat_diffs["f_ret_open"] = max(feat_diffs.get("f_ret_open", 0.0), abs((sp / op0 - 1) * 100 - r["f_ret_open"]))
        feat_diffs["f_range_pct"] = max(feat_diffs.get("f_range_pct", 0.0), abs((hi - lo) / sp * 100 - r["f_range_pct"]))
        feat_diffs["f_pos_range"] = max(feat_diffs.get("f_pos_range", 0.0), abs(((sp - lo) / (hi - lo) - 0.5) - r["f_pos_range"]))
        if c0 is not None and p0 is not None:
            feat_diffs["f_strad_pct"] = max(feat_diffs.get("f_strad_pct", 0.0), abs((c0 + p0) / sp * 100 - r["f_strad_pct"]))
        # Check f_rv30: realized vol sqrt(sum(r^2)) * sqrt(390/len) or std(r)*sqrt(390)*100
        cl_win = [float(sd.loc[m, "close"]) for m in range(T - 31, T) if m in sd.index]
        if len(cl_win) >= 20:
            lr = np.diff(np.log(cl_win))
            rv30_calc = float(np.sqrt(np.mean(lr ** 2)) * np.sqrt(390) * 100)
            rv30_raw = float(np.std(lr) * np.sqrt(252 * 390) * 100)
            feat_diffs["f_rv30_mean390"] = max(feat_diffs.get("f_rv30_mean390", 0.0), abs(rv30_calc - r["f_rv30"]))
    print("2023-08-17 (truncated at T=750) max diffs vs saved ml_2018_2023:")
    for k_f, v_f in sorted(feat_diffs.items()):
        print(f"  {k_f}: {v_f:.6f}")

    # 5. Truncation test for build_ta.py & inspection of ta_2018_2023.parquet!
    print("\n=== 5. BUILD_TA.PY TIMESTAMP UNIT & TRUNCATION TEST ===")
    print("stk['ts'] dtype:", stk["ts"].dtype)
    as_i64 = stk["ts"].astype("int64").iloc[:3].to_numpy()
    print("stk['ts'].astype('int64')[:3]:", as_i64)
    print("stk['ts'].astype('int64') // 1_000_000:", as_i64 // 1_000_000)
    print("Actual unix epoch seconds of stk['ts'].iloc[0]:", stk["ts"].iloc[0].timestamp())

    ta = pd.read_parquet(TA_PATH)
    print("ta_2018_2023 shape:", ta.shape)
    ta_cols = [c for c in ta.columns if c not in ("night", "T")]
    nan_rates = ta[ta_cols].isna().mean().sort_values(ascending=False)
    print("Top 10 NaN rate cols in ta_2018_2023:\n", nan_rates.head(10).to_string())
    cols_5m = [c for c in ta_cols if "5m" in c]
    cols_15m = [c for c in ta_cols if "15m" in c]
    cols_1h = [c for c in ta_cols if "1h" in c]
    print(f"Counts: 5m cols={len(cols_5m)}, 15m cols={len(cols_15m)}, 1h cols={len(cols_1h)}")
    if cols_5m:
        print("Sample 5m/15m/1h values on 2023-06-15 first 8 T rows:\n",
              ta[ta["night"] == "2023-06-15"][["T", "v1r_5m", "pctb_5m", "pctb_15m", "pctb_1h", "t3_zz_dir_1h"]].head(8).to_string())

    # Build full build_ta pipeline equivalent using updown_ta, updown_t4, updown_pat
    one = reg[["ts", "open", "high", "low", "close", "volume"]].copy().sort_values("ts").reset_index(drop=True)

    def build_ta_panel(s):
        idx = pd.Index((s["ts"].astype("int64") // 1_000_000 + 60).to_numpy(), dtype=np.int64)
        b1m = pd.DataFrame({
            "o": s["open"].to_numpy(), "h": s["high"].to_numpy(),
            "l": s["low"].to_numpy(), "c": s["close"].to_numpy(),
            "v": s["volume"].to_numpy(), "tb": np.zeros(len(s), dtype=float),
        }, index=idx)
        ts_et = s["ts"].dt.tz_convert("America/New_York")
        mfo = (ts_et.dt.hour.to_numpy() * 60 + ts_et.dt.minute.to_numpy()) - 570
        open_ep = idx.to_numpy(dtype=np.int64) - 60 - mfo * 60

        def make_htf(m):
            bend = open_ep + np.minimum(390, (mfo // m + 1) * m) * 60
            gb = pd.DataFrame({
                "o": s["open"].to_numpy(), "h": s["high"].to_numpy(),
                "l": s["low"].to_numpy(), "c": s["close"].to_numpy(),
                "v": s["volume"].to_numpy(), "tb": np.zeros(len(s), dtype=float), "b": bend,
            }).groupby("b", sort=True).agg(
                o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"),
                v=("v", "sum"), tb=("tb", "sum"),
            )
            return gb

        parts = [
            updown_ta.v1(b1m, "1m"),
            updown_ta.ta2(b1m, "1m"),
            updown_ta.candles(b1m, "1m"),
        ]
        # Note: build_ta calls t4_bar / v1 / ta2 / candles / htf across 5m / 15m / 1h!
        for m, tag in [(5, "5m"), (15, "15m"), (60, "1h")]:
            gb = make_htf(m)
            parts.append(updown_ta.v1(gb, tag).reindex(idx, method="ffill"))
            parts.append(updown_ta.ta2(gb, tag).reindex(idx, method="ffill"))
            parts.append(updown_ta.htf(gb, tag).reindex(idx, method="ffill"))
            if m in (5, 15):
                parts.append(updown_ta.candles(gb, tag).reindex(idx, method="ffill"))
                pat_arr = updown_pat.patterns(gb["o"].to_numpy(), gb["h"].to_numpy(), gb["l"].to_numpy(), gb["c"].to_numpy())
                pat_df = pd.DataFrame(pat_arr, index=gb.index, columns=[f"pat_{n}_{tag}" for n in updown_pat.NAMES]).reindex(idx, method="ffill")
                parts.append(pat_df)
        out = pd.concat(parts, axis=1)
        out = out.loc[:, ~out.columns.duplicated()]
        return out

    print("\n=== 6. GENUINE TRUNCATION TEST ON BUILD_TA EQUIVALENT ===")
    win = one.tail(150000).reset_index(drop=True)
    full_t = build_ta_panel(win)
    ts_et_w = win["ts"].dt.tz_convert("America/New_York")
    win_keys = pd.DataFrame({
        "night": ts_et_w.dt.strftime("%Y-%m-%d"),
        "T": (ts_et_w.dt.hour * 60 + ts_et_w.dt.minute + 1).astype(np.int32),
    })

    check_cols = [c for c in full_t.columns if c in ta.columns]
    missing_from_our_panel = [c for c in ta_cols if c not in full_t.columns]
    print(f"Matched {len(check_cols)}/{len(ta_cols)} cols in ta_2018_2023 (remaining: {len(missing_from_our_panel)} all={missing_from_our_panel})")
    rebuilt_df = pd.concat([win_keys, full_t[check_cols].reset_index(drop=True)], axis=1).iloc[60000:]
    rebuilt_df = rebuilt_df[(rebuilt_df["T"] % 5 == 0) & (rebuilt_df["T"].between(600, 900))]
    merged_check = ta.merge(rebuilt_df, on=["night", "T"], suffixes=("_saved", "_re"))
    diffs_vs_saved = []
    for c in check_cols:
        a = merged_check[f"{c}_saved"].to_numpy(dtype=float)
        b = merged_check[f"{c}_re"].to_numpy(dtype=float)
        if not np.allclose(a, b, atol=1e-3, rtol=1e-3, equal_nan=True):
            diffs_vs_saved.append((c, float(np.nanmax(np.abs(a - b)))))
    print(f"Check against ta_2018_2023 on {len(merged_check)} rows: diffs={len(diffs_vs_saved)} {diffs_vs_saved[:8]}")

    for cut_offset in [12347, 54321]:
        cut = len(win) - cut_offset
        cut_ts = win.iloc[cut - 1]["ts"]
        tr_t = build_ta_panel(win.iloc[:cut].copy())
        leaks = []
        for c in check_cols:
            a = full_t[c].iloc[:cut].to_numpy(dtype=float)
            b = tr_t[c].to_numpy(dtype=float)
            if not np.allclose(a, b, atol=1e-5, rtol=1e-5, equal_nan=True):
                diff_idx = np.where(~np.isclose(a, b, atol=1e-5, rtol=1e-5, equal_nan=True))[0]
                leaks.append((c, len(diff_idx), int(cut - 1 - diff_idx[0]), float(np.nanmax(np.abs(a - b)))))
        print(f"Cutoff idx={cut} ({cut_ts.tz_convert('America/New_York')}): leaking cols={len(leaks)} {leaks[:15]}")


if __name__ == "__main__":
    main()
