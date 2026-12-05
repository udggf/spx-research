#!/usr/bin/env python3
"""PREREG_2026-12-05_option-money-tree_v1.md: builds the dataset (inputs known at the decision, results of six option plans after costs). Prints counts only, never a result.
Decision every minute m (590 - 900); 5-minute inputs come from the last finished 5-minute bar. Option bars carry the START of their minute, SPY bars the END (checked on 3 Dec: one minute apart).
Entry = option trade price one minute after the decision; exit 5, 15, 60 or 240 minutes later, or at 15:55 (last trade within 3 minutes). Net = (out - in - 0.03) / in."""
import os, sys
import numpy as np, pandas as pd, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import lw_common as LC
W = LC.W; OUT = os.path.join(HERE, "om_out"); os.makedirs(OUT, exist_ok=True); COST = 0.03; HOLD = (5, 15, 60, 240, "eod"); DEC = np.arange(590, 901)
r = LC.data("SPY"); px = LC.Px(r); U15, CM = px.U(15), px.CM; b = W.bars(r, 5).reset_index(drop=True)


def wild(x, n): return pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().to_numpy()


F = []
for e, g in b.groupby("era", sort=False):                                                     # 5-minute inputs on the continuous series of each era: finished bars only
    g = g.reset_index(drop=True); c, h, l, o = [g[k].to_numpy(float) for k in "chlo"]; d = np.diff(c, prepend=c[0]); up, dn = wild(np.maximum(d, 0), 6), wild(np.maximum(-d, 0), 6)
    rsi = 100 * up / np.maximum(up + dn, 1e-9); hh, ll = pd.Series(h).rolling(21).max().to_numpy(), pd.Series(l).rolling(21).min().to_numpy(); rsv = np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)
    mid = pd.Series(c).rolling(20).mean().to_numpy(); sd = pd.Series(c).rolling(20).std(ddof=0).to_numpy(); rg = h - l; tr = pd.Series(rg).rolling(20, min_periods=20).mean().to_numpy()
    F.append(pd.DataFrame(dict(di=g["di"], m=g["m"], rsi6=rsi - 50, new0=wild(rsv, 5) - 50, bb=(c - mid) / np.maximum(2 * sd, 1e-6), wick=(np.minimum(o, c) - l - (h - np.maximum(o, c))) / np.maximum(rg, 1e-6), rng=rg / np.maximum(tr, 1e-6))))
F = pd.concat(F).sort_values(["di", "m"]); F = {k: (g["m"].to_numpy(), g[["rsi6", "new0", "bb", "wick", "rng"]].to_numpy()) for k, g in F.groupby("di")}; N6 = pd.read_parquet(os.path.join(HERE, "n6_out", "n6_wf_scores_v1.parquet")).sort_values(["di", "m"]); N6 = {k: g for k, g in N6.groupby("di")}
rows = []; cnt = dict(days=0, no_option_day=0, priced=0, unpriced=0)
for y in (2022, 2023, 2024, 2025):
    P = pq.ParquetFile(os.path.expanduser(f"~/mm/in/hf_spy_options/hf_spy_options_{y}.parquet")); parts = []
    for bt in P.iter_batches(batch_size=3_000_000, columns=["ts", "expiry", "right", "strike", "close"]):
        q = bt.to_pandas(); t = pd.to_datetime(q["ts"], utc=True).dt.tz_convert("America/New_York"); di = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).to_numpy(np.int64); ex = pd.to_datetime(q["expiry"]); ei = (ex.dt.year * 10000 + ex.dt.month * 100 + ex.dt.day).to_numpy(np.int64)
        ok = (di == ei) & H.keep(di); q = q[ok]; parts.append(pd.DataFrame(dict(di=di[ok], mi=(t.dt.hour * 60 + t.dt.minute).to_numpy()[ok], right=q["right"].to_numpy(), k=q["strike"].to_numpy(float), p=q["close"].to_numpy(float))))   # reserved dates are dropped here, before anything else
    Q = pd.concat(parts); Q = Q[(Q["mi"] >= 570) & (Q["mi"] <= 960)]; Q = Q.sort_values(["di", "right", "k", "mi"]).drop_duplicates(["di", "right", "k", "mi"], keep="last")
    for d, g in Q.groupby("di"):
        if d not in px.row: continue
        kr = px.row[d]; cm = CM[kr]; cnt["days"] += 1; ks = np.sort(g["k"].unique()); ki = {k: i for i, k in enumerate(ks)}
        A = {s: np.full((len(ks), 391), np.nan) for s in "CP"}                                  # price by strike and start minute (570 = 09:30)
        for s in "CP": z = g[g["right"] == s]; A[s][z["k"].map(ki).to_numpy(), z["mi"].to_numpy() - 570] = z["p"].to_numpy()
        hl = px.HM[kr]; lo = px.LM[kr]; pr = px.row[d] - 1; ph = np.nanmax(px.HM[pr]) if pr >= 0 and px.era[pr] == px.era[kr] else np.nan; pl = np.nanmin(px.LM[pr]) if pr >= 0 and px.era[pr] == px.era[kr] else np.nan
        op = cm[0]; n6 = N6.get(d)
        def last(s, i, a, b_): w = A[s][i, a - 570:b_ - 570 + 1] if a >= 570 else A[s][i, 0:b_ - 570 + 1]; w = w[np.isfinite(w)]; return w[-1] if len(w) else np.nan
        for m in DEC:
            j = m - 571; s0 = cm[j]; u = U15[kr, j]
            if not (np.isfinite(s0) and np.isfinite(u) and u > 0): continue
            best = None
            for k in sorted(ks[np.abs(ks - s0) <= 2.0], key=lambda x: abs(x - s0))[:4]:
                i = ki[k]; c0, p0 = last("C", i, m - 3, m - 1), last("P", i, m - 3, m - 1)
                if np.isfinite(c0) and np.isfinite(p0): best = (k, i, c0, p0); break
            if best is None: cnt["unpriced"] += 1; continue
            k, i, c0, p0 = best; fm, fv = F[d]; q_ = int(np.searchsorted(fm, m, side="right")) - 1
            if q_ < 0 or m - fm[q_] > 5: continue
            f = dict(zip(("rsi6", "new0", "bb", "wick", "rng"), fv[q_]))
            dr = np.diff(cm[max(j - 30, 0):j + 1]); nd = int(np.isfinite(dr).sum()); rv = np.sqrt(np.nansum(dr ** 2) * 30 / nd) if nd >= 15 else np.nan; left = max(960 - m, 1); st = c0 + p0
            lvu = [v for v in (ph, np.nanmax(hl[:15]), np.nanmax(hl[: j + 1])) if np.isfinite(v) and v > s0]; lvd = [v for v in (pl, np.nanmin(lo[:15]), np.nanmin(lo[: j + 1])) if np.isfinite(v) and v < s0]
            nx = n6[n6["m"] <= m] if n6 is not None else None; n6c, n6p = (float(nx["n6_call"].iloc[-1]), float(nx["n6_put"].iloc[-1])) if nx is not None and len(nx) and m - int(nx["m"].iloc[-1]) <= 5 else (np.nan, np.nan)
            base = dict(di=d, m=m, u=u, ivp=st / s0, cheap=rv * np.sqrt(left / 30) / st, tleft=left / 390, day=(s0 - op) / u, mom5=(s0 - cm[j - 5]) / u, up_room=(min(lvu) - s0) / u if lvu else np.nan, dn_room=(s0 - max(lvd)) / u if lvd else np.nan,
                        rsi6=f["rsi6"], new0=f["new0"], bb=f["bb"], wick=f["wick"], rng=f["rng"], n6_call=n6c, n6_put=n6p, strike=k, prem_c=c0, prem_p=p0)
            for s in "CP":
                pin = last(s, i, m, m); base["pin_" + s.lower()] = pin
                for hz in HOLD:
                    pout = (last(s, i, 952, 954) if m <= 925 else np.nan) if hz == "eod" else (last(s, i, m + hz - 2, m + hz) if m + hz <= 954 else np.nan)
                    base[f"r_{s}{hz}"] = (pout - pin - COST) / pin if np.isfinite(pin) and np.isfinite(pout) and pin > 0 else np.nan
            rows.append(base); cnt["priced"] += 1
    print(y, {k: v for k, v in cnt.items()}, "rows so far", len(rows), flush=True)
R = pd.DataFrame(rows); R.to_parquet(os.path.join(OUT, "om_v1.parquet"), index=False)
X = [c for c in R if not c.startswith("r_") and c not in ("di", "m", "strike")]; print("rows", len(R), "days", R["di"].nunique(), "first / last", R["di"].min(), R["di"].max()); print("missing share of inputs:", R[X].isna().mean().round(3).to_dict()); print("missing share of results:", {c: round(float(R[c].isna().mean()), 3) for c in R if c.startswith("r_")}); print("OM_BUILD_END")
