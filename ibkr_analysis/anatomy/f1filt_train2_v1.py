#!/usr/bin/env python3
"""PREREG_2026-12-06_f1-daily-chart-filters_v1.md: five daily-chart filters on F1's priced signal trades (build 2016 - 22 Dec 2020, check 10 Jan 2022 - 19 Nov 2025).
SPY 1-minute bars END-labelled (bar m ends at clock m). Half-day signal days are left out (counted). Writes ~/mm/conf_v1/f1filt/f1filt_result_v1.json."""
import os, sys, json, glob
import numpy as np, pandas as pd
AG = os.path.expanduser("~/mm/ag_work"); sys.path.insert(0, AG)
import holdout_2021 as HO
import n6_inputs_lib as L
C = os.path.expanduser("~/mm/conf_v1"); OUT = os.path.join(C, "f1filt"); os.makedirs(OUT, exist_ok=True)
HALF = {20161125, 20170703, 20171124, 20180703, 20181123, 20181224, 20190703, 20191129, 20191224, 20201127, 20201224, 20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703}
# trades: date = the signal day D, ret = % of the premium
a = pd.read_csv(os.path.join(C, "c30", "cycle30_sessions_v1.csv")); a = a[a["tg"].notna() & a["r1601"].notna()][["date", "r1601"]].rename(columns={"r1601": "ret"})
b = pd.read_csv(os.path.join(C, "cycle33_sessions_v1.csv")); b = b[(b["grp"] == "DIP") & b["ATM"].notna()][["date", "ATM"]].rename(columns={"ATM": "ret"})
TR = pd.concat([a, b], ignore_index=True); TR["di"] = TR["date"].astype(str).str.replace("-", "").astype(np.int64)
TR = TR[((TR["di"] >= 20160104) & (TR["di"] <= 20201222)) | ((TR["di"] >= 20220110) & (TR["di"] <= 20251119))]; TR = TR[HO.keep(TR["di"].to_numpy())]
HO.refuse(TR["di"].to_numpy(), "f1filt trades"); assert not TR.duplicated("di").any(), "two trades on one signal day"
# bars: panel before 20 Nov 2018, moomoo after (no 2021 file opened)
old = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(AG, "v33_old", "old", "SPY", "*.parquet")))], ignore_index=True)
ts = pd.to_datetime(old["time_key"]); old["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); old["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
old = old[(old["di"] < 20181120)][["di", "m", "high", "low", "close"]]
mo = pd.concat([L.load_rth("SPY", cols=("high", "low", "close"), first=x, last=y) for x, y in (("2018-11", "2020-12"), ("2022-01", "2025-11"))], ignore_index=True)
mo["di"] = L.date_int(mo["date"]); mo = mo[(mo["di"] >= 20181120)][["di", "m", "high", "low", "close"]]
SP = pd.concat([old, mo], ignore_index=True); SP = SP[(SP["m"] >= 571) & (SP["m"] <= 960) & HO.keep(SP["di"].to_numpy()) & (SP["di"] <= 20251119)].drop_duplicates(["di", "m"])
HO.refuse(SP["di"].to_numpy(), "f1filt bars"); DAYS = sorted(int(x) for x in SP["di"].unique()); DIX = {d: i for i, d in enumerate(DAYS)}
piv = lambda c: SP.pivot(index="di", columns="m", values=c).reindex(index=DAYS, columns=range(571, 961)).to_numpy(float)  # noqa: E731
H, Lo, Cl = piv("high"), piv("low"), piv("close"); Clf = pd.DataFrame(Cl).ffill(axis=1).to_numpy()
DH, DL = np.nanmax(H, axis=1), np.nanmin(Lo, axis=1); DC = Clf[:, 389]                                                # day high, low, 16:00 close
LH = np.log(Clf[:, 955 - 571] / Clf[:, 930 - 571]); DT = pd.to_datetime([str(d) for d in DAYS])


def feats(d):
    i = DIX.get(d)
    if i is None: return None
    f = {"WICK": (DC[i] - DL[i]) / (DH[i] - DL[i]) if DH[i] > DL[i] else np.nan, "LASTHOUR": DC[i] / Clf[i, 900 - 571] - 1}
    p = [k for k in range(max(0, i - 250), i) if (DT[i] - DT[k]).days <= 400]                                        # previous 250 sessions within 400 days
    f["LATESELL"] = float(LH[i] < 0 and abs(LH[i]) >= np.nanpercentile(np.abs(LH[p]), 80)) if len(p) >= 200 else np.nan
    q = [k for k in range(max(0, i - 20), i) if (DT[i] - DT[k]).days <= 40]
    f["FLOOR"] = float(DC[i] <= 1.01 * np.nanmin(DL[q])) if len(q) == 20 else np.nan
    def cnd(end):
        j1 = end - 571; j0 = j1 - 4; hh, ll = H[i, j0:j1 + 1], Lo[i, j0:j1 + 1]
        return None if not (np.isfinite(hh).all() and np.isfinite(ll).all() and np.isfinite(Cl[i, j1])) else (hh.max(), ll.min(), Cl[i, j1])
    cur, prev = cnd(960), [cnd(960 - 5 * k) for k in (1, 2, 3)]
    f["REJ5"] = np.nan if cur is None or any(x is None for x in prev) else float(cur[1] < min(x[1] for x in prev) and cur[2] > min(x[1] for x in prev))
    return f


rows, half = [], 0
for _, r in TR.iterrows():
    d = int(r["di"])
    if d in HALF: half += 1; continue
    f = feats(d)
    if f is None: continue
    rows.append(dict(di=d, ret=float(r["ret"]), **f))
X = pd.DataFrame(rows); X["period"] = np.where(X["di"] <= 20201222, "build", "check")
# look-ahead test: features with every bar after the signal day removed must not change
SP2 = SP.copy(); bad = 0
for d in X["di"].sample(min(30, len(X)), random_state=3):
    Hs, Ls, Cs = H.copy(), Lo.copy(), Clf.copy(); i = DIX[int(d)]; Hs[i + 1:] = np.nan; Ls[i + 1:] = np.nan; Cs[i + 1:] = np.nan
    g0 = feats(int(d)); H_, L_, C_ = H, Lo, Clf
    H, Lo, Clf = Hs, Ls, Cs; g1 = feats(int(d)); H, Lo, Clf = H_, L_, C_
    bad += int(any(not ((np.isnan(g0[k]) and np.isnan(g1[k])) or g0[k] == g1[k]) for k in g0))
assert bad == 0, f"look-ahead test failed on {bad}"
med = float(X.loc[X["period"] == "build", "WICK"].median()); X["WICK_HI"] = np.where(X["WICK"].notna(), (X["WICK"] >= med).astype(float), np.nan)
X["LASTHOUR_UP"] = np.where(X["LASTHOUR"].notna(), (X["LASTHOUR"] > 0).astype(float), np.nan)
FL = {"WICK_HI": "WICK_HI", "LASTHOUR_UP": "LASTHOUR_UP", "LATESELL": "LATESELL", "FLOOR": "FLOOR", "REJ5": "REJ5"}
X.to_csv(os.path.join(OUT, "f1filt_trades_v1.csv"), index=False)


def welch(a_, b_):
    a_, b_ = np.asarray(a_, float), np.asarray(b_, float)
    return float((a_.mean() - b_.mean()) / np.sqrt(a_.var(ddof=1) / len(a_) + b_.var(ddof=1) / len(b_))) if len(a_) > 2 and len(b_) > 2 else float("nan")


Bd, Ck = X[X["period"] == "build"], X[X["period"] == "check"]
out = {"trades": {"build": int(len(Bd)), "check": int(len(Ck))}, "half_days_left_out": half, "wick_median_build": med,
       "all_mean": {"build": float(Bd["ret"].mean()), "check": float(Ck["ret"].mean())}, "build": {}, "check": {}}
for nm, col in FL.items():
    for side in (1.0, 0.0):
        k = f"{nm}={int(side)}"; s = Bd[Bd[col] == side]; o = Bd[Bd[col] == 1.0 - side]
        out["build"][k] = {"n": int(len(s)), "mean": float(s["ret"].mean()) if len(s) else None, "rest_n": int(len(o)), "rest_mean": float(o["ret"].mean()) if len(o) else None,
                           "welch_t": welch(s["ret"], o["ret"]), "no_value": int(Bd[col].isna().sum())}
ok = [k for k, v in out["build"].items() if v["n"] >= 15]; best = max(ok, key=lambda k: out["build"][k]["mean"]); out["chosen"] = best
nm, side = best.split("="); col = FL[nm]; side = float(side)
keep, drop = Ck[Ck[col] == side], Ck[Ck[col] == 1.0 - side]
out["check"][best] = {"kept_n": int(len(keep)), "kept_mean": float(keep["ret"].mean()) if len(keep) else None, "dropped_n": int(len(drop)),
                      "dropped_mean": float(drop["ret"].mean()) if len(drop) else None, "welch_t": welch(keep["ret"], drop["ret"]), "no_value": int(Ck[col].isna().sum()),
                      "kept_median": float(keep["ret"].median()) if len(keep) else None}
c = out["check"][best]; out["PASS"] = bool(c["kept_mean"] is not None and c["kept_mean"] > 0 and c["welch_t"] >= 1)
json.dump(out, open(os.path.join(OUT, "f1filt_result_v1.json"), "w"), indent=1, default=float); print(json.dumps({k: out[k] for k in ("trades", "chosen", "PASS")}, default=float))
