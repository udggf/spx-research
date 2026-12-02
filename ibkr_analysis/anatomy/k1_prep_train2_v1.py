#!/usr/bin/env python3
"""PREREG K1 step 1 (`k1_prep_train2_v1.py`): SPY regular-session one-minute bars and the decision list for the Kronos test.
Bars 3 Jun 2024 - 30 Apr 2026 (June 2024 only supplies the first look-back windows); decisions every 15 minutes
09:45-15:30 New York from 1 Jul 2024, where the 400 bars before and the 16 bars after exist. May-Oct 2026 is not loaded."""
import glob, json, os
import numpy as np, pandas as pd

MM = os.path.expanduser("~/mm"); OUT = os.path.join(MM, "ag_work", "k1"); os.makedirs(OUT, exist_ok=True)
fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if "2024-06" <= os.path.basename(f)[:7] <= "2026-04"]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
raw["ts"] = pd.to_datetime(raw["time_key"].astype(str)); raw["date"] = raw["ts"].dt.strftime("%Y-%m-%d"); raw["m"] = (raw["ts"].dt.hour * 60 + raw["ts"].dt.minute).astype(np.int32)
b = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True)
assert b["date"].max() <= "2026-04-30"
b["amount"] = b["volume"] * (b["high"] + b["low"] + b["close"]) / 3.0
b = b[["ts", "date", "m", "open", "high", "low", "close", "volume", "amount"]]
pos = {(d, m): i for i, (d, m) in enumerate(zip(b["date"], b["m"]))}
dec = []
for d in sorted(b["date"].unique()):
    if d < "2024-07-01": continue
    for m in range(585, 931, 15):
        g = pos.get((d, m))
        if g is None or g < 399: continue
        if (d, m + 1) not in pos or (d, m + 16) not in pos: continue
        if not all((d, m + k) in pos for k in range(1, 17)): continue
        dec.append((g, d, m))
D = pd.DataFrame(dec, columns=["g", "date", "m"])
b.to_parquet(os.path.join(OUT, "k1_bars.parquet"), index=False); D.to_parquet(os.path.join(OUT, "k1_decisions.parquet"), index=False)
json.dump({"n_decisions": int(len(D)), "days": int(D["date"].nunique()), "first": D["date"].min(), "last": D["date"].max(), "bars": int(len(b))}, open(os.path.join(OUT, "k1_meta.json"), "w"))
print("bars %d | decisions %d on %d days, %s to %s | per day median %d" % (len(b), len(D), D["date"].nunique(), D["date"].min(), D["date"].max(), int(D.groupby("date").size().median())))
