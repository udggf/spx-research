"""Extended build for the final replay: lockbox 2016 .. 2025-10 + moomoo 2025-11-03 .. 2026-11-25 (data only).
variant main: moomoo as built; variant sens: minute-959 close replaced by minute 958 close (history convention, near as possible)."""
import os, sys, pandas as pd, numpy as np
LB = os.path.expanduser("~/mm/in/lockbox_build/base"); MM = os.path.expanduser("~/mm/oos/moomoo/base")
COLS = ["date", "minute", "B_open", "B_high", "B_low", "B_close", "B_volume", "B_ffill"]
for var in ("main", "sens"):
    out = os.path.expanduser(f"~/mm/oos/build_{var}/base"); os.makedirs(out, exist_ok=True)
    for y in range(2016, 2025):
        dst = os.path.join(out, f"{y}.parquet")
        if not os.path.exists(dst):
            os.symlink(os.path.join(LB, f"{y}.parquet"), dst)
    lb25 = pd.read_parquet(os.path.join(LB, "2025.parquet"), columns=COLS); lb25["date"] = lb25.date.astype(str).str[:10]
    mm = pd.concat([pd.read_parquet(os.path.join(MM, f"{y}.parquet")) for y in (2025, 2026)], ignore_index=True)
    mm["date"] = mm.date.astype(str).str[:10]; mm["minute"] = mm.minute.astype(int); mm["B_ffill"] = 0
    mm = mm[(mm.minute >= 570) & (mm.minute <= 959)][COLS].sort_values(["date", "minute"]).reset_index(drop=True)
    if var == "sens":
        c958 = mm[mm.minute == 958].set_index("date").B_close; k = mm.minute == 959
        mm.loc[k, "B_close"] = mm.loc[k, "date"].map(c958).values
        mm.loc[k, "B_high"] = np.maximum(mm.loc[k, "B_open"], mm.loc[k, "B_close"]); mm.loc[k, "B_low"] = np.minimum(mm.loc[k, "B_open"], mm.loc[k, "B_close"])
    assert lb25.date.max() < mm.date.min()
    pd.concat([lb25, mm[mm.date < "2026"]], ignore_index=True).to_parquet(os.path.join(out, "2025.parquet"), index=False)
    mm[mm.date >= "2026"].to_parquet(os.path.join(out, "2026.parquet"), index=False)
    print(var, "2025 rows", len(lb25) + (mm.date < "2026").sum(), "2026 rows", (mm.date >= "2026").sum())
