#!/usr/bin/env python3
"""PREREG_2026-12-05_dipbuy-expression-study_v1.md: dip-buy v2.0 entries 2022-2025, five option expressions, exit rules, price-at-entry split.
Reserved dates are never read: SPY daily rows before 2022-01-03 and after 2025-11-19 are dropped before anything is computed, so B / C (which need a 250-day history) can only
fire from about January 2023; A (2-day RSI + VIX) fires from mid-January 2022."""
import math, os, sys, json
import numpy as np, pandas as pd, pyarrow.dataset as ds
sys.path.insert(0, os.path.expanduser("~/fwdV")); import fwd_v20_tracker_v1 as T
OUT = os.path.expanduser("~/mm/ag_work/dx_out"); os.makedirs(OUT, exist_ok=True); COST = 0.03; LO, HI = "2022-01-03", "2025-11-19"
S = pd.read_csv(os.path.expanduser("~/fwdD/data/SPY_daily_current.csv")); S["date"] = S["date"].astype(str).str[:10]; S = S[(S["date"] >= LO) & (S["date"] <= HI)].reset_index(drop=True)
dv = pd.read_csv(os.path.expanduser("~/fwdD/data/SPY_div_current.csv")); dv = dv[(dv["ex_date"].astype(str) >= LO) & (dv["ex_date"].astype(str) <= HI)]
V = pd.read_csv(os.path.expanduser("~/mm/in/cboe_vix_daily_pre20251103.csv")); V["date"] = pd.to_datetime(V["DATE"]).dt.strftime("%Y-%m-%d"); vmap = dict(zip(V["date"], V["CLOSE"]))
vix = np.array([vmap.get(x, np.nan) for x in S["date"]]); G = T.signals(S, dv, vix); d, c, n, ex5, ac = G["d"], G["c"], G["n"], G["ex5"], G["ac"]
r2 = T.rsi(ac, 2)
# v2.0 entries, one position at a time, as the tracker
ent = []; pos = None; last_exit = -1
for t in range(n):
    if pos is not None:
        R = T.TRIG[pos["tg"]]; held = t - pos["i"]; out = held >= 5 if R["exit"] == "X4" else (bool(ex5[t]) or held >= 10)
        if out: pos["exit_i"] = t; ent.append(pos); pos = None; last_exit = t; continue
    if pos is None and t > last_exit and np.isfinite(vix[t]):
        for tg in ("A", "B", "C"):
            if G[tg][t]: R = T.TRIG[tg]; pos = dict(i=t, tg=tg, K=float(round(R["mult"] * c[t])), exp=T.expiry_for(d[t], R["mind"], friday=(tg == "A"))); break
ent = [e for e in ent if e["i"] + 20 < n]
print("entries", len(ent), {k: sum(e["tg"] == k for e in ent) for k in "ABC"}, "first", d[ent[0]["i"]] if ent else None, "last", d[ent[-1]["i"]] if ent else None, flush=True)
DS = ds.dataset([os.path.expanduser(f"~/mm/in/hf_spy_options/hf_spy_options_{y}.parquet") for y in range(2022, 2026)])


def window(d0, d1):                                                                             # option minute bars between two dates (NY), as a frame with date, time, expiry, right, strike, close
    a, b = pd.Timestamp(d0, tz="America/New_York"), pd.Timestamp(d1, tz="America/New_York") + pd.Timedelta(days=1)
    q = DS.to_table(columns=["ts", "expiry", "right", "strike", "close"], filter=(ds.field("ts") >= a.tz_convert("UTC")) & (ds.field("ts") < b.tz_convert("UTC"))).to_pandas()
    t = pd.to_datetime(q["ts"], utc=True).dt.tz_convert("America/New_York"); q["date"] = t.dt.strftime("%Y-%m-%d"); q["mi"] = t.dt.hour * 60 + t.dt.minute; q["exp"] = pd.to_datetime(q["expiry"]).dt.strftime("%Y-%m-%d"); return q


def closes(q):                                                                                  # daily close per contract: last trade 15:45-16:00, else the day's last trade
    q = q[(q["mi"] >= 570) & (q["mi"] <= 960)].sort_values("mi"); late = q[q["mi"] >= 945]
    a = late.groupby(["exp", "right", "strike", "date"])["close"].last(); b = q.groupby(["exp", "right", "strike", "date"])["close"].last(); return a.combine_first(b), set(a.index)


def bs(S0, K, Tt, sig, call=True, r=0.04):
    if Tt <= 0 or sig <= 0: return max(S0 - K, 0) if call else max(K - S0, 0)
    d1 = (math.log(S0 / K) + (r + sig * sig / 2) * Tt) / (sig * math.sqrt(Tt)); d2 = d1 - sig * math.sqrt(Tt); N = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
    return S0 * N(d1) - K * math.exp(-r * Tt) * N(d2) if call else K * math.exp(-r * Tt) * N(-d2) - S0 * N(-d1)


def iv(p, S0, K, Tt, call=True):
    lo, hi = 0.01, 3.0
    if not (p > 0) or p <= (max(S0 - K, 0) if call else max(K - S0, 0)) + 1e-6: return np.nan
    for _ in range(60): m = (lo + hi) / 2; lo, hi = (m, hi) if bs(S0, K, Tt, m, call) < p else (lo, m)
    return (lo + hi) / 2


lr = np.diff(np.log(c), prepend=np.nan); rv = lr ** 2
def har(i):                                                                                     # HAR forecast of next-day variance from days before i only (needs 80 days), annualised vol
    if i < 80: return np.nan
    D = rv[1:i]; idx = np.arange(22, len(D) - 1); X = np.column_stack([np.ones(len(idx)), D[idx], [D[k - 4:k + 1].mean() for k in idx], [D[k - 21:k + 1].mean() for k in idx]]); y = D[idx + 1]
    b = np.linalg.lstsq(X, y, rcond=None)[0]; x = np.array([1, D[-1], D[-5:].mean(), D[-22:].mean()]); return float(np.sqrt(max(x @ b, 1e-8) * 252))


rows = []; late_n = tot_n = 0
for e in ent:
    i = e["i"]; d0 = d[i]; dl = d[min(i + 20, n - 1)]; q = window(d0, dl); cl, late = closes(q); S0 = c[i]
    day0 = q[q["date"] == d0]; exps = sorted(set(day0["exp"]))
    def pick_exp(mind):
        tgt = (pd.Timestamp(d0) + pd.Timedelta(days=mind)).strftime("%Y-%m-%d"); x = [z for z in exps if z >= tgt]; return x[0] if x else None
    def pick_k(ex, right, target):
        ks = np.array(sorted(set(day0[(day0["exp"] == ex) & (day0["right"] == right)]["strike"]))); return float(ks[np.argmin(np.abs(ks - target))]) if len(ks) else None
    arms = {"ATM21": (pick_exp(21), 1.00), "ITM21": (pick_exp(21), 0.97), "OTM21": (pick_exp(21), 1.03), "ATM7": (pick_exp(7), 1.00), "ATM35": (pick_exp(35), 1.00)}
    ref_exp = e["exp"].strftime("%Y-%m-%d"); ref_exp = ref_exp if ref_exp in exps else pick_exp((e["exp"] - pd.Timestamp(d0)).days)
    path_days = [d[k] for k in range(i, min(i + 21, n))]
    def series(ex, K, right="C"):                                                              # option close each day; on and after expiry: what it is worth exercised at that day's SPY close (Amendment 1)
        out = []
        for k, dd in enumerate(path_days):
            v = cl.get((ex, right, K, dd), np.nan)
            if dd >= ex: v = max(c[i + k] - K, 0.0) if right == "C" else max(K - c[i + k], 0.0)
            out.append(v)
        return out
    def last_i(ex): return max(k for k, dd in enumerate(path_days) if dd <= ex)
    rec = dict(entry=d0, tg=e["tg"], spy=S0, vix=float(vix[i]))
    for nm, (ex, mult) in list(arms.items()) + [("REF", (ref_exp, e["K"] / S0))]:
        if ex is None: continue
        K = pick_k(ex, "C", mult * S0)
        if K is None: continue
        p = series(ex, K); rec[nm + "_p"] = p
        tot_n += 1; late_n += int((ex, "C", K, d0) in late)
        Lx = last_i(ex)
        if nm == "REF": hold = min(e["exit_i"] - i, Lx); rec["REF_ret"] = (p[hold] - p[0] - COST) / p[0] if hold < len(p) and np.isfinite(p[hold]) and p[0] > 0 else np.nan
        else: k10 = min(10, Lx); rec[nm + "_ret10"] = (p[k10] - p[0] - COST) / p[0] if np.isfinite(p[k10]) and p[0] > 0 else np.nan
        if nm == "ATM21": rec.update(atm_exp=ex, atm_K=K)
    # design 2 inputs
    if "atm_exp" in rec:
        Tt = (pd.Timestamp(rec["atm_exp"]) + pd.Timedelta(hours=16) - pd.Timestamp(d0) - pd.Timedelta(hours=16)).days / 365
        p0 = rec["ATM21_p"][0]; rec["iv0"] = iv(p0, S0, rec["atm_K"], Tt); rec["har"] = har(i); rec["A_cheap"] = rec["iv0"] - rec["har"] if np.isfinite(rec["har"]) else np.nan
        kp, kc = pick_k(rec["atm_exp"], "P", 0.97 * S0), pick_k(rec["atm_exp"], "C", 1.03 * S0)
        if kp and kc: rec["skew"] = iv(cl.get((rec["atm_exp"], "P", kp, d0), np.nan), S0, kp, Tt, call=False) - iv(cl.get((rec["atm_exp"], "C", kc, d0), np.nan), S0, kc, Tt)
        # design 3 exits on ATM21
        p = np.array(rec["ATM21_p"], float); p0 = p[0]; L = min(len(p) - 1, 20, last_i(rec["atm_exp"]))          # rules capped at expiry
        def ret(k): k = min(k, L); return (p[k] - p0 - COST) / p0 if np.isfinite(p[k]) and p0 > 0 else np.nan
        ex_rules = {"d10": 10, "d20": 20}; pk = p0; tr = None; tg_ = None; ivr = None; dec = None
        for k in range(1, L + 1):
            if not np.isfinite(p[k]): continue
            if tg_ is None and p[k] >= 2 * p0: tg_ = k
            pk = max(pk, p[k])
            if tr is None and pk > p0 and p[k] <= 0.6 * pk: tr = k
            Tk = max((pd.Timestamp(rec["atm_exp"]) - pd.Timestamp(d[i + k])).days, 0) / 365
            if ivr is None and np.isfinite(rec["iv0"]) and iv(p[k], c[i + k], rec["atm_K"], Tk) >= rec["iv0"] + 0.05: ivr = k
            if dec is None and ((np.isfinite(vix[i + k]) and vix[i + k] < 20) or r2[i + k] > 70): dec = k
        for nm, k in (("d10", 10), ("d20", 20), ("tgt100", tg_ or 20), ("trail40", tr or 20), ("iv5", ivr or 20), ("decay", dec or 20)): rec["x_" + nm] = ret(k)
    rows.append(rec)
R = pd.DataFrame([{k: v for k, v in r.items() if not k.endswith("_p")} for r in rows]); R.to_csv(os.path.join(OUT, "dx_trades_v1.csv"), index=False)
R["cl"] = np.where(R["entry"] < "2022-07-01", "2022H1", np.where(R["entry"] < "2023-01-01", "2022H2", R["entry"].str[:4]))
def summ(col):
    x = R[col].dropna(); loo = {g: float(R.loc[R["cl"] != g, col].mean()) for g in sorted(R["cl"].unique())}
    return dict(n=int(len(x)), mean=round(float(x.mean()), 4), median=round(float(x.median()), 4), worst=round(float(x.min()), 3), best=round(float(x.max()), 3), logg15=round(float(np.log1p(0.15 * x.clip(lower=-1)).mean()), 4), loo={k: round(v, 3) for k, v in loo.items()})
out = {"entries": int(len(R)), "by_trigger": R["tg"].value_counts().to_dict(), "late_close_share": round(late_n / max(tot_n, 1), 3), "clusters": R["cl"].value_counts().to_dict()}
out["design1"] = {c_: summ(c_) for c_ in ["REF_ret", "ATM21_ret10", "ITM21_ret10", "OTM21_ret10", "ATM7_ret10", "ATM35_ret10"] if c_ in R}
out["design1_by_trigger"] = {tg: {c_: round(float(R.loc[R["tg"] == tg, c_].mean()), 4) for c_ in ["REF_ret", "ATM21_ret10", "ITM21_ret10", "OTM21_ret10", "ATM7_ret10", "ATM35_ret10"] if c_ in R} for tg in "ABC"}
out["design3"] = {c_: summ(c_) for c_ in [x for x in R if x.startswith("x_")]}
for v in ("A_cheap", "skew"):
    if v in R:
        m = R[v].median(); out["design2_" + v] = {"split": round(float(m), 4), "low": {"n": int((R[v] <= m).sum()), "mean": round(float(R.loc[R[v] <= m, "ATM21_ret10"].mean()), 4)}, "high": {"n": int((R[v] > m).sum()), "mean": round(float(R.loc[R[v] > m, "ATM21_ret10"].mean()), 4)}}
json.dump(out, open(os.path.join(OUT, "dx_result_v1.json"), "w"), indent=1); print(json.dumps(out, indent=1)); print("DX_END")
