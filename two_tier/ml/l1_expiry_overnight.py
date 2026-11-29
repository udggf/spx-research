"""PREREG_2026-11-19_layer1-expiry-overnight.md. SPY alone, 2016-2023 (2024 locked). Read-only."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(s.m >= 570) & (s.m < 960)].copy(); s["d"] = s.et.dt.strftime("%Y-%m-%d")
s = s[(s.d >= "2016-01-01") & (s.d < "2024-01-01")]; assert s.d.max() < "2024-01-01"
nb = s.groupby("d").size(); days = sorted(nb.index); full = set(nb[nb >= 380].index)
P = s.set_index(["d", "m"]).close.to_dict()

dset = set(days); exp_days = set()
for mth in sorted({d[:7] for d in days}):
    m_ = int(mth[5:])
    fr = [x for x in pd.date_range(f"{mth}-01", periods=31, freq="D") if x.month == m_ and x.weekday() == 4][2].strftime("%Y-%m-%d")
    exp_days.add(fr if fr in dset else (pd.Timestamp(fr) - pd.Timedelta(days=1)).strftime("%Y-%m-%d"))

DIV = pd.read_csv(HERE.parent.parent / "market_data" / "hf_gemini" / "batch3" / "spy_dividends.csv")
DIV = dict(zip(DIV.ex_date, DIV.amount)); DIV = {k: v for k, v in DIV.items() if k < "2024-01-01"}
QEX = {d for d in exp_days if d[5:7] in ("03", "06", "09", "12")}  # ex-dividend nights (3rd Friday of quarter months)
rows = {}
for i in range(1, len(days)):
    d, p = days[i], days[i - 1]
    a, z = P.get((p, 954)), P.get((d, 574))
    if d in full and p in full and a is not None and z is not None:
        div = DIV.get(d, 0.0)
        if d < "2018-01-01" and d in QEX:
            continue  # ex-dividend night without an amount (2016-2017): dropped
        rows[d] = dict(x=1.0 if d in exp_days else 0.0, ret=((z + div) / a - 1) * 1e4)
D = pd.DataFrame.from_dict(rows, orient="index").sort_index()


def ols(df):
    X = np.column_stack([np.ones(len(df)), df.x.to_numpy(float)]); y = df.ret.to_numpy(float)
    XtX = np.linalg.inv(X.T @ X); b = XtX @ X.T @ y; e = y - X @ b
    wk = pd.to_datetime(df.index).strftime("%G-%V"); meat = np.zeros((2, 2))
    for _, idx in pd.Series(range(len(df))).groupby(np.asarray(wk)).indices.items():
        sc = X[idx].T @ e[idx]; meat += np.outer(sc, sc)
    G = len(set(wk)); n = len(y); V = XtX @ meat @ XtX * G / (G - 1) * (n - 1) / (n - 2)
    return b[1], b[1] / np.sqrt(V[1, 1])


yr = pd.Series(D.index.str[:4].astype(int), index=D.index)
b, t = ols(D); h1, _ = ols(D[yr <= 2019]); h2, _ = ols(D[yr >= 2020]); br, tr = ols(D[yr >= 2022])
ys = [(y_, ols(D[yr == y_])[0]) for y_ in range(2016, 2024)]; npos = sum(v > 0 for _, v in ys)
ok = b > 0 and t >= 2.0 and h1 > 0 and h2 > 0 and npos >= 5 and br > 0 and b >= 4
on = D[D.x == 1]
q = D.copy(); q["x"] = np.where(q.index.isin([d for d in exp_days if d[5:7] in ("03", "06", "09", "12")]), 1.0, 0.0); bq, tq = ols(q)
out = [f"pairs {len(D)}, expiry pairs {len(on)}; normal overnight 15:55->09:35 mean {D[D.x == 0].ret.mean():+.2f} bp",
       f"Expiry overnight (Thu 15:55 -> Fri 09:35), up: b {b:+.2f} bp t {t:+.2f} | halves {h1:+.2f} / {h2:+.2f} | 2022-23 {br:+.2f} (t {tr:+.2f}) "
       f"| years + {npos}/8 | up on {np.mean(on.ret > 0):.0%} of expiry nights (others {np.mean(D[D.x == 0].ret > 0):.0%})",
       "   by year b: " + "; ".join(f"{y_} {v:+.1f}" for y_, v in ys),
       f"   -> {'PASS' if ok else 'FAIL'}",
       f"   beside: quarterly expiries only b {bq:+.2f} t {tq:+.2f} (n {int(q.x.sum())})"]
print("\n".join(out)); (HERE / "l1_expiry_overnight_divfix.log").write_text("\n".join(out) + "\n")
