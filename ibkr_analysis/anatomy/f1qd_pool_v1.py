#!/usr/bin/env python3
"""PREREG_2026-12-06_f1-qqq-dia-overnight-calls_v1.md, pooled verdict: reads ~/mm/conf_v1/f1qd/{QQQ,DIA}/f1qd_<FUND>_sessions_v1.csv (written by f1qd_v1.py score).
P2 = every signal trade with a 16:01 entry (r1601), whatever the expiry; control = the sampled other sessions. Unrounded figures decide."""
import os, json
import numpy as np, pandas as pd
H = os.path.expanduser("~/mm/conf_v1"); F = {}
for f in ("QQQ", "DIA"):
    R = pd.read_csv(os.path.join(H, "f1qd", f, f"f1qd_{f}_sessions_v1.csv")); R["fund"] = f; F[f] = R
A = pd.concat(F.values(), ignore_index=True); has = A["r1601"].notna()
sig, ctl = A[has & A["tg"].notna()], A[has & A["tg"].isna()]


def tstat(a):
    a = np.asarray(a, float); return float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))) if len(a) > 2 else float("nan")


def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))) if len(a) > 2 and len(b) > 2 else float("nan")


out = {"pooled_P2": {"n": int(len(sig)), "mean_pct": float(sig["r1601"].mean()), "t": tstat(sig["r1601"]), "median_pct": float(sig["r1601"].median()),
                     "win": float((sig["r1601"] > 0).mean()), "without_best_3": float(sig["r1601"].sort_values().iloc[:-3].mean()),
                     "control_n": int(len(ctl)), "control_mean_pct": float(ctl["r1601"].mean()), "welch_t_vs_control": welch(sig["r1601"], ctl["r1601"])}}
for f in ("QQQ", "DIA"):
    s = sig[sig["fund"] == f]["r1601"]; c = ctl[ctl["fund"] == f]["r1601"]; n1 = sig[(sig["fund"] == f) & (sig["next_day"] == True)]["r1601"]  # noqa: E712
    out[f] = {"P2_n": int(len(s)), "P2_mean_pct": float(s.mean()), "P2_t": tstat(s), "control_n": int(len(c)), "control_mean_pct": float(c.mean()), "welch_t": welch(s, c),
              "P1_n": int(len(n1)), "P1_mean_pct": float(n1.mean()) if len(n1) else None, "by_year": {y: [int(len(g)), float(g["r1601"].mean())] for y, g in sig[sig["fund"] == f].groupby(sig["date"].str[:4])}}
p = out["pooled_P2"]
out["verdict"] = ("SUPPORTS" if p["mean_pct"] > 0 and p["welch_t_vs_control"] >= 1 and out["QQQ"]["P2_mean_pct"] > 0 and out["DIA"]["P2_mean_pct"] > 0
                  else "CONTRADICTS" if p["mean_pct"] <= 0 or p["welch_t_vs_control"] <= 0 else "UNCLEAR")
c29, c30 = os.path.join(H, "cycle29_sessions_v1.csv"), os.path.join(H, "c30", "cycle30_sessions_v1.csv")
if os.path.exists(c29) and os.path.exists(c30):
    o = pd.read_csv(c29); o = o[o["tg"].notna()]["f1"].dropna(); t30 = pd.read_csv(c30); t30 = t30[t30["tg"].notna() & (t30["next_day"] == True)]["r1601"].dropna()  # noqa: E712
    al = np.concatenate([o.values, t30.values, sig["r1601"].values])
    out["pooled_with_SPY_F1"] = {"n": int(len(al)), "mean_pct": float(al.mean()), "t": tstat(al), "bar": "candidate leg only if t >= 2.5"}
json.dump(out, open(os.path.join(H, "f1qd", "f1qd_pooled_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
