#!/usr/bin/env python3
"""PREREG_2026-12-07_push-in-the-money-same-day_v1.md: the saved push trades (2016-18, 2019-20, 2022-23) priced as same-day SPY options at the money and
$1 / $2 / $3 in the money, real bid / ask (opra_0dte cbbo-1m, ts_recv timing; the audited rules of v33p2). Writes v33_out/pitm_result.json, pitm_trades.csv."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
OUT = os.path.join(HERE, "v33_out"); QDIR = os.path.join(L.MM, "in", "opra_0dte"); FEE_USD = 1.40; XS = (0, 1, 2, 3)

A = pd.read_csv(os.path.join(OUT, "v33c5_trades.csv")); A["period"] = "2016-18"
B = pd.read_csv(os.path.join(OUT, "v33p2_trades.csv")); B["period"] = "2019-20"
C = pd.read_csv(os.path.join(OUT, "v33s0_baseline_trades.csv")); C = C[C["date"] <= 20231229].copy(); C["period"] = "2022-23"
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sy = D["dec_sym"].astype(int)
key = {(int(a), int(b)): i for i, (a, b, s) in enumerate(zip(dt, tm, sy)) if s == 0}
ri = np.array([key[(int(a), int(b))] for a, b in zip(C["date"], C["tm"])]); C["entm"] = D["dec_entm"][ri].astype(int); C["exm"] = D["Y_exm"][ri, C["action"].to_numpy(int)].astype(int)
assert np.allclose(D["Y_moves"][ri, C["action"].to_numpy(int)], C["result_c"], atol=1e-3), "baseline rows do not match the dataset"
spy = L.load_rth("SPY", cols=("close",), first="2022-01", last="2023-12"); spy["di"] = L.date_int(spy["date"]); spy = spy[HO.keep(spy["di"].to_numpy())]
px = spy.set_index(["di", "m"])["close"]; C["spy_in"] = [float(px.get((int(d), int(m)), np.nan)) for d, m in zip(C["date"], C["entm"])]
C["right"] = np.where(C["action"] == 1, "C", "P"); assert set(C["action"].unique()) <= {1, 5} and C["spy_in"].notna().all()
keep = ["date", "tm", "action", "entm", "exm", "result_c", "spy_in", "right", "period"]
T = pd.concat([A[keep + ["usd"]].rename(columns={"usd": "usd_saved"}), B[keep + ["usd"]].rename(columns={"usd": "usd_saved"}), C[keep]], ignore_index=True)
HO.refuse(T["date"].to_numpy(), "pitm trades"); assert (T["exm"] > T["entm"]).all() and not T.duplicated(["date", "tm"]).any()


def quotes(d):                                                                      # v33p2's (ts_recv timing)
    s = "%d-%02d-%02d" % (d // 10000, d // 100 % 100, d % 100); f = os.path.join(QDIR, s + ".parquet")
    if not os.path.exists(f): return None
    HO.refuse(np.array([d]), "pitm quote file")
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"]).reset_index(); body = q["symbol"].str.strip().str[-15:]
    q = q[body.str[:6] == s[2:4] + s[5:7] + s[8:10]].copy(); body = body[q.index]
    q["right"] = body.str[6].to_numpy(); q["strike"] = body.str[7:].astype(float).to_numpy() / 1000.0; assert not q.duplicated(["symbol", "ts_recv"]).any()
    ny = q["ts_recv"].dt.tz_convert("America/New_York"); q["sec"] = (ny.dt.hour * 3600 + ny.dt.minute * 60 + ny.dt.second + ny.dt.microsecond / 1e6).to_numpy()
    return q.sort_values("sec", kind="stable").reset_index(drop=True)


recs = []
for d, td in T.groupby("date"):
    q = quotes(int(d))
    for _, r in td.iterrows():
        rec = {"date": int(d), "tm": int(r["tm"]), "has_file": q is not None}
        if q is not None:
            t_in, t_out = r["entm"] * 60.0, r["exm"] * 60.0; g = q[q["right"] == r["right"]]; near = g[(g["sec"] <= t_in) & (g["sec"] >= t_in - 180) & (g["ask_px_00"] > 0)]
            ks = near["strike"].unique(); sgn = 1.0 if r["right"] == "C" else -1.0
            for x in XS:
                rec[f"p{x}"] = False
                if not len(ks): continue
                tgt = r["spy_in"] - sgn * x; K = float(ks[np.argmin(np.abs(ks - tgt))])
                if x > 0 and abs(K - tgt) > 0.5: continue                             # no strike that deep in the money: unpriced, counted
                gk = g[g["strike"] == K]; qi = gk[(gk["sec"] <= t_in) & (gk["sec"] >= t_in - 180)]
                lo = max(t_out - 180, t_in + 1e-6); qo = gk[(gk["sec"] <= t_out) & (gk["sec"] >= lo)]; late = False
                if not len(qo): qo = gk[(gk["sec"] <= t_out) & (gk["sec"] >= max(t_out - 900, t_in + 1e-6))]; late = True
                ask = float(qi["ask_px_00"].iloc[-1]) if len(qi) else np.nan
                if len(qi) and len(qo) and np.isfinite(ask) and ask > 0:
                    bid = float(np.nan_to_num(qo["bid_px_00"].iloc[-1])); bi = float(np.nan_to_num(qi["bid_px_00"].iloc[-1])); ao = float(np.nan_to_num(qo["ask_px_00"].iloc[-1]))
                    rec.update({f"p{x}": True, f"K{x}": K, f"usd{x}": 100.0 * (bid - ask) - FEE_USD, f"prem{x}": 100.0 * ask, f"late{x}": late,
                                f"spr_in{x}": 100.0 * (ask - bi), f"spr_out{x}": 100.0 * (ao - bid) if ao > 0 else np.nan, f"itm{x}": sgn * (r["spy_in"] - K),
                                f"age_in{x}": t_in - float(qi["sec"].iloc[-1]), f"age_out{x}": t_out - float(qo["sec"].iloc[-1]), f"zero_bid{x}": bid <= 0,   # review 5c
                                f"ask_below_intrinsic{x}": ask < sgn * (r["spy_in"] - K) - 0.05})
        recs.append(rec)
T = T.merge(pd.DataFrame(recs), on=["date", "tm"], how="left", validate="1:1"); T["year"] = T["date"] // 10000
T["covid"] = (T["date"] >= 20200224) & (T["date"] <= 20200430); T.to_csv(os.path.join(OUT, "pitm_trades.csv"), index=False)


def cr1(v, g):
    v = np.asarray(v, float); s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")


def money(Tx, x, n=4000, seed=21, fresh=False):
    t = Tx[Tx[f"p{x}"] == True]  # noqa: E712
    if fresh: t = t[t[f"age_in{x}"] <= 0.0]                                          # review 5c: entry quote stamped at the entry minute itself
    if len(t) < 10: return {"n": int(len(t))}
    days = np.unique(t["date"]); g = t.groupby("date"); u = g[f"usd{x}"].sum().reindex(days).to_numpy(); p = g[f"prem{x}"].sum().reindex(days).to_numpy()
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); b = 100.0 * u[i].sum(1) / p[i].sum(1)
    return {"n": int(len(t)), "days": int(len(days)), "rop_raw": 100.0 * float(t[f"usd{x}"].sum() / t[f"prem{x}"].sum()), "lo95_raw": float(np.percentile(b, 2.5)),
            "age_in_mean_s": round(float(t[f"age_in{x}"].mean()), 1), "age_in_share_0": round(float((t[f"age_in{x}"] <= 0).mean()), 3), "age_out_mean_s": round(float(t[f"age_out{x}"].mean()), 1),
            "zero_bid_exits": int(t[f"zero_bid{x}"].sum()), "ask_below_intrinsic": int(t[f"ask_below_intrinsic{x}"].sum()),
            "rop_pct": round(100.0 * float(t[f"usd{x}"].sum() / t[f"prem{x}"].sum()), 2), "lo95": round(float(np.percentile(b, 2.5)), 2),
            "hi95": round(float(np.percentile(b, 97.5)), 2), "usd_mean": round(float(t[f"usd{x}"].mean()), 2), "usd_se": round(cr1(t[f"usd{x}"], t["date"]), 2),
            "mean_trade_pct": round(100.0 * float((t[f"usd{x}"] / t[f"prem{x}"]).mean()), 2), "prem_mean": round(float(t[f"prem{x}"].mean()), 1), "win_pct": round(100 * float((t[f"usd{x}"] > 0).mean()), 1),
            "spread_in_c": round(float(t[f"spr_in{x}"].mean()), 2), "spread_out_c": round(float(t[f"spr_out{x}"].mean()), 2), "itm_usd_mean": round(float(t[f"itm{x}"].mean()), 2),
            "spy_cents_of_priced": round(float(t["result_c"].mean()), 2), "exit_late": int(t[f"late{x}"].sum())}


F = T[T["has_file"] == True]  # noqa: E712
out = {"trades": int(len(T)), "on_quote_days": int(len(F)), "by_period_trades": T.groupby("period").size().to_dict(), "by_period_quote_days": F.groupby("period").size().to_dict(),
       "spy_cents_all": round(float(T["result_c"].mean()), 2), "spy_cents_quote_days": round(float(F["result_c"].mean()), 2)}
sv = F[F["usd_saved"].notna() & (F["p0"] == True)]  # noqa: E712
out["parity_atm_max_abs_usd"] = round(float((sv["usd0"] - sv["usd_saved"]).abs().max()), 4); out["parity_rows"] = int(len(sv))
old = F[F["period"] != "2022-23"]; out["parity_priced_mismatch"] = int(((old["p0"] == True) != old["usd_saved"].notna()).sum())   # review 1b  # noqa: E712
PARITY = out["parity_priced_mismatch"] == 0 and out["parity_atm_max_abs_usd"] < 0.01; out["parity_ok"] = bool(PARITY)
for x in XS:
    out[f"itm{x}"] = {"priced_share": round(float((F[f"p{x}"] == True).mean()), 3), "all": money(F, x), "by_period": {p: money(g, x) for p, g in F.groupby("period")},  # noqa: E712
                      "by_year": {str(y): money(g, x) for y, g in F.groupby("year")}, "without_covid": money(F[~F["covid"]], x),
                      "calls": money(F[F["right"] == "C"], x), "puts": money(F[F["right"] == "P"], x), "fresh_entry_quote": money(F, x, fresh=True)}
m = out["itm2"]; per = [v.get("rop_raw") for v in m["by_period"].values() if "rop_raw" in v]; yrs = [v.get("rop_raw") for v in m["by_year"].values() if "rop_raw" in v]
out["years_judged"] = len(yrs); share2 = float((F["p2"] == True).mean())  # noqa: E712
out["PASS"] = bool(PARITY and m["all"].get("rop_raw", -9) >= 1.5 and m["all"].get("lo95_raw", -9) > 0 and sum(1 for v in per if v > 0) >= 2 and sum(1 for v in yrs if v > 0) >= 5   # review 6a: unrounded
                   and m["without_covid"].get("rop_raw", -9) > 0 and share2 >= 0.95)
json.dump(out, open(os.path.join(OUT, "pitm_result.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
