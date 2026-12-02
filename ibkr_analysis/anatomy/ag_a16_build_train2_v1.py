#!/usr/bin/env python3
"""Cycle A16 Step 2 (`ag_a16_build_train2_v1.py`): merge the four symbols' decision datasets into `ag_a16_dataset.npz`.
  - Symbols: SPY (= `ag_a12_dataset.npz`), QQQ, IWM, DIA (`ag_a16_<SYM>.npz`, built by `ag_a16_prep_symbol_train2_v1.py`).
  - Adds `dec_sym` (0..3), `dec_vol` (the symbol's prior 14-day mean daily range / prior close) and 15 columns
    known before the decision minute (Fed decision day, calendar, prior-day VIX curve) after the 48 context columns.
  - Pure market data ONLY (`<= 2026-04-30`). No outcome column is changed.
"""
import glob, os, time
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm")
OUT_DIR = os.path.join(MM, "ag_work")
INP = os.path.join(OUT_DIR, "a16_inputs")
CUTOFF_SEALED = "2026-05-01"
SYMS = ["SPY", "QQQ", "IWM", "DIA"]


def load_rth(sym):
    fs = sorted(glob.glob(os.path.join(MM, "in", "moomoo", "1m", sym, "*.parquet")))
    fs = [f for f in fs if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"])
    raw["date"] = ts.dt.strftime("%Y-%m-%d")
    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)
    return raw[(raw["date"] < CUTOFF_SEALED) & (raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True)


def daily_prior(csv_path, date_col, fmt):
    """Series: date string -> the close of the last trading day strictly BEFORE that date."""
    v = pd.read_csv(csv_path)
    v["d"] = pd.to_datetime(v[date_col], format=fmt).dt.strftime("%Y-%m-%d")
    return v.sort_values("d").drop_duplicates("d").set_index("d")["CLOSE"].astype(float)


def main():
    t0 = time.time()
    parts = {k: [] for k in ("X1m", "X5m", "day_start_rth", "dec_gk", "dec_dt", "dec_tm", "dec_entm", "Xctx", "Y_moves", "Y_exm", "mv_15m", "dec_vol", "dec_sym")}
    off = 0
    for si, sym in enumerate(SYMS):
        D = np.load(os.path.join(OUT_DIR, "ag_a12_dataset.npz" if sym == "SPY" else f"ag_a16_{sym}.npz"))
        rth = load_rth(sym)
        day_bars = rth.groupby("date", sort=True).agg(h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("m", "size"))
        day_bars = day_bars[day_bars["n"] >= 180].copy()
        d_idx_map = {d: i for i, d in enumerate(day_bars.index)}
        rth = rth[rth["date"].isin(d_idx_map)].copy().reset_index(drop=True)
        gk = D["dec_gk"].astype(np.int64)
        date_int = (rth["date"].str[:4].astype(int) * 10000 + rth["date"].str[5:7].astype(int) * 100 + rth["date"].str[8:10].astype(int)).to_numpy()
        assert len(rth) == len(D["X1m"]), (sym, len(rth), len(D["X1m"]))
        assert (rth["m"].to_numpy()[gk] == D["dec_tm"]).all() and (date_int[gk] == D["dec_dt"]).all(), f"{sym}: row index mismatch"
        Dc, Dh, Dl = day_bars["c"].to_numpy(np.float64), day_bars["h"].to_numpy(np.float64), day_bars["l"].to_numpy(np.float64)
        D_atr = pd.Series(Dh - Dl).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
        d_i = np.array([d_idx_map[d] for d in rth["date"].to_numpy()[gk]])
        # floor of 0.5 dollars scaled to the symbol's price (the SPY prep used 0.5 at SPY's price level)
        vol = (np.maximum(D_atr[d_i], 0.0008 * Dc[np.maximum(d_i - 1, 0)]) / Dc[np.maximum(d_i - 1, 0)]).astype(np.float32)
        parts["X1m"].append(D["X1m"]); parts["X5m"].append(D["X5m"])
        parts["day_start_rth"].append(D["day_start_rth"].astype(np.int64) + off)
        parts["dec_gk"].append(gk + off)
        for k in ("dec_dt", "dec_tm", "dec_entm", "Xctx", "Y_moves", "Y_exm", "mv_15m"):
            parts[k].append(D[k])
        parts["dec_vol"].append(vol); parts["dec_sym"].append(np.full(len(gk), si, np.int8))
        print(f"[A16 Build] {sym}: rows {len(gk):,}, days {len(np.unique(D['dec_dt']))}, minute rows {len(rth):,}, median normal range {float(np.median(vol)):.5f}", flush=True)
        off += len(rth)
    M = {k: np.concatenate(v) for k, v in parts.items()}

    # ---- 15 columns known before the decision minute ----
    dt = M["dec_dt"]; tm = M["dec_tm"].astype(np.int32)
    days = np.unique(dt)
    dstr = pd.to_datetime(pd.Series(days.astype(str)), format="%Y%m%d")
    cal = pd.DataFrame({"d": days, "ts": dstr})
    cal["dow"] = cal["ts"].dt.dayofweek
    cal["ym"] = cal["ts"].dt.strftime("%Y%m")
    cal["dom"] = cal["ts"].dt.day
    cal["third_fri"] = ((cal["dow"] == 4) & (cal["dom"] >= 15) & (cal["dom"] <= 21)).astype(float)
    cal["quad"] = (cal["third_fri"] > 0) & cal["ts"].dt.month.isin([3, 6, 9, 12])
    cal["first_fri"] = ((cal["dow"] == 4) & (cal["dom"] <= 7)).astype(float)
    cal["month_end"] = (cal["ym"] != cal["ym"].shift(-1)).astype(float)       # last trading day of the month (calendar fact)
    cal.loc[cal.index[-1], "month_end"] = 1.0 if str(days[-1])[6:] in ("30", "31") else 0.0
    cal["month_start"] = (cal["ym"] != cal["ym"].shift(1)).astype(float)
    fomc = set(int(x.replace("-", "")) for x in open(os.path.join(INP, "fomc_decision_days.txt")).read().split())
    cal["fomc"] = cal["d"].isin(fomc).astype(float)
    vix = daily_prior(os.path.join(MM, "oos", "VIX_History_ext.csv"), "DATE", "%m/%d/%Y")
    v9 = daily_prior(os.path.join(INP, "VIX9D_History.csv"), "DATE", "%m/%d/%Y")
    v3 = daily_prior(os.path.join(INP, "VIX3M_History.csv"), "DATE", "%m/%d/%Y")
    ds = cal["ts"].dt.strftime("%Y-%m-%d")
    def prior(series):
        s = series.sort_index()
        pos = np.searchsorted(s.index.to_numpy(), ds.to_numpy(), side="left") - 1     # strictly before the day
        return np.where(pos >= 0, s.to_numpy()[np.maximum(pos, 0)], np.nan)
    pv, p9, p3 = prior(vix), prior(v9), prior(v3)
    cal["r9"] = np.clip(np.nan_to_num(p9 / pv - 1.0, nan=0.0), -0.6, 0.6) * 5.0
    cal["r3"] = np.clip(np.nan_to_num(pv / p3 - 1.0, nan=0.0), -0.6, 0.6) * 5.0
    cal = cal.set_index("d")
    row = cal.loc[dt]
    f_day = row["fomc"].to_numpy()
    ev = np.column_stack([
        f_day, f_day * (tm < 840), f_day * (tm >= 840),
        *[(row["dow"].to_numpy() == k).astype(float) for k in range(5)],
        row["third_fri"].to_numpy(), row["quad"].to_numpy().astype(float), row["month_end"].to_numpy(), row["month_start"].to_numpy(), row["first_fri"].to_numpy(),
        row["r9"].to_numpy(), row["r3"].to_numpy(),
    ]).astype(np.float32)
    assert ev.shape[1] == 15 and np.isfinite(ev).all()
    M["Xctx"] = np.concatenate([M["Xctx"].astype(np.float32), ev], axis=1)
    npz_p = os.path.join(OUT_DIR, "ag_a16_dataset.npz")
    np.savez_compressed(npz_p, **M)
    print(f"[A16 Build] Saved {npz_p}: rows {len(dt):,}, Xctx {M['Xctx'].shape}, X1m {M['X1m'].shape}, Fed days in data {int(cal['fomc'].sum())}, "
          f"VIX-curve rows missing {int(np.isnan(p9).sum())}/{int(np.isnan(p3).sum())}, size={os.path.getsize(npz_p)/1e6:.1f} MB [{time.time()-t0:.1f}s]", flush=True)


if __name__ == "__main__":
    main()
