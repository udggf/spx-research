#!/usr/bin/env python3
"""PREREG_2026-12-03_late-selloff-filter-on-dip-call-f1_v1.md. Reads stored F1 returns; allowed days only."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L
P = lambda *a: print(*a, flush=True)  # noqa: E731
CV = os.path.expanduser("~/mm/conf_v1")
a = pd.read_csv(CV + "/c30/cycle30_sessions_v1.csv"); a = a[a["tg"].notna()][["date", "x", "tg", "r1555"]].rename(columns={"r1555": "ret"})
b = pd.read_csv(CV + "/cycle29_sessions_v1.csv"); b = b[b["tg"].notna()][["date", "tg", "f1"]].rename(columns={"f1": "ret"})
r = L.load_rth("SPY"); r["di"] = L.date_int(r["date"])
days = np.sort(r["di"].unique()); nxt = {d: days[i + 1] for i, d in enumerate(days[:-1])}
b["x"] = [str(nxt.get(int(d.replace("-", "")), 0)) for d in b["date"]]
b["x"] = [x[:4] + "-" + x[4:6] + "-" + x[6:] if x != "0" else "" for x in b["x"]]
t = pd.concat([a[a["date"] < "2022-05-01"], b[b["date"] >= "2022-05-01"]]).dropna(subset=["ret"]).reset_index(drop=True)
p = r.pivot_table(index="di", columns="m", values="close")
c1530, c1555 = p[930], p[955]; LH = np.log(c1555 / c1530); aLH = LH.abs()
thr = aLH.rolling(250, min_periods=250).quantile(0.8).shift(1)                 # previous 250 sessions only
rows = []
for _, q in t.iterrows():
    D = int(q["date"].replace("-", "")); X = int(str(q["x"]).replace("-", "") or 0)
    if not X or X > 20251119 or not (H.keep(np.array([D]))[0] and H.keep(np.array([X]))[0]): continue
    if D not in LH.index or not np.isfinite(thr.get(D, np.nan)) or not np.isfinite(LH[D]) or X not in c1555.index: continue
    rows.append({"D": D, "tg": q["tg"], "ret": float(q["ret"]), "und": 100 * float(c1555[X] / c1555[D] - 1), "LH": float(LH[D]),
                 "sell": bool(LH[D] < 0 and abs(LH[D]) >= thr[D]), "rally": bool(LH[D] > 0 and abs(LH[D]) >= thr[D])})
T = pd.DataFrame(rows); P("signal trades:", len(T), "| strong selloff:", int(T.sell.sum()), "| strong rally:", int(T.rally.sum()), "| span", T.D.min(), T.D.max())
rng = np.random.default_rng(20261203)


def split(col, lab):
    s = T[col].to_numpy(); out = {}
    for v in ("ret", "und"):
        x = T[v].to_numpy(); d = x[s].mean() - x[~s].mean()
        perm = np.array([x[pp].mean() - x[~pp].mean() for pp in (rng.permutation(s) for _ in range(10000))])
        out[v] = {"n": int(s.sum()), "in_mean": round(float(x[s].mean()), 2), "in_median": round(float(np.median(x[s])), 2),
                  "out_n": int((~s).sum()), "out_mean": round(float(x[~s].mean()), 2), "D": round(float(d), 2), "p": float((perm >= d).mean())}
        P("  %-8s %s n %d: mean %+.2f%% (median %+.2f) | others n %d: %+.2f%% | D %+.2f  p %.4f" % (lab, v, s.sum(), x[s].mean(), np.median(x[s]), (~s).sum(), x[~s].mean(), d, out[v]["p"]))
    return out


res = {"n": len(T), "selloff": split("sell", "selloff"), "rally_info": split("rally", "rally")}
res["pass"] = bool(res["selloff"]["ret"]["D"] > 0 and res["selloff"]["ret"]["p"] <= 0.05 and res["selloff"]["und"]["D"] > 0)
res["by_year_selloff"] = T[T.sell].groupby(T.D // 10000)["ret"].agg(["size", "mean"]).round(1).reset_index().values.tolist()
P("RULE:", "PASS" if res["pass"] else "NO PASS"); P("selloff trades by year:", res["by_year_selloff"])
T.to_csv(os.path.join(HERE, "n6_out", "late_selloff_f1_trades_v1.csv"), index=False)
json.dump(res, open(os.path.join(HERE, "n6_out", "late_selloff_f1_v1.json"), "w"), indent=1); P("LSF_END")
