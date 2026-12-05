#!/usr/bin/env python3
"""PREREG_2026-12-05_vix-post-peak-calls_v1.md: daily leg. Signal at a daily close (stress in the previous 10 sessions: VIX / VIX3M >= 1 and VIX >= 20;
turn: VIX at least 7% below its highest close of the previous 10 sessions and SPY above its 5-day average; not a dip-buy day: 2-day RSI sum >= 35);
one signal per episode. Outcome: SPY from the next open to the close 5 sessions later. Main sample Sep 2009 - Dec 2020; replication 1993 - Aug 2009 with VIX >= 1.2 x its 63-day median as stress.
Matched controls: non-signal days with VIX within 2 points in the same year. Option-era counts (2022 - Oct 2025) printed only."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import holdout_2021 as HO
OUT = os.path.join(HERE, "vpk_out"); os.makedirs(OUT, exist_ok=True); SEED = 20261213
def rd(p):
    q = pd.read_csv(os.path.expanduser(p)); q["di"] = pd.to_datetime(q["date"]).dt.strftime("%Y%m%d").astype(np.int64); return q.rename(columns={"open": "o", "close": "c"})[["di", "o", "c"]]
pp = pd.read_parquet(os.path.join(HERE, "lw_out", "daily_SPY.parquet")); pp = pp[(pp["di"] >= 20240101) & pp["o"].notna() & ~pp["reserved"].fillna(False).astype(bool)][["di", "o", "c"]]
S = pd.concat([rd("~/mm/in/long_hist/spy_daily_1993_2014_yahoo.csv"), rd("~/mm/in/spy_daily_to2023.csv"), pp]).sort_values("di").drop_duplicates("di")
S = S[HO.keep(S["di"].to_numpy()) & (S["di"] <= 20251119)].reset_index(drop=True)
V = pd.read_csv(os.path.expanduser("~/mm/in/cboe_vix_daily_pre20251103.csv")); V["di"] = pd.to_datetime(V["DATE"]).dt.strftime("%Y%m%d").astype(np.int64)
V3 = pd.read_csv(os.path.expanduser("~/mm/in/vix3m_cboe_raw.csv")); V3["di"] = pd.to_datetime(V3["DATE"]).dt.strftime("%Y%m%d").astype(np.int64)
D = S.merge(V[["di", "CLOSE"]].rename(columns={"CLOSE": "vix"}), on="di", how="inner").merge(V3[["di", "CLOSE"]].rename(columns={"CLOSE": "v3"}), on="di", how="left")
D = D[HO.keep(D["di"].to_numpy())].reset_index(drop=True); D["era"] = np.where(D["di"] < 20210101, 1, 2)
out = []
for e, g in D.groupby("era"):
    g = g.copy().reset_index(drop=True); c, v = g["c"], g["vix"]; lr = np.log(c).diff(); up = lr.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-lr.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean(); r2 = 100 * up / (up + dn)
    g["rsi2sum"] = r2 + r2.shift(1); g["sma5"] = c.rolling(5).mean(); g["vhi10"] = v.shift(1).rolling(10).max(); g["med63"] = v.rolling(63).median()
    st_new = (v / g["v3"] >= 1.0) & (v >= 20); st_old = (v >= 1.2 * g["med63"])
    g["stress_new"] = st_new.astype(float).shift(1).rolling(10).max().fillna(0) > 0; g["stress_old"] = st_old.astype(float).shift(1).rolling(10).max().fillna(0) > 0
    g["turn"] = (v <= 0.93 * g["vhi10"]) & (c > g["sma5"]) & (g["rsi2sum"] >= 35)
    g["fwd"] = g["c"].shift(-5) / g["o"].shift(-1) - 1                                         # next open to the close 5 sessions later
    for col in ("new", "old"):
        sig = np.zeros(len(g), bool); armed = True; st = g["stress_" + col].to_numpy(); tu = g["turn"].to_numpy(); raw = (st_new if col == "new" else st_old).to_numpy()
        for i in range(len(g)):
            if raw[i]: armed = True                                                              # a fresh stress day re-arms the episode
            if armed and st[i] and tu[i]: sig[i] = True; armed = False
        g["sig_" + col] = sig
    out.append(g)
D = pd.concat(out).reset_index(drop=True); D["yr"] = D["di"] // 10000
def leg(mask_sig, sample, name):
    q = D[sample & D["fwd"].notna()]; s = q[mask_sig[q.index]]; ctrl = []
    for i, row in s.iterrows():
        m = q[(q["yr"] == row["yr"]) & (~mask_sig[q.index]) & ((q["vix"] - row["vix"]).abs() <= 2)]["fwd"]; ctrl.append(m.mean() if len(m) else np.nan)
    s = s.assign(ctrl=ctrl); diff = (s["fwd"] - s["ctrl"]).dropna(); g = np.random.default_rng(SEED)
    bs = np.array([g.choice(diff.to_numpy(), len(diff)).mean() for _ in range(20000)]) if len(diff) > 2 else np.array([np.nan])
    return dict(name=name, n=int(len(s)), mean=float(s["fwd"].mean()) if len(s) else None, matched_mean=float(s["ctrl"].mean()) if len(s) else None, diff=float(diff.mean()) if len(diff) else None,
                p_diff_le_0=float((bs <= 0).mean()), by_year={int(y): (int(len(gg)), round(float(gg["fwd"].mean()), 4)) for y, gg in s.groupby("yr")}, win=float((s["fwd"] > 0).mean()) if len(s) else None)
res = {"main_2009_2020": leg(D["sig_new"], (D["di"] >= 20090918) & (D["di"] < 20210101), "VIX/VIX3M stress"), "replication_1993_2009": leg(D["sig_old"], (D["di"] < 20090918), "VIX >= 1.2 x 63-day median")}
res["option_era_counts"] = {int(y): int(D[(D["yr"] == y) & D["sig_new"]].shape[0]) for y in (2022, 2023, 2024, 2025)}
m = res["main_2009_2020"]; res["daily_gate"] = {"mean>=1.0%": bool(m["mean"] is not None and m["mean"] >= 0.01), "beats_matched_by_0.6%": bool(m["diff"] is not None and m["diff"] >= 0.006), "p<0.05": m["p_diff_le_0"] < 0.05,
                                                  "replication_not_negative": bool(res["replication_1993_2009"]["diff"] is not None and res["replication_1993_2009"]["diff"] >= 0), "enough_triggers(25 daily, 12 option-era)": m["n"] >= 25 and sum(res["option_era_counts"].values()) >= 12}
res["daily_pass"] = bool(all(res["daily_gate"].values()))
json.dump(res, open(os.path.join(OUT, "daily.json"), "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float)); print("VPK_END")
