#!/usr/bin/env python3
"""PREREG_2026-12-06_v3.3-step0-measurements_v1.md: three measurements on v2's (N6's) 907 walk-forward trades; nothing is fitted.
M1 cost bridge, M2 a volatility switch known at the decision, M3 a plain 5-minute push baseline with v2's selection and exits (after a parity control).
SPY bars END-labelled (m = 571 is the 09:31 bar; j = m - 571). Usable dates only. Writes v33_out/v33s0_result.json."""
import os, sys, json, warnings
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
warnings.filterwarnings("ignore", category=RuntimeWarning)
OUT = os.path.join(HERE, "v33_out"); os.makedirs(OUT, exist_ok=True); P = lambda *a: print(*a, flush=True)  # noqa: E731
FOLDS = [("2022", 20220110, 20221231), ("2023", 20230101, 20231231), ("2024", 20240101, 20241231), ("2025", 20250101, 20251119)]  # n6_gate_train2_v1.py FOLDS
CALL, PUT, SPY = 1, 5, 0

# ---- trades: v2's 907 and their option prices
T = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); assert len(T) == 907
HO.refuse(T["date"].to_numpy(), "v33s0 trades")
R = pd.read_csv(os.path.join(HERE, "n6_out", "n6_option_reprice_trades_v1.csv")); assert len(R) == 907
assert not T.duplicated(["date", "tm"]).any() and not R.duplicated(["date", "tm"]).any()
T = T.merge(R.drop(columns=["u"]), on=["date", "tm"], how="left", validate="1:1"); assert len(T) == 907 and np.allclose(T["result_c"], T["spy_result_c"])
MED_COST = float(json.load(open(os.path.join(HERE, "n6_out", "n6_option_reprice_results_v1.json")))["spread"]["median_round_trip_cost_vs_trade_prices_usd"])
T["priced"] = T["priced"].astype(bool); T["C_usd"] = T["A_usd"] - 100.0 * MED_COST

# ---- dataset rows (SPY), outcomes and exits of each action
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); entm = D["dec_entm"].astype(np.int64)
Y = D["Y_moves"].astype(np.float64); EXM = D["Y_exm"].astype(np.int64); dvol = D["dec_vol"].astype(np.float64)
spy_rows = np.where(sym == SPY)[0]; key = pd.Series(spy_rows, index=pd.MultiIndex.from_arrays([dt[spy_rows], tm[spy_rows]]))
ix = key.reindex(pd.MultiIndex.from_arrays([T["date"], T["tm"]])).to_numpy(); assert np.isfinite(ix.astype(float)).all(); ix = ix.astype(np.int64)
assert np.allclose(Y[ix, T["action"].to_numpy()], T["result_c"], atol=1e-3)
T["hold"] = EXM[ix, T["action"].to_numpy()] - entm[ix]; assert (T["hold"] > 0).all()

# ---- SPY 1-minute bars, usable days from 2022 only (no reference reaches back across the reserved 2021)
spy = L.load_rth("SPY", cols=("close", "volume"), first="2022-01"); spy["di"] = L.date_int(spy["date"])
spy = spy[HO.keep(spy["di"].to_numpy()) & (spy["di"] >= 20220110) & (spy["di"] <= 20251119)]                           # audit (Kimi 2): the usable calendar only
HO.refuse(spy["di"].to_numpy(), "v33s0 bars"); DAYS = np.array(sorted(spy["di"].unique())); DI = {int(d): i for i, d in enumerate(DAYS)}
assert DAYS[0] >= 20220110 and DAYS[-1] <= 20251119
C0 = spy.pivot(index="di", columns="m", values="close").reindex(index=DAYS, columns=range(571, 961)).to_numpy(float)
C = pd.DataFrame(C0).ffill(axis=1).to_numpy(); N_FILLED = int((~np.isfinite(C0) & np.isfinite(C)).sum())          # audit (Qwen 3): a missing minute carries the last close
V = spy.pivot(index="di", columns="m", values="volume").reindex(index=DAYS, columns=range(571, 961)).to_numpy(float)
P("[v33s0] usable SPY days %d (%d - %d); minute closes carried forward %d; days without the 09:31 bar %d" % (len(DAYS), DAYS[0], DAYS[-1], N_FILLED, int((~np.isfinite(C[:, 0])).sum())))


def prior_median(A, n=20, need=15):
    """Median at each clock column over the previous n days (rows before i only); nan unless at least `need` finite values."""
    out = np.full(A.shape, np.nan)
    for i in range(len(A)):
        w = A[max(0, i - n):i]
        if len(w) < need: continue
        out[i] = np.where(np.isfinite(w).sum(0) >= need, np.nanmedian(w, axis=0), np.nan)
    return out


lr2 = np.diff(np.log(C), axis=1) ** 2                                                   # return of bar j (j >= 1) = log C[j] / C[j - 1]; base = the 09:31 close
RV = np.concatenate([np.full((len(C), 1), np.nan), np.sqrt(np.cumsum(lr2, axis=1))], axis=1)   # RV[:, j]: returns of bars 1..j, known at the close of bar j; j = 0 undefined
RV[~np.isfinite(C[:, 0])] = np.nan; RVREF = prior_median(RV)                             # audit (Qwen 3, 4): no 09:31 close = no value that day; NaN propagates
VS = sum(V[:, 4 - k:390 - k] for k in range(5)); VS = np.concatenate([np.full((len(V), 4), np.nan), VS], axis=1)   # VS[:, j] = volume of bars j-4..j
VSREF = prior_median(VS)


def cr1(v, g):
    v = np.asarray(v, float); s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")


def line(x, col):
    x = x[np.isfinite(x[col].to_numpy(float))]
    return {"n": int(len(x)), "mean": round(float(x[col].mean()), 2) if len(x) else None, "se": round(cr1(x[col], x["date"]), 2) if len(x) > 1 else None,
            "win_pct": round(100 * float((x[col] > 0).mean()), 1) if len(x) else None}


def boot_diff(a, b, col, n=4000, seed=7):
    """Day-clustered bootstrap of mean(a) - mean(b); a day is drawn once for both sets."""
    a = a[np.isfinite(a[col])]; b = b[np.isfinite(b[col])]; days = np.union1d(a["date"].unique(), b["date"].unique())
    f = lambda x: (x.groupby("date")[col].sum().reindex(days, fill_value=0).to_numpy(), x.groupby("date").size().reindex(days, fill_value=0).to_numpy())  # noqa: E731
    (sa, ca), (sb, cb) = f(a), f(b); i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); na, nb = ca[i].sum(1), cb[i].sum(1)
    d = np.where((na > 0) & (nb > 0), sa[i].sum(1) / np.maximum(na, 1) - sb[i].sum(1) / np.maximum(nb, 1), np.nan)          # audit (Qwen 8): empty draws undefined
    return {"diff": round(float(a[col].mean() - b[col].mean()), 2), "lo95": round(float(np.nanpercentile(d, 2.5)), 2), "hi95": round(float(np.nanpercentile(d, 97.5)), 2),
            "valid_draws": int(np.isfinite(d).sum())}


out = {"usable_days": int(len(DAYS)), "minute_closes_carried_forward": N_FILLED, "median_round_trip_cost_usd_a_share": MED_COST}

# ---- M1 cost bridge
Rp = T[T["priced"]].copy(); Rp["move_c"] = Rp["spy_result_c"] * Rp["spy_in"] / 680.0; Rp["dopt_c"] = (Rp["opt_out"] - Rp["opt_in"]) * 100.0


def bridge(x):
    if len(x) < 30: return {"trades": int(len(x)), "small_n": True}                                                        # audit (Qwen 7, Kimi 5): every slice is reported
    X = np.column_stack([np.ones(len(x)), x["move_c"], x["hold"]]); a, b, c = np.linalg.lstsq(X, x["dopt_c"].to_numpy(), rcond=None)[0]
    mv, hd, prem = float(x["move_c"].mean()), float(x["hold"].mean()), float(x["opt_in"].mean() * 100)
    meas = float(x["dopt_c"].mean() - 1.40)
    return {"trades": int(len(x)), "mean_premium_c": round(prem, 1), "mean_spy_move_real_c": round(mv, 2), "mean_hold_min": round(hd, 1),
            "if_delta_0.5_c": round(0.5 * mv, 2), "sensitivity_b": round(float(b), 3), "move_part_c": round(float(b) * mv, 2),
            "decay_per_min_c": round(float(c), 3), "decay_part_c": round(float(c) * hd, 2), "intercept_c": round(float(a), 2), "fee_c": 1.40,
            "measured_net_c_a_share": round(meas, 2), "measured_net_pct_of_mean_premium": round(100 * meas / prem, 2),
            "mean_of_trade_returns_pct": round(float(x["A_ret"].mean()), 2), "est_bid_ask_net_c_a_share": round(meas - 100 * MED_COST, 2)}


out["M1"] = {"all": bridge(Rp)}
for nm, m in (("same_day", Rp["dte"] == 0), ("next_day", Rp["dte"] == 1), ("hold_lt15", Rp["hold"] < 15), ("hold_15_45", (Rp["hold"] >= 15) & (Rp["hold"] <= 45)), ("hold_gt45", Rp["hold"] > 45)):
    out["M1"][nm] = bridge(Rp[m])
P("[M1] %s" % json.dumps(out["M1"]["all"]))

# ---- M2 volatility switch known at the decision
j = (T["tm"] - 571).to_numpy(); ii = np.array([DI.get(int(d), -1) for d in T["date"]]); assert (ii >= 0).all()
T["rv"] = RV[ii, j]; T["rvref"] = RVREF[ii, j]; valid = np.isfinite(T["rv"]) & np.isfinite(T["rvref"]) & (j >= 1)                 # audit (Qwen 2, Kimi 4)
T["sw"] = np.where(valid, (T["rv"] >= T["rvref"]).astype(float), np.nan)
on, off = T[T["sw"] == 1], T[T["sw"] == 0]
out["M2"] = {"no_switch_value": int(T["sw"].isna().sum()), "on": {}, "off": {}}
for nm, x in (("on", on), ("off", off)):
    out["M2"][nm] = {"spy_c": line(x, "result_c"), "A_usd": line(x[x["priced"]], "A_usd"), "C_usd_est": line(x[x["priced"]], "C_usd"),
                     "by_year_spy_c": {str(y): line(x[x["date"] // 10000 == y], "result_c") for y in (2022, 2023, 2024, 2025)},
                     "by_year_A_usd": {str(y): line(x[x["priced"] & (x["date"] // 10000 == y)], "A_usd") for y in (2022, 2023, 2024, 2025)},     # audit (Kimi 5)
                     "by_year_C_usd_est": {str(y): line(x[x["priced"] & (x["date"] // 10000 == y)], "C_usd") for y in (2022, 2023, 2024, 2025)}}
out["M2"]["on_minus_off"] = {"spy_c": boot_diff(on, off, "result_c"), "C_usd_est": boot_diff(on[on["priced"]], off[off["priced"]], "C_usd")}
ub = pd.cut(T["u"], [-np.inf, 0.8, 1.3, np.inf], labels=["calm", "normal", "volatile"], right=False)
out["M2"]["overlap_with_14day_split"] = {str(k): {"switch_on": int(((ub == k) & (T["sw"] == 1)).sum()), "switch_off": int(((ub == k) & (T["sw"] == 0)).sum())} for k in ("calm", "normal", "volatile")}
P("[M2] on %s | off %s | on-off %s" % (out["M2"]["on"]["spy_c"], out["M2"]["off"]["spy_c"], out["M2"]["on_minus_off"]))


# ---- M3 plain push baseline with v2's selection (parity control first)
def simulate(rows, su, act):
    o = np.lexsort((tm[rows], dt[rows])); rows, su, act = rows[o], su[o], act[o]; d = dt[rows]; days = np.unique(d); byday = {x: np.where(d == x)[0] for x in days}; tr = []
    for i, x in enumerate(days):
        if i < 20: continue
        thr = float(np.quantile(np.concatenate([su[byday[y]] for y in days[max(0, i - 60):i]]), 0.98)); busy = -1
        for k in byday[x]:
            if su[k] >= thr and su[k] > 0.0 and tm[rows[k]] >= busy:
                r = rows[k]; a = int(act[k]); busy = int(EXM[r, a]); tr.append((int(x), int(tm[r]), a, float(su[k]), float(Y[r, a])))
    return pd.DataFrame(tr, columns=["date", "tm", "action", "su", "result_c"])


W = pd.read_parquet(os.path.join(HERE, "n6_out", "n6_wf_scores_v1.parquet")); wk = pd.Series(np.arange(len(W)), index=pd.MultiIndex.from_arrays([W["di"].astype(np.int64), W["m"].astype(np.int64)]))
par, base = [], []
for name, a0, a1 in FOLDS:
    rows = spy_rows[(dt[spy_rows] >= a0) & (dt[spy_rows] <= a1)]
    wi = wk.reindex(pd.MultiIndex.from_arrays([dt[rows], tm[rows]])).to_numpy(); assert np.isfinite(wi.astype(float)).all(), "a v2 decision row has no saved score"
    wi = wi.astype(np.int64); pc, pp = W["n6_call"].to_numpy(float)[wi], W["n6_put"].to_numpy(float)[wi]
    par.append(simulate(rows, np.maximum(pc, pp), np.where(pc >= pp, CALL, PUT)))
    jj = tm[rows] - 571; di = np.array([DI.get(int(d), -1) for d in dt[rows]]); ok = (di >= 0) & (jj >= 5)                 # audit (Qwen 1, Kimi 1): never a negative column
    d0, j0, j5 = np.maximum(di, 0), np.maximum(jj, 0), np.maximum(jj - 5, 0)
    c0 = np.where(ok, C[d0, j0], np.nan); c5 = np.where(ok, C[d0, j5], np.nan); push = (c0 - c5) / c0 * 68000.0          # $680-cent units on the decision price
    vs = np.where(ok, VS[d0, j0], np.nan); vr = np.where(ok, VSREF[d0, j0], np.nan); vok = np.isfinite(vs) & np.isfinite(vr) & (vs >= vr)
    elig = ok & vok & np.isfinite(push) & (push != 0)                                                                        # audit (Qwen 5): no direction on a zero push
    su = np.where(elig, np.abs(np.nan_to_num(push)) / dvol[rows], 0.0); act = np.where(elig & (push > 0), CALL, np.where(elig, PUT, -1))
    b = simulate(rows, su, act); b["fold"] = name; base.append(b)
    P("[M3] fold %s: rows %d, no bar day %d, volume above normal %.1f%%, baseline trades %d" % (name, len(rows), int((~ok).sum()), 100 * vok.mean(), len(b)))
PAR = pd.concat(par, ignore_index=True); B = pd.concat(base, ignore_index=True); assert (B["action"] != -1).all()
dup = int(PAR.duplicated(["date", "tm"]).sum())                                                                                # audit (Kimi 3): one-to-one comparison
k1 = set(zip(PAR["date"], PAR["tm"], PAR["action"])); k0 = set(zip(T["date"], T["tm"], T["action"])); match = len(k1 & k0) / len(k0); extra = len(k1 - k0) / len(k0)
# Amendment 2: the score file is stage 1 only, equal to v2 in 2022-2023 (stage 2 dropped there); parity = exact there + logged stage-1-alone counts in 2024-2025
e = PAR["date"] <= 20231231; k1e = set(zip(PAR.loc[e, "date"], PAR.loc[e, "tm"], PAR.loc[e, "action"])); te = T["date"] <= 20231231; k0e = set(zip(T.loc[te, "date"], T.loc[te, "tm"], T.loc[te, "action"]))
n24, n25 = int(((PAR["date"] >= 20240101) & (PAR["date"] <= 20241231)).sum()), int((PAR["date"] >= 20250101).sum())
ok_par = (k1e == k0e) and dup == 0 and n24 == 205 and n25 == 170
out["M3"] = {"parity": {"all_years_reproduced_pct": round(100 * match, 2), "all_years_extra_pct": round(100 * extra, 2), "duplicates": dup, "replica_trades": int(len(PAR)),
                        "2022_2023_exact": bool(k1e == k0e), "2022_2023_trades": len(k0e), "replica_2024": n24, "replica_2025": n25, "logged_stage1_alone_2024_2025": [205, 170], "pass": bool(ok_par)}}
P("[M3] parity (Amendment 2): 2022-2023 exact %s (%d trades), replica 2024 %d / 2025 %d vs logged 205 / 170, duplicates %d -> %s" % (k1e == k0e, len(k0e), n24, n25, dup, "PASS" if ok_par else "FAIL"))
if ok_par:
    out["M3"]["baseline"] = {"spy_c": line(B, "result_c"), "by_year": {str(y): line(B[B["date"] // 10000 == y], "result_c") for y in (2022, 2023, 2024, 2025)},
                             "calls_pct": round(100 * float((B["action"] == CALL).mean()), 1), "shared_trades_with_v2": int(len(set(zip(B["date"], B["tm"])) & set(zip(T["date"], T["tm"]))))}
    out["M3"]["v2"] = {"spy_c": line(T, "result_c")}; out["M3"]["v2_minus_baseline"] = boot_diff(T, B, "result_c")
    B.to_csv(os.path.join(OUT, "v33s0_baseline_trades.csv"), index=False)                                                     # for the next-day contract test
    P("[M3] baseline %s | v2 %s | v2-baseline %s" % (out["M3"]["baseline"]["spy_c"], out["M3"]["v2"]["spy_c"], out["M3"]["v2_minus_baseline"]))
else:
    out["M3"]["baseline"] = "not reported: parity failed (needs 99% reproduced, at most 1% extra, no duplicates)"
json.dump(out, open(os.path.join(OUT, "v33s0_result.json"), "w"), indent=1, default=float); P("V33S0_END")
