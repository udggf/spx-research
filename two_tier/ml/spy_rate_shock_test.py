"""Pre-registered test: two_tier/PREREG_2026-11-20_spy-rate-shock-gated.md. One shot.
python -I spy_rate_shock_test.py --fetch   (downloads SPY, IEF daily adjusted closes from Yahoo's public chart endpoint)
python -I spy_rate_shock_test.py           (runs the test on the saved CSV)"""
from __future__ import annotations

import json
import math
import sys
import urllib.request
from datetime import datetime, timezone

import numpy as np
import pandas as pd

CSV = "spy_ief_daily_adj.csv"


def fetch() -> None:
    out = {}
    for sym in ("SPY", "IEF"):
        u = (f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=1025481600&period2=1704153600"
             "&interval=1d&events=div,split&includeAdjustedClose=true")
        j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60).read())
        r = j["chart"]["result"][0]
        d = [datetime.fromtimestamp(int(t), timezone.utc).date().isoformat() for t in r["timestamp"]]
        out[sym] = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], index=d)
    df = pd.DataFrame(out).dropna(); df.index.name = "date"; df.to_csv(CSV)
    print(f"saved {len(df)} rows {df.index.min()} .. {df.index.max()}")


def tline(name, x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) < 3:
        return f"  {name:40s} n={len(x)}"
    t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))
    return f"  {name:40s} n={len(x):5d} mean={x.mean() * 1e4:+7.2f} bp sd={x.std(ddof=1) * 1e4:6.1f} bp t={t:+5.2f}"


def run() -> None:
    df = pd.read_csv(CSV, index_col="date", parse_dates=True)
    r = np.log(df).diff()
    rho = r["SPY"].rolling(60).corr(r["IEF"]); sig = r["IEF"].rolling(60).std()
    z = r["IEF"] / sig
    pos = np.sign(rho) * np.sign(z)
    gate = (rho.abs() >= 0.20) & (z.abs() >= 1.0)
    nxt = r["SPY"].shift(-1)
    T = pd.DataFrame({"pos": pos, "nxt": nxt, "rho": rho, "gate": gate}).dropna()
    T = T[T["gate"]]
    T["ret"] = T["pos"] * T["nxt"]
    ym = r["SPY"].groupby(r.index.year).mean()
    T["dn"] = T["ret"] - T["pos"] * T.index.year.map(ym).values
    P = T[(T.index >= "2003-01-01") & (T.index <= "2023-12-28")]
    h1 = P[P.index <= "2012-12-31"]; h2 = P[P.index >= "2013-01-01"]
    x = P["ret"].values; t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))
    print(f"data {df.index.min():%Y-%m-%d} .. {df.index.max():%Y-%m-%d}; trading days in period {((r.index >= '2003-01-01') & (r.index <= '2023-12-28')).sum()}")
    print(tline("PRIMARY signed next-day SPY, 2003-2023", P["ret"]))
    print(tline("  half 1 2003-2012", h1["ret"]))
    print(tline("  half 2 2013-2023", h2["ret"]))
    ok = t >= 2.0 and h1["ret"].mean() > 0 and h2["ret"].mean() > 0
    print(f"VERDICT: {'PASS' if ok else 'FAIL'} (t {t:+.2f}; bar t >= 2.0 and both halves > 0; literature expects ~0)")
    print("beside:")
    print(tline("  2018-2023", P[P.index >= "2018-01-01"]["ret"]))
    print(tline("  2021-2023", P[P.index >= "2021-01-01"]["ret"]))
    print(tline("  rho > 0 regime", P[P["rho"] > 0]["ret"]))
    print(tline("  rho < 0 regime", P[P["rho"] < 0]["ret"]))
    print(tline("  drift-neutral", P["dn"]))
    print(f"  longs {int((P['pos'] > 0).sum())}, shorts {int((P['pos'] < 0).sum())}; net of 1.5 bp: {(P['ret'].mean() - 1.5e-4) * 1e4:+.2f} bp")


if __name__ == "__main__":
    fetch() if "--fetch" in sys.argv else run()
