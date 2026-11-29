"""Robustness check of the PASS in gex_layer1.log (NOT pre-registered; a check against a confound, not a new chance):
is 'short gamma at the open' just the overnight gap (or a VIX that moved overnight) in disguise?"""
import runpy, numpy as np, pandas as pd
ns = runpy.run_path("gex_layer1.py", run_name="x")
D, ols = ns["D"], ns["ols"]
s = pd.read_parquet("spy_stock_to2023.parquet", columns=["ts", "open", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); m = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(m >= 570) & (m < 960)].copy(); s["night"] = s.et.dt.strftime("%Y-%m-%d")
oc = s.groupby("night").agg(o=("open", "first"), c=("close", "last")).reset_index().sort_values("night")
oc["gap"] = np.log(oc.o / oc.c.shift(1))
v = pd.read_parquet("vix_daily_pre20251103.parquet", columns=["date", "open"]); v["night"] = v.date.astype(str).str[:10]
D = D.merge(oc[["night", "gap"]], on="night").merge(v[["night", "open"]].rename(columns={"open": "vixopen"}), on="night")
D["absgap"] = D.gap.abs() / D.vixprev * np.sqrt(252); D["downgap"] = np.minimum(D.gap, 0) / D.vixprev * np.sqrt(252)
D["y_vo"] = np.log(D.rv / (D.vixopen / 100)); D["c_vo"] = np.log(D.rv5 / (D.vixopen / 100))
print("days", len(D))
for lab, yc, xs, sub in [("primary again", "y", ["SHORT", "c"], D),
                         ("+ overnight gap size & down-gap", "y", ["SHORT", "c", "absgap", "downgap"], D),
                         ("VIX at the open as yardstick", "y_vo", ["SHORT", "c_vo"], D),
                         ("VIX open + gap controls", "y_vo", ["SHORT", "c_vo", "absgap", "downgap"], D),
                         ("2022-2023 only, VIX open + gap", "y_vo", ["SHORT", "c_vo", "absgap", "downgap"], D[D.year >= 2022]),
                         ("2023 only, VIX open + gap", "y_vo", ["SHORT", "c_vo", "absgap", "downgap"], D[D.year == 2023])]:
    b, t = ols(sub, yc, xs); print(f"{lab:36s} b {b:+.3f} (x{np.exp(b):.2f}) t {t:+.2f} n {len(sub)}")
print("share short-gamma after a down gap > 0.5%:", round(float(D.SHORT[D.gap < -0.005].mean()), 2), "| after up gap > 0.5%:", round(float(D.SHORT[D.gap > 0.005].mean()), 2), "| all:", round(float(D.SHORT.mean()), 2))
