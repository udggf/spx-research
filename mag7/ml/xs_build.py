"""Build per-ticker option window table for PREREG_2026-11-19_cross-section-g1-g3.md (read-only on raw data).
For every (day, expiry, strike, right): last trade in 15:40-15:44 (c1545), 15:00-15:44 (c1500), 09:30-15:44 (cday),
09:45-09:59 (c0945), 10:00-10:29 (c1000). Trade dates 2021-08-01 .. 2023-06-30 only (validation / locked never read).
Output: mag7/ml/xs_agg/<TICKER>.parquet"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

RAW = Path(r"D:\0dte\market_data\hf_gemini\raw\options_1m"); OUT = Path(__file__).parent / "xs_agg"; OUT.mkdir(exist_ok=True)
LO, HI = pd.Timestamp("2021-08-01", tz="UTC"), pd.Timestamp("2023-07-01 04:00", tz="UTC")   # HI = 2023-07-01 00:00 ET
WIN = {"c1545": (940, 945), "c1500": (900, 945), "cday": (570, 945), "c0945": (585, 600), "c1000": (600, 630)}
KEY = ["d", "expiry", "strike", "right"]


def one(t):
    out = OUT / f"{t}.parquet"
    if out.exists():
        return t, "kept"
    parts = []
    for f in sorted(RAW.glob(f"{t}_*.parquet")):
        if int(f.stem.split("_")[-1]) < 2021:
            continue
        x = pq.read_table(f, columns=["ts", "expiry", "right", "strike", "close"],
                          filters=[("ts", ">=", LO), ("ts", "<", HI)]).to_pandas()
        if not len(x):
            continue
        et = x.ts.dt.tz_convert("America/New_York")
        assert et.max() < pd.Timestamp("2023-07-01", tz="America/New_York")
        x["d"] = et.dt.tz_localize(None).dt.normalize()
        x["m"] = (et.dt.hour * 60 + et.dt.minute).astype("int16")
        x = x[(x.m >= 570) & (x.m < 945)]
        x["expiry"] = pd.to_datetime(x.expiry.astype(str).str[:10])
        x = x.sort_values("ts")
        cols = []
        for name, (a, b) in WIN.items():
            cols.append(x[(x.m >= a) & (x.m < b)].groupby(KEY, sort=False).close.last().rename(name))
        parts.append(pd.concat(cols, axis=1).reset_index())
    if not parts:
        return t, "no data"
    y = pd.concat(parts).groupby(KEY).last().reset_index()      # a contract sits in one expiry-year file only
    y.to_parquet(out, index=False)
    return t, len(y)


if __name__ == "__main__":
    U = pd.read_csv("D:/0dte/mag7/data/universe_200.csv")
    todo = list(U.ticker)
    with ProcessPoolExecutor(max_workers=int(sys.argv[1]) if len(sys.argv) > 1 else 6) as ex:
        for i, (t, n) in enumerate(ex.map(one, todo)):
            print(i + 1, t, n, flush=True)
    print("done")
