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
CACHE = {}
def day(d):
    if d not in CACHE:
        f = os.path.join(OD, f"{d}.npz"); CACHE.clear(); CACHE[d] = dict(np.load(f)) if os.path.exists(f) else None
    return CACHE[d]


def pick(Z, S, side, mi, itm=0.0):                                                               # strike: calls at or just below S (0-0.3% in the money), puts at or just above; must have traded in the entry minute
    r = "C" if side > 0 else "P"; idx = np.flatnonzero((Z["right"] == r) & np.isfinite(Z["bars"][:, mi, 1]))
    if not len(idx): return None
    K = Z["strike"][idx]; tgt = S * (1 - side * itm)
    good = idx[(side * (tgt - K) >= 0) & (side * (tgt - K) <= 0.003 * S)] if itm == 0 else idx
    cand = good if len(good) else idx; return int(cand[np.argmin(np.abs(Z["strike"][cand] - tgt))])


def fill(Z, i, mi, buy, lag=3):                                                                  # first minute from mi (up to lag later) with a print; pessimistic and optimistic prices
    for x in range(mi, min(mi + lag + 1, 390)):
        b = Z["bars"][i, x]
        if np.isfinite(b[1]): return (float(b[1]) if buy else float(b[2])), float(b[0]), x
    return None


rows = []
for e in E.itertuples(index=False):
    Z = day(e.di); rec = dict(di=e.di, m=e.m, fake=e.fake, module=e.module, side=e.side)
    if Z is None: rows.append(dict(rec, status="no_session")); continue
    mi0 = e.m - 570                                                                             # option bar starting at the SPY decision minute's end
    for itm, tag in ((0.0, "atm"), (0.01, "itm")):
        i = pick(Z, e.S, e.side, mi0, itm)
        if i is None: rec[f"{tag}_status"] = "no_print"; continue
        f_in = fill(Z, i, mi0, True)
        if f_in is None or f_in[0] < 0.60: rec[f"{tag}_status"] = "no_fill_or_cheap"; continue
        rec[f"{tag}_K"] = float(Z["strike"][i]); rec[f"{tag}_in_p"], rec[f"{tag}_in_o"] = f_in[0], f_in[1]
        for tmax in (20, 60):
            je = getattr(e, f"exit_j_{tmax}"); f_out = fill(Z, i, int(je) + 1, False, lag=5)
            pnl_p = (f_out[0] - f_in[0] - FEE) if f_out else -f_in[0]; pnl_o = (f_out[1] - f_in[1] - FEE) if f_out else -f_in[1]   # no exit print within 5 minutes: counted as a total loss (logged)
            rec[f"{tag}_out_ok_{tmax}"] = int(f_out is not None)
            rj = getattr(e, f"re_j_{tmax}", np.nan)
            if pd.notna(rj):
                g_in = fill(Z, i, int(rj) + 1, True); g_out = fill(Z, i, int(getattr(e, f"re_exit_j_{tmax}")) + 1, False, lag=5)
                if g_in: pnl_p += (g_out[0] - g_in[0] - FEE) if g_out else -g_in[0]; pnl_o += (g_out[1] - g_in[1] - FEE) if g_out else -g_in[1]
            rec[f"{tag}_ret_p_{tmax}"], rec[f"{tag}_ret_o_{tmax}"] = pnl_p / f_in[0], pnl_o / f_in[1]
        rec[f"{tag}_status"] = "ok"
    rows.append(rec)
F = pd.DataFrame(rows); F.to_parquet(os.path.join(OUT, "v3_fills.parquet"), index=False)
print("setups 2022-2025", len(F), "| by fake:", F.groupby("fake").size().to_dict()); print("ATM status:", F["atm_status"].value_counts(dropna=False).to_dict()); print("ITM status:", F["itm_status"].value_counts(dropna=False).to_dict())
print("exit print found (ATM, 20 min):", float(F["atm_out_ok_20"].mean())); print("V3_DATA_END")
