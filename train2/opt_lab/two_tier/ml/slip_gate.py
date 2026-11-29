"""Single-leg slippage gate (PREREG_2026-11-18_single-leg-slippage-gate.md). Reads ml/w_2018..2023 only (2024 locked).
Recomputes each blind entry's dollars per contract at slippage s from the stored values, then week-clustered t per slice."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
FEE, OLD = 1.04, 0.02
W = pd.concat([pd.read_parquet(HERE / f"w_{y}.parquet") for y in range(2018, 2024)], ignore_index=True)
assert W.night.max() < "2024-01-01"
W["week"] = pd.to_datetime(W.night).dt.strftime("%G-%V"); W["yr"] = W.night.str[:4]; W["post"] = W.night >= "2022-05-16"


def usd_at(s):
    cost = (W.c_in + s) * 100 + FEE
    out = {"cost": cost}
    for nm in ("eod", "on", "d1", "d2"):
        v = (W[f"usd_{nm}"] + (W.c_in + OLD) * 100 + FEE + FEE) / 100           # = max(0, x - 0.02)
        x = np.where(v > 1e-9, v + OLD, 0.0)                                   # last trade at exit (0 if it was worthless)
        out[nm] = np.where(W[f"usd_{nm}"].notna(), np.maximum(0, x - s) * 100 - FEE - cost, np.nan)
    intr = (W.usd_exp + (W.c_in + OLD) * 100 + FEE) / 100                     # intrinsic value at expiry
    out["exp"] = np.where(W.usd_exp.notna(), np.where(intr > 1e-9, np.maximum(0, intr - s) * 100 - FEE, 0.0) - cost, np.nan)
    return out


def summ(v, m):
    x = pd.DataFrame({"v": v[m], "week": W.week[m], "yr": W.yr[m], "post": W.post[m]}).dropna()
    wk = x.groupby("week").v.mean(); by = x.groupby("yr").v.mean()
    t = wk.mean() / (wk.std() / np.sqrt(len(wk))) if len(wk) > 2 else np.nan
    return dict(n=len(x), weeks=len(wk), mean=round(x.v.mean(), 2), t_week=round(t, 2), years_pos=int((by > 0).sum()),
                after_may22=round(x[x.post].v.mean(), 2), worst_year=round(by.min(), 1))


rows = []
for s in (0.02, 0.05, 0.08):
    U = usd_at(s); ok = U["cost"] <= 300
    for side in ("C", "P"):
        for itm in (0, 2):
            for nm in ("eod", "on", "d1", "d2", "exp"):
                m = ok & (W.right == side) & (W.itm == itm)
                r = dict(slip=s, side=side, strike="ATM" if itm == 0 else "ITM2", hold=nm, **summ(U[nm], m))
                r["PASS"] = bool(s == 0.05 and side == "C" and r["t_week"] >= 3.0 and r["years_pos"] >= 5 and r["after_may22"] > 0)
                rows.append(r)
R = pd.DataFrame(rows)
pd.set_option("display.width", 200); pd.set_option("display.max_rows", 200)
print("Single-leg slippage gate, 2018-2023, entries costing <= $300, dollars per contract after costs\n")
print(R.to_string(index=False))
prim = R[(R.slip == 0.05) & (R.side == "C")]
print("\nVERDICT:", "PASS" if prim.PASS.any() else "FAIL", "| primary call slices passing at $0.05:", int(prim.PASS.sum()), "of", len(prim))
U = usd_at(0.05); ok = U["cost"] <= 300
print("\nDescriptive only, calls at $0.05 by days to expiry (mean $ per contract, hold eod / d1 / exp):")
for bd in range(1, 6):
    m = ok & (W.right == "C") & (W.bdte == bd)
    print(f"  {bd} day(s): n {int(m.sum()):6d}  eod {np.nanmean(U['eod'][m]):7.2f}  d1 {np.nanmean(U['d1'][m]):7.2f}  exp {np.nanmean(U['exp'][m]):7.2f}")
R.to_csv(HERE / "slip_gate_results.csv", index=False)
