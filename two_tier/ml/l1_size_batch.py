"""PREREG_2026-11-19_layer1-size-vs-straddle.md. Read-only; 2018-2023 only (2024 locked)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent; ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from l2common import score  # noqa: E402

FEE, SL = 0.65, 0.01
s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "open", "high", "low", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(s.m >= 570) & (s.m < 960)].copy(); s["night"] = s.et.dt.strftime("%Y-%m-%d")
nb = s.groupby("night").size(); full = sorted(nb[nb >= 380].index)
SP = s.set_index(["night", "m"]).close.to_dict(); CL = s.sort_values("m").groupby("night").close.last().to_dict()
OP = s[s.m == 570].set_index("night").open.to_dict()
mr = s[s.m < 600].groupby("night").agg(hi=("high", "max"), lo=("low", "min"))
# Z1 history: |close - price at 10:00| / price at 10:00, previous 5 full sessions
hist = pd.Series({d: abs(CL[d] - SP[(d, 599)]) / SP[(d, 599)] for d in full if (d, 599) in SP}).sort_index()
rv5 = hist.shift(1).rolling(5).mean()
g = pd.read_parquet(HERE / "gx" / "extra_2018_2023.parquet", columns=["night", "ev_fomc_day"]).drop_duplicates("night").set_index("night").ev_fomc_day

rows = []
for y in range(2018, 2024):
    b = pd.read_parquet(ROOT / f"hf_0dte_{y}.parquet", columns=["d", "hm", "strike", "right", "close", "exp"])
    b = b[b.exp.astype(str).str[:10] == b.d]; assert b.d.max() < "2024-01-01"
    b["m"] = b.hm.str[:2].astype(int) * 60 + b.hm.str[3:].astype(int)
    pxT = {}
    for T in (600, 835, 900):
        x = b[(b.m >= T - 5) & (b.m < T)].sort_values("m"); pxT[T] = x.groupby(["d", "strike", "right"]).close.last().to_dict()
    for d in sorted(b.d.unique()):
        if nb.get(d, 0) < 380:
            continue
        r = dict(night=d)
        for T in (600, 835, 900):
            if (d, T - 1) not in SP:
                continue
            S = SP[(d, T - 1)]; K = float(round(S)); c, p = pxT[T].get((d, K, "C")), pxT[T].get((d, K, "P"))
            if c and p:
                st = c + p; intr = abs(CL[d] - K)
                r[f"st{T}"] = st; r[f"S{T}"] = S; r[f"R{T}"] = intr / st - 1
                r[f"usd{T}"] = ((intr - SL) * 100 - FEE if intr >= 0.05 else 0.0) - ((st + 2 * SL) * 100 + 2 * FEE)
        rows.append(r)
P = pd.DataFrame(rows).set_index("night")
P["x1"] = -np.log((P.st600 / P.S600) / rv5.reindex(P.index))
P["x2"] = g.reindex(P.index)
P["x3"] = np.log((mr.hi - mr.lo).reindex(P.index) / P.st600)
P["x8"] = np.log((pd.Series({d: abs(SP.get((d, 899), np.nan) - OP.get(d, np.nan)) for d in P.index}).clip(lower=0.01)) / P.st600)


def ols_b(df, xc, yc):
    X = np.column_stack([np.ones(len(df)), df[xc].to_numpy(float)]); yv = df[yc].to_numpy(float)
    XtX = np.linalg.inv(X.T @ X); bb = XtX @ X.T @ yv; e = yv - X @ bb
    wk = pd.to_datetime(df.index).strftime("%G-%V"); meat = np.zeros((2, 2))
    for _, idx in pd.Series(range(len(df))).groupby(np.asarray(wk)).indices.items():
        sc = X[idx].T @ e[idx]; meat += np.outer(sc, sc)
    G = len(set(wk)); n = len(yv); V = XtX @ meat @ XtX * G / (G - 1) * (n - 1) / (n - 2)
    return bb[1], bb[1] / np.sqrt(V[1, 1])


tests = [("Z1 cheap straddle vs recent moves (VRP)", "x1", 600), ("Z2 FOMC day, 13:55 straddle", "x2", 835),
         ("Z3 busy first half-hour", "x3", 600), ("Z8 trend day into the close, 15:00 straddle", "x8", 900)]
out = [f"0DTE full days {len(P)}; mean R (straddle return at last trade, no costs, held to close): "
       + ", ".join(f"{T}: {P[f'R{T}'].mean():+.3f}" for T in (600, 835, 900))]
for name, xc, T in tests:
    df = P[[xc, f"R{T}", f"usd{T}"]].dropna().rename(columns={f"R{T}": "R", f"usd{T}": "usd"})
    df = df[np.isfinite(df[xc])]
    yr = pd.Series(df.index.str[:4].astype(int), index=df.index)
    b, t = ols_b(df, xc, "R"); bh1, _ = ols_b(df[yr <= 2020], xc, "R"); bh2, _ = ols_b(df[yr >= 2021], xc, "R"); brec, trec = ols_b(df[yr >= 2022], xc, "R")
    ys = [(y_, ols_b(df[yr == y_], xc, "R")[0]) if df[yr == y_][xc].nunique() > 1 else (y_, np.nan) for y_ in range(2018, 2024)]
    npos = sum(1 for _, v in ys if v == v and v > 0)
    ok = b > 0 and t >= 2.5 and bh1 > 0 and bh2 > 0 and npos >= 4 and brec > 0
    out += [f"{name}: n {len(df)} | b {b:+.4f} t {t:+.2f} | halves {bh1:+.4f} / {bh2:+.4f} | 2022-23 {brec:+.4f} (t {trec:+.2f}) | years + {npos}/6",
            "   by year b: " + "; ".join(f"{y_} {v:+.3f}" for y_, v in ys), f"   -> layer 1 {'PASS' if ok else 'FAIL'}"]
    if ok:
        if xc == "x2":
            pick = df[df[xc] == 1]
        else:
            cut = df[yr <= 2020][xc].quantile(2 / 3); pick = df[df[xc] >= cut]
            out.append(f"   layer 2 picks x >= {cut:.3f} (top third of 2018-2020)")
        pick = pick.reset_index().rename(columns={"index": "night"})
        _, l2 = score(pick, "   layer 2 BUY straddle", 4); out += l2
print("\n".join(out)); (HERE / "l1_size_batch.log").write_text("\n".join(out) + "\n")
P.to_parquet(HERE / "l1_size_batch_data.parquet")
