"""Line 3: Cross-Asset 1-5 Minute Lead-Lag into SPY (moomoo 1m, 2019-2026).

Executed on train2 (~/mm/venv, nice, max 4 workers). Strictly follows:
  D:\\0dte\\ibkr_analysis\\anatomy\\ag_intraday\\PREREG_2026-11-27_intraday-edge-search_v1.md
Moomoo time_key is bar END in NY local time (09:31..16:00 RTH).
"""
from __future__ import annotations

import glob
import json
import os
import pathlib
import time

import numpy as np
import pandas as pd

ASSETS = [
    "QQQ", "IWM", "DIA", "SMH", "XLK", "XLF", "XLE",
    "TLT", "HYG", "GLD", "UVXY", "VXX",
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA",
]
MAG7 = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]


from scipy.stats import rankdata

def fast_auc(y: np.ndarray, score: np.ndarray) -> float:
    m = np.isfinite(y) & np.isfinite(score)
    y = y[m]
    score = score[m]
    n1 = int(np.sum(y == 1))
    n0 = int(np.sum(y == 0))
    if n1 < 50 or n0 < 50:
        return float("nan")
    ranks = rankdata(score, method="average")
    r1 = float(np.sum(ranks[y == 1]))
    return (r1 - n1 * (n1 + 1) / 2.0) / (n1 * n0)


def day_block_bootstrap_auc(dates: np.ndarray, y: np.ndarray, score: np.ndarray, n_boot: int = 1000, seed: int = 42, alpha_bonf: float = 0.05):
    m = np.isfinite(y) & np.isfinite(score)
    dates, y, score = dates[m], y[m], score[m]
    pt = fast_auc(y, score)
    if not np.isfinite(pt):
        return pt, float("nan"), float("nan"), float("nan")
    uniq, inv = np.unique(dates, return_inverse=True)
    n_days = len(uniq)
    by_day_y = [[] for _ in range(n_days)]
    by_day_s = [[] for _ in range(n_days)]
    # Group efficiently via sort on inv
    ord_d = np.argsort(inv, kind="mergesort")
    inv_s = inv[ord_d]
    y_s = y[ord_d]
    s_s = score[ord_d]
    splits = np.flatnonzero(np.diff(inv_s)) + 1
    y_chunks = np.split(y_s, splits)
    s_chunks = np.split(s_s, splits)
    rng = np.random.default_rng(seed)
    aucs = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        idx = rng.integers(0, len(y_chunks), size=len(y_chunks))
        yb = np.concatenate([y_chunks[k] for k in idx])
        sb = np.concatenate([s_chunks[k] for k in idx])
        aucs[b] = fast_auc(yb, sb)
    aucs = aucs[np.isfinite(aucs)]
    lo95, hi95 = np.quantile(aucs, [0.025, 0.975])
    q_b = max(alpha_bonf / 2.0, 1.0 / (len(aucs) + 1))
    return float(pt), float(lo95), float(hi95), float(np.quantile(aucs, q_b))


def load_ticker_rth(moomoo_dir: str, ticker: str) -> pd.Series:
    files = sorted(glob.glob(os.path.join(moomoo_dir, "1m", ticker, "*.parquet")))
    dfs = []
    for f in files:
        ym = os.path.basename(f).replace(".parquet", "")
        if ym < "2019-01":
            continue
        dfs.append(pd.read_parquet(f, columns=["time_key", "close"]))
    df = pd.concat(dfs, ignore_index=True)
    ts = pd.to_datetime(df["time_key"])
    m = ts.dt.hour * 60 + ts.dt.minute
    ok = (m >= 571) & (m <= 960)
    df = df.loc[ok].copy()
    df["ts"] = ts.loc[ok]
    df = df.sort_values("ts").drop_duplicates("ts", keep="last")
    return pd.Series(df["close"].to_numpy(dtype=np.float32), index=df["ts"], name=ticker)


def main():
    t0 = time.time()
    moomoo_dir = os.path.expanduser("~/mm/in/moomoo")
    print("[Line 3] Loading SPY + 19 cross-assets (2019-01..2026-11)...", flush=True)
    spy = load_ticker_rth(moomoo_dir, "SPY")
    panel = pd.DataFrame({"SPY": spy})
    panel["date"] = panel.index.strftime("%Y-%m-%d")
    panel["ym"] = panel.index.strftime("%Y-%m")
    panel["minute"] = panel.index.hour * 60 + panel.index.minute

    # Compute SPY same-day returns (strictly within each day, never crossing overnight!)
    g_spy = panel.groupby("date")["SPY"]
    panel["SPY_ret5"] = g_spy.pct_change(5)
    for h in (5, 15, 30):
        panel[f"y_{h}"] = g_spy.shift(-h) / panel["SPY"] - 1.0

    # Load all 19 assets aligned strictly to SPY's index (bar-END timestamps match exactly)
    feats = {}
    ret5_map = {}
    ret1_map = {}
    for tk in ASSETS:
        s = load_ticker_rth(moomoo_dir, tk).reindex(panel.index)
        g = s.groupby(panel["date"])
        r1 = g.pct_change(1).to_numpy(dtype=np.float32)
        r5 = g.pct_change(5).to_numpy(dtype=np.float32)
        rel5 = (r5 - panel["SPY_ret5"].to_numpy(dtype=np.float32)).astype(np.float32)
        feats[f"{tk}_1m"] = r1
        feats[f"{tk}_5m"] = r5
        feats[f"{tk}_rel5m"] = rel5
        ret1_map[tk] = r1
        ret5_map[tk] = r5

    # MAG7 composites
    mag1 = np.nanmean(np.vstack([ret1_map[k] for k in MAG7]), axis=0).astype(np.float32)
    mag5 = np.nanmean(np.vstack([ret5_map[k] for k in MAG7]), axis=0).astype(np.float32)
    feats["MAG7_1m"] = mag1
    feats["MAG7_5m"] = mag5
    feats["MAG7_rel5m"] = (mag5 - panel["SPY_ret5"].to_numpy(dtype=np.float32)).astype(np.float32)

    # RISK_5m composite standardized strictly on Build (2019-2021)
    dates_arr = panel["date"].to_numpy()
    ym_arr = panel["ym"].to_numpy()
    mins_arr = panel["minute"].to_numpy()
    b_mask_all = (dates_arr >= "2019-01-01") & (dates_arr <= "2021-12-31")
    c_mask_all = (dates_arr >= "2022-01-01") & (dates_arr <= "2024-12-31")
    r_mask_all = dates_arr >= "2025-01-01"

    def z_build(arr):
        v = arr[b_mask_all & np.isfinite(arr)]
        return (arr - float(np.mean(v))) / max(float(np.std(v)), 1e-8)

    feats["RISK_5m"] = (
        z_build(ret5_map["HYG"]) + z_build(ret5_map["SMH"]) - z_build(ret5_map["TLT"]) - z_build(ret5_map["VXX"])
    ).astype(np.float32)

    print(f"[Line 3] Loaded {len(panel):,} bars, {len(feats)} features in {time.time()-t0:.1f}s. Scoring 183 variants...", flush=True)

    N_VARIANTS = len(feats) * 3
    results = []
    for h in (5, 15, 30):
        y_raw = panel[f"y_{h}"].to_numpy(dtype=np.float32)
        win = (mins_arr >= 576) & (mins_arr <= 955 - h) & np.isfinite(y_raw) & (y_raw != 0.0)
        y_bin = (y_raw > 0).astype(np.int8)

        bm = win & b_mask_all
        cm = win & c_mask_all
        rm = win & r_mask_all

        yb, yc, yr = y_bin[bm], y_bin[cm], y_bin[rm]
        dc, ymc = dates_arr[cm], ym_arr[cm]

        for fname, arr in feats.items():
            raw_b = fast_auc(yb, arr[bm])
            if not np.isfinite(raw_b):
                continue
            sign = 1.0 if raw_b >= 0.5 else -1.0
            auc_b = raw_b if sign > 0 else 1.0 - raw_b
            sc = sign * arr[cm]
            sr = sign * arr[rm]
            auc_c = fast_auc(yc, sc)
            auc_r = fast_auc(yr, sr)

            # Check monthly AUCs (only for candidates >= 0.515 or top ones later, fast enough for all? 36 months x 183 = 6588 fast_aucs ~ 10s, compute for >=0.515)
            m_gt50 = None
            m_aucs = {}
            ci_lo = ci_hi = bonf_lo = None
            if np.isfinite(auc_c) and auc_c >= 0.515:
                for m_str in sorted(np.unique(ymc)):
                    mm = ymc == m_str
                    ma = fast_auc(yc[mm], sc[mm])
                    if np.isfinite(ma):
                        m_aucs[str(m_str)] = round(ma, 4)
                m_gt50 = f"{sum(1 for v in m_aucs.values() if v > 0.50)}/{len(m_aucs)}"
                _, lo, hi, blo = day_block_bootstrap_auc(dc, yc, sc, n_boot=500, seed=500 + h, alpha_bonf=0.05 / N_VARIANTS)
                ci_lo, ci_hi, bonf_lo = round(lo, 4), round(hi, 4), round(blo, 4)

            results.append({
                "horizon_m": h,
                "feature": fname,
                "build_sign": int(sign),
                "auc_build": round(auc_b, 4),
                "auc_check": round(auc_c, 4),
                "auc_report": round(auc_r, 4) if np.isfinite(auc_r) else None,
                "ci95_lo": ci_lo,
                "ci95_hi": ci_hi,
                "bonf_lo": bonf_lo,
                "months_gt50": m_gt50,
                "monthly_check": m_aucs,
            })

    # Always compute full 1000-rep bootstrap + monthly AUCs for top 5 by Check AUC
    top5 = sorted(results, key=lambda x: x["auc_check"], reverse=True)[:5]
    for row in top5:
        h = row["horizon_m"]
        y_raw = panel[f"y_{h}"].to_numpy(dtype=np.float32)
        win = (mins_arr >= 576) & (mins_arr <= 955 - h) & np.isfinite(y_raw) & (y_raw != 0.0)
        cm = win & c_mask_all
        yc = (y_raw[cm] > 0).astype(np.int8)
        sc = row["build_sign"] * feats[row["feature"]][cm]
        dc = dates_arr[cm]
        ymc = ym_arr[cm]
        m_aucs = {}
        for m_str in sorted(np.unique(ymc)):
            mm = ymc == m_str
            ma = fast_auc(yc[mm], sc[mm])
            if np.isfinite(ma):
                m_aucs[str(m_str)] = round(ma, 4)
        row["monthly_check"] = m_aucs
        row["months_gt50"] = f"{sum(1 for v in m_aucs.values() if v > 0.50)}/{len(m_aucs)}"
        _, lo, hi, blo = day_block_bootstrap_auc(dc, yc, sc, n_boot=1000, seed=900 + h, alpha_bonf=0.05 / N_VARIANTS)
        row["ci95_lo"], row["ci95_hi"], row["bonf_lo"] = round(lo, 4), round(hi, 4), round(blo, 4)

    out = {
        "n_variants_line": N_VARIANTS,
        "build_days": int(len(np.unique(dates_arr[b_mask_all]))),
        "check_days": int(len(np.unique(dates_arr[c_mask_all]))),
        "report_days": int(len(np.unique(dates_arr[r_mask_all]))),
        "elapsed_sec": round(time.time() - t0, 1),
        "results": results,
    }
    out_path = os.path.expanduser("~/ag_intraday/line3_cross_asset_results.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)

    print(f"\n=== [Line 3] TOP 15 CROSS-ASSET FEATURES (of {N_VARIANTS}, elapsed={out['elapsed_sec']}s) ===", flush=True)
    for r in sorted(results, key=lambda x: x["auc_check"], reverse=True)[:15]:
        print(
            f"h={r['horizon_m']:2d}m | {r['feature']:12s} | sgn={r['build_sign']:+d} | "
            f"Build={r['auc_build']:.4f} | Check={r['auc_check']:.4f} | Rep={r['auc_report']} | "
            f"CI95=[{r['ci95_lo']},{r['ci95_hi']}] | Bonf={r['bonf_lo']} | mos>0.5={r['months_gt50']}",
            flush=True,
        )


if __name__ == "__main__":
    main()
