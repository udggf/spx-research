#!/usr/bin/env python3
"""PREREG_2026-12-06_module-exits_v1.md: exit rules on the push signals from the quote-path table v2, real same-day bid / ask. Entry at w = 1 (fresh ask).
Decision exits are decided at a minute's close and sold at the NEXT minute's bid; fixed-time exits sell at that minute's bid. Choose on 2016-2020, read 2022-2023 once.
SPY bars END-labelled (m = 571 is the 09:31 bar). Writes qpath/mod2_result.json."""
import os, sys, json, glob
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
FEE, W = 1.40, 1
Q = pd.read_parquet(os.path.join(HERE, "qpath", "qpath_v2.parquet")); M = pd.read_csv(os.path.join(HERE, "qpath", "qpath_signals_v2.csv"))
HO.refuse(M["date"].to_numpy(), "mod2"); Q = Q[Q["off"] == 0].sort_values(["sid", "k"]); assert not Q.duplicated(["sid", "k"]).any()
M = M[M["K0"].notna()].set_index("sid"); assert set(M["last_m"].unique()) <= {960, 780}
ASK, BID, AGE = {}, {}, {}
for sid, g in Q.groupby("sid"):
    k = g["k"].to_numpy(); n = int(k.max()) + 1; a = np.full(n, np.nan); b = np.full(n, np.nan); ag = np.full(n, -1)
    a[k] = np.where(g["valid"] & (g["age"] == 0), g["ask"], np.nan)                                               # entry: fresh valid book
    b[k] = np.where(~g["has_book"], np.nan, np.where(g["crossed"], -1.0, np.nan_to_num(g["bid"].to_numpy(float), nan=0.0)))   # -1 crossed, NaN no book
    ag[k] = g["age"].to_numpy(); ASK[sid], BID[sid], AGE[sid] = a, b, ag
# SPY 1-minute closes and the 1-minute Bollinger band (20, 2) within each day, END-labelled; no 2021 file is opened
old = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(HERE, "v33_old", "old", "SPY", "*.parquet")))], ignore_index=True)
ts = pd.to_datetime(old["time_key"]); old["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); old["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
old = old[(old["di"] < 20181120) & (old["m"] >= 571) & (old["m"] <= 960)][["di", "m", "close"]]
mo = pd.concat([L.load_rth("SPY", cols=("close",), first=a_, last=b_) for a_, b_ in (("2018-11", "2020-12"), ("2022-01", "2023-12"))], ignore_index=True)
mo["di"] = L.date_int(mo["date"]); mo = mo[HO.keep(mo["di"].to_numpy()) & (mo["di"] >= 20181120)][["di", "m", "close"]]
SP = pd.concat([old, mo], ignore_index=True).drop_duplicates(["di", "m"]); HO.refuse(SP["di"].to_numpy(), "mod2 bars")
DAYS = np.array(sorted(SP["di"].unique())); DI = {int(d): i for i, d in enumerate(DAYS)}
CL = pd.DataFrame(SP.pivot(index="di", columns="m", values="close").reindex(index=DAYS, columns=range(571, 961)).to_numpy(float)).ffill(axis=1)
MID = CL.T.rolling(20, min_periods=20).mean().T.to_numpy(); SD = CL.T.rolling(20, min_periods=20).std(ddof=0).T.to_numpy(); CL = CL.to_numpy()
UP, DN = MID + 2 * SD, MID - 2 * SD
EX = {}
for path_, s_ in ((os.path.join(HERE, "ag_n1_dataset.npz"), "spy"), (os.path.join(HERE, "v33_old", "old_SPY.npz"), "all")):
    Z = np.load(path_); s = (Z["dec_sym"] == 0) if s_ == "spy" else np.ones(len(Z["dec_dt"]), bool)
    for dt_, tm_, e1, e5 in zip(Z["dec_dt"][s], Z["dec_tm"][s], Z["Y_exm"][s][:, 1], Z["Y_exm"][s][:, 5]): EX[(int(dt_), int(tm_))] = (int(e1), int(e5))


def sell(sid, kk, a):
    b = BID[sid][kk] if kk < len(BID[sid]) else np.nan
    if not np.isfinite(b): return ("exit_no_book_15min", 100.0 * (0.0 - a) - FEE, 100.0 * a)
    if b < 0: return ("exit_crossed", 100.0 * (0.0 - a) - FEE, 100.0 * a)
    return (100.0 * (b - a) - FEE, 100.0 * a)


def exit_minute(sid, r, rule, a, kcap, why):
    """The minute (k after the signal) whose bid is sold, using only data up to each decision minute. Skipped decision minutes (no or crossed book) are counted."""
    b = BID[sid]; side = 1 if r["right"] == "C" else -1; di = DI.get(int(r["date"]), -1); tm = int(r["tm"]); skipped = False
    kind, _, hz = rule.partition("-"); horizon = kcap if hz == "C" or rule == "C" else min(W + 60, kcap)
    if rule == "C": return kcap
    if rule == "F60": return min(W + 60, kcap)
    if rule == "V2":
        e = EX.get((int(r["date"]), tm)); return None if e is None else min((e[0] if side > 0 else e[1]) - tm, kcap)
    peak, armed = -np.inf, False
    for k in range(W + 1, horizon):                                                     # decisions at the close of minute k, sale at k + 1
        bk = b[k] if k < len(b) else np.nan
        if not (np.isfinite(bk) and bk >= 0):                                           # review 2: a decision minute with no usable book is counted
            if not skipped: why["trades_with_a_skipped_decision_minute"] = why.get("trades_with_a_skipped_decision_minute", 0) + 1; skipped = True
            continue
        if kind in ("S10", "S20") and k == W + int(kind[1:]):
            if bk < a: return k + 1
        if kind == "T":
            peak = max(peak, bk); armed = armed or bk >= 1.5 * a
            if armed and bk < a + 0.5 * (peak - a): return k + 1
        if kind == "B" and bk > a and di >= 0:
            m = tm + k; j = m - 571
            if 0 <= j < 390 and np.isfinite(UP[di, j]) and ((side > 0 and CL[di, j] >= UP[di, j]) or (side < 0 and CL[di, j] <= DN[di, j])): return k + 1
    return horizon


def cell(sub, rule):
    rows, why, z = [], {}, []
    for sid, r in sub.iterrows():
        kcap = int(r["last_m"]) - 1 - int(r["tm"])
        if sid not in ASK or W >= kcap: why["no_time"] = why.get("no_time", 0) + 1; continue
        a = ASK[sid][W] if W < len(ASK[sid]) else np.nan
        if not (np.isfinite(a) and a > 0): why["no_fresh_entry_book"] = why.get("no_fresh_entry_book", 0) + 1; continue
        kk = exit_minute(sid, r, rule, a, kcap, why)
        if kk is None: why["no_v2_exit"] = why.get("no_v2_exit", 0) + 1; continue
        if kk <= W: why["exit_before_entry"] = why.get("exit_before_entry", 0) + 1; continue
        ke = min(kk, kcap); t = sell(sid, ke, a)
        if isinstance(t[0], str): why[t[0]] = why.get(t[0], 0) + 1; z.append((int(r["date"]), t[1], t[2], sid))
        else: rows.append((int(r["date"]), t[0], t[1], int(ke - W), sid, int(AGE[sid][ke] > 3)))
    x = pd.DataFrame(rows, columns=["date", "usd", "prem", "hold", "sid", "late_exit"]); x.attrs["why"] = why
    x.attrs["zero_bound"] = pd.concat([x[["date", "usd", "prem", "sid"]], pd.DataFrame(z, columns=["date", "usd", "prem", "sid"])], ignore_index=True); return x


def stats(x, n=4000, seed=61):
    o = {"not_traded": dict(x.attrs.get("why", {}))}
    if len(x) < 10: o["n"] = int(len(x)); return o
    days = np.unique(x["date"]); g = x.groupby("date"); u = g["usd"].sum().reindex(days).to_numpy(); p = g["prem"].sum().reindex(days).to_numpy()
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); bb = 100.0 * u[i].sum(1) / p[i].sum(1); zb = x.attrs.get("zero_bound", x)
    o.update({"n": int(len(x)), "days": int(len(days)), "rop_pct": 100.0 * float(x["usd"].sum() / x["prem"].sum()), "lo95": float(np.percentile(bb, 2.5)), "hi95": float(np.percentile(bb, 97.5)),
              "usd_mean": float(x["usd"].mean()), "win_pct": 100.0 * float((x["usd"] > 0).mean()), "median_hold": float(x["hold"].median()),
              "exits_on_late_book": int(x["late_exit"].sum()), "rop_pct_if_dropped_exits_were_0": 100.0 * float(zb["usd"].sum() / zb["prem"].sum())})
    nd = sum(v for k_, v in o["not_traded"].items() if k_ in ("exit_no_book_15min", "exit_crossed")); o["exit_gap_share"] = nd / max(o["n"] + nd, 1)
    return o


def by_year(x):
    """Review 3: per-year figures with that year's own rows (attrs are not carried across)."""
    res = {}
    for y, g in x.groupby(x["date"] // 10000):
        g = g.copy(); g.attrs = {"zero_bound": x.attrs["zero_bound"][x.attrs["zero_bound"]["date"] // 10000 == y]}; res[str(y)] = stats(g)
    return res


def paired_vs_v2(a, b, n=4000, seed=62):
    """Review 1: the chosen rule against v2's own exit on the signals traded under BOTH; return on premium of each and the day-clustered bound of the difference."""
    s = set(a["sid"]) & set(b["sid"]); A_, B_ = a[a["sid"].isin(s)], b[b["sid"].isin(s)]
    if len(s) < 10: return {"shared": len(s)}
    days = np.unique(A_["date"]); ga, gb = A_.groupby("date"), B_.groupby("date")
    ua, pa, ub, pb = (ga["usd"].sum().reindex(days).to_numpy(), ga["prem"].sum().reindex(days).to_numpy(), gb["usd"].sum().reindex(days).to_numpy(), gb["prem"].sum().reindex(days).to_numpy())
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); d = 100.0 * (ua[i].sum(1) / pa[i].sum(1) - ub[i].sum(1) / pb[i].sum(1))
    return {"n_rule": int(len(a)), "n_v2": int(len(b)), "shared": len(s), "rule_rop_pct": 100.0 * float(A_["usd"].sum() / A_["prem"].sum()),
            "v2_rop_pct": 100.0 * float(B_["usd"].sum() / B_["prem"].sum()), "diff_lo95": float(np.percentile(d, 2.5)), "diff_hi95": float(np.percentile(d, 97.5))}


RULES = ["C", "S10-60", "S10-C", "S20-60", "S20-C", "T-60", "T-C", "B-60", "B-C"]; REFS = ["V2", "F60"]
build = M[(M["set"] == "push") & (M["date"] <= 20201222)]; check = M[(M["set"] == "push") & (M["date"] >= 20220101)]; v2 = M[M["set"] == "v2"]
out = {"signals": {"build": int(len(build)), "check": int(len(check)), "v2": int(len(v2))}, "build": {}, "check": {}, "v2": {}}
for rl in RULES + REFS: out["build"][rl] = stats(cell(build, rl))
best = max((k for k in RULES if "rop_pct" in out["build"][k]), key=lambda k: out["build"][k]["rop_pct"]); out["chosen"] = best
zbest = max((k for k in RULES if "rop_pct" in out["build"][k]), key=lambda k: out["build"][k]["rop_pct_if_dropped_exits_were_0"])
C = cell(check, best); out["check"][best] = stats(C); out["check"]["by_year"] = by_year(C)
CV = cell(check, "V2"); out["check"]["V2"] = stats(CV); out["check"]["F60"] = stats(cell(check, "F60")); out["check"]["vs_v2_same_signals"] = paired_vs_v2(C, CV)
for rl in [best] + REFS: out["v2"][rl] = stats(cell(v2, rl))
c = out["check"][best]; yrs = out["check"]["by_year"]; pv = out["check"]["vs_v2_same_signals"]
out["choice_same_with_dropped_exits_at_0"] = zbest == best; out["cells_with_exit_gap_share_over_1pct"] = [k for k in RULES if out["build"][k].get("exit_gap_share", 0) > 0.01]
out["PASS"] = bool(c.get("lo95", -1) > 0 and c.get("rop_pct", -1) > 0 and all(yrs.get(y, {}).get("rop_pct", -1) > 0 for y in ("2022", "2023"))
                   and pv.get("rule_rop_pct", -1) > pv.get("v2_rop_pct", 1e9))                       # review 1: above v2's exit on the SAME signals
json.dump(out, open(os.path.join(HERE, "qpath", "mod2_result.json"), "w"), indent=1, default=float); print(json.dumps({k: out[k] for k in ("chosen", "PASS")}, default=float))
