#!/usr/bin/env python3
"""PREREG_2026-12-06_f1-qqq-dia-overnight-calls_v1.md (+ Amendment 1), pooled verdict. Reads ~/mm/conf_v1/f1qd/{QQQ,DIA}/f1qd_<FUND>_sessions_v1.csv.
Review fixes: (2) one value per NIGHT: trades of the same signal date (QQQ, DIA, and SPY in the pooled-with-SPY line) are averaged before any t, so the same night is
not counted as independent trades; control nights likewise. (1) SPY's F1 legs are the F1 recheck's sources: cycle 47 r1601 (2013-15), cycle 30 r1601 all signal
rows (2016 - Apr 2022), cycle 33 rows grp == DIP column ATM (May 2022 - Nov 2026, the 16:01 entry), reported with and without that 2022-26 leg.
Reserved windows (calendar 2021, 2 Dec 2025 - 2 Dec 2026) are excluded everywhere. Unrounded figures decide."""
import os, json
import numpy as np, pandas as pd
H = os.path.expanduser("~/mm/conf_v1")
RES = lambda s: ((s >= "2021-01-01") & (s <= "2021-12-31")) | ((s >= "2025-12-02") & (s <= "2026-12-02"))  # noqa: E731


def tstat(a):
    a = np.asarray(a, float); return float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))) if len(a) > 2 else float("nan")


def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))) if len(a) > 2 and len(b) > 2 else float("nan")


F = []
for f in ("QQQ", "DIA"):
    R = pd.read_csv(os.path.join(H, "f1qd", f, f"f1qd_{f}_sessions_v1.csv")); R["fund"] = f; F.append(R)
A = pd.concat(F, ignore_index=True); A = A[A["r1601"].notna() & ~RES(A["date"].astype(str)) & ~RES(A["x"].astype(str))]
sig, ctl = A[A["tg"].notna()], A[A["tg"].isna()]
ns, nc = sig.groupby("date")["r1601"].mean(), ctl.groupby("date")["r1601"].mean()                    # one value per night
out = {"pooled_P2_by_night": {"trades": int(len(sig)), "nights": int(len(ns)), "mean_pct": float(ns.mean()), "t": tstat(ns), "median_pct": float(ns.median()),
                              "win": float((ns > 0).mean()), "without_best_3_nights": float(ns.sort_values().iloc[:-3].mean()),
                              "control_nights": int(len(nc)), "control_mean_pct": float(nc.mean()), "welch_t_vs_control": welch(ns, nc),
                              "trade_level_mean_pct": float(sig["r1601"].mean())}}
for f in ("QQQ", "DIA"):
    s = sig[sig["fund"] == f]; c = ctl[ctl["fund"] == f]["r1601"]; p1 = s[s["next_day"] == True]["r1601"]  # noqa: E712
    out[f] = {"P2_n": int(len(s)), "P2_mean_pct": float(s["r1601"].mean()), "P2_t": tstat(s["r1601"]), "control_n": int(len(c)), "control_mean_pct": float(c.mean()),
              "welch_t": welch(s["r1601"], c), "P1_n": int(len(p1)), "P1_mean_pct": float(p1.mean()) if len(p1) else None,
              "by_year": {y: [int(len(g)), float(g["r1601"].mean())] for y, g in s.groupby(s["date"].astype(str).str[:4])}}
p = out["pooled_P2_by_night"]
out["verdict"] = ("SUPPORTS" if p["mean_pct"] > 0 and p["welch_t_vs_control"] >= 1 and out["QQQ"]["P2_mean_pct"] > 0 and out["DIA"]["P2_mean_pct"] > 0
                  else "CONTRADICTS" if p["mean_pct"] <= 0 or p["welch_t_vs_control"] <= 0 else "UNCLEAR")
# pooled with SPY's F1 (the F1 recheck's sources), one value per night
legs = []
for nm, path, col in (("c47", H + "/c47/cycle47_sessions_v1.csv", "r1601"), ("c30", H + "/c30/cycle30_sessions_v1.csv", "r1601"), ("c33", H + "/cycle33_sessions_v1.csv", "ATM")):
    d = pd.read_csv(path)
    if nm == "c33":
        c29 = pd.read_csv(H + "/cycle29_sessions_v1.csv")[["date", "tg"]].rename(columns={"date": "x"}); d = d.merge(c29[c29["tg"].notna()], on="x", how="left")
        d.loc[d["grp"] != "DIP", "tg"] = np.nan; assert int((d["grp"] == "DIP").sum()) == int(d["tg"].notna().sum()) == 62
    d = d[d["tg"].notna() & d[col].notna()].copy(); scale = 1.0 if d[col].abs().max() > 20 else 100.0
    d = d[~RES(d["date"].astype(str))]; legs.append(pd.DataFrame({"date": d["date"].astype(str), "r": d[col].astype(float) * scale, "leg": nm}))
L = pd.concat(legs + [pd.DataFrame({"date": sig["date"].astype(str), "r": sig["r1601"], "leg": "qqq_dia"})], ignore_index=True)
for lab, keep in (("with_2022_26_leg", L), ("without_2022_26_leg", L[L["leg"] != "c33"])):
    n = keep.groupby("date")["r"].mean()
    out["pooled_with_SPY_F1_by_night_" + lab] = {"nights": int(len(n)), "mean_pct": float(n.mean()), "t": tstat(n), "legs_trades": keep["leg"].value_counts().to_dict(),
                                                 "bar": "candidate leg only if t >= 2.5"}
# Amendment 2 (written before any QQQ / DIA result): deep + fear (A, B) against ordinary (C), one value per night
ab = sig[sig["tg"].isin(["A", "B"])].groupby("date")["r1601"].mean(); cc_ = sig[sig["tg"] == "C"].groupby("date")["r1601"].mean()
out["secondary_trigger_split"] = {"AB_nights": int(len(ab)), "AB_mean_pct": float(ab.mean()) if len(ab) else None, "C_nights": int(len(cc_)), "C_mean_pct": float(cc_.mean()) if len(cc_) else None,
                                  "welch_t_AB_vs_C": welch(ab, cc_),
                                  "by_fund_trigger": {f"{f}_{t}": [int(len(g)), float(g["r1601"].mean())] for (f, t), g in sig.groupby(["fund", "tg"])}}
st_ = out["secondary_trigger_split"]
st_["SUPPORTED"] = bool(st_["AB_mean_pct"] is not None and st_["C_mean_pct"] is not None and st_["AB_mean_pct"] > 0 and st_["AB_mean_pct"] > st_["C_mean_pct"] and st_["welch_t_AB_vs_C"] >= 1)
json.dump(out, open(os.path.join(H, "f1qd", "f1qd_pooled_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
