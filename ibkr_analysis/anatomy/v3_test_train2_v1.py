#!/usr/bin/env python3
"""PREREG_2026-12-05_v3-full-scope_v1.md: v3 as one system. Setups (real levels) -> inputs (his combined reading, step A / B answers, frozen-tree read, option price, regime)
-> a small tree refitted every month on earlier setups predicts each setup's net option result -> trade predicted > 0, first 2 a day, one at a time -> pessimistic fills.
Modes: noise (outcomes moved between days of the same year), planted (+25% of premium when the 1-hour and week trends agree with the side), real (needs su_out/V3_RUN_ALLOWED and both rehearsals).
Controls: every setup taken (no model); 1,000 placebo sets (each traded setup replaced by a random entry on the same day, same module, side and risk, within 30 minutes, same plan and option rules)."""
import hashlib, json, os, sys
import numpy as np, pandas as pd, lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.join(HERE, "su_out"); OD = os.path.join(OUT, "opt")
MODE = sys.argv[1] if len(sys.argv) > 1 else ""; assert MODE in ("noise", "planted", "real"); SEED = 20261210; FEE = 0.015
SHA = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("v3_test_train2_v1.py", "v3_data_train2_v1.py", "v3_opt.py", "su_build_train2_v1.py", os.path.join("su_out", "su_events.parquet"), os.path.join("su_out", "v3_fills.parquet"), os.path.join("vixd_out", "vixd_scores.parquet"))}
if MODE == "real":
    assert os.path.exists(os.path.join(OUT, "V3_RUN_ALLOWED")) and not os.path.exists(os.path.join(OUT, "v3_real.json")), "one real run only"
    jn, jp = (json.load(open(os.path.join(OUT, f"v3_{k}.json"))) for k in ("noise", "planted")); assert jn["sha"] == SHA and jp["sha"] == SHA and not jn["pass"] and jp["pass"], "rehearsals"
    os.remove(os.path.join(OUT, "V3_RUN_ALLOWED"))
import lw_common as LC
r = LC.data("SPY"); r = r[r["di"] >= 20220101]; px = LC.Px(r); days = px.days; kpos = {int(d): i for i, d in enumerate(days)}
def mat(c): return r.pivot_table(index="di", columns="m", values=c).reindex(index=days, columns=range(571, 961)).to_numpy(float)
O, H, L, C, V = mat("open"), px.HM, px.LM, px.CM, mat("volume")
E = pd.read_parquet(os.path.join(OUT, "su_events.parquet")); Fl = pd.read_parquet(os.path.join(OUT, "v3_fills.parquet"))
E = E[(E["fake"] == 0) & (E["di"] >= 20220110) & (E["di"] <= 20251119)].merge(Fl[Fl["fake"] == 0].drop(columns=["side", "module"]), on=["di", "m", "fake"], how="left").sort_values(["di", "m"]).reset_index(drop=True)
E = E[E["atm_status"] == "ok"].reset_index(drop=True); s = E["side"].to_numpy(float)
# inputs: his reading signed toward the trade
X = pd.DataFrame({"tr_h1": E["tr_h1"] * s, "tr_w": E["tr_w"] * s, "rj_w": E["rj_w"] * s, "rj_h4": E["rj_h4"] * s, "ema_side": E["ema_side"] * s, "ema_rej": E["ema_rej"] * s,
                  "risk_u": E["risk"] / E["u"], "rawrisk_u": E["raw_risk"] / E["u"], "open_mod": (E["module"] == "open").astype(float), "tod": (E["m"] - 570) / 390.0,
                  "lvl": E["level"].map({"r5": 0, "or_h": 1, "or_l": 1, "pd_h": 2, "pd_l": 2, "pd_c": 3, "d2_h": 4, "d2_l": 4, "wk_h": 5, "wk_l": 5}).astype(float),
                  "prem_rel": E["atm_in_p"] / E["S"] * 100, "vix": E["vix"], "vix_vix3m": E["vix_vix3m"], "rv_terc": E["rv_terc"], "above200": E["above200"]})
vol = []
for d, m in zip(E["di"], E["m"]):                                                                # last 5 minutes' volume against the same clock time of the previous 20 sessions
    k = kpos[int(d)]; j = int(m) - 571; a = np.nansum(V[k, max(j - 4, 0):j + 1]); b = np.nanmedian([np.nansum(V[q, max(j - 4, 0):j + 1]) for q in range(max(k - 20, 0), k)]) if k >= 5 else np.nan; vol.append(np.log(a / b) if b and b > 0 and a > 0 else np.nan)
X["vol5"] = vol
VA = pd.read_parquet(os.path.join(HERE, "va_out", "va_scores.parquet")); VA = VA[VA["scale"] == "intra"]
for q, nm in (("break", "a_break"), ("touch", "a_hold")):
    t = VA[VA["q"] == q].groupby(["di", "m"])["score"].mean(); X[nm] = [t.get((int(d), int(m)), np.nan) for d, m in zip(E["di"], E["m"])]
VB = pd.read_parquet(os.path.join(HERE, "vb_out", "vb_scores.parquet")); VB = VB[VB["hold_kind"] == "60"].set_index(["di", "m"])["b_pred"]
X["b_move"] = [VB.get((int(d), int(m) - int(m) % 5), VB.get((int(d), int(m) - int(m) % 5 - 5), np.nan)) for d, m in zip(E["di"], E["m"])]
N6 = pd.read_parquet(os.path.join(HERE, "n6_out", "n6_wf_scores_v1.parquet")).set_index(["di", "m"])
X["n6_own"] = [(N6["n6_call"] if sd > 0 else N6["n6_put"]).get((int(d), int(m) - int(m) % 5), np.nan) for d, m, sd in zip(E["di"], E["m"], E["side"])]
VD = pd.read_parquet(os.path.join(HERE, "vixd_out", "vixd_scores.parquet")).set_index("di")                 # step V (Amendment 1), made at the previous close
X["vix_up"] = (E["di"].map(VD["p_up5"]) - 0.5) * s; X["vix_dv"] = -E["di"].map(VD["d_vix5"]) * s
y = E["atm_ret_p_20"].to_numpy(float).copy(); rng = np.random.default_rng(SEED); E["yr"] = E["di"] // 10000
if MODE != "real":
    for _, ix in E.groupby("yr").groups.items():
        ix = np.asarray(ix); dd = np.unique(E.loc[ix, "di"]); pm = rng.permutation(len(dd))
        while (pm == np.arange(len(dd))).any(): pm = rng.permutation(len(dd))
        pool = {d: list(y[ix][E.loc[ix, "di"].to_numpy() == d]) for d in dd}; mp = dict(zip(dd, dd[pm]))
        for i in ix: src = pool[mp[E.at[i, "di"]]]; y[i] = src[int(rng.integers(len(src)))]
    if MODE == "planted": y = y + 0.25 * ((X["tr_h1"] > 0) & (X["tr_w"] > 0)).to_numpy()          # Amendment 2: +0.06 could not clear the bar from a -14% base
yc = np.clip(y, -1, 3)
# monthly walk-forward
E["ym"] = E["di"] // 100; months = sorted(m for m in E["ym"].unique() if m >= 202301); pred = np.full(len(E), np.nan); dpos = E["di"].map(kpos).to_numpy()
P = dict(objective="regression", max_depth=2, num_leaves=4, learning_rate=0.03, feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, deterministic=True, force_row_wise=True, num_threads=6, verbose=-1)
for ym in months:
    te = np.flatnonzero(E["ym"].to_numpy() == ym); start = dpos[te].min(); tr = np.flatnonzero(dpos < start - 5)
    if len(tr) < 200: continue
    p = np.zeros(len(te))
    for sd in range(5): mdl = lgb.train(dict(P, min_data_in_leaf=max(20, int(0.05 * len(tr))), seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), lgb.Dataset(X.to_numpy(float)[tr], yc[tr]), num_boost_round=200); p += mdl.predict(X.to_numpy(float)[te]) / 5
    pred[te] = p
def take(mask):                                                                                  # first 2 a day, one at a time (next only after the previous exit minute)
    out = []; 
    for d, g in E[mask].groupby("di"):
        free = -1; n = 0
        for i in g.index:
            if n >= 2: break
            if E.at[i, "j"] <= free: continue
            out.append(i); n += 1; free = max(E.at[i, "exit_j_20"], E.at[i, "re_exit_j_20"] if pd.notna(E.at[i, "re_exit_j_20"]) else -1)
    return np.array(out, int)
live = np.isfinite(pred)
T = take(live & (pred > 0)); A = take(live)
def stats(idx, vals):
    v = vals[idx]; d = pd.Series(v).groupby(E["di"].to_numpy()[idx]).sum(); n = len(v)
    blk = (pd.Series(E["di"].to_numpy()[idx]).map(kpos) // 5).to_numpy(); ub, inv = np.unique(blk, return_inverse=True); S_ = np.bincount(inv, v, len(ub)); N_ = np.bincount(inv, minlength=len(ub)).astype(float)
    g = np.random.default_rng(SEED); W = g.multinomial(len(ub), np.full(len(ub), 1 / len(ub)), size=20000); lb = float(np.percentile((W @ S_) / np.maximum(W @ N_, 1), 5)) if n else np.nan
    return dict(n=int(n), mean=float(v.mean()) if n else np.nan, lb5=lb, by_year={int(yy): (int((E["yr"].to_numpy()[idx] == yy).sum()), float(v[E["yr"].to_numpy()[idx] == yy].mean()) if (E["yr"].to_numpy()[idx] == yy).any() else np.nan) for yy in (2023, 2024, 2025)}, best5_share=float(np.sort(v)[-5:].sum() / v.sum()) if n and v.sum() > 0 else None)
res = {"mode": MODE, "sha": SHA, "setups_with_fills": int(len(E)), "months_scored": int(live.sum() > 0 and len(set(E["ym"][live]))), "v3": stats(T, y), "every_setup": stats(A, y)}
# placebo: each traded setup replaced by a random entry (same day, module, side, risk, within 30 minutes), same plan and option rules
from v3_opt import pick, fill, day as oday
def sim(k, j0, side, stop, target, tmax=20):
    jm = min(j0 + tmax, 379)
    for j in range(j0 + 1, jm + 1):
        h, l = (H[k, j], L[k, j]) if side > 0 else (-L[k, j], -H[k, j])
        if not np.isfinite(h): continue
        if l <= side * stop: return j
        if h >= side * target: return j
    return jm
cache = {}
def placebo_ret(i, g):
    d = int(E.at[i, "di"]); k = kpos[d]; j0 = int(E.at[i, "j"]); sd = int(E.at[i, "side"]); rk = float(E.at[i, "risk"]); step = 1 if E.at[i, "module"] == "open" else 5
    lo, hi = (1, 8) if step == 1 else (max(14, j0 - 30), min(299, j0 + 30)); j = int(g.integers(lo, hi + 1)); j = j - (j - 14) % 5 if step == 5 else j
    key = (d, j, sd, round(rk, 2))
    if key in cache: return cache[key]
    S = C[k, j]; Z = oday(d)
    if not np.isfinite(S) or Z is None: cache[key] = np.nan; return np.nan
    oi = pick(Z, S, sd, j + 1); 
    if oi is None: cache[key] = np.nan; return np.nan
    fi = fill(Z, oi, j + 1, True)
    if fi is None or fi[0] < 0.60: cache[key] = np.nan; return np.nan
    je = sim(k, j, sd, S - sd * rk, S + sd * 1.5 * rk); fo = fill(Z, oi, je + 1, False, lag=5); v = ((fo[0] - fi[0] - FEE) if fo else -fi[0]) / fi[0]; cache[key] = v; return v
g = np.random.default_rng(SEED); NP = 1000 if MODE == "real" else 100; pm = []
for _ in range(NP):
    v = np.array([placebo_ret(i, g) for i in T]); pm.append(float(np.nanmean(v)) if np.isfinite(v).any() else np.nan)
pm = np.array(pm); res["placebo"] = {"draws": NP, "mean": float(np.nanmean(pm)), "p95": float(np.nanpercentile(pm, 95))}
v3 = res["v3"]; yrs = [v3["by_year"][yy][1] for yy in (2023, 2024, 2025)]; npos = sum(x > 0 for x in yrs if np.isfinite(x))
res["checks"] = {"mean>=3%": v3["mean"] >= 0.03, "lb5>0": v3["lb5"] > 0, "years": npos == 3 or (npos == 2 and min(x for x in yrs if np.isfinite(x)) > -0.02), "n>=150": v3["n"] >= 150,
                 "beats_every_setup_by_3": v3["mean"] - res["every_setup"]["mean"] >= 0.03, "beats_placebo_p95_by_3": v3["mean"] - res["placebo"]["p95"] >= 0.03}
res["pass"] = bool(all(res["checks"].values()))
if MODE == "real":
    for nm, col in (("optimistic", "atm_ret_o_20"), ("time60", "atm_ret_p_60"), ("itm", "itm_ret_p_20")): res["shown_" + nm] = stats(T, E[col].to_numpy(float))
    res["shown_calls_puts"] = {int(sd): stats(T[E["side"].to_numpy()[T] == sd], y) for sd in (1, -1)}
    for c in ("rv_terc", "above200", "module"): res["shown_by_" + c] = {str(v_): stats(T[(E[c].to_numpy()[T] == v_)], y)["mean"] for v_ in pd.unique(E[c].to_numpy()[T]) if pd.notna(v_)}
json.dump(res, open(os.path.join(OUT, f"v3_{MODE}.json"), "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float)); print("V3_TEST_END")
