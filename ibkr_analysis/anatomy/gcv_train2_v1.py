#!/usr/bin/env python3
"""INFO_2026-12-07_goal-case-v1-plus-ecr_v1.md. Writes gcv_result_v1.json."""
import os, sys, json
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/mm/conf_v1"))
import hss_train2_v1 as S
import cycle38_exit_time_v1 as c38
H = os.path.expanduser("~")
c38.EXITS = dict(X0936=576, X1030=630, X1555=955); c38.STAMPS = [961, 962, 963] + [m + j for m in c38.EXITS.values() for j in range(4)]
iso = lambda x: f"{x // 10000}-{x // 100 % 100:02d}-{x % 100:02d}"


def sim(R, f):
    eq = 5000.0; peak = eq; dd = 0.0; yr = {}
    for d, r in R:
        y = d[:4]; yr.setdefault(y, [eq, eq]); eq *= 1 + f * r / 100; yr[y][1] = eq; peak = max(peak, eq); dd = min(dd, eq / peak - 1)
    return dict(end=round(eq), worst_drop_pct=round(dd * 100, 1), year_multiple={y: round(b / a, 2) for y, (a, b) in yr.items()}, trades=len(R))


if __name__ == "__main__":
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); F1 = {v["date"] for v in P.values() if v["fund"] == "SPY"}
    S1 = set(json.load(open(os.path.join(H, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"])
    EC = {iso(t["d"]) for t in json.load(open(os.path.join(HERE, "ecr_result_v1.json")))["trade_list"]}
    days = [d for d in c38.DAYS[:-1] if "2022-05-02" <= d <= "2025-11-18" and c38.NEXT[d] <= "2025-11-19" and d in (F1 | S1 | EC)
            and d not in c38.HALF and c38.NEXT[d] not in c38.HALF and int(c38.NEXT[d].replace("-", "")) == S.NEXT_SES.get(int(d.replace("-", "")))]
    need = sorted(set(days) | {c38.NEXT[d] for d in days})
    with Pool(4) as pl: RQ = dict(zip(need, pl.map(c38.one, need, chunksize=4)))
    rows = []; union = sorted(d for d in (F1 | S1 | EC) if "2022-05-02" <= d <= "2025-11-18")
    for d in days:
        a = RQ[d]
        if "E1" not in a: rows.append(dict(d=d, ok=False)); continue
        ex, K, ask, F = a["E1"]; b = RQ[c38.NEXT[d]]; r = dict(d=d, ok=True, S1=d in S1, F1=d in F1, EC=d in EC)
        for xn in c38.EXITS:
            bid = b["exit"][xn].get((ex, K)); r["m" + xn] = bid is None; r[xn] = ((bid or 0.0) - ask - c38.COMM) / ask * 100
        rows.append(r)
    T = pd.DataFrame(rows); T = T[T.ok]
    T["part"] = np.where(T.S1, "S1", np.where(T.F1, "F1", "ECR")); T["ret"] = np.where(T.part == "S1", T.X1030, np.where(T.part == "F1", T.X1555, T.X0936))
    T["ret_ecr1555"] = np.where(T.part == "ECR", T.X1555, T.ret)
    miss = int(np.where(T.part == "S1", T.mX1030, np.where(T.part == "F1", T.mX1555, T.mX0936)).sum())                   # review 3: the exit used only
    out = dict(union_days_in_window=len(union), dropped_half_day_or_session_gap=len(union) - len(days), days_no_entry=int(len(days) - len(T)),   # review 4
               missing_exit_bids_as_zero=int(miss), n_by_part=T.part.value_counts().to_dict(),
               mean_by_part={p: round(float(g.ret.mean()), 1) for p, g in T.groupby("part")}, ecr_only_1555_mean=round(float(T[T.part == "ECR"].X1555.mean()), 1))
    V1 = [(d, r) for d, r, p in zip(T.d, T.ret, T.part) if p != "ECR"]; ALL = list(zip(T.d, T.ret)); ALL55 = list(zip(T.d, T.ret_ecr1555))
    out["sim"] = {f"f{int(f * 100)}": dict(V1=sim(V1, f), V1_plus_ECR_0936=sim(ALL, f), V1_plus_ECR_1555=sim(ALL55, f)) for f in (0.10, 0.20, 0.30, 0.50)}
    out["years"] = round((pd.Timestamp("2025-11-18") - pd.Timestamp("2022-05-02")).days / 365.25, 2)
    json.dump(out, open(os.path.join(HERE, "gcv_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
