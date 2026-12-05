#!/usr/bin/env python3
"""PREREG_2026-12-05_v3-stepB-move-vs-price_v1.md: builds step B rows (decision minute x hold) with the target y = log(realised move / implied move) and 12 inputs.
Prints counts and input summaries only, never a target average. VB_TRUNC=1: look-ahead test (compares inputs with the saved file)."""
import os, sys
import numpy as np, pandas as pd
from scipy.stats import norm
from scipy.optimize import brentq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "vb_out"); os.makedirs(OUT, exist_ok=True); np.seterr(all="ignore"); TR = os.environ.get("VB_TRUNC") == "1"
X = ["rv_sofar", "dsemi60", "quart60", "breakout", "iv_vs_rv5", "gap", "fh_range", "yday_range", "vol60", "vix", "vix5", "fomc", "min_to_14", "nfp", "friday", "tleft", "h"]
HOLDS = (60, 120, 240, 9999)                                                                    # 9999 = to 15:55
FOMC = {int(x.strip().replace("-", "")) for x in open(os.path.join(HERE, "a16_inputs", "fomc_decision_days.txt")) if x.strip()}
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True); CUT = {}
if TR:
    dd = np.sort(r.loc[r["di"] >= 20220301, "di"].unique()); g_ = np.random.default_rng(6); pick = g_.choice(dd, 20, replace=False); CUT = {int(d): int(g_.integers(640, 820)) for d in pick}
    bad = r["m"].to_numpy() > r["di"].map(CUT).to_numpy(float)
    for c in ("open", "high", "low", "close", "volume"): r[c] = np.where(bad, r[c].to_numpy(float) * 1.37, r[c].to_numpy(float))
r = r[r["di"] >= 20220101]; days = np.sort(r["di"].unique()); nd = len(days); kix = {d: i for i, d in enumerate(days)}


def mat(c): return r.pivot_table(index="di", columns="m", values=c).reindex(index=days, columns=range(571, 961)).to_numpy(float)


O, H, L, C, V = (mat(c) for c in ("open", "high", "low", "close", "volume")); LR = np.diff(np.log(C), axis=1); LR = np.c_[np.full(nd, np.nan), LR]   # LR[:, j] = return of minute j (j >= 1)
R2 = LR ** 2; HD = {20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703}         # half-days by the calendar
VIX = pd.read_csv(os.path.expanduser("~/mm/in/cboe_vix_daily_pre20251103.csv")); VIX["di"] = pd.to_datetime(VIX["DATE"]).dt.strftime("%Y%m%d").astype(np.int64); VIX = VIX.sort_values("di").reset_index(drop=True); vmap = dict(zip(VIX["di"], VIX["CLOSE"]))
vd = np.sort(VIX["di"].to_numpy()); vc = VIX.set_index("di")["CLOSE"]
P = pd.read_parquet(os.path.join(HERE, "om_out", "om_v1.parquet"), columns=["di", "m", "strike", "prem_c", "prem_p"]); P = P[(P["m"] >= 600) & (P["m"] <= 840) & (P["m"] % 5 == 0)]


def sigma_from_straddle(st, d):                                                                 # normal model: straddle(K) = s * (2 phi(x) + x (2 Phi(x) - 1)), x = d / s, d = S - K; returns s (= sigma sqrt T in dollars)
    f = lambda s: s * (2 * norm.pdf(d / s) + (d / s) * (2 * norm.cdf(d / s) - 1)) - st
    if st <= abs(d) + 1e-4: return np.nan
    try: return brentq(f, 1e-4, 50 * st)
    except ValueError: return np.nan


rows = []
for d, g in P.groupby("di"):
    k = kix.get(int(d))
    if k is None or k < 25 or int(d) in HD: continue
    pv = list(range(max(0, k - 63), k)); w = np.nanmedian(R2[pv], axis=0); w = np.where(np.isfinite(w), w, 0.0)   # clock: previous sessions only
    p20 = list(range(k - 20, k)); p5 = list(range(k - 5, k))
    rv5 = np.nansum(R2[p5]) / max(np.nansum(np.tile(w, (5, 1))[np.isfinite(R2[p5])]), 1e-12)
    rng_prev = np.nanmax(H[p20], 1) - np.nanmin(L[p20], 1); med_rng = np.nanmedian(rng_prev); yday = (np.nanmax(H[k - 1]) - np.nanmin(L[k - 1])) / med_rng
    fh = (np.nanmax(H[k, :60]) - np.nanmin(L[k, :60])) / np.nanmedian(np.nanmax(H[p20, :60], 1) - np.nanmin(L[p20, :60], 1))
    gap = (O[k, 0] - C[k - 1, 389]) / med_rng if np.isfinite(C[k - 1, 389]) else np.nan
    vi = np.searchsorted(vd, d) - 1; vix = float(vc.iloc[vi]) if vi >= 5 and vd[vi] >= days[k - 1] else np.nan; vix5 = float(vc.iloc[vi] - vc.iloc[vi - 5]) if np.isfinite(vix) else np.nan
    dt = pd.Timestamp(str(d)); nfp = int(dt.weekday() == 4 and dt.day <= 7); fomc = int(d in FOMC)
    for m, K, pc, pp in zip(g["m"], g["strike"], g["prem_c"], g["prem_p"]):
        j = m - 571; S = C[k, j]
        if not (np.isfinite(S) and np.isfinite(pc) and np.isfinite(pp)): continue
        s = sigma_from_straddle(pc + pp, S - K)
        if not np.isfinite(s): continue
        cv_rem = w[j + 1:390].sum(); Vrem = (s / S) ** 2                                         # implied log variance to 16:00
        if cv_rem <= 0: continue
        IMc = s * np.sqrt(2 / np.pi)                                                            # expected |move| to the close in dollars
        sofar = np.nansum(R2[k, 1:j + 1]) / max(w[1:j + 1].sum(), 1e-12)
        a = slice(max(j - 59, 1), j + 1); rr = LR[k, a]; rr = rr[np.isfinite(rr)]; rv60 = (rr ** 2).sum(); ds = 2 * (rr[rr < 0] ** 2).sum(); iv60 = Vrem * w[j + 1:j + 1 + len(rr)].sum() / cv_rem                       # same number of minutes on both sides
        quart = len(rr) * (rr ** 4).sum() / (3 * rv60 ** 2) if rv60 > 0 else np.nan
        hi, lo = np.nanmax(H[k, :j + 1]), np.nanmin(L[k, :j + 1]); brk = abs(S - O[k, 0]) / IMc * (2 * abs(S - (hi + lo) / 2) / (hi - lo)) if hi > lo else np.nan
        v60 = np.nansum(V[k, max(j - 59, 0):j + 1]) / np.nanmedian(np.nansum(V[p20, max(j - 59, 0):j + 1], 1))                 # before 10:30: since the open
        base = dict(di=int(d), m=int(m), rv_sofar=sofar, dsemi60=ds / iv60 if iv60 > 0 else np.nan, quart60=quart, breakout=brk, iv_vs_rv5=(Vrem / cv_rem) / rv5 if rv5 > 0 else np.nan,
                    gap=gap, fh_range=fh if m >= 630 else np.nan, yday_range=yday, vol60=v60, vix=vix, vix5=vix5, fomc=fomc, min_to_14=float(840 - m) if fomc else np.nan, nfp=nfp, friday=int(dt.weekday() == 4), tleft=float(960 - m))
        for h in HOLDS:
            e = 955 if h == 9999 else m + h
            if e > 955 or (h == 9999 and 955 - m in (60, 120, 240)): continue           # no duplicate of a fixed hold
            Se = C[k, e - 571]
            if not np.isfinite(Se): continue
            IM = IMc * np.sqrt(w[j + 1:e - 571 + 1].sum() / cv_rem); y = float(np.log(max(abs(Se - S), 0.01) / IM))
            rows.append(dict(base, h=float(e - m), hold_kind="close" if h == 9999 else str(h), y=y, IM=float(IM)))
F = pd.DataFrame(rows)
if TR:
    A = pd.read_parquet(os.path.join(OUT, "vb_rows.parquet")); ks = np.sort(list(CUT)); kp = {q: int(np.searchsorted(days, q)) for q in ks}
    clean = [q for q in ks if not any(0 < kp[q] - kp[e] <= 70 for e in ks if e != q)]; J = F[F["di"].isin(clean) & (F["m"] <= F["di"].map(CUT))].merge(A, on=["di", "m", "hold_kind"], suffixes=("", "_a"))
    print("clean spoiled days", len(clean), "of", len(ks), "| rows compared", len(J))
    for c in X[:-1]: print("  ", c, "%.2e" % float(np.nanmax(np.abs(J[c].to_numpy(float) - J[c + "_a"].to_numpy(float)))) if len(J) else "-", "missing mismatch", int((np.isnan(J[c].to_numpy(float)) != np.isnan(J[c + "_a"].to_numpy(float))).sum()))
    print("VB_TRUNC_END"); sys.exit()
F.to_parquet(os.path.join(OUT, "vb_rows.parquet"), index=False); print("rows", len(F), "| days", F["di"].nunique(), "| first / last", F["di"].min(), F["di"].max(), "| by hold", F.groupby("h").size().describe()[["count", "min", "max"]].to_dict())
print(F[X].describe().T[["mean", "std", "min", "max"]].round(3).to_string()); print("missing", F[X].isna().mean().round(3).to_dict()); print("VB_BUILD_END")
