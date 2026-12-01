"""Cycle 22 scorer: order flow, leave-one-month-out on Nov 2025 - Feb 2026. Rules fixed in CYCLE_LOG_0dte_v1.md (1 Dec 14:49 AEST) before training.
Index level, trades that could be taken (one position at a time, entry one minute after the signal, 15-minute hold).
Usage (train2): python cycle22_score_v1.py <folder with fold_YYYY-MM subfolders> [quick]   ('quick' also scores folds that are not complete; never used for the verdict)"""
import sys, glob, os, re, numpy as np, pandas as pd
ROOT = sys.argv[1]; QUICK = len(sys.argv) > 2
P = pd.read_parquet("confluence_v1_preds.parquet", columns=["date", "e", "c"]); P = P[(P.date >= "2025-11-01") & (P.date <= "2026-02-28")]; C = {d: g.set_index("e").c for d, g in P.groupby("date")}


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; G = len(r)
    return mu, (mu / np.sqrt(G / (G - 1) * (r ** 2).sum() / len(x) ** 2) if G > 2 else np.nan)


def trades(K):
    rows = []
    for d, g in K.sort_values(["date", "e"]).groupby("date"):
        c = C.get(d); busy = -1
        if c is None: continue
        for e, f in zip(g.e.values, g.ens.values):
            if e <= busy or e < 585 or e > 914 or (e + 1) not in c.index or (e + 16) not in c.index: continue
            busy = e + 16; rows.append((d, int(e), int(np.sign(f)), np.sign(f) * (c[e + 16] / c[e + 1] - 1) * 100))
    return pd.DataFrame(rows, columns=["date", "e", "side", "mv"])


ALL = {q: [] for q in (0.10, 0.05, 0.02)}; nseed = {}
for M in ("2025-11", "2025-12", "2026-01", "2026-02"):
    fs = sorted(glob.glob(os.path.join(ROOT, f"fold_{M}", "cycle17_preds_seed*.csv"))); nseed[M] = len(fs)
    if len(fs) < (1 if QUICK else 8): continue
    Z = None
    for f in fs:
        k = "z" + re.search(r"seed(\d+)", f).group(1); A = pd.read_csv(f, usecols=["date", "e", "flow_900"]); tr = (A.date <= "2026-04-30") & ~A.date.str.startswith(M)
        A[k] = A.flow_900 / A[tr].flow_900.std(); Z = A[["date", "e", k]] if Z is None else Z.merge(A[["date", "e", k]], on=["date", "e"])
    Z["ens"] = Z[[c for c in Z.columns if c.startswith("z")]].mean(1); tr = (Z.date <= "2026-04-30") & ~Z.date.str.startswith(M); H = Z[Z.date.str.startswith(M)]
    for q in ALL: ALL[q].append(trades(H[H.ens.abs() >= Z[tr].ens.abs().quantile(1 - q)]).assign(month=M))
print("seeds per fold:", nseed, "(the verdict needs 8 in every fold)" if min(nseed.values()) < 8 else "")
for q, nm in ((0.05, "strongest 5% (RULE)"), (0.10, "strongest 10%"), (0.02, "strongest 2%")):
    if not ALL[q]: continue
    T = pd.concat(ALL[q]); m, t = clt(T.mv, T.date); dd = T.groupby("date").mv.sum().sort_values(); wo = T[~T.date.isin(dd.index[-3:])]
    L, S = T[T.side > 0], T[T.side < 0]; ml, tl = clt(L.mv, L.date) if len(L) > 5 else (np.nan, np.nan); ms, tsh = clt(S.mv, S.date) if len(S) > 5 else (np.nan, np.nan)
    print(f"  {nm:20s} {m * 680:+6.1f}c (t {t:+.2f}) | n {len(T)} on {T.date.nunique()} days ({len(T) / max(T.date.nunique(), 1):.1f} a day) | by month " + " ".join(f"{k} {v * 680:+.1f}c (n {int((T.month == k).sum())})" for k, v in T.groupby("month").mv.mean().items())
          + f" | longs {ml * 680:+.1f}c (t {tl:+.2f}, n {len(L)}) shorts {ms * 680:+.1f}c (t {tsh:+.2f}, n {len(S)}) | w/o best 3 days {wo.mv.mean() * 680:+.1f}c")
print("  bars (rule row): pooled >= 12c with t >= 2.5; 3 of 4 months positive; shorts alone >= 5.7c. Under 5.7c pooled = closed.")
