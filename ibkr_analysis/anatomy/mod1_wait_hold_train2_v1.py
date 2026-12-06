#!/usr/bin/env python3
"""PREREG_2026-12-06_module-entry-wait-x-hold_v1.md: entry wait w x hold h on the push signals from the quote-path table, real same-day bid / ask.
Choose the best cell on 2016-2020 (build), read it once on 2022-2023 (check). Writes qpath/mod1_result.json."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
Q = pd.read_parquet(os.path.join(HERE, "qpath", "qpath_v2.parquet")); M = pd.read_csv(os.path.join(HERE, "qpath", "qpath_signals_v2.csv"))   # Amendment 2: table v2
HO.refuse(M["date"].to_numpy(), "mod1"); Q = Q[Q["off"] == 0].copy()
WS, HS, FEE = (1, 2, 3, 5), (5, 10, 15, 30, 60), 1.40
assert max(WS) + max(HS) <= int(Q["k"].max()), "the table does not reach the longest cell"                        # review 1
assert not Q.duplicated(["sid", "k"]).any()                                                                       # re-review: one book per signal and minute
Q["ask_in"] = np.where(Q["valid"] & (Q["age"] == 0), Q["ask"], np.nan)                                          # entry: a fresh, valid book only
Q["bid_out"] = np.where(~Q["has_book"], np.nan, np.where(Q["crossed"], -1.0, np.nan_to_num(Q["bid"].to_numpy(float), nan=0.0)))   # -1 = crossed (dropped, counted)
Q["late_out"] = (Q["has_book"] & (Q["age"] > 3)).astype(int)
A = Q.pivot_table(index="sid", columns="k", values="ask_in", aggfunc="first", dropna=False)
B = Q.pivot_table(index="sid", columns="k", values="bid_out", aggfunc="first", dropna=False).reindex(A.index)
LT = Q.pivot_table(index="sid", columns="k", values="late_out", aggfunc="first", dropna=False).reindex(A.index)
M = M[M["K0"].notna()].set_index("sid"); assert set(M["last_m"].unique()) <= {960, 780}, "a session without its last bar"   # re-review: the cap is real
# reference: v2's own exit minute for the push's action (the dataset), bought at w = 1
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); old = np.load(os.path.join(HERE, "v33_old", "old_SPY.npz"))
ex = {}
for Z, s in ((D, D["dec_sym"] == 0), (old, np.ones(len(old["dec_dt"]), bool))):
    for dt_, tm_, e1, e5 in zip(Z["dec_dt"][s], Z["dec_tm"][s], Z["Y_exm"][s][:, 1], Z["Y_exm"][s][:, 5]): ex[(int(dt_), int(tm_))] = (int(e1), int(e5))


def trade(sid, tm, last_m, w, h):
    """(usd, premium, late exit book) for a trade, (reason, usd if $0, premium) for a dropped exit, or a reason string. Re-review: reasons counted per cell."""
    if sid not in A.index: return "no_table_row"
    kcap = int(last_m) - 1 - int(tm)                                                # the session's last book (15:59, or 12:59 on a 13:00 close)
    if w >= kcap: return "no_time"
    a = A.loc[sid].get(w, np.nan)
    if not (np.isfinite(a) and a > 0): return "no_fresh_entry_book"
    ko = min(w + h, kcap)
    b = B.loc[sid].get(ko, np.nan)
    if not np.isfinite(b): return ("exit_no_book_15min", 100.0 * (0.0 - a) - FEE, 100.0 * a)       # a data gap: dropped, never booked as $0 (its $0 value kept for the bound)
    if b < 0: return ("exit_crossed", 100.0 * (0.0 - a) - FEE, 100.0 * a)
    lt = LT.loc[sid].get(ko, 0); return 100.0 * (b - a) - FEE, 100.0 * a, bool(lt == 1)


def cell(sub, w, h=None, v2exit=False):
    rows, why, z = [], {}, []
    for sid, r in sub.iterrows():
        if v2exit:
            e = ex.get((int(r["date"]), int(r["tm"])))
            if e is None: why["no_v2_exit"] = why.get("no_v2_exit", 0) + 1; continue
            hh = (e[0] if r["right"] == "C" else e[1]) - int(r["tm"]) - w
            if hh <= 0: why["v2_exit_before_entry"] = why.get("v2_exit_before_entry", 0) + 1; continue
            t = trade(sid, r["tm"], r["last_m"], w, hh)
        else: t = trade(sid, r["tm"], r["last_m"], w, h)
        if isinstance(t, str): why[t] = why.get(t, 0) + 1
        elif isinstance(t[0], str): why[t[0]] = why.get(t[0], 0) + 1; z.append((int(r["date"]), t[1], t[2]))
        else: rows.append((int(r["date"]), t[0], t[1], t[2]))
    x = pd.DataFrame(rows, columns=["date", "usd", "prem", "late_exit"]); x.attrs["why"] = why
    x.attrs["zero_bound"] = pd.concat([x[["date", "usd", "prem"]], pd.DataFrame(z, columns=["date", "usd", "prem"])], ignore_index=True)
    return x


def stats(x, n=4000, seed=51):
    o = {"not_traded": dict(x.attrs.get("why", {}))}
    if len(x) < 10: o["n"] = int(len(x)); return o
    days = np.unique(x["date"]); g = x.groupby("date"); u = g["usd"].sum().reindex(days).to_numpy(); p = g["prem"].sum().reindex(days).to_numpy()
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); b = 100.0 * u[i].sum(1) / p[i].sum(1); zb = x.attrs.get("zero_bound", x)
    o.update({"n": int(len(x)), "days": int(len(days)), "rop_pct": 100.0 * float(x["usd"].sum() / x["prem"].sum()), "lo95": float(np.percentile(b, 2.5)), "hi95": float(np.percentile(b, 97.5)),
              "usd_mean": float(x["usd"].mean()), "win_pct": 100.0 * float((x["usd"] > 0).mean()), "exits_on_late_book": int(x["late_exit"].sum()),
              "rop_pct_if_dropped_exits_were_0": 100.0 * float(zb["usd"].sum() / zb["prem"].sum())})        # re-review: a bound, reported only
    return o


build = M[(M["set"] == "push") & (M["date"] <= 20201222)]; check = M[(M["set"] == "push") & (M["date"] >= 20220101)]; v2 = M[M["set"] == "v2"]
out = {"signals_with_book": {"build": int(len(build)), "check": int(len(check)), "v2": int(len(v2))}, "build": {}, "check": {}, "v2": {}}
for w in WS:
    for h in HS:
        key = f"w{w}_h{h}"; out["build"][key] = stats(cell(build, w, h))
out["build"]["v2exit_w1"] = stats(cell(build, 1, v2exit=True))
best = max((k for k in out["build"] if k.startswith("w") and "rop_pct" in out["build"][k]), key=lambda k: out["build"][k]["rop_pct"]); out["chosen"] = best
w, h = int(best.split("_")[0][1:]), int(best.split("_")[1][1:])
C = cell(check, w, h); out["check"][best] = stats(C); out["check"]["by_year"] = {str(y): stats(g.copy()) for y, g in C.groupby(C["date"] // 10000)}
gap_share = {k: (v["not_traded"].get("exit_no_book_15min", 0) + v["not_traded"].get("exit_crossed", 0)) / max(v.get("n", 0) + v["not_traded"].get("exit_no_book_15min", 0) + v["not_traded"].get("exit_crossed", 0), 1)
             for k, v in out["build"].items() if k.startswith("w")}
zb_best = max((k for k in out["build"] if k.startswith("w") and "rop_pct_if_dropped_exits_were_0" in out["build"][k]), key=lambda k: out["build"][k]["rop_pct_if_dropped_exits_were_0"])
out["gap_flags"] = {"choice_same_with_dropped_exits_at_0": zb_best == best, "cells_with_exit_gap_share_over_1pct": [k for k, s in gap_share.items() if s > 0.01]}   # re-review
out["check"]["v2exit_w1"] = stats(cell(check, 1, v2exit=True)); out["v2"][best] = stats(cell(v2, w, h)); out["v2"]["v2exit_w1"] = stats(cell(v2, 1, v2exit=True))
c = out["check"][best]; yrs = out["check"]["by_year"]
out["PASS"] = bool(c.get("lo95", -1) > 0 and c.get("rop_pct", -1) > 0 and all(yrs.get(y, {}).get("rop_pct", -1) > 0 for y in ("2022", "2023")))
json.dump(out, open(os.path.join(HERE, "qpath", "mod1_result.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
