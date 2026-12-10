#!/usr/bin/env python3
"""PREREG_2026-12-03_daily-turn-signs-c1-c2-c7_v1.md (`daily_turn_signs_train2_v1.py`). Signs only; no model; allowed dates only."""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

P = lambda *a: print(*a, flush=True)  # noqa: E731
HM = os.path.expanduser("~")
r = L.load_rth("SPY"); r["di"] = L.date_int(r["date"])
nb = r.groupby("di")["m"].size(); r = r[r["di"].isin(nb.index[nb >= 380])].reset_index(drop=True)      # full sessions (lookback may include 2021)
day = r.groupby("di").agg(c=("close", "last")); di = day.index.to_numpy(); C = day["c"].to_numpy(float); n = len(di)
c1530 = r[r["m"] == 930].set_index("di")["close"].reindex(di).to_numpy(float)
r5 = r[(r["m"] - 570) % 5 == 0].copy(); r5["ret"] = np.log(r5["close"]).groupby(r5["di"]).diff()
rp = r5.assign(p=np.where(r5["ret"] > 0, r5["ret"] ** 2, 0.0), q=np.where(r5["ret"] < 0, r5["ret"] ** 2, 0.0)).groupby("di")[["p", "q"]].sum().reindex(di)
RSp = rp["p"].rolling(5).sum().to_numpy(); RSm = rp["q"].rolling(5).sum().to_numpy()


def ok(a, b): return bool(H.keep(np.array([a]))[0] and H.keep(np.array([b]))[0] and b <= 20251119)


def wk(d): return pd.to_datetime(pd.Series(np.asarray(d).astype(str)), format="%Y%m%d").dt.strftime("%G%V").to_numpy()


def test(dates, v, sig, base, direction):
    """direction -1: signal group expected LOWER than base; +1: HIGHER. One-sided weekly sign-flip bootstrap."""
    out = {}
    for per, lo, hi in (("look", 0, 20201231), ("check 2022-2024", 20220110, 20241231), ("2025", 20250101, 20251119)):
        m = (dates >= lo) & (dates <= hi); a = m & sig; b = m & base
        if a.sum() < 3 or b.sum() < 3: out[per] = {"n_signal": int(a.sum())}; continue
        w = wk(dates); weeks = np.unique(w[a | b]); wi = {x: i for i, x in enumerate(weeks)}
        def terms(mm): x = v[mm]; return np.bincount([wi[q] for q in w[mm]], weights=(x - x.mean()) / mm.sum(), minlength=len(weeks)), float(x.mean())
        ta, ma = terms(a); tb, mb = terms(b); d = ma - mb
        fl = np.random.default_rng(20261203).choice([-1.0, 1.0], size=(10000, len(weeks))) @ (ta - tb)
        p = float((fl <= d).mean()) if direction < 0 else float((fl >= d).mean())
        out[per] = {"n_signal": int(a.sum()), "signal_pct": round(100 * ma, 3), "n_base": int(b.sum()), "base_pct": round(100 * mb, 3), "D_pct": round(100 * d, 3), "p": p}
        P("   %-16s signal n %4d: %+.3f%% | base n %5d: %+.3f%% | D %+.3f%%  p %.4f" % (per, a.sum(), 100 * ma, b.sum(), 100 * mb, 100 * d, p))
    c, l = out.get("check 2022-2024", {}), out.get("look", {})
    out["pass"] = bool("D_pct" in c and "D_pct" in l and direction * c["D_pct"] > 0 and c["p"] <= 0.0167 and direction * l["D_pct"] > 0)
    P("   RULE: %s" % ("PASS" if out["pass"] else "NO PASS")); return out


res = {}
# C1
rows = []
for i in range(250 + 20, n - 1):
    if not ok(di[i], di[i + 1]) or not np.isfinite(RSm[i]): continue
    tr = np.sign(C[i] / C[i - 20] - 1.0)
    if tr == 0: continue
    pp = np.quantile(RSp[i - 250:i], 0.8); pm = np.quantile(RSm[i - 250:i], 0.8)
    sig = (RSm[i] > pm and RSp[i] <= pp) if tr > 0 else (RSp[i] > pp and RSm[i] <= pm)
    rows.append((di[i], tr * (C[i + 1] / C[i] - 1.0), sig))
X = np.array(rows, dtype=object); d1 = X[:, 0].astype(np.int64); v1 = X[:, 1].astype(float); s1 = X[:, 2].astype(bool)
P("\n== C1 hidden counter-selling (next-day return in the trend direction)"); res["C1"] = test(d1, v1, s1, ~s1, -1)
# C2: daily closes 1993 onward
a = pd.read_csv(HM + "/mm/in/long_hist/spy_daily_1993_2014_yahoo.csv"); b = pd.read_csv(HM + "/fwdD/data/SPY_daily_current.csv")
a.columns = [x.lower() for x in a.columns]; b.columns = [x.lower() for x in b.columns]
for x in (a, b): x["date"] = x["date"].astype(str).str[:10]
dd = pd.concat([a[a["date"] < b["date"].min()][["date", "close"]], b[["date", "close"]]]).drop_duplicates("date").sort_values("date")
dd = dd[dd["date"] <= "2025-11-19"].reset_index(drop=True); D2 = L.date_int(dd["date"]); CC = dd["close"].to_numpy(float); lr = np.diff(np.log(CC), prepend=np.nan)
rows = []
for i in range(61, len(CC) - 5):
    if not ok(D2[i], D2[i + 5]): continue
    x = lr[i - 59:i + 1]; phi = x.mean() * np.sqrt(60) / x.std(ddof=1)
    rows.append((D2[i], np.sign(phi) * (CC[i + 5] / CC[i] - 1.0), abs(phi)))
X = np.array(rows); d2 = X[:, 0].astype(np.int64); v2 = X[:, 1]; ph = X[:, 2]
P("\n== C2 overstretched trend (next 5-day return in the trend direction; |phi| > 1.74 against 0.5-1.5)")
res["C2"] = test(d2, v2, ph > 1.74, (ph > 0.5) & (ph <= 1.5), -1)
# C7
LH = np.log(C / c1530); rows = []
for i in range(251, n - 2):
    if not ok(di[i], di[i + 2]) or not np.isfinite(LH[i]): continue
    hist = np.abs(LH[i - 250:i]); hist = hist[np.isfinite(hist)]
    rows.append((di[i], -np.sign(LH[i]) * (C[i + 2] / C[i] - 1.0), abs(LH[i]) >= np.quantile(hist, 0.8)))
X = np.array(rows, dtype=object); d7 = X[:, 0].astype(np.int64); v7 = X[:, 1].astype(float); s7 = X[:, 2].astype(bool)
P("\n== C7 late-day run reverses (next 2 sessions against the 15:30-close move)"); res["C7"] = test(d7, v7, s7, ~s7, +1)
json.dump(res, open(os.path.join(HERE, "n6_out", "daily_turn_signs_v1.json"), "w"), indent=1); P("\nDTS_END")
