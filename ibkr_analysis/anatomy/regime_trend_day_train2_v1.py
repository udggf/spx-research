#!/usr/bin/env python3
"""PREREG_2026-12-03_regime-trend-day-test_v1.md (`regime_trend_day_train2_v1.py`). No model fitted; no reserved period read."""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

P = lambda *a: print(*a, flush=True)  # noqa: E731
r = L.load_rth("SPY"); r["di"] = L.date_int(r["date"]); r = r[H.keep(r["di"].to_numpy())].reset_index(drop=True)
nb = r.groupby("date")["m"].size(); r = r[r["date"].isin(nb.index[nb >= 380])].reset_index(drop=True)
r["g"] = (r["m"] - 571) // 5
b = r.groupby(["date", "g"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m=("m", "last"), n=("m", "size")).reset_index()
b = b[b["n"] == 5].reset_index(drop=True)                                   # complete 5-minute bars, continuous across days
pc = b["c"].shift(1); tr = np.maximum(b["h"] - b["l"], np.maximum((b["h"] - pc).abs(), (b["l"] - pc).abs()))
b["atr9"] = tr.rolling(9).mean(); b["atr50"] = tr.rolling(50).mean()
up = b["h"].diff(); dn = -b["l"].diff(); pdm = np.where((up > dn) & (up > 0), up, 0.0); mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
w = lambda x: pd.Series(x).ewm(alpha=1 / 14, adjust=False).mean()  # noqa: E731   Wilder smoothing
atr14 = w(tr); pdi = 100 * w(pdm) / atr14; mdi = 100 * w(mdm) / atr14; dx = 100 * (pdi - mdi).abs() / (pdi + mdi).replace(0, np.nan); b["adx"] = w(dx.fillna(0)).to_numpy()
rows = []
for d, x in b.groupby("date", sort=True):
    a = x[x["m"] == 630]; e = x[x["m"] == 955]; aft = x[(x["m"] > 630) & (x["m"] <= 955)]
    if not len(a) or not len(e) or len(aft) < 60: continue
    a = a.iloc[0]; o0 = float(x["o"].iloc[0]); c1 = float(a["c"]); c2 = float(e["c"].iloc[0]); hi = float(aft["h"].max()); lo = float(aft["l"].min())
    hv = a["atr9"] / a["atr50"] >= 1.0; trd = a["adx"] >= 25; reg = (3 if trd else 4) if hv else (1 if trd else 2)
    rows.append({"date": int(d.replace("-", "")), "regime": reg, "atr_ratio": float(a["atr9"] / a["atr50"]), "adx": float(a["adx"]),
                 "trend_strength": abs(c2 - c1) / max(hi - lo, 1e-6), "cont_c": np.sign(c1 - o0) * (c2 - c1) / c1 * 68000.0})
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "n6_out", "regime_trend_day_v1.csv"), index=False)
R["wk"] = pd.to_datetime(R["date"].astype(str)).dt.strftime("%G%V")


def boot(x, y, col, sign=1.0):
    """One-sided weekly sign-flip p for mean(x) - mean(y) > 0 (y may be None: mean(x) > 0). Days are independent units grouped by week."""
    if y is None: v = sign * x[col].to_numpy(); d = v.mean(); t = pd.Series(v - d).groupby(x["wk"].to_numpy()).sum() / len(v)
    else:
        a = x[col].to_numpy(); c = y[col].to_numpy(); d = a.mean() - c.mean()
        t = (pd.Series(a - a.mean()).groupby(x["wk"].to_numpy()).sum() / len(a)).add(-pd.Series(c - c.mean()).groupby(y["wk"].to_numpy()).sum() / len(c), fill_value=0)
    return float(d), float(((np.random.default_rng(20261203).choice([-1.0, 1.0], size=(10000, len(t))) @ t.to_numpy()) >= d).mean())


out = {}
for nm, lo, hi in (("look 2019-2020", 0, 20201231), ("check 2022-2024", 20220110, 20241231), ("2025 to 19 Nov", 20250101, 20251119)):
    x = R[(R["date"] >= lo) & (R["date"] <= hi)]; o = {"days": int(len(x))}
    P("\n== %s: %d days" % (nm, len(x)))
    for g in (1, 2, 3, 4):
        y = x[x["regime"] == g]; o["regime_%d" % g] = {"days": int(len(y)), "trend_strength": round(float(y["trend_strength"].mean()), 3), "cont_after_cost_c": round(float(y["cont_c"].mean() - 9), 1)}
        P("   regime %d (%s): %3d days | trend strength %.3f | continuation after cost %+.1f cents" % (g, ["low-vol trend", "low-vol chop", "high-vol trend", "high-vol chop"][g - 1], len(y), y["trend_strength"].mean(), y["cont_c"].mean() - 9))
    tr_ = x[x["regime"].isin([1, 3])]; ch = x[x["regime"].isin([2, 4])]; o["trend_minus_chop"], o["p1"] = boot(tr_, ch, "trend_strength")
    y3 = x[x["regime"] == 3].assign(net=lambda z: z["cont_c"] - 9); o["reg3_net"], o["p2"] = boot(y3, None, "net"); o["reg3_minus_reg4_cont"] = round(float(y3["cont_c"].mean() - x[x["regime"] == 4]["cont_c"].mean()), 1)
    P("   trend regimes minus chop regimes, trend strength %+.3f (p %.3f) | regime 3 continuation after cost %+.1f (p %.3f) | regime 3 minus 4 %+.1f" % (o["trend_minus_chop"], o["p1"], o["reg3_net"], o["p2"], o["reg3_minus_reg4_cont"]))
    out[nm] = o
c = out["check 2022-2024"]; l = out["look 2019-2020"]
rule = {"1_trend_strength": bool(c["trend_minus_chop"] > 0 and c["p1"] <= 0.05 and l["trend_minus_chop"] > 0), "2_regime3_pays": bool(c["reg3_net"] > 0 and c["p2"] <= 0.05 and l["reg3_net"] > 0),
        "3_reg3_above_reg4": bool(c["reg3_minus_reg4_cont"] > 0 and l["reg3_minus_reg4_cont"] > 0)}
rule["pass"] = all(rule.values()); out["rule"] = rule; P("\nRULE: %s -> %s" % (rule, "PASS" if rule["pass"] else "NO PASS"))
json.dump(out, open(os.path.join(HERE, "n6_out", "regime_trend_day_v1.json"), "w"), indent=1); P("REGIME_END")
