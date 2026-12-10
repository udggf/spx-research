#!/usr/bin/env python3
"""PREREG_2026-12-06_v3.3-next-day-contract_v1.md: v2's 907 trades and the plain-push baseline's 1,082, same entry and exit minutes, priced on the
same-day ATM contract (S) and the next-day ATM contract (N) from SPY option 1-minute trade bars, 10 Jan 2022 - 19 Nov 2025. Paired by trade.
SPY bars END-labelled; option bars START-labelled (the SPY minute ending m is option start minute m - 1). Writes v33_out/v33nd_result.json."""
import os, sys, json, bisect, time, warnings
import numpy as np, pandas as pd, pyarrow.dataset as pads, pyarrow.compute as pc
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
warnings.filterwarnings("ignore", category=RuntimeWarning)
OUT = os.path.join(HERE, "v33_out"); FEE = 1.40 / 100.0; T0 = time.time(); P = lambda *a: print(*a, flush=True)  # noqa: E731
SPREAD = float(json.load(open(os.path.join(HERE, "n6_out", "n6_option_reprice_results_v1.json")))["spread"]["median_round_trip_cost_vs_trade_prices_usd"])

D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int)
entm = D["dec_entm"].astype(np.int64); EXM = D["Y_exm"].astype(np.int64); spy_rows = np.where(sym == 0)[0]
key = pd.Series(spy_rows, index=pd.MultiIndex.from_arrays([dt[spy_rows], tm[spy_rows]]))


def attach(df, name):
    HO.refuse(df["date"].to_numpy(), name); assert df["date"].min() >= 20220110 and df["date"].max() <= 20251119
    ix = key.reindex(pd.MultiIndex.from_arrays([df["date"], df["tm"]])).to_numpy(); assert np.isfinite(ix.astype(float)).all(); ix = ix.astype(np.int64)
    df = df.copy(); df["entm"] = entm[ix]; df["exm"] = EXM[ix, df["action"].to_numpy()]; df["right"] = np.where(df["action"] == 1, "C", "P"); df["set"] = name
    assert (df["entm"] > df["tm"]).all() and (df["exm"] > df["entm"]).all() and df["action"].isin([1, 5]).all(); return df


V2 = attach(pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")), "v2"); assert len(V2) == 907
BL = attach(pd.read_csv(os.path.join(OUT, "v33s0_baseline_trades.csv")), "baseline"); assert len(BL) == 1082
A = pd.concat([V2[["set", "date", "tm", "action", "right", "entm", "exm", "result_c"]], BL[["set", "date", "tm", "action", "right", "entm", "exm", "result_c"]]], ignore_index=True)
spy = L.load_rth("SPY", cols=("close",), first="2022-01"); spy["di"] = L.date_int(spy["date"]); spy = spy[(spy["di"] >= 20220110) & (spy["di"] <= 20251119)]
HO.refuse(spy["di"].to_numpy(), "v33nd bars"); sc = spy.set_index(["di", "m"])["close"]
A["spy_in"] = sc.reindex(pd.MultiIndex.from_arrays([A["date"], A["entm"]])).to_numpy(); assert A["spy_in"].notna().all()
A["d"] = pd.to_datetime(A["date"].astype(str)).dt.date

DS = {y: pads.dataset(os.path.join(L.MM, "in", "hf_spy_options", "hf_spy_options_%d.parquet" % y)) for y in (2022, 2023, 2024, 2025)}
allexp = sorted({e for y in DS for e in pc.unique(DS[y].to_table(columns=["expiry"]).column("expiry")).to_pylist()}); EXPSET = set(allexp)


def day_bars(d, e):
    """Option trade bars of expiry e on New York day d (start minute, minutes after midnight New York)."""
    if e is None: return None
    ys = [y for y in sorted({d.year, e.year}) if y in DS]                                                                     # audit (Qwen 2): trade-day year and expiry year
    if not ys: return None
    tb = pd.concat([DS[y].to_table(columns=["ts", "right", "strike", "close"], filter=pads.field("expiry") == e).to_pandas() for y in ys], ignore_index=True)
    tb = tb.drop_duplicates(["ts", "right", "strike"]).reset_index(drop=True)
    ny = tb["ts"].dt.tz_convert("America/New_York"); tb = tb[(ny.dt.date == d).to_numpy()].copy(); ny = ny[tb.index]
    tb["ms"] = (ny.dt.hour * 60 + ny.dt.minute).to_numpy(); return tb


def last_px(g, m_end):
    """Last trade-bar close for the SPY minute ending m_end (option start minute m_end - 1), at most 3 minutes older."""
    x = g[(g["ms"] <= m_end - 1) & (g["ms"] >= m_end - 4)]
    return float(x.sort_values("ms")["close"].iloc[-1]) if len(x) else np.nan


def price(b, r):
    if b is None or not len(b): return np.nan, np.nan, np.nan
    g = b[b["right"] == r["right"]]; near = g[(g["ms"] <= r["entm"] - 1) & (g["ms"] >= r["entm"] - 4)]
    if not len(near): return np.nan, np.nan, np.nan
    ks = near["strike"].unique(); K = float(ks[np.argmin(np.abs(ks - r["spy_in"]))]); gk = g[g["strike"] == K]
    return K, last_px(gk, r["entm"]), last_px(gk, r["exm"])


rows = []
for d, td in A.groupby("d", sort=True):
    e0 = d if d in EXPSET else None; e1 = allexp[bisect.bisect_right(allexp, d)] if bisect.bisect_right(allexp, d) < len(allexp) else None
    bS, bN = day_bars(d, e0), day_bars(d, e1)
    for _, r in td.iterrows():
        rec = {"set": r["set"], "date": int(r["date"]), "tm": int(r["tm"]), "action": int(r["action"]), "right": r["right"], "hold": int(r["exm"] - r["entm"]), "result_c": float(r["result_c"]),
               "same_day_exists": e0 is not None, "n_dte": (e1 - d).days if e1 is not None else -1, "S_bars": bS is not None and len(bS) > 0, "N_bars": bN is not None and len(bN) > 0}
        for arm, b in (("S", bS), ("N", bN)):
            K, pin, pout = price(b, r); ok = bool(pin == pin and pout == pout and pin > 0)
            rec.update({arm + "_K": K, arm + "_in": pin, arm + "_out": pout, arm + "_ok": ok, arm + "_usd": 100.0 * (pout - pin - FEE) if ok else np.nan, arm + "_prem": 100.0 * pin if ok else np.nan})
        rows.append(rec)
R = pd.DataFrame(rows); R["year"] = R["date"] // 10000; R.to_csv(os.path.join(OUT, "v33nd_trades.csv"), index=False)
P("[v33nd] priced: %s [%.0fs]" % ({s: (int(g["S_ok"].sum()), int(g["N_ok"].sum()), len(g)) for s, g in R.groupby("set")}, time.time() - T0))

# check: S arm on v2's trades = v2's repricing where that used a same-day contract
RP = pd.read_csv(os.path.join(HERE, "n6_out", "n6_option_reprice_trades_v1.csv")); RP = RP[(RP["dte"] == 0) & RP["priced"].astype(bool)]
RV2 = R[R["set"] == "v2"]; assert not RV2.duplicated(["date", "tm"]).any() and not RP.duplicated(["date", "tm"]).any()        # audit (Qwen 3, Kimi 2): one-to-one, full coverage
J = RP.merge(RV2, on=["date", "tm"], how="left", validate="one_to_one", indicator=True, suffixes=("_rp", "")); assert (J["_merge"] == "both").all() and len(J) == len(RP) > 0
same = (J["right_rp"] == J["right"]) & (np.abs(J["S_K"] - J["strike"]) < 1e-6) & np.isclose(J["S_in"], J["opt_in"]) & np.isclose(J["S_out"], J["opt_out"])
check = {"eligible": int(len(RP)), "compared": int(len(J)), "identical_pct": round(100 * float(same.mean()), 2)}; P("[v33nd] check against v2's repricing: %s" % check)
assert check["identical_pct"] >= 99.0, "S arm differs from v2's repricing"


def cr1(v, g):
    v = np.asarray(v, float); s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")


def rop(x, arm, spread=0.0):
    """Return on premium in %, dollar-weighted, after an extra round-trip spread (dollars a share)."""
    return 100.0 * float((x[arm + "_usd"] - 100.0 * spread).sum() / x[arm + "_prem"].sum())


def arm_stats(x, arm, spreads):
    x = x[x[arm + "_ok"]]
    if len(x) < 2: return {"n": int(len(x))}
    out = {"n": int(len(x)), "usd_mean": round(float(x[arm + "_usd"].mean()), 2), "usd_se": round(cr1(x[arm + "_usd"], x["date"]), 2), "prem_mean": round(float(x[arm + "_prem"].mean()), 1)}
    for nm, s in spreads: out["rop_pct_" + nm] = round(rop(x, arm, s), 2)
    out.update(boot_rop(x, arm, spreads[-1][1])); return out


def boot_rop(x, arm, spread, n=4000, seed=11):
    days = np.unique(x["date"]); g = x.groupby("date"); su = (g[arm + "_usd"].sum() - 100.0 * spread * g.size()).reindex(days).to_numpy(); pr = g[arm + "_prem"].sum().reindex(days).to_numpy()
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); b = 100.0 * su[i].sum(1) / pr[i].sum(1)
    return {"rop_lo95_last_spread": round(float(np.percentile(b, 2.5)), 2), "rop_hi95_last_spread": round(float(np.percentile(b, 97.5)), 2)}


def paired(x, n=4000, seed=12):
    x = x[x["S_ok"] & x["N_ok"] & x["same_day_exists"]]
    if len(x) < 20: return {"n": int(len(x))}
    days = np.unique(x["date"]); g = x.groupby("date"); f = lambda c: g[c].sum().reindex(days).to_numpy()  # noqa: E731
    uS, pS, uN, pN = f("S_usd"), f("S_prem"), f("N_usd"), f("N_prem"); i = np.random.default_rng(seed).integers(0, len(days), (n, len(days)))
    b = 100.0 * (uN[i].sum(1) / pN[i].sum(1) - uS[i].sum(1) / pS[i].sum(1))
    return {"n": int(len(x)), "days": int(len(days)), "S_rop": round(rop(x, "S"), 2), "N_rop": round(rop(x, "N"), 2), "N_minus_S": round(rop(x, "N") - rop(x, "S"), 2),
            "lo95": round(float(np.percentile(b, 2.5)), 2), "hi95": round(float(np.percentile(b, 97.5)), 2),
            "S_usd": round(float(x["S_usd"].mean()), 2), "N_usd": round(float(x["N_usd"].mean()), 2), "S_prem": round(float(x["S_prem"].mean()), 1), "N_prem": round(float(x["N_prem"].mean()), 1)}


out = {"check_S_vs_v2_repricing": check, "spread_used_usd_a_share": SPREAD, "sets": {}}
for s, x in R.groupby("set"):
    o = {"trades": int(len(x)), "no_same_day_expiry": int((~x["same_day_exists"]).sum()), "next_expiry_days_ahead": {str(k): int(v) for k, v in x["n_dte"].value_counts().sort_index().items()},
         "S_unpriced_same_day_exists": int((x["same_day_exists"] & ~x["S_ok"]).sum()), "S_no_bars": int((x["same_day_exists"] & ~x["S_bars"]).sum()),
         "N_unpriced": int((~x["N_ok"]).sum()), "N_no_bars": int((~x["N_bars"]).sum())}
    o["S"] = arm_stats(x, "S", [("trade_prices", 0.0), ("spread", SPREAD)]); o["N"] = arm_stats(x, "N", [("trade_prices", 0.0), ("spread", SPREAD), ("spread_x2", 2 * SPREAD)])
    o["paired"] = paired(x); o["paired_by_year"] = {str(y): paired(x[x["year"] == y]) for y in (2022, 2023, 2024, 2025)}
    o["EXPLORATORY_not_registered_paired_by_hold"] = {nm: paired(x[m]) for nm, m in (("lt15", x["hold"] < 15), ("15_45", (x["hold"] >= 15) & (x["hold"] <= 45)), ("gt45", x["hold"] > 45))}
    out["sets"][s] = o; P("[v33nd] %s: S %s | N %s | paired %s" % (s, o["S"], o["N"], o["paired"]))
v, bl = out["sets"]["v2"], out["sets"]["baseline"]; yrs = [y for y in v["paired_by_year"].values() if y.get("n", 0) >= 20]
sgn = np.sign(v["paired"].get("N_minus_S", 0)); same_years = sum(np.sign(y["N_minus_S"]) == sgn for y in yrs)
better = sgn > 0 and v["paired"].get("lo95", -1) > 0 and len(yrs) >= 3 and same_years >= 3 and np.sign(bl["paired"].get("N_minus_S", 0)) > 0   # audit (Qwen 1, Kimi 1)
out["read"] = {"N_better_contract": bool(better),
               "years_counted": len(yrs), "years_same_sign": int(same_years), "N_positive_as_options": bool(v["N"].get("rop_lo95_last_spread", -1) > 0)}
P("[v33nd] READ %s" % out["read"]); json.dump(out, open(os.path.join(OUT, "v33nd_result.json"), "w"), indent=1, default=float); P("V33ND_END [%.0fs]" % (time.time() - T0))
