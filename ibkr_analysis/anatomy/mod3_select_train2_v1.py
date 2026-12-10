#!/usr/bin/env python3
"""PREREG_2026-12-06_module-signal-selection_v1.md: selection of push signals by time of day (S1), push size vs the previous 60 signals in the same era (S2) and the
previous session's VIX close (S3); entry w = 1 (fresh ask), exit at v2's own exit minute; quote rules of modules 1-2. Choose on 2016-2020, read 2022-2023 once.
Table / quote / statistics code copied from mod2_exits_train2_v1.py (reviewed). Writes qpath/mod3_result.json."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
FEE, W = 1.40, 1
Q = pd.read_parquet(os.path.join(HERE, "qpath", "qpath_v2.parquet")); M = pd.read_csv(os.path.join(HERE, "qpath", "qpath_signals_v2.csv"))
HO.refuse(M["date"].to_numpy(), "mod3"); Q = Q[Q["off"] == 0].sort_values(["sid", "k"]); assert not Q.duplicated(["sid", "k"]).any()
M = M[M["set"] == "push"].copy(); assert not M.duplicated(["date", "tm"]).any()                                    # review 1: selectors on ALL push signals first
ASK, BID, AGE = {}, {}, {}
for sid, g in Q.groupby("sid"):
    k = g["k"].to_numpy(); n = int(k.max()) + 1; a = np.full(n, np.nan); b = np.full(n, np.nan); ag = np.full(n, -1)
    a[k] = np.where(g["valid"] & (g["age"] == 0), g["ask"], np.nan)
    b[k] = np.where(~g["has_book"], np.nan, np.where(g["crossed"], -1.0, np.nan_to_num(g["bid"].to_numpy(float), nan=0.0)))
    ag[k] = g["age"].to_numpy(); ASK[sid], BID[sid], AGE[sid] = a, b, ag
EX = {}
for path_, s_ in ((os.path.join(HERE, "ag_n1_dataset.npz"), "spy"), (os.path.join(HERE, "v33_old", "old_SPY.npz"), "all")):
    Z = np.load(path_); s = (Z["dec_sym"] == 0) if s_ == "spy" else np.ones(len(Z["dec_dt"]), bool)
    for dt_, tm_, e1, e5 in zip(Z["dec_dt"][s], Z["dec_tm"][s], Z["Y_exm"][s][:, 1], Z["Y_exm"][s][:, 5]): EX[(int(dt_), int(tm_))] = (int(e1), int(e5))
# selectors, all known at the signal
V = os.path.join(HERE, "v33_out"); SU = pd.concat([pd.read_csv(os.path.join(V, f))[["date", "tm", "su"]] for f in ("v33c5_trades.csv", "v33p2_trades.csv", "v33s0_baseline_trades.csv")], ignore_index=True)
assert not SU.drop_duplicates(["date", "tm", "su"]).duplicated(["date", "tm"]).any(), "two scores for one signal"   # review 4
SU = SU.drop_duplicates(["date", "tm"]); M = M.merge(SU, on=["date", "tm"], how="left", validate="m:1"); assert M["su"].notna().all()
M["era"] = np.where(M["date"] <= 20181119, "2016-18", np.where(M["date"] <= 20201222, "2019-20", "2022-23")); M = M.sort_values(["date", "tm"]).reset_index(drop=True)
M["su_ref"] = np.nan
for e, g in M.groupby("era"):
    v = g["su"].to_numpy(); M.loc[g.index, "su_ref"] = [np.median(v[max(0, i - 60):i]) if i >= 30 else np.nan for i in range(len(v))]     # previous 60 signals, same era
VX = pd.read_csv(os.path.join(os.path.expanduser("~/mm"), "oos", "VIX_History_ext.csv")); VX["di"] = pd.to_datetime(VX["DATE"], format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(np.int64)
VX = VX.sort_values("di").set_index("di")["CLOSE"]; assert VX.index.is_unique                                                              # review 2
vp = []
for d in M["date"]:
    prev = VX[VX.index < d]; pd_ = pd.Timestamp(str(prev.index[-1])); assert (pd.Timestamp(str(d)) - pd_).days <= 5 and np.isfinite(prev.iloc[-1]), f"VIX gap before {d}"
    vp.append(float(prev.iloc[-1]))
M["vix_prev"] = vp                                                                                                                         # the previous session's close
M = M[M["K0"].notna()].reset_index(drop=True); assert set(M["last_m"].unique()) <= {960, 780}                                              # review 1: trade only signals with a strike
SEL = {"S1_before_1300": M["tm"] <= 780, "S1_after_1300": M["tm"] > 780, "S2_bigger_push": M["su_ref"].notna() & (M["su"] >= M["su_ref"]),
       "S2_smaller_push": M["su_ref"].notna() & (M["su"] < M["su_ref"]), "S3_vix_20_up": M["vix_prev"] >= 20, "S3_vix_under_20": M["vix_prev"] < 20}
M = M.set_index("sid")


def sell(sid, kk, a):
    b = BID[sid][kk] if kk < len(BID[sid]) else np.nan
    if not np.isfinite(b): return ("exit_no_book_15min", 100.0 * (0.0 - a) - FEE, 100.0 * a)
    if b < 0: return ("exit_crossed", 100.0 * (0.0 - a) - FEE, 100.0 * a)
    return (100.0 * (b - a) - FEE, 100.0 * a)


def cell(sub):
    rows, why, z = [], {}, []
    for sid, r in sub.iterrows():
        kcap = int(r["last_m"]) - 1 - int(r["tm"])
        if sid not in ASK or W >= kcap: why["no_time"] = why.get("no_time", 0) + 1; continue
        a = ASK[sid][W] if W < len(ASK[sid]) else np.nan
        if not (np.isfinite(a) and a > 0): why["no_fresh_entry_book"] = why.get("no_fresh_entry_book", 0) + 1; continue
        e = EX.get((int(r["date"]), int(r["tm"])))
        if e is None: why["no_v2_exit"] = why.get("no_v2_exit", 0) + 1; continue
        kk = min((e[0] if r["right"] == "C" else e[1]) - int(r["tm"]), kcap)
        if kk <= W: why["exit_before_entry"] = why.get("exit_before_entry", 0) + 1; continue
        t = sell(sid, kk, a)
        if isinstance(t[0], str): why[t[0]] = why.get(t[0], 0) + 1; z.append((int(r["date"]), t[1], t[2], sid))
        else: rows.append((int(r["date"]), t[0], t[1], int(kk - W), sid, int(AGE[sid][kk] > 3)))
    x = pd.DataFrame(rows, columns=["date", "usd", "prem", "hold", "sid", "late_exit"]); x.attrs["why"] = why
    x.attrs["zero_bound"] = pd.concat([x[["date", "usd", "prem", "sid"]], pd.DataFrame(z, columns=["date", "usd", "prem", "sid"])], ignore_index=True); return x


def stats(x, n=4000, seed=71):
    o = {"not_traded": dict(x.attrs.get("why", {}))}
    if len(x) < 10: o["n"] = int(len(x)); return o
    days = np.unique(x["date"]); g = x.groupby("date"); u = g["usd"].sum().reindex(days).to_numpy(); p = g["prem"].sum().reindex(days).to_numpy()
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); bb = 100.0 * u[i].sum(1) / p[i].sum(1); zb = x.attrs.get("zero_bound", x)
    o.update({"n": int(len(x)), "days": int(len(days)), "rop_pct": 100.0 * float(x["usd"].sum() / x["prem"].sum()), "lo95": float(np.percentile(bb, 2.5)), "hi95": float(np.percentile(bb, 97.5)),
              "usd_mean": float(x["usd"].mean()), "win_pct": 100.0 * float((x["usd"] > 0).mean()), "median_hold": float(x["hold"].median()),
              "exits_on_late_book": int(x["late_exit"].sum()), "rop_pct_if_dropped_exits_were_0": 100.0 * float(zb["usd"].sum() / zb["prem"].sum())})
    return o


def by_year(x):
    res = {}
    for y, g in x.groupby(x["date"] // 10000):
        g = g.copy(); g.attrs = {"zero_bound": x.attrs["zero_bound"][x.attrs["zero_bound"]["date"] // 10000 == y]}; res[str(y)] = stats(g)
    return res


build_m = M["date"] <= 20201222; check_m = M["date"] >= 20220101
out = {"signals": {"build": int(build_m.sum()), "check": int(check_m.sum())}, "build": {"ALL": stats(cell(M[build_m]))}, "check": {}}
for nm, s in SEL.items(): out["build"][nm] = stats(cell(M[build_m & s.to_numpy()]))
ok = [k for k in SEL if out["build"][k].get("n", 0) >= 100 and "rop_pct" in out["build"][k]]
if not ok:                                                                                                                                 # review 3
    out.update(chosen=None, PASS=False); json.dump(out, open(os.path.join(HERE, "qpath", "mod3_result.json"), "w"), indent=1, default=float); print("no subset with 100 trades: FAIL"); sys.exit(0)
best = max(ok, key=lambda k: out["build"][k]["rop_pct"]); out["chosen"] = best
out["choice_same_with_dropped_exits_at_0"] = best == max(ok, key=lambda k: out["build"][k]["rop_pct_if_dropped_exits_were_0"])
C = cell(M[check_m & SEL[best].to_numpy()]); A_ = cell(M[check_m]); out["check"][best] = stats(C); out["check"]["by_year"] = by_year(C); out["check"]["ALL"] = stats(A_)
for nm, s in SEL.items():
    if nm != best: out["check"]["other_" + nm] = stats(cell(M[check_m & s.to_numpy()]))       # reported only, after the choice
c = out["check"][best]; yrs = out["check"]["by_year"]
out["PASS"] = bool(c.get("lo95", -1) > 0 and c.get("rop_pct", -1) > 0 and all(yrs.get(y, {}).get("rop_pct", -1) > 0 for y in ("2022", "2023"))
                   and c.get("rop_pct", -1) > out["check"]["ALL"].get("rop_pct", 1e9))
json.dump(out, open(os.path.join(HERE, "qpath", "mod3_result.json"), "w"), indent=1, default=float); print(json.dumps({k: out[k] for k in ("chosen", "PASS")}, default=float))
