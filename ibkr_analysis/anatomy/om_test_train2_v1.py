#!/usr/bin/env python3
"""PREREG_2026-12-05_option-money-tree_v1.md: one tree scores ten option plans every minute, walk-forward 2022-23 -> 2024 and 2022-24 -> 2025.
Modes: noise   - results exchanged between days of the same year (must not pass)
       planted - the same, plus 0.25 of the premium when RSI(6) is in its top fifth for the option's side (must be found)
       real    - real results; needs om_out/OM_RUN_ALLOWED and both rehearsals from this code and data; one run only
Writes om_out/om_<mode>.json."""
import hashlib, json, os, sys
import numpy as np, pandas as pd, lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "om_out"); MODE = sys.argv[1]; assert MODE in ("noise", "planted", "real"); SEED = 20261207; AP = os.environ.get("OM_AP") == "1"; DF, TAG, LOW = ("om_v3.parquet", "omap", 1) if AP else ("om_v2.parquet", "om", 5)                # OM_AP=1: the air-pocket version
SHA = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("om_test_train2_v1.py", "om_build_train2_v1.py", "om_add_train2_v1.py", os.path.join("om_out", DF), "lw_common.py", "holdout_2021.py", "om_ap_train2_v1.py")}
if MODE == "real":
    assert os.path.exists(os.path.join(OUT, TAG.upper() + "_RUN_ALLOWED")) and not os.path.exists(os.path.join(OUT, f"{TAG}_real.json")), "one real run only"
    for k in ("noise", "planted"): assert json.load(open(os.path.join(OUT, f"{TAG}_{k}.json")))["sha"] == SHA, f"rehearsal {k} is from other code or data"
    assert not json.load(open(os.path.join(OUT, f"{TAG}_noise.json")))["pass"] and json.load(open(os.path.join(OUT, f"{TAG}_planted.json")))["pass"], "a rehearsal misbehaved"
BASE = json.load(open(os.path.join(OUT, "om_real.json")))["mean"] if AP and MODE == "real" else None
R = pd.read_parquet(os.path.join(OUT, DF)); assert R["di"].min() >= 20220110 and R["di"].max() <= 20251119; HD = (20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703); print("days ending before 14:50 that are not calendar half-days:", sorted(set(R.loc[R.groupby("di")["m"].transform("max") < 890, "di"]) - set(HD))); HALF = int(R["di"].isin(HD).groupby(R["di"]).first().sum()); R = R[~R["di"].isin(HD)]        # half-days (known from the calendar) are not traded
PLANS = [(s, h) for s in "CP" for h in (5, 15, 60, 240, "eod")]; DAYS = np.sort(R["di"].unique()); D, M = len(DAYS), 311; YR = DAYS // 10000
di, mi = np.searchsorted(DAYS, R["di"].to_numpy()), R["m"].to_numpy() - 590; MIN = np.arange(590, 901)


SG = ("mom5", "rsi6", "new0", "wick", "wick1", "body", "body0", "pl_d", "tr_d", "rj_1", "rj_5", "pl_h1", "tr_h1", "rj_h1", "pl_h4", "tr_h4", "rj_h4", "pl_w", "tr_w", "rj_w", "ema20", "ema_run", "ema_rib", "ema_rej", "ema_h1", "vwap")                # signed inputs: they flip for a put


def grid(v): a = np.full((D, M), np.nan, np.float32); a[di, mi] = v; return a


G = {c: grid(R[c].to_numpy(float)) for c in ("ivp", "cheap", "tleft", "rng", "vol5", "vol_day", *SG, "n6_call", "n6_put", "prem_c", "prem_p", "pin_c", "pin_p", "strike") + (("thin_up", "thin_dn") if AP else ())}
Y = np.stack([grid(R[f"r_{s}{h}"].to_numpy(float)) for s, h in PLANS], 2)                           # net result at 3 cents
EXIT = np.stack([np.where(MIN <= 925, 955, 9999) if h == "eod" else np.where(MIN + h <= 954, MIN + h + 1, 9999) for s, h in PLANS], 1)      # end of the exit minute (the entry is made in the minute after the decision); 9999 = plan not offered
PR = np.stack([G["prem_c"] if s == "C" else G["prem_p"] for s, h in PLANS], 2); PIN = np.stack([G["pin_c"] if s == "C" else G["pin_p"] for s, h in PLANS], 2)
px = LC.Px(LC.data("SPY")); CM = px.CM[[px.row[d] for d in DAYS]]; filled = 0                         # an exit without an option trade is booked at what the option is worth if exercised, never dropped
for k, (s, h) in enumerate(PLANS):
    ep = PIN[:, :, k]; ex = EXIT[:, k]; off = ex < 9999; S = np.full((D, M), np.nan); S[:, off] = CM[:, ex[off] - 571]
    iv = np.maximum((S - G["strike"]) if s == "C" else (G["strike"] - S), 0); w = off[None, :] & (ep > 0) & ~np.isfinite(Y[:, :, k]) & np.isfinite(iv); Y[:, :, k] = np.where(w, (iv - ep - 0.03) / np.where(ep > 0, ep, 1), Y[:, :, k]); filled += int(w.sum())
    Y[:, ~off, k] = np.nan
NAMES = ["ivp", "cheap", "tleft", "rng", "vol5", "vol_day", *SG, "n6_own", "hold"] + (["thin_ahead", "thin_behind"] if AP else [])


def feats(k, d=slice(None)):                                                                      # (days, minutes, inputs) for plan k; signed inputs flip for a put
    s, h = PLANS[k]; z = 1 if s == "C" else -1; hold = np.broadcast_to(np.where(EXIT[:, k] < 9999, EXIT[:, k] - MIN - 1, np.nan).astype(np.float32), G["ivp"][d].shape)
    n = "n6_call" if s == "C" else "n6_put"
    return np.stack([G[c][d] for c in ("ivp", "cheap", "tleft", "rng", "vol5", "vol_day")] + [z * G[c][d] for c in SG] + [G[n][d], hold] + (([G["thin_up"][d], G["thin_dn"][d]] if s == "C" else [G["thin_dn"][d], G["thin_up"][d]]) if AP else []), 2)


def shuffled(Y, rng):                                                                             # whole days' results exchanged inside each year
    p = np.arange(D)
    for y in np.unique(YR): ix = np.where(YR == y)[0]; p[ix] = ix[rng.permutation(len(ix))]
    return Y[p]


PAR = dict(objective="regression", max_depth=3, num_leaves=8, min_data_in_leaf=3000, learning_rate=0.03, feature_fraction=0.7, bagging_fraction=0.7, bagging_freq=1, deterministic=True, force_row_wise=True, num_threads=6, verbose=-1)
OFF = EXIT < 9999; TM = (MIN % 5 == 0)


def scores(Y, years, seeds, cols=None):                                                           # {test year: (days x minutes x plans) predictions, with the 60 sessions before it}
    cols = cols or list(range(len(NAMES))); res = {}
    for ty in years:
        te = np.where(YR == ty)[0]; tr = np.where(YR < ty)[0][:-5]; X, T = [], []
        for k in range(10):
            f = feats(k, tr)[:, TM][:, :, cols].reshape(-1, len(cols)); t = np.clip(Y[tr][:, TM, k].reshape(-1), -1, 1); ok = np.isfinite(t) & np.isfinite(f[:, 0]); X.append(f[ok]); T.append(t[ok])
        X, T = np.concatenate(X), np.concatenate(T); ds = lgb.Dataset(X, T, free_raw_data=False); sd_ = np.arange(te[0] - 60, te[-1] + 1); P = np.zeros((len(seeds), len(sd_), M, 10), np.float32)
        for j, sd in enumerate(seeds):
            m = lgb.train(dict(PAR, seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), ds, num_boost_round=600)
            for k in range(10):
                f = feats(k, sd_)[:, :, cols]; p = m.predict(f.reshape(-1, len(cols))).reshape(len(sd_), M); bad = ~np.isfinite(f[:, :, 0]) | ~OFF[None, :, k] | ~(PR[sd_][:, :, k] >= 0.05); P[j, :, :, k] = np.where(bad, -9, p)
        res[ty] = (sd_, P)
    return res


def trade(res, Y, pick, how="top"):                                                               # how: 'top' = the model's plan; returns day, year, result, premium, plan, minute
    rows = []; miss = 0
    for ty, (sd_, P) in res.items():
        p = pick(P); B = p.max(2); A = p.argmax(2)
        for r in range(60, len(sd_)):
            h = B[r - 60:r]; h = h[h > -9]; cut = np.quantile(h, 0.95); d = sd_[r]; free = 0
            for j in np.where(B[r] > cut)[0]:
                if MIN[j] < free: continue
                k = int(A[r, j]); y = Y[d, j, k]
                if not np.isfinite(y): miss += 1; continue                                       # no option trade in the entry minute: no fill
                rows.append((DAYS[d], ty, y, PIN[d, j, k], k, MIN[j], float(np.nanmean(Y[d, j])))); free = EXIT[j, k]
    return pd.DataFrame(rows, columns=["di", "yr", "y", "prem", "k", "m", "any_plan"]), miss


def low5(t, NB=20000):
    g = t.groupby("di")["y"].agg(["sum", "count"]); r = np.random.default_rng(SEED); s, n = g["sum"].to_numpy(), g["count"].to_numpy(); o = [(s[i].sum(1) / n[i].sum(1)) for i in (r.integers(0, len(g), (2000, len(g))) for _ in range(NB // 2000))]
    return float(np.percentile(np.concatenate(o), LOW))


def summary(t): return dict(n=int(len(t)), mean=float(t["y"].mean()) if len(t) else float("nan"), median=float(t["y"].median()) if len(t) else float("nan"), by_year={int(k): (int(len(g)), float(g["y"].mean())) for k, g in t.groupby("yr")}, plans={f"{PLANS[k][0]}{PLANS[k][1]}": int(v) for k, v in t["k"].value_counts().items()}, any_plan=float(t["any_plan"].mean()) if len(t) else float("nan"), at_5c=float((t["y"] - 0.02 / t["prem"]).mean()) if len(t) else float("nan"))


rng = np.random.default_rng(SEED); Yr = Y
if MODE != "real": Yr = shuffled(Y, rng)
if MODE == "planted":
    for k in range(10): f = G["rsi6"] * (1 if PLANS[k][0] == "C" else -1); Yr[:, :, k] = Yr[:, :, k] + 0.25 * (f > np.nanquantile(f, 0.8))
res = scores(Yr, (2024, 2025), range(5)); t, miss = trade(res, Yr, lambda P: P.mean(0)); o = {"mode": MODE, "sha": SHA, "filled_exits": filled, "half_days_dropped": HALF, "no_fill": miss, **summary(t)}
o["low5"] = low5(t) if len(t) else None; o["seed_means"] = [float(trade(res, Yr, lambda P, j=j: P[j])[0]["y"].mean()) for j in range(5)]; o["seed_median"] = float(np.median(o["seed_means"]))
yrs = o["by_year"]; o["checks"] = {**({"better than without": o["mean"] > BASE} if AP and MODE == "real" else {}), "mean>=3%": o["mean"] >= 0.03, "low5>0": bool(o["low5"] is not None and o["low5"] > 0), "both_years>0": len(yrs) == 2 and all(v[1] > 0 for v in yrs.values()), "n>=200": o["n"] >= 200, "5c>0": o["at_5c"] > 0, "seed_median>=3%": o["seed_median"] >= 0.03}
if MODE == "real": os.remove(os.path.join(OUT, TAG.upper() + "_RUN_ALLOWED"))
print(json.dumps(o, indent=1), flush=True); json.dump(o, open(os.path.join(OUT, f"{TAG}_{MODE}.json"), "w"), indent=1)                # saved at once
if True:
    nc = [i for i, n in enumerate(NAMES) if not n.startswith("n6")]; o["without_n6"] = summary(trade(scores(Yr, (2024, 2025), range(5), nc), Yr, lambda P: P.mean(0))[0])
if all(o["checks"].values()):                                                                     # the 200 shuffled refits: only needed when everything else passed; single-seed, compared with the median single seed
    pm = []
    for i in range(200 if MODE == "real" else 10): ys = shuffled(Yr, rng); pm.append(float(trade(scores(ys, (2024, 2025), [0]), ys, lambda P: P[0])[0]["y"].mean()))
    o["perm"] = {"n": len(pm), "p": float((1 + sum(x >= min(o["mean"], o["seed_median"]) for x in pm)) / (len(pm) + 1)), "top": float(max(pm))}; o["checks"]["perm<=5%"] = bool(o["perm"]["p"] <= 0.05 or MODE != "real")
o["pass"] = bool(all(o["checks"].values()) and "perm" in o); json.dump(o, open(os.path.join(OUT, f"{TAG}_{MODE}.json"), "w"), indent=1); print(json.dumps({k: o[k] for k in o if k != "sha"}, indent=1)); print("OM_TEST_END")
