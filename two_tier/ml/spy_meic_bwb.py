"""Pre-registered Non-Directional SPY Options: MEIC (0DTE IC) & Weekly Put BWB (2022-2023 OPRA, 2024+ LOCKED).
PREREG: D:\\0dte\\two_tier\\PREREG_2026-11-19_spy-meic-bwb.md
"""
from pathlib import Path
import time
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

t0 = time.time()
HERE = Path(__file__).parent
DATA = HERE.parent.parent / "market_data"
HF = DATA / "hf_gemini"

# 1. Load SPY 1m stock bars (2022-2023 strictly) + VIX daily (< 2024-01-01)
s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "open", "high", "low", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York")
s = s[(s.et >= "2021-12-20") & (s.et < "2024-01-01")].copy()
s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(s.m >= 570) & (s.m < 960)].copy()
s["night"] = s.et.dt.strftime("%Y-%m-%d")
assert s["night"].max() < "2024-01-01"

daily_hl = s.groupby("night").agg(hi=("high", "max"), lo=("low", "min"), cls=("close", "last"))
daily_hl["prev_range_pct"] = ((daily_hl["hi"] - daily_hl["lo"]) / daily_hl["cls"]).shift(1) * 100.0
spy_close_day = daily_hl["cls"].to_dict()
prev_range_map = daily_hl["prev_range_pct"].to_dict()

spy_1m = {d: g.set_index("m")["close"] for d, g in s[s["night"] >= "2022-01-01"].groupby("night")}

vix = pd.read_csv(HF / "cboe_vix_daily_pre20251103.csv")
vix["night"] = pd.to_datetime(vix["DATE"]).dt.strftime("%Y-%m-%d")
vix = vix[vix["night"] < "2024-01-01"].set_index("night")
vix_open_map = vix["OPEN"].to_dict()

# Helper to get last trade price within [m - max_age, m]
def get_px(series, m, max_age=5):
    if series is None:
        return np.nan
    idx = series.index.searchsorted(m, side="right") - 1
    if idx < 0:
        return np.nan
    t_found = series.index[idx]
    if m - t_found > max_age:
        return np.nan
    return float(series.iloc[idx])


def run_year(yr):
    p = DATA / f"hf_spy_options_{yr}.parquet"
    pf = pq.ParquetFile(p)
    meic_parts = []
    bwb_parts = []

    for rg in range(pf.num_row_groups):
        tbl = pf.read_row_group(rg, columns=["ts", "expiry", "right", "strike", "close"]).to_pandas()
        et = tbl["ts"].dt.tz_convert("America/New_York")
        m = (et.dt.hour * 60 + et.dt.minute).to_numpy()
        d_np = et.dt.tz_localize(None).to_numpy(dtype="datetime64[D]")
        e_np = tbl["expiry"].to_numpy(dtype="datetime64[D]")
        dte = (e_np - d_np).astype(np.int32)
        yr_start = np.datetime64(f"{yr}-01-01", "D")
        yr_end = np.datetime64(f"{yr}-12-31", "D")
        rth = (m >= 570) & (m < 960) & (d_np >= yr_start) & (d_np <= yr_end)
        if not rth.any():
            continue

        # 0DTE slice for MEIC
        m0 = rth & (dte == 0)
        if m0.any():
            sub0 = tbl.loc[m0, ["right", "strike", "close"]].copy()
            sub0["night"] = pd.Series(d_np[m0]).astype(str).to_numpy()
            sub0["m"] = m[m0]
            meic_parts.append(sub0)

        # Weekly Put slice for BWB (dte 0..5, right == 'P', Friday expiry: (e_np - 1970-01-01) % 7 == 1 since 1970-01-01 was Thu)
        is_fri = ((e_np.astype(np.int64) - 1) % 7) == 0
        mb = rth & (tbl["right"].to_numpy() == "P") & (dte >= 0) & (dte <= 5) & is_fri
        if mb.any():
            subb = tbl.loc[mb, ["strike", "close"]].copy()
            subb["night"] = pd.Series(d_np[mb]).astype(str).to_numpy()
            subb["exp"] = pd.Series(e_np[mb]).astype(str).to_numpy()
            subb["m"] = m[mb]
            bwb_parts.append(subb)

    meic_df = pd.concat(meic_parts, ignore_index=True) if meic_parts else pd.DataFrame()
    bwb_df = pd.concat(bwb_parts, ignore_index=True) if bwb_parts else pd.DataFrame()
    print(f"Loaded {yr}: 0DTE rows={len(meic_df):,}, Weekly-Put rows={len(bwb_df):,} ({time.time()-t0:.1f}s)", flush=True)

    # --- Simulate MEIC (0DTE) ---
    meic_trades = []
    if len(meic_df) > 0:
        for d, gday in meic_df.groupby("night"):
            if d not in spy_1m or d not in spy_close_day:
                continue
            sp = spy_1m[d]
            s_cls = float(spy_close_day[d])
            v_op = float(vix_open_map.get(d, np.nan))
            p_rng = float(prev_range_map.get(d, np.nan))
            low_vol = (v_op == v_op and v_op < 20.0) and (p_rng == p_rng and p_rng < 1.25)

            # Build per-(right, strike) minute close series
            gday = gday.sort_values("m").drop_duplicates(["right", "strike", "m"], keep="last")
            book = {(r, float(k)): grp.set_index("m")["close"] for (r, k), grp in gday.groupby(["right", "strike"])}

            for m_in in [585, 615, 645, 675, 705]:
                if m_in not in sp.index:
                    continue
                S0 = float(sp.loc[m_in])
                mins_left = 960 - m_in
                otm_f = 0.0065 * np.sqrt(mins_left / 390.0)
                k_sp = float(min(np.floor(S0) - 1.0, np.round(S0 * (1.0 - otm_f))))
                k_lp = k_sp - 2.0
                k_sc = float(max(np.ceil(S0) + 1.0, np.round(S0 * (1.0 + otm_f))))
                k_lc = k_sc + 2.0

                s_sp = book.get(("P", k_sp))
                s_lp = book.get(("P", k_lp))
                s_sc = book.get(("C", k_sc))
                s_lc = book.get(("C", k_lc))

                p_sp = get_px(s_sp, m_in, 5)
                p_lp = get_px(s_lp, m_in, 5)
                p_sc = get_px(s_sc, m_in, 5)
                p_lc = get_px(s_lc, m_in, 5)
                if np.isnan(p_sp) or np.isnan(p_lp) or np.isnan(p_sc) or np.isnan(p_lc):
                    continue

                put_cr_g = p_sp - p_lp
                call_cr_g = p_sc - p_lc
                tot_cr_g = put_cr_g + call_cr_g
                put_cr_n = put_cr_g - 0.02
                call_cr_n = call_cr_g - 0.02
                tot_cr_n = put_cr_n + call_cr_n
                if tot_cr_n < 0.15 or put_cr_n <= 0.02 or call_cr_n <= 0.02:
                    continue

                # Forward-filled minute grid from m_in+1 .. 955
                grid = np.arange(m_in + 1, 956)
                f_sp = s_sp.reindex(grid, method="ffill").fillna(p_sp).to_numpy()
                f_lp = s_lp.reindex(grid, method="ffill").fillna(p_lp).to_numpy()
                f_sc = s_sc.reindex(grid, method="ffill").fillna(p_sc).to_numpy()
                f_lc = s_lc.reindex(grid, method="ffill").fillna(p_lc).to_numpy()

                put_mtm = np.clip(f_sp - f_lp, 0.0, 2.0)
                call_mtm = np.clip(f_sc - f_lc, 0.0, 2.0)

                # Stop trigger: side loss >= 1.0 * tot_cr_n (using realistic exit slip 0.02)
                p_stop_idx = np.where((put_mtm + 0.02 - put_cr_n) >= tot_cr_n)[0]
                c_stop_idx = np.where((call_mtm + 0.02 - call_cr_n) >= tot_cr_n)[0]

                p_stopped = len(p_stop_idx) > 0
                c_stopped = len(c_stop_idx) > 0

                if p_stopped:
                    p_exit = float(put_mtm[p_stop_idx[0]])
                    p_slip_ex = 0.02
                    p_comm_ex = 1.30
                else:
                    p_exit = max(0.0, k_sp - s_cls) - max(0.0, k_lp - s_cls)
                    p_slip_ex = 0.0
                    p_comm_ex = 0.0

                if c_stopped:
                    c_exit = float(call_mtm[c_stop_idx[0]])
                    c_slip_ex = 0.02
                    c_comm_ex = 1.30
                else:
                    c_exit = max(0.0, s_cls - k_sc) - max(0.0, s_cls - k_lc)
                    c_slip_ex = 0.0
                    c_comm_ex = 0.0

                gross_usd = (tot_cr_g - p_exit - c_exit) * 100.0
                # Primary net: $0.01/leg slip + $0.65/leg comm
                slip_1c = (0.04 + p_slip_ex + c_slip_ex) * 100.0
                comm_usd = 2.60 + p_comm_ex + c_comm_ex
                net_usd = gross_usd - slip_1c - comm_usd
                nocomm_usd = gross_usd - slip_1c
                heavy_usd = gross_usd - 2.0 * slip_1c - comm_usd

                meic_trades.append({
                    "yr": yr, "night": d, "m_in": m_in, "low_vol": low_vol,
                    "credit_usd": tot_cr_n * 100.0,
                    "gross": gross_usd, "net": net_usd, "nocomm": nocomm_usd, "heavy": heavy_usd,
                    "p_stop": p_stopped, "c_stop": c_stopped,
                })

    # --- Simulate Weekly Put BWB (Mon 10:00 -> Fri 15:45) ---
    bwb_trades = []
    if len(bwb_df) > 0:
        bwb_df = bwb_df.sort_values(["exp", "night", "m"]).drop_duplicates(["exp", "strike", "night", "m"], keep="last")
        for exp, gexp in bwb_df.groupby("exp"):
            days = sorted(gexp["night"].unique())
            if len(days) < 3 or exp not in days:
                continue
            d0 = days[0]
            if d0 not in spy_1m or 600 not in spy_1m[d0].index:
                continue
            S0 = float(spy_1m[d0].loc[600])
            k_up = float(np.round(S0 * 0.99))
            k_mid = k_up - 2.0
            k_lo = k_mid - 4.0

            sub = gexp[gexp["strike"].isin([k_up, k_mid, k_lo])]
            if sub["strike"].nunique() < 3:
                continue

            # Build per-(night, strike) series
            bk = {(dn, float(k)): grp.set_index("m")["close"] for (dn, k), grp in sub.groupby(["night", "strike"])}
            p_up0 = get_px(bk.get((d0, k_up)), 600, 10)
            p_mid0 = get_px(bk.get((d0, k_mid)), 600, 10)
            p_lo0 = get_px(bk.get((d0, k_lo)), 600, 10)
            if np.isnan(p_up0) or np.isnan(p_mid0) or np.isnan(p_lo0):
                continue

            cr_g = 2.0 * p_mid0 - p_up0 - p_lo0
            cr_n = cr_g - 0.04
            if cr_n < 0.05:
                continue

            max_prof_usd = (2.0 + cr_n) * 100.0
            tp_target = 0.50 * max_prof_usd

            cur_up, cur_mid, cur_lo = p_up0, p_mid0, p_lo0
            exit_reason = "EXP_1545"
            exit_debit_g = np.nan

            done = False
            for dn in days:
                if dn not in spy_1m:
                    continue
                sp = spy_1m[dn]
                s_u = bk.get((dn, k_up))
                s_m = bk.get((dn, k_mid))
                s_l = bk.get((dn, k_lo))
                m_start = 601 if dn == d0 else 575
                m_end = 945 if dn == exp else 955
                grid = np.arange(m_start, m_end + 1)
                sp_g = sp.reindex(grid, method="ffill").to_numpy()
                u_g = s_u.reindex(grid, method="ffill").to_numpy() if s_u is not None else np.full(len(grid), np.nan)
                m_g = s_m.reindex(grid, method="ffill").to_numpy() if s_m is not None else np.full(len(grid), np.nan)
                l_g = s_l.reindex(grid, method="ffill").to_numpy() if s_l is not None else np.full(len(grid), np.nan)

                for i in range(len(grid)):
                    if not np.isnan(u_g[i]):
                        cur_up = float(u_g[i])
                    if not np.isnan(m_g[i]):
                        cur_mid = float(m_g[i])
                    if not np.isnan(l_g[i]):
                        cur_lo = float(l_g[i])
                    deb = 2.0 * cur_mid - cur_up - cur_lo
                    cur_prof = (cr_n - deb - 0.04) * 100.0
                    s_now = sp_g[i]
                    if s_now == s_now and s_now <= k_lo:
                        exit_reason = "STOP_KLO"
                        exit_debit_g = deb
                        done = True
                        break
                    if cur_prof >= tp_target:
                        exit_reason = "TP_50PCT"
                        exit_debit_g = deb
                        done = True
                        break
                if done:
                    break
            if not done:
                exit_debit_g = 2.0 * cur_mid - cur_up - cur_lo

            gross_usd = (cr_g - exit_debit_g) * 100.0
            net_usd = gross_usd - 8.0 - 5.20      # $0.04 entry + $0.04 exit slip + 8 legs * $0.65
            nocomm_usd = gross_usd - 8.0
            heavy_usd = gross_usd - 16.0 - 5.20

            bwb_trades.append({
                "yr": yr, "night": d0, "exp": exp, "reason": exit_reason,
                "credit_usd": cr_n * 100.0,
                "gross": gross_usd, "net": net_usd, "nocomm": nocomm_usd, "heavy": heavy_usd,
            })

    return pd.DataFrame(meic_trades), pd.DataFrame(bwb_trades)


m22, b22 = run_year(2022)
m23, b23 = run_year(2023)
MEIC = pd.concat([m22, m23], ignore_index=True)
BWB = pd.concat([b22, b23], ignore_index=True)


def week_stats(df, col="net"):
    if len(df) < 5:
        return np.nan, np.nan, 0.0, 0.0, len(df), np.nan
    d = df.sort_values("night").copy()
    d["wk"] = pd.to_datetime(d["night"]).dt.strftime("%G-%V")
    y = d[col].to_numpy(float)
    n = len(y)
    mu = float(np.mean(y))
    tot = float(np.sum(y))
    gs = pd.Series(y - mu).groupby(d["wk"].to_numpy()).sum().to_numpy()
    G = len(gs)
    se = np.sqrt(float(np.sum(gs ** 2)) / (n * n) * (G / (G - 1.0))) if G >= 2 else np.nan
    t = mu / se if se and se > 0 else np.nan
    eq = np.cumsum(y)
    dd = float(np.max(np.maximum.accumulate(np.insert(eq, 0, 0.0)) - np.insert(eq, 0, 0.0)))
    win = float((y > 0).mean())
    return mu, t, tot, dd, n, win


lines = [f"Non-Directional SPY Options (2022 Disc -> 2023 Val, 2024+ LOCKED) | 1-contract defined-risk ($2,000 benchmark)"]
lines.append("Primary NET: $0.01/leg slip + $0.65/leg comm ($0 exit on expired OTM legs). Pass: 2022 t>=2.0, 2023 t>=1.5, maxDD<$600.")
passed = []

for name, df in [
    ("MEIC_RAW (5x/day 0DTE IC, 1x-credit per-leg stop)", MEIC),
    ("MEIC_LOWVOL (VIX<20 & prev_range<1.25%)", MEIC[MEIC["low_vol"]].copy() if len(MEIC) else MEIC),
    ("BWB_WEEKLY (Mon 10:00 -> Fri 15:45 Put BWB)", BWB),
]:
    d22 = df[df["yr"] == 2022]
    d23 = df[df["yr"] == 2023]
    m22_, t22_, tot22_, dd22_, n22_, w22_ = week_stats(d22, "net")
    m23_, t23_, tot23_, dd23_, n23_, w23_ = week_stats(d23, "net")
    mf_, tf_, totf_, ddf_, nf_, wf_ = week_stats(df, "net")
    mg_, _, totg_, _, _, _ = week_stats(df, "gross")
    mnc_, _, totnc_, _, _, _ = week_stats(df, "nocomm")
    mhv_, _, tothv_, _, _, _ = week_stats(df, "heavy")
    avg_cr = float(df["credit_usd"].mean()) if len(df) else np.nan

    ok = (m22_ > 0 and t22_ >= 2.00 and m23_ > 0 and t23_ >= 1.50 and ddf_ < 600.0)
    if ok:
        passed.append(name.split()[0])

    lines.append(f"\n=== {name} -> {'PASS' if ok else 'FAIL'} ===")
    lines.append(f"  2022 Disc (n={n22_}): NET ${m22_:+.2f}/tr (tot ${tot22_:+.0f}, t={t22_:+.2f}, win={w22_:.1%}, maxDD ${dd22_:.0f})")
    lines.append(f"  2023 Val  (n={n23_}): NET ${m23_:+.2f}/tr (tot ${tot23_:+.0f}, t={t23_:+.2f}, win={w23_:.1%}, maxDD ${dd23_:.0f})")
    lines.append(f"  Full 22-23(n={nf_}): NET ${mf_:+.2f}/tr (tot ${totf_:+.0f}, t={tf_:+.2f}, maxDD ${ddf_:.0f}) | avg credit ${avg_cr:.1f}")
    lines.append(f"  Sensitivity (Full tot): Gross ${totg_:+.0f} | Zero-Comm ${totnc_:+.0f} | Heavy($0.02/leg) ${tothv_:+.0f}")
    if "reason" in df.columns and len(df):
        lines.append("  Exit mix: " + ", ".join(f"{k}={v}" for k, v in df["reason"].value_counts().items()))
    elif "p_stop" in df.columns and len(df):
        both = int((df["p_stop"] & df["c_stop"]).sum())
        one = int((df["p_stop"] ^ df["c_stop"]).sum())
        none_ = int((~df["p_stop"] & ~df["c_stop"]).sum())
        lines.append(f"  Stop mix: none={none_} ({none_/len(df):.0%}), one_side={one} ({one/len(df):.0%}), both={both} ({both/len(df):.0%})")

lines.append(f"\nOVERALL PASSED: {passed if passed else 'none (0 of 3)'}")
lines.append(f"Runtime: {time.time() - t0:.1f}s")
out = "\n".join(lines)
print(out)
(HERE / "spy_meic_bwb.log").write_text(out + "\n", encoding="utf-8")
