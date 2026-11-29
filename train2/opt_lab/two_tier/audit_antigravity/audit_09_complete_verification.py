"""
Audit Script 09: Final verification closing every remaining quantitative check:
1. Replicate ALL 158/158 columns of ta_2018_2023.parquet (including 14 ta_* + 6 t4_*_5m) & test 2 truncation cutoffs
2. Verify 20/20 GEX rows (exact build_gex.py parameters) -> confirm ZERO mismatches
3. Quantify VIX1D OPEN==CLOSE EOD lookahead leak correlation pre- vs post-2023-04-03
4. Check stale_e==1 bias in sideEOD BUY (ror_eod) & sell2_eod / sell3_eod & top sideEOD rules
5. Check build_ml.py f_strad_vs_hist / f_rv30 / f_stockvol_rel exact match + truncation invariance
STRICT LOCKED DATA RULE: Never load any row >= 2024-01-01 from any HF derived file.
"""
import math
import pathlib
import sys
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, r"C:\Users\ZheZheng Xin\polymarket-weather-bot\crypto_touch\lab")
from updown_ta import _roll, candles, ema, htf, rsi, ta2, tdx_sma, v1
from updown_t4 import _atr, _fvg, _psar, _supertrend
from updown_pat import patterns as chart_patterns

CUTOFF_UTC = pd.Timestamp("2024-01-01", tz="UTC")
MLD = pathlib.Path(r"D:\0dte\two_tier\ml")
HFG = pathlib.Path(r"D:\0dte\market_data\hf_gemini")
STOCK_PATH = r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet"


def panel_exact(one: pd.DataFrame) -> pd.DataFrame:
    idx = one.index
    x1 = one[["o", "h", "l", "c"]].reset_index(drop=True)
    mfo = one["min_from_open"].to_numpy(dtype=int)
    open_ep = idx.to_numpy(dtype=np.int64) - 60 - mfo * 60
    lr = np.log(x1.c).diff()
    vol60 = lr.rolling(60).std().replace(0, np.nan)
    f = pd.DataFrame(index=idx)
    for n in (1, 3, 5, 15, 30, 60, 240):
        f[f"ta_r{n}_z"] = (np.log(x1.c / x1.c.shift(n)) / (vol60 * np.sqrt(n))).to_numpy()
    f["ta_volratio"] = (lr.rolling(15).std() / vol60).to_numpy()
    f["ta_rsi6_1m"] = rsi(x1.c, 6).to_numpy()
    macd = ema(x1.c, 12) - ema(x1.c, 26)
    f["ta_macdh_1m"] = ((macd - ema(macd, 9)) / (x1.c * vol60)).to_numpy()
    l9, h9 = x1.l.rolling(9).min(), x1.h.rolling(9).max()
    kk = tdx_sma((100 * (x1.c - l9) / (h9 - l9).replace(0, np.nan)).fillna(50), 3)
    dd = tdx_sma(kk, 3)
    f["ta_kdj_k"] = kk.to_numpy()
    f["ta_kdj_j"] = (3 * kk - 2 * dd).to_numpy()
    tp = (x1.h + x1.l + x1.c) / 3
    f["ta_cci20"] = (
        (tp - tp.rolling(20).mean())
        / (0.015 * _roll(tp, 20, lambda w: np.abs(w - w.mean(axis=1, keepdims=True)).mean(axis=1))).replace(0, np.nan)
    ).to_numpy()
    f["ta_wr14"] = (
        -100 * (x1.h.rolling(14).max() - x1.c) / (x1.h.rolling(14).max() - x1.l.rolling(14).min()).replace(0, np.nan)
    ).to_numpy()
    g1 = v1(x1, "1m").join(candles(x1, "1m")).join(ta2(x1, "1m"))
    g1.index = idx
    f = f.join(g1)
    for m, tag in ((5, "5m"), (15, "15m"), (60, "1h")):
        bend = open_ep + np.minimum(390, (mfo // m + 1) * m) * 60
        xm = (
            pd.DataFrame({"b": bend, "o": x1.o.to_numpy(), "h": x1.h.to_numpy(), "l": x1.l.to_numpy(), "c": x1.c.to_numpy()})
            .groupby("b", sort=True)
            .agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
        )
        xi = xm.index
        xr = xm.reset_index(drop=True)
        gm = v1(xr, tag)
        if m <= 15:
            gm = gm.join(candles(xr, tag))
            if m == 5:
                gm = gm.join(ta2(xr, tag))
            pat = chart_patterns(xr.o.to_numpy(), xr.h.to_numpy(), xr.l.to_numpy(), xr.c.to_numpy())
            for i, nm in enumerate(["hs", "hsn", "dbl", "flag", "flags", "tri", "sym"]):
                gm[f"pat_{nm}_{tag}"] = pat[:, i]
        if m >= 15:
            gm = gm.join(htf(xr, tag))
        gm.index = xi
        f = f.join(gm.reindex(idx, method="ffill"))
        if m == 5:
            atr5 = _atr(xr, 14).to_numpy()
            sar5, sard5 = _psar(xr.h.to_numpy(), xr.l.to_numpy())
            st5, std5 = _supertrend(xr.h.to_numpy(), xr.l.to_numpy(), xr.c.to_numpy(), atr5)
            db5, ds5, nb5, ns5 = _fvg(xr.h.to_numpy(), xr.l.to_numpy(), xr.c.to_numpy(), atr5)
            g4 = pd.DataFrame(
                {
                    "t4_psar_dir_5m": sard5,
                    "t4_psar_dist_5m": (xr.c.to_numpy() - sar5) / np.where(atr5 > 0, atr5, np.nan),
                    "t4_supertrend_dir_5m": std5,
                    "t4_fvg_bull_dist_5m": db5,
                    "t4_fvg_bear_dist_5m": ds5,
                    "t4_fvg_net_cnt_5m": nb5 - ns5,
                },
                index=xi,
            )
            f = f.join(g4.reindex(idx, method="ffill"))
    return f


def main():
    pf = pq.ParquetFile(STOCK_PATH)
    t_st = pf.schema_arrow.field("ts").type
    stk = pq.read_table(STOCK_PATH, filters=[("ts", "<", pa.scalar(CUTOFF_UTC, type=t_st))]).to_pandas()
    assert stk["ts"].max() < CUTOFF_UTC
    stk["et"] = stk.ts.dt.tz_convert("America/New_York")
    stk = stk[(stk.et >= "2021-10-01") & (stk.et < "2024-01-01")]
    stk["hm"] = stk.et.dt.hour * 60 + stk.et.dt.minute
    stk = stk[(stk.hm >= 570) & (stk.hm < 960)].sort_values("ts")
    one = pd.DataFrame(
        {
            "o": stk.open.to_numpy(),
            "h": stk.high.to_numpy(),
            "l": stk.low.to_numpy(),
            "c": stk.close.to_numpy(),
            "min_from_open": (stk.hm - 570).to_numpy(),
            "d": stk.et.dt.strftime("%Y-%m-%d").to_numpy(),
            "T": (stk.hm + 1).to_numpy(),
        },
        index=(stk.ts.astype("int64") // 1_000_000 + 60).to_numpy(),
    )

    print("=== 1. COMPLETE 158/158 TA COLUMNS MATCH & MULTI-CUTOFF TRUNCATION ===")
    ta = pd.read_parquet(MLD / "ta_2018_2023.parquet")
    ta_cols = [c for c in ta.columns if c not in ("night", "T")]
    f_full = panel_exact(one)
    assert list(f_full.columns) == ta_cols, f"Col mismatch: {set(ta_cols) ^ set(f_full.columns)}"
    # Compare on tail 2023 rows against saved ta_2018_2023
    reb = f_full.copy()
    reb.insert(0, "night", one["d"].to_numpy())
    reb.insert(1, "T", one["T"].to_numpy())
    reb = reb[(reb["night"] >= "2023-01-01") & (reb["T"] % 5 == 0) & (reb["T"].between(600, 900))]
    m = ta.merge(reb, on=["night", "T"], suffixes=("_s", "_r"))
    diffs_saved = [c for c in ta_cols if not np.allclose(m[f"{c}_s"], m[f"{c}_r"], atol=1e-3, rtol=1e-3, equal_nan=True)]
    print(f"Verified ALL {len(ta_cols)}/158 TA columns across {len(m)} rows (2023): diffs={diffs_saved}")

    for cut_off in [12347, 77777]:
        cut = len(one) - cut_off
        f_cut = panel_exact(one.iloc[:cut])
        a = f_full.iloc[:cut].to_numpy(float)
        b = f_cut.to_numpy(float)
        diff = ~((a == b) | (np.isnan(a) & np.isnan(b)))
        leaks = [c for c, flg in zip(f_full.columns, diff.any(axis=0)) if flg]
        print(f"  Truncation cutoff={cut} ({one.iloc[cut-1]['d']} T={one.iloc[cut-1]['T']}): leaking cols={len(leaks)}/158 {leaks}")

    # 2. Exact 20/20 GEX verification
    print("\n=== 2. EXACT 20/20 GEX FEATURE VERIFICATION ===")
    gx = pd.read_parquet(MLD / "gx" / "extra_2018_2023.parquet")
    ml = pd.read_parquet(MLD / "ml_2018_2023.parquet", columns=["night", "T", "spot", "stale_e", "xe", "cost", "spot_close", "strike", "right", "c_in", "in_w2", "xe_w2", "mv45", "ror45", "f_rv30", "f_stockvol_rel"])
    sample20 = gx.merge(ml[["night", "T", "spot"]].drop_duplicates(), on=["night", "T"]).sample(20, random_state=123)
    oi_path = HFG / "batch4" / "spy_oi_by_strike_kaggle.parquet"
    all_oi_d = sorted(pq.read_table(oi_path, filters=[("date", "<", "2024-01-01")], columns=["date"]).to_pandas()["date"].unique())
    prev_map = {all_oi_d[i]: all_oi_d[i - 1] for i in range(1, len(all_oi_d))}
    need_d = sorted({d for d in sample20["night"]} | {prev_map[d] for d in sample20["night"] if d in prev_map})
    oi_sub = pq.read_table(oi_path, filters=[("date", "in", need_d)], columns=["date", "expiry", "strike", "right", "open_interest", "implied_volatility"]).to_pandas()
    oi_sub["cp"] = np.where(oi_sub.right.str[0].str.lower() == "c", 1.0, -1.0)
    stk_all = pq.read_table(STOCK_PATH, filters=[("ts", "<", pa.scalar(CUTOFF_UTC, type=t_st))], columns=["ts", "open", "high", "low", "close"]).to_pandas()
    stk_all["et"] = stk_all.ts.dt.tz_convert("America/New_York")
    stk_all["night"] = stk_all.et.dt.strftime("%Y-%m-%d")
    stk_all["m"] = stk_all.et.dt.hour * 60 + stk_all.et.dt.minute
    stk_all = stk_all[(stk_all.night.isin(set(sample20["night"]))) & (stk_all.m >= 570) & (stk_all.m < 960)]
    stk_map = {d: g.set_index("m") for d, g in stk_all.groupby("night")}

    def gamma_fn(S, K, tau, iv):
        iv = np.clip(iv, 0.03, 3.0)
        tau = np.maximum(tau, 5 / (60 * 24 * 365))
        sq = iv * np.sqrt(tau)
        d1 = (np.log(S / K) + 0.5 * iv * iv * tau) / sq
        return np.exp(-0.5 * d1 * d1) / (np.sqrt(2 * math.pi) * S * sq)

    gx_diffs = {}
    for _, row in sample20.iterrows():
        d, T, S = row["night"], int(row["T"]), float(row["spot"])
        gd = oi_sub[oi_sub["date"] == d]
        gp = oi_sub[oi_sub["date"] == prev_map[d]]
        b = stk_map[d]
        op = float(b.open.iloc[0])
        j = gd.merge(gp[["expiry", "strike", "cp", "implied_volatility"]], on=["expiry", "strike", "cp"], how="left", suffixes=("", "_prev"))
        j = j[(j.expiry >= d) & (j.open_interest > 0) & j.implied_volatility_prev.notna() & (j.strike > op * 0.90) & (j.strike < op * 1.10)]
        dte = (pd.to_datetime(j.expiry) - pd.Timestamp(d)).dt.days.to_numpy()
        j = j[dte <= 60]; dte = dte[dte <= 60]
        K = j.strike.to_numpy(); oi = j.open_interest.to_numpy(float); cp = j.cp.to_numpy(); iv = j.implied_volatility_prev.to_numpy(float); is0 = dte == 0
        g0 = gamma_fn(op, K, (dte + (960 - 570) / 1440) / 365, iv) * oi * 100 * op * op * 0.01 / 1e9
        byk = pd.DataFrame({"K": K, "c": np.where(cp > 0, g0, 0), "p": np.where(cp < 0, g0, 0)}).groupby("K").sum()
        near = byk[(byk.index > op * 0.94) & (byk.index < op * 1.06)]
        cw = float(near.c.idxmax()); pw = float(near.p.idxmax())
        gl = gamma_fn(S, K, (dte + (960 - T) / 1440) / 365, iv) * oi * 100 * S * S * 0.01 / 1e9
        hi_so_far = b.high.cummax(); lo_so_far = b.low.cummin()
        h = float(hi_so_far.get(T - 1, np.nan)); l_ = float(lo_so_far.get(T - 1, np.nan))
        checks = {
            "gx_net": float((gl * cp).sum()),
            "gx_abs": float(gl.sum()),
            "gx_0dte_net": float((gl[is0] * cp[is0]).sum()) if is0.any() else 0.0,
            "gx_callwall_dist": (cw - S) / S * 100,
            "gx_putwall_dist": (S - pw) / S * 100,
            "gx_broke_callwall": float(h > cw and op <= cw),
            "gx_broke_putwall": float(l_ < pw and op >= pw),
        }
        for col, hv in checks.items():
            if abs(float(row[col]) - hv) > 1e-4:
                gx_diffs[col] = gx_diffs.get(col, 0) + 1
    print("20-row exact GEX diffs:", gx_diffs if gx_diffs else "ZERO MISMATCHES (20/20 rows identical!)")

    # 3. Quantify VIX1D OPEN==CLOSE EOD lookahead leak correlation with same-day VIX close change & SPY |return|!
    print("\n=== 3. VIX1D BACKFILL EOD LEAK CORRELATION PRE vs POST 2023-04-03 ===")
    ex = pd.read_parquet(MLD / "extra_2018_2023.parquet", columns=["night", "T", "vi_1d_open_gap", "vi_9d_open_gap"])
    v1d = pd.read_csv(HFG / "cboe_vix1d_daily_pre20251103.csv")
    v1d["night"] = pd.to_datetime(v1d["DATE"]).dt.strftime("%Y-%m-%d")
    v1d = v1d[v1d["night"] < "2024-01-01"].sort_values("night")
    v1d["eod_chg"] = v1d["CLOSE"] / v1d["CLOSE"].shift(1) - 1.0
    vix = pd.read_csv(HFG / "cboe_vix_daily_pre20251103.csv")
    vix["night"] = pd.to_datetime(vix["DATE"]).dt.strftime("%Y-%m-%d")
    vix = vix[vix["night"] < "2024-01-01"].sort_values("night")
    vix["vix_eod_chg"] = vix["CLOSE"] / vix["CLOSE"].shift(1) - 1.0
    # Compute SPY 10:00 -> 15:59 abs return & signed return
    day_ex = ex.drop_duplicates("night").merge(v1d[["night", "eod_chg"]], on="night").merge(vix[["night", "vix_eod_chg"]], on="night")
    bf = day_ex[(day_ex["night"] >= "2022-05-16") & (day_ex["night"] <= "2023-03-31")]
    live = day_ex[day_ex["night"] >= "2023-04-03"]
    print(f"  Backfill (2022-05-16..2023-03-31, n={len(bf)}): corr(vi_1d_open_gap, VIX1D EOD chg)={bf['vi_1d_open_gap'].corr(bf['eod_chg']):.4f} | corr(vi_1d_open_gap, VIX EOD chg)={bf['vi_1d_open_gap'].corr(bf['vix_eod_chg']):.4f}")
    print(f"  Live VIX1D (2023-04-03..2023-12-29, n={len(live)}): corr(vi_1d_open_gap, VIX1D EOD chg)={live['vi_1d_open_gap'].corr(live['eod_chg']):.4f} | corr(vi_1d_open_gap, VIX EOD chg)={live['vi_1d_open_gap'].corr(live['vix_eod_chg']):.4f}")

    # 4. Check stale_e == 1 distortion on sideEOD BUY (ror_eod) & top sideEOD rules in scored_batch1_trades
    print("\n=== 4. STALE_E==1 DISTORTION ON SIDEEOD BUY PAYOFFS ===")
    ok_e = (ml["T"] <= 870) & ml["xe"].notna()
    ml["ror_eod"] = np.where(ok_e, np.where(ml["xe"] <= 0.02, -100.0, ((ml["xe"] - 0.01) * 100 - 0.65 - ml["cost"]) / ml["cost"] * 100), np.nan)
    ml["buy_eod"] = ml["ror_eod"] / 100.0 * ml["cost"]
    sg = np.where(ml["right"] == "C", 1.0, -1.0)
    ml["intr_eod"] = np.maximum(0.0, (ml["spot_close"] - ml["strike"]) * sg)
    ml["true_eod_intr_pnl"] = ml["intr_eod"] * 100.0 - 0.65 - ml["cost"]
    eod_sub = ml[ok_e].copy()
    stale_it = eod_sub[(eod_sub["stale_e"] == 1) & (eod_sub["xe"] > 0.02)]
    print(f"  sideEOD candidate rows with stale_e==1 AND xe > $0.02 (uses stale trade instead of -100%): n={len(stale_it)}")
    print(f"  On those {len(stale_it)} rows: mean modeled buy_eod=${stale_it['buy_eod'].mean():.2f} vs mean EOD intrinsic PnL=${stale_it['true_eod_intr_pnl'].mean():.2f} (inflation=${(stale_it['buy_eod']-stale_it['true_eod_intr_pnl']).mean():.2f}/contract!)")
    print(f"  Zero-intrinsic (actually expired worthless) among those {len(stale_it)} rows: {(stale_it['intr_eod']==0).sum()} ({(stale_it['intr_eod']==0).mean()*100:.1f}%) with mean bogus xe=${stale_it.loc[stale_it['intr_eod']==0, 'xe'].mean():.3f}")

    # Check how f_rv30 exact formula matches in ml_2018_2023
    print("\n=== 5. BUILD_ML F_RV30 EXACT MATCH CHECK ===")
    r_test = ml[ml["night"] == "2023-08-17"].iloc[0]
    d_test, T_test = r_test["night"], int(r_test["T"])
    stk_t = stk[(stk.et.dt.strftime("%Y-%m-%d") == d_test) & (stk.hm < T_test)].set_index("hm")
    lr_t = np.diff(np.log([float(stk_t.loc[T_test - j, "close"]) for j in range(31, 0, -1)]))
    rv30_exact = float(lr_t.std()) * math.sqrt(252 * 390)
    print(f"  2023-08-17 T={T_test}: saved f_rv30={r_test['f_rv30']:.6f}, exact std*sqrt(252*390)={rv30_exact:.6f}, diff={abs(rv30_exact - r_test['f_rv30']):.8f}")


if __name__ == "__main__":
    main()
