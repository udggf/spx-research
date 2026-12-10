#!/usr/bin/env python3
"""Cycle A15 Step 1 (`ag_a15_addon_prep_train2_v1.py`): add cross-market context and a volatility unit to the A12 dataset.
  - Reads `ag_a12_dataset.npz` (decisions at 5-minute closes) and writes `ag_a15_dataset.npz`:
      * `Xctx` = the 48 A12 context columns + 42 cross-market columns (14 symbols x 3), all known at the decision minute;
      * `dec_vol` = prior 14-day mean daily range / prior close (the day's normal range, known before the open).
  - Pure market data ONLY (`<= 2026-04-30`; May-Oct 2026 never opened). No outcome column is touched.
"""
import glob, os, time
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm")
OUT_DIR = os.path.join(MM, "ag_work")
CUTOFF_SEALED = "2026-05-01"
SYMS = ["SPY", "QQQ", "IWM", "DIA", "VXX", "TLT", "HYG", "GLD", "SMH", "XLF", "XLE", "NVDA", "AAPL", "MSFT"]


def load_rth(sym, cols):
    fs = sorted(glob.glob(os.path.join(MM, "in", "moomoo", "1m", sym, "*.parquet")))
    fs = [f for f in fs if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]
    raw = pd.concat([pd.read_parquet(f, columns=cols) for f in fs], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"])
    raw["date"] = ts.dt.strftime("%Y-%m-%d")
    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)
    return raw[(raw["date"] < CUTOFF_SEALED) & (raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True)


def main():
    t0 = time.time()
    # The SPY minute frame, built exactly as the A11 / A12 prep builds it, so `dec_gk` indexes the same rows.
    rth = load_rth("SPY", ["time_key", "open", "high", "low", "close", "volume"])
    day_bars = rth.groupby("date", sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("m", "size"))
    day_bars = day_bars[day_bars["n"] >= 180].copy()
    valid_dates = list(day_bars.index)
    d_idx_map = {d: i for i, d in enumerate(valid_dates)}
    rth = rth[rth["date"].isin(d_idx_map)].copy().reset_index(drop=True)

    D = np.load(os.path.join(OUT_DIR, "ag_a12_dataset.npz"))
    gk = D["dec_gk"].astype(np.int64)
    date_int = (rth["date"].str[:4].astype(int) * 10000 + rth["date"].str[5:7].astype(int) * 100 + rth["date"].str[8:10].astype(int)).to_numpy()
    assert len(rth) == len(D["X1m"]), (len(rth), len(D["X1m"]))
    assert (rth["m"].to_numpy()[gk] == D["dec_tm"]).all() and (date_int[gk] == D["dec_dt"]).all(), "row index does not match the A12 dataset"

    # Position of each row inside its day, and the day's first row.
    grp = rth.groupby("date", sort=False)
    loc_in_day = grp.cumcount().to_numpy()
    first_idx = (np.arange(len(rth)) - loc_in_day)

    key = pd.MultiIndex.from_frame(rth[["date", "m"]])
    cols = []
    for sym in SYMS:
        s = rth[["date", "m", "close"]] if sym == "SPY" else load_rth(sym, ["time_key", "close"])[["date", "m", "close"]]
        c = s.set_index(["date", "m"])["close"].reindex(key).ffill().bfill().to_numpy(np.float64)  # last known price (causal)
        lc = np.log(np.maximum(c, 1e-6))
        base = lc[first_idx]                                   # the symbol's price at the day's first minute (09:31)
        since_open = lc - base
        lc5 = pd.Series(lc).shift(5).to_numpy(); lc30 = pd.Series(lc).shift(30).to_numpy()
        r5 = np.where(loc_in_day >= 5, lc - lc5, since_open)   # never reaches across the overnight gap
        r30 = np.where(loc_in_day >= 30, lc - lc30, since_open)
        for x in (r5, r30, since_open):
            sd = pd.Series(x).rolling(3900, min_periods=390).std(ddof=0).shift(1).to_numpy()   # past 10 days, excludes this minute
            z = np.clip(x / np.where(np.isfinite(sd) & (sd > 1e-7), sd, np.nan), -6.0, 6.0)
            cols.append(np.nan_to_num(z, nan=0.0).astype(np.float32))
        print(f"[A15 Prep] {sym}: aligned, missing-before-fill share {float(s.set_index(['date','m'])['close'].reindex(key).isna().mean()):.4f}", flush=True)
    cross = np.column_stack(cols)                               # (rows, 42)

    Dc, Dh, Dl = day_bars["c"].to_numpy(np.float64), day_bars["h"].to_numpy(np.float64), day_bars["l"].to_numpy(np.float64)
    D_atr = pd.Series(Dh - Dl).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    d_i = np.array([d_idx_map[d] for d in rth["date"].to_numpy()[gk]])
    dec_vol = (np.maximum(D_atr[d_i], 0.5) / Dc[np.maximum(d_i - 1, 0)]).astype(np.float32)

    Xctx = np.concatenate([D["Xctx"].astype(np.float32), cross[gk]], axis=1)
    out = {k: D[k] for k in D.files if k != "Xctx"}
    npz_p = os.path.join(OUT_DIR, "ag_a15_dataset.npz")
    np.savez_compressed(npz_p, Xctx=Xctx, dec_vol=dec_vol, **out)
    print(f"[A15 Prep] Saved {npz_p}: N_dec={len(gk):,}, Xctx={Xctx.shape}, dec_vol median {float(np.median(dec_vol)):.5f}, nonfinite {int((~np.isfinite(Xctx)).sum())}, size={os.path.getsize(npz_p)/1e6:.2f} MB [{time.time()-t0:.1f}s]", flush=True)


if __name__ == "__main__":
    main()
