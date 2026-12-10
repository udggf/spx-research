#!/usr/bin/env python3
"""PREREG_2026-12-05_v3-full-scope_v1.md: same-day option minute bars per session (strikes within 3% of SPY) cached to su_out/opt/<di>.npz,
and option fills for every setup in su_events (real and fake levels): ATM same-day contract on the setup's side, entry in the minute after the signal,
exit in the minute after the SPY exit (20- and 60-minute plans), re-entry likewise. Pessimistic (buy at the minute's high, sell at its low) and optimistic (opens).
Prints counts and fill coverage only."""
import os, sys
import numpy as np, pandas as pd, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
OUT = os.path.join(HERE, "su_out"); OD = os.path.join(OUT, "opt"); os.makedirs(OD, exist_ok=True); FEE = 0.015
E = pd.read_parquet(os.path.join(OUT, "su_events.parquet")); E = E[(E["di"] >= 20220110) & (E["di"] <= 20251119)].reset_index(drop=True); need = set(E["di"].unique())
for y in (2022, 2023, 2024, 2025):
    todo = {d for d in need if d // 10000 == y and not os.path.exists(os.path.join(OD, f"{d}.npz"))}
    if not todo: continue
    P = pq.ParquetFile(os.path.expanduser(f"~/mm/in/hf_spy_options/hf_spy_options_{y}.parquet")); parts = []
    for bt in P.iter_batches(batch_size=3_000_000, columns=["ts", "expiry", "right", "strike", "open", "high", "low", "close"]):
        q = bt.to_pandas(); t = pd.to_datetime(q["ts"], utc=True).dt.tz_convert("America/New_York"); di = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).to_numpy(np.int64)
        ex = pd.to_datetime(q["expiry"]); ei = (ex.dt.year * 10000 + ex.dt.month * 100 + ex.dt.day).to_numpy(np.int64); ok = (di == ei) & HO.keep(di) & np.isin(di, list(todo))
        q = q[ok]; parts.append(pd.DataFrame(dict(di=di[ok], mi=(t.dt.hour * 60 + t.dt.minute).to_numpy()[ok] - 570, r=q["right"].to_numpy(), k=q["strike"].to_numpy(float), o=q["open"].to_numpy(float), h=q["high"].to_numpy(float), l=q["low"].to_numpy(float))))
    Q = pd.concat(parts)
    for d, g in Q.groupby("di"):
        g = g[(g["mi"] >= 0) & (g["mi"] < 390)]; keys = sorted(set(zip(g["r"], g["k"]))); ki = {kk: i for i, kk in enumerate(keys)}; A = np.full((len(keys), 390, 3), np.nan, np.float32)
        A[[ki[(a, b)] for a, b in zip(g["r"], g["k"])], g["mi"].to_numpy(), :] = g[["o", "h", "l"]].to_numpy(np.float32)
        np.savez_compressed(os.path.join(OD, f"{d}.npz"), right=np.array([a for a, _ in keys]), strike=np.array([b for _, b in keys], float), bars=A)
    print(y, "sessions cached", len(todo), flush=True)
from v3_opt import day, pick, last_print, run_legs
import lw_common as LC
r = LC.data("SPY"); r = r[r["di"] >= 20220101]; spy_close = r[r["m"] == 960].set_index("di")["close"].to_dict()


rows = []
for e in E.itertuples(index=False):
    Z = day(e.di); rec = dict(di=e.di, m=e.m, j=e.j, fake=e.fake, module=e.module, side=e.side)
    if Z is None: rows.append(dict(rec, atm_status="no_session", itm_status="no_session")); continue
    mi0 = e.j + 1; sc = spy_close.get(e.di, np.nan)                                          # option bar right after the SPY decision
    for itm, tag in ((0.0, "atm"), (0.01, "itm")):
        pk = pick(Z, e.S, e.side, mi0, itm)
        if pk is None: rec[f"{tag}_status"] = "no_contract"; continue
        i, inband = pk; K = float(Z["strike"][i]); p_dec = last_print(Z, i, mi0)
        if p_dec is None or p_dec < 0.60: rec[f"{tag}_status"] = "cheap_or_unpriced_at_decision"; continue     # floor on the price known at the decision (setup-first Amendment 1, item 4)
        rec.update({f"{tag}_K": K, f"{tag}_inband": int(inband), f"{tag}_p_dec": p_dec})
        for tmax in (20, 60):
            legs = [(mi0, int(getattr(e, f"exit_j_{tmax}")) + 1)]; rj = getattr(e, f"re_j_{tmax}", np.nan)
            if pd.notna(rj): legs.append((int(rj) + 1, int(getattr(e, f"re_exit_j_{tmax}")) + 1))
            out = run_legs(Z, i, K, e.side, legs, sc)
            if out["first"] is None: rec[f"{tag}_ret_p_{tmax}"] = np.nan; rec[f"{tag}_ret_o_{tmax}"] = np.nan; rec[f"{tag}_flags_{tmax}"] = ";".join(out["flags"]); continue
            rec[f"{tag}_in_p_{tmax}"] = out["first"][0]; rec[f"{tag}_ret_p_{tmax}"] = out["pnl_p"] / out["first"][0]; rec[f"{tag}_ret_o_{tmax}"] = out["pnl_o"] / out["first"][1]
            rec[f"{tag}_end_mi_{tmax}"] = out["end"]; rec[f"{tag}_flags_{tmax}"] = ";".join(out["flags"])
        rec[f"{tag}_status"] = "ok" if pd.notna(rec.get(f"{tag}_ret_p_20", np.nan)) else "no_entry_print"
    rows.append(rec)
F = pd.DataFrame(rows); F.to_parquet(os.path.join(OUT, "v3_fills.parquet"), index=False)
print("setups 2022-2025", len(F), "| by fake:", F.groupby("fake").size().to_dict()); print("ATM status:", F["atm_status"].value_counts(dropna=False).to_dict()); print("ITM status:", F["itm_status"].value_counts(dropna=False).to_dict())
print("ATM inside the 0-0.3% band:", float(F["atm_inband"].mean())); fl = F["atm_flags_20"].fillna(""); print("ATM 20-min flags:", {k: int(fl.str.contains(k).sum()) for k in ("overlap", "no_entry", "expiry_value")}); print("V3_DATA_END")
