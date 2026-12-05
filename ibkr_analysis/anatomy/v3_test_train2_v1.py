#!/usr/bin/env python3
"""PREREG_2026-12-05_v3-full-scope_v1.md (Amendments 1-3): v3 as one system. Setups (real levels) -> inputs known at the decision (his combined reading, step A / B / V answers,
frozen-tree read, the option's last price before the decision, regime) -> a small tree refitted every month on all earlier setups (at least 12 months) predicts each
setup's net option result -> trade setups predicted > 0, the first 2 qualifying a day in time order, one at a time (next entry only after the previous option exit) -> pessimistic fills.
Modes: noise (outcomes permuted within each year), planted (+25% of premium when the 1-hour and week trends agree with the side), real (needs su_out/V3_RUN_ALLOWED and both rehearsals).
Controls: every eligible setup (no model, no daily limits); 1,000 placebo sets: each traded setup replaced by a random entry on the same day, same module, side and risk, inside 30 minutes,
run through the same plan (stop / target / 20-minute time stop / one re-entry) and option rules, with the same one-at-a-time and 2-a-day limits."""
import glob, hashlib, json, os, sys
import numpy as np, pandas as pd, lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.join(HERE, "su_out")
MODE = sys.argv[1] if len(sys.argv) > 1 else ""
if MODE not in ("noise", "planted", "real"): raise SystemExit("mode")
SEED = 20261210; NP = 1000
def h(f): return hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16]
FILES = ["v3_test_train2_v1.py", "v3_data_train2_v1.py", "v3_opt.py", "su_build_train2_v1.py", "lw_common.py", "vixd_train2_v1.py", "su_out/su_events.parquet", "su_out/v3_fills.parquet",
         "vixd_out/vixd_scores.parquet", "va_out/va_scores.parquet", "vb_out/vb_scores.parquet", "n6_out/n6_wf_scores_v1.parquet"]
SHA = {f: h(f) for f in FILES}; SHA["opt_cache"] = hashlib.sha256("".join(f"{os.path.basename(p)}{os.path.getsize(p)}" for p in sorted(glob.glob(os.path.join(OUT, "opt", "*.npz")))).encode()).hexdigest()[:16]
if MODE == "real":
    if not os.path.exists(os.path.join(OUT, "V3_RUN_ALLOWED")) or os.path.exists(os.path.join(OUT, "v3_real.json")) or os.path.exists(os.path.join(OUT, "v3_real.started")): raise SystemExit("one real run only")
    jn, jp = (json.load(open(os.path.join(OUT, f"v3_{k}.json"))) for k in ("noise", "planted"))
    if not (jn["sha"] == SHA and jp["sha"] == SHA and not jn["pass"] and jp["pass"]): raise SystemExit("rehearsals are from other code / data, or misbehaved")
    open(os.path.join(OUT, "v3_real.started"), "w").write("started")
import lw_common as LC
from v3_opt import day as oday, pick, last_print, run_legs
r = LC.data("SPY"); r = r[r["di"] >= 20220101]; px = LC.Px(r); days = px.days; kpos = {int(d): i for i, d in enumerate(days)}
def mat(c): return r.pivot_table(index="di", columns="m", values=c).reindex(index=days, columns=range(571, 961)).to_numpy(float)
O, H, L, C, V = mat("open"), px.HM, px.LM, px.CM, mat("volume"); spy_close = r[r["m"] == 960].set_index("di")["close"].to_dict()
E = pd.read_parquet(os.path.join(OUT, "su_events.parquet")); Fl = pd.read_parquet(os.path.join(OUT, "v3_fills.parquet"))
E = E[(E["fake"] == 0) & (E["di"] >= 20220110) & (E["di"] <= 20251119)].merge(Fl[Fl["fake"] == 0].drop(columns=["side", "module", "j"]), on=["di", "m", "fake"], how="left").sort_values(["di", "m"]).reset_index(drop=True)
E = E[E["atm_status"] == "ok"].reset_index(drop=True); s = E["side"].to_numpy(float)
X = pd.DataFrame({"tr_h1": E["tr_h1"] * s, "tr_w": E["tr_w"] * s, "rj_w": E["rj_w"] * s, "rj_h4": E["rj_h4"] * s, "ema_side": E["ema_side"] * s, "ema_rej": E["ema_rej"] * s,
                  "risk_u": E["risk"] / E["u"], "rawrisk_u": E["raw_risk"] / E["u"], "open_mod": (E["module"] == "open").astype(float), "tod": (E["m"] - 570) / 390.0,
                  "lvl": E["level"].map({"r5": 0, "or_h": 1, "or_l": 1, "pd_h": 2, "pd_l": 2, "pd_c": 3, "d2_h": 4, "d2_l": 4, "wk_h": 5, "wk_l": 5}).astype(float),
                  "prem_rel": E["atm_p_dec"] / E["S"] * 100, "vix": E["vix"], "vix_vix3m": E["vix_vix3m"], "rv_terc": E["rv_terc"], "above200": E["above200"]})
vol = []
for d, j in zip(E["di"], E["j"]):
    k = kpos[int(d)]; a = np.nansum(V[k, max(j - 4, 0):j + 1]); b = np.nanmedian([np.nansum(V[q, max(j - 4, 0):j + 1]) for q in range(max(k - 20, 0), k)]) if k >= 5 else np.nan; vol.append(np.log(a / b) if b and b > 0 and a > 0 else np.nan)
X["vol5"] = vol
VA = pd.read_parquet(os.path.join(HERE, "va_out", "va_scores.parquet")); VA = VA[VA["scale"] == "intra"]
for q, nm in (("break", "a_break"), ("touch", "a_hold")):
    t = VA[VA["q"] == q].groupby(["di", "m"])["score"].mean(); X[nm] = [t.get((int(d), int(m)), np.nan) for d, m in zip(E["di"], E["m"])]
VB = pd.read_parquet(os.path.join(HERE, "vb_out", "vb_scores.parquet")); VB = VB[VB["hold_kind"] == "60"].groupby(["di", "m"])["b_pred"].mean()
X["b_move"] = [VB.get((int(d), int(m) - int(m) % 5), VB.get((int(d), int(m) - int(m) % 5 - 5), np.nan)) for d, m in zip(E["di"], E["m"])]
N6 = pd.read_parquet(os.path.join(HERE, "n6_out", "n6_wf_scores_v1.parquet")).groupby(["di", "m"])[["n6_call", "n6_put"]].mean()
X["n6_own"] = [(N6["n6_call"] if sd > 0 else N6["n6_put"]).get((int(d), int(m) - int(m) % 5), np.nan) for d, m, sd in zip(E["di"], E["m"], E["side"])]
VD = pd.read_parquet(os.path.join(HERE, "vixd_out", "vixd_scores.parquet")).groupby("di")[["p_up5", "d_vix5"]].mean()
X["vix_up"] = (E["di"].map(VD["p_up5"]) - 0.5) * s; X["vix_dv"] = -E["di"].map(VD["d_vix5"]) * s
y = E["atm_ret_p_20"].to_numpy(float).copy(); rng = np.random.default_rng(SEED); E["yr"] = E["di"] // 10000
if MODE != "real":
    for _, ix in E.groupby("yr").groups.items(): ix = np.asarray(ix); y[ix] = y[ix][rng.permutation(len(ix))]                  # outcomes permuted within each year, without replacement
    if MODE == "planted": y = y + 0.25 * ((X["tr_h1"] > 0) & (X["tr_w"] > 0)).to_numpy()
yc = np.clip(y, -1, 3)                                                                           # training target clipped (Amendment 3); results use the unclipped values
E["ym"] = E["di"] // 100; dpos = E["di"].map(kpos).to_numpy(); first_ym = int(E["ym"].min())
def add_months(ym, n): yy, mm = divmod(ym, 100); t = yy * 12 + mm - 1 + n; return (t // 12) * 100 + t % 12 + 1
months = sorted(m for m in E["ym"].unique() if m >= add_months(first_ym, 12) and m >= 202301); pred = np.full(len(E), np.nan)
P = dict(objective="regression", max_depth=2, num_leaves=4, learning_rate=0.03, feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, deterministic=True, force_row_wise=True, num_threads=6, verbose=-1)
XA = X.to_numpy(float)
for ym in months:
    te = np.flatnonzero(E["ym"].to_numpy() == ym); tr = np.flatnonzero(dpos < dpos[te].min()); p = np.zeros(len(te))
    for sd in range(5): mdl = lgb.train(dict(P, min_data_in_leaf=max(20, int(0.05 * len(tr))), seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), lgb.Dataset(XA[tr], yc[tr]), num_boost_round=200); p += mdl.predict(XA[te]) / 5
    pred[te] = p
live = np.isfinite(pred)
def take(mask, end_col="atm_end_mi_20"):                                                         # first 2 qualifying a day, in time order; next entry only after the previous option exit
    out = []
    for d, g in E[mask].groupby("di"):
        free = -1; n = 0
        for i in g.index:
            if n >= 2: break
            if E.at[i, "j"] + 1 <= free: continue
            out.append(i); n += 1; free = E.at[i, end_col]
    return np.array(out, int)
T = take(live & (pred > 0))
def stats(idx, vals):
    idx = np.asarray(idx, int); v = vals[idx] if len(idx) else np.array([]); idx = idx[np.isfinite(v)]; v = v[np.isfinite(v)]; n = len(v)
    yrs = {int(yy): (int((E["yr"].to_numpy()[idx] == yy).sum()), float(v[E["yr"].to_numpy()[idx] == yy].mean()) if (E["yr"].to_numpy()[idx] == yy).any() else np.nan) for yy in (2023, 2024, 2025)}
    if n == 0: return dict(n=0, mean=np.nan, lb5=np.nan, by_year=yrs, best5_share=None)
    dd = E["di"].to_numpy()[idx]; ud, inv = np.unique(dd, return_inverse=True); S_ = np.bincount(inv, v, len(ud)); N_ = np.bincount(inv, minlength=len(ud)).astype(float)   # day clusters
    g = np.random.default_rng(SEED); W = g.multinomial(len(ud), np.full(len(ud), 1 / len(ud)), size=20000); lb = float(np.percentile((W @ S_) / np.maximum(W @ N_, 1), 5))
    return dict(n=int(n), mean=float(v.mean()), lb5=lb, by_year=yrs, best5_share=float(np.sort(v)[-5:].sum() / v.sum()) if v.sum() > 0 else None)
res = {"mode": MODE, "sha": SHA, "setups_with_fills": int(len(E)), "months_scored": int(len(months)), "v3": stats(T, y), "every_setup": stats(np.flatnonzero(live), y)}
# placebo
def sim(k, j0, side, stop, target, tmax=20):
    jm = min(j0 + tmax, 379)
    for j in range(j0 + 1, jm + 1):
        hh, ll = (H[k, j], L[k, j]) if side > 0 else (-L[k, j], -H[k, j])
        if not np.isfinite(hh): continue
        if ll <= side * stop: return j, "stop"
        if hh >= side * target: return j, "target"
    return jm, "time"
def plan_legs(k, j, side, rk, lv):
    S = C[k, j]; je, why = sim(k, j, side, S - side * rk, S + side * 1.5 * rk); legs = [(j + 1, je + 1)]
    if why == "stop":
        for jj in range(je + 1, min(je + 11, 379)):
            oo, hh, ll, cc = O[k, jj], H[k, jj], L[k, jj], C[k, jj]
            if np.isfinite(cc) and hh > ll and side * (cc - lv) > 0 and side * (cc - oo) >= 0.5 * (hh - ll):
                S2 = cc; tip2 = ll if side > 0 else hh; rk2 = float(np.clip(side * (S2 - (tip2 - side * 0.03)), 0.25, 1.5)); je2, _ = sim(k, jj, side, S2 - side * rk2, S2 + side * 1.5 * rk2); legs.append((jj + 1, je2 + 1)); break
    return S, legs
def placebo_trade(i, g):
    d = int(E.at[i, "di"]); k = kpos[d]; j0 = int(E.at[i, "j"]); sd = int(E.at[i, "side"]); rk = float(E.at[i, "risk"]); lv = float(E.at[i, "lv"])
    if E.at[i, "module"] == "open": grid = np.arange(1, 10)
    else: grid = np.arange(14, 300, 5); grid = grid[np.abs(grid - j0) <= 30]
    j = int(g.choice(grid)); S = C[k, j]; Z = oday(d)
    if not np.isfinite(S) or Z is None: return None
    pk = pick(Z, S, sd, j + 1)
    if pk is None: return None
    oi, _ = pk; pd_ = last_print(Z, oi, j + 1)
    if pd_ is None or pd_ < 0.60: return None
    S, legs = plan_legs(k, j, sd, rk, lv); out = run_legs(Z, oi, float(Z["strike"][oi]), sd, legs, spy_close.get(d, np.nan))
    return None if out["first"] is None else (j + 1, out["end"], out["pnl_p"] / out["first"][0])
g = np.random.default_rng(SEED); pm = []; byday = {}
for i in T: byday.setdefault(int(E.at[i, "di"]), []).append(i)
for _ in range(NP):
    vals = []
    for d, lst in byday.items():
        free = -1; n = 0
        for i in lst:
            t = placebo_trade(i, g)
            if t is None or t[0] <= free or n >= 2: continue
            vals.append(t[2]); free = t[1]; n += 1
    pm.append(float(np.mean(vals)) if vals else np.nan)
pm = np.array(pm); res["placebo"] = {"draws": NP, "mean": float(np.nanmean(pm)), "p95": float(np.nanpercentile(pm, 95))}
v3 = res["v3"]; yrs = [v3["by_year"][yy][1] for yy in (2023, 2024, 2025)]; allfin = all(np.isfinite(x) for x in yrs); npos = sum(x > 0 for x in yrs if np.isfinite(x))
res["checks"] = {"mean>=3%": bool(v3["mean"] >= 0.03), "lb5>0": bool(v3["lb5"] > 0), "years": bool(allfin and (npos == 3 or (npos == 2 and min(yrs) > -0.02))), "n>=150": v3["n"] >= 150,
                 "beats_every_setup_by_3": bool(v3["mean"] - res["every_setup"]["mean"] >= 0.03), "beats_placebo_p95_by_3": bool(v3["mean"] - res["placebo"]["p95"] >= 0.03)}
res["pass"] = bool(all(res["checks"].values()))
res["shown_optimistic"] = stats(T, E["atm_ret_o_20"].to_numpy(float)); T60 = take(live & (pred > 0), "atm_end_mi_60"); res["shown_time60"] = stats(T60, E["atm_ret_p_60"].to_numpy(float))
res["shown_itm"] = stats(T, E["itm_ret_p_20"].to_numpy(float)); res["shown_calls_puts"] = {str(sd): stats(T[E["side"].to_numpy()[T] == sd], y) for sd in (1, -1)}
for c in ("rv_terc", "above200", "module"): res["shown_by_" + c] = {str(v_): stats(T[(E[c].to_numpy()[T] == v_)], y)["mean"] for v_ in pd.unique(E[c].to_numpy()[T]) if pd.notna(v_)}
json.dump(res, open(os.path.join(OUT, f"v3_{MODE}.json"), "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
if MODE == "real": os.remove(os.path.join(OUT, "V3_RUN_ALLOWED"))
print("V3_TEST_END")
