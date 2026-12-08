#!/usr/bin/env python3
"""PREREG_2026-12-09_put-below-200-day-open-2024-25_v1.md: the 86 filed open puts of 2024-25 split by the prior close against its 200-day mean. ONE run."""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
RES = os.path.join(HERE, "pb2_result_v1.json"); MOO = os.path.join(os.path.expanduser("~"), "mm", "in", "moomoo", "1m", "SPY")


def cell(x):
    if not len(x): return dict(n=0)
    v = x.ITM_at0.to_numpy(float); return dict(n=int(len(x)), days=int(x.d.nunique()), mean_pct=round(float(v.mean()), 2), winners_pct=round(float((v > 0).mean() * 100)), median_pct=round(float(np.median(v)), 1), spy_fell_pct=round(float((x.rem < 0).mean() * 100)))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    T = pd.read_csv(os.path.join(HERE, "rdp_trades_v1.csv")); T = T[(T.d >= 20240102) & np.isfinite(T.ITM_at0)].reset_index(drop=True); HO.refuse(T.d.to_numpy(), "pb2"); assert HO.keep(T.d.to_numpy()).all()
    files = [f for f in sorted(glob.glob(os.path.join(MOO, "*.parquet"))) if "2022-10" <= os.path.basename(f)[:7] <= "2025-11"]
    B = pd.concat([pd.read_parquet(f, columns=["time_key", "close"]) for f in files], ignore_index=True); ts = pd.to_datetime(B.time_key.astype(str)); B["di"] = ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day; B["m"] = ts.dt.hour * 60 + ts.dt.minute
    B = B[HO.keep(B.di.to_numpy()) & (B.m >= 571) & (B.m <= 960)]; C = B.sort_values(["di", "m"]).groupby("di").close.last(); rel = C / C.rolling(200, min_periods=200).mean(); di = C.index.to_numpy()
    i = np.searchsorted(di, T.d.to_numpy()) - 1; assert (i >= 0).all(); T["rel"] = rel.to_numpy()[i]; assert np.isfinite(T.rel).all(); T["below"] = T.rel < 1
    b, a = cell(T[T.below]), cell(T[~T.below]); word = "TOO FEW" if b["n"] < 10 else "HOLDS" if (b["mean_pct"] > 0 and b["mean_pct"] - a.get("mean_pct", 0.0) >= 5) else "FAILS"
    out = dict(WORD=word, rows=int(len(T)), below=b, above=a, below_days=sorted(int(d) for d in T.d[T.below].unique()), below_by_year={int(y): cell(g) for y, g in T[T.below].groupby(T.d // 10000)}, above_by_year={int(y): cell(g) for y, g in T[~T.below].groupby(T.d // 10000)})
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444); print(json.dumps(out, indent=1))
