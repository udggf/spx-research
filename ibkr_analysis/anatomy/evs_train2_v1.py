#!/usr/bin/env python3
"""PREREG_2026-12-06_event-eve-straddle_v1.md: next-day SPXW ATM straddle bought at the 16:01 asks on the eve of a CPI / NFP release, sold at the bids after 09:36 on
the release day; control = every other one-night pair. Quote handling follows cycle 38 (cycle 33's reviewed code), extended to puts. Writes evs/evs_result_v1.json."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
H = os.path.expanduser("~"); NY = "America/New_York"; COMM = 0.026; OUT = os.path.join(HERE, "evs"); os.makedirs(OUT, exist_ok=True)
EXP = dict(E1=1, E2=2); EXITS = dict(X0936=576, X1030=630, X1555=955)
HALF = {"2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28"}
FILES = {}
for sub in ("friend2_spx", "friend_spx"):                                       # friend_spx wins where both exist (as cycles 29-41)
    for f in glob.glob(os.path.join(H, "mm", "gex", sub, "*.cbbo.parquet")): FILES[os.path.basename(f)[:10]] = f
LASTDAY = "2025-12-01"; DAYS = sorted(d for d in FILES if d <= LASTDAY)                                 # reserved from 2 Dec 2025: never opened
di = lambda d: int(d.replace("-", ""))                                                                     # noqa: E731
assert HO.keep(np.array([di(d) for d in DAYS])).all(); HO.refuse(np.array([di(d) for d in DAYS]), "evs files")
NEXT = {d: DAYS[i + 1] for i, d in enumerate(DAYS[:-1])}
osi = lambda d: d[2:4] + d[5:7] + d[8:10]                                       # noqa: E731
STAMPS = [961, 962, 963] + [m + j for m in EXITS.values() for j in range(4)]
MAC = json.load(open(os.path.join(H, "mm", "gex", "cal", "macro_2021_2026.json"))); EVT = {k: {e["date"] for e in MAC if e["kind"] == k} for k in ("CPI", "NFP")}


def one(d):
    Q = pd.read_parquet(FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin(STAMPS) & (s.str[:6].str.strip() == "SPXW"); Q = Q[keep].copy(); s = s[keep]
    Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"])
    out = dict(date=d); i = DAYS.index(d)
    for nm, kk in EXP.items():                                                  # entries at 16:01-16:03, each expiry priced on its own
        if i + kk >= len(DAYS): continue
        ex = osi(DAYS[i + kk])
        for m in (961, 962, 963):
            g = Q[(Q.exp == ex) & (Q.qm == m) & (Q.ask > 0) & (Q.bid >= 0) & (Q.bid <= Q.ask)]
            c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = c.index.intersection(p.index)
            if len(ks):
                cm, pm = (c.bid + c.ask).reindex(ks) / 2, (p.bid + p.ask).reindex(ks) / 2; K0 = (cm - pm).abs().idxmin()
                out[nm] = dict(ex=ex, K=float(K0), ca=float(c.ask[K0]), pa=float(p.ask[K0]), mid=float(cm[K0] + pm[K0]), F=float(K0 + cm[K0] - pm[K0])); break
    out["exit"] = {}
    for xn, m in EXITS.items():                                                 # every row in the file: first row within 3 minutes after each stamp, per (exp, cp, K)
        x = Q[(Q.qm >= m) & (Q.qm <= m + 3)].sort_values("qm", kind="stable").drop_duplicates(["exp", "cp", "K"])
        out["exit"][xn] = {(e_, c_, float(k_)): (float(b) if np.isfinite(b) and b > 0 else 0.0, float(a) if np.isfinite(a) else np.nan)
                           for e_, c_, k_, b, a in zip(x.exp, x.cp, x.K, x.bid, x.ask)}
    return out


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    sd = a.std(ddof=1); return dict(n=int(len(a)), mean=float(a.mean()), t=float(a.mean() / (sd / np.sqrt(len(a)))), win=float((a > 0).mean()), median=float(np.median(a)),
                                    without_best_3=float(np.sort(a)[:-3].mean()))


def welch(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
    return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))) if len(a) > 2 and len(b) > 2 else float("nan")


if __name__ == "__main__":
    with Pool(4) as p: R = p.map(one, DAYS, chunksize=8)
    R = {r["date"]: r for r in R}; rows = []; drop = {}
    cnt = lambda k: drop.__setitem__(k, drop.get(k, 0) + 1)                     # noqa: E731
    for d in DAYS[:-1]:
        x = NEXT[d]; ev = "CPI" if x in EVT["CPI"] else ("NFP" if x in EVT["NFP"] else None)
        if (pd.Timestamp(x) - pd.Timestamp(d)).days != 1: cnt(f"not_one_night_{ev or 'control'}"); continue
        if d in HALF or x in HALF: cnt(f"half_day_{ev or 'control'}"); continue
        r = R[d]; row = dict(date=d, x=x, ev=ev or "CONTROL", both=bool(x in EVT["CPI"] and x in EVT["NFP"]))
        for e in EXP:
            if e not in r: cnt(f"{e}_no_entry_{ev or 'control'}"); continue
            z = r[e]; cost = z["ca"] + z["pa"]; row[e + "_cost"] = cost; row[e + "_mid"] = z["mid"]
            for xn in EXITS:
                bc, bp = R[x]["exit"][xn].get((z["ex"], "C", z["K"])), R[x]["exit"][xn].get((z["ex"], "P", z["K"]))
                v0 = (bc[0] if bc else 0.0) + (bp[0] if bp else 0.0)
                row[f"{e}_{xn}_legs0"] = (v0 - cost - 2 * COMM) / cost * 100                                   # a missing leg at $0 (bound)
                if bc is None or bp is None: cnt(f"{e}_{xn}_no_exit_row_{ev or 'control'}"); continue
                row[f"{e}_{xn}"] = (bc[0] + bp[0] - cost - 2 * COMM) / cost * 100
                if e == "E1" and np.isfinite(bc[1]) and np.isfinite(bp[1]) and bc[1] > 0 and bp[1] > 0:          # index at the exit from parity at the same strike
                    Fx = z["K"] + (bc[0] + bc[1]) / 2 - (bp[0] + bp[1]) / 2; row[f"ratio_{xn}"] = abs(Fx - z["F"]) / z["mid"]
        rows.append(row)
    T = pd.DataFrame(rows).set_index("date"); assert HO.keep(np.array([di(v) for v in T["x"]])).all()
    T.to_csv(os.path.join(OUT, "evs_sessions_v1.csv"))
    ev = T[T.ev != "CONTROL"]; ctl = T[T.ev == "CONTROL"]; res = dict(drops=drop, counts=T.ev.value_counts().to_dict(), both_cpi_nfp=int(T.both.sum()))
    for g, X in (("EVENT", ev), ("CPI", T[T.ev == "CPI"]), ("NFP", T[T.ev == "NFP"]), ("CONTROL", ctl)):
        res[g] = {}
        for c in [f"{e}_{xn}" for e in EXP for xn in EXITS] + [f"{e}_{xn}_legs0" for e in EXP for xn in EXITS] + [f"ratio_{xn}" for xn in EXITS]:
            if c not in X: continue
            a = st(X[c]); a["welch_t_vs_control"] = welch(X[c], ctl[c]) if g != "CONTROL" else None
            if g != "CONTROL": a["by_year"] = {y: [int(q.notna().sum()), float(q.mean())] for y, q in X[c].groupby(X.index.str[:4])}
            res[g][c] = a
        res[g]["median_cost_usd"] = float(X["E1_cost"].median() * 100) if "E1_cost" in X else None
    p = res["EVENT"]["E1_X0936"]; yrs = p.get("by_year", {})
    res["PASS"] = bool(p.get("mean", -1) > 0 and p.get("t", 0) >= 2 and p.get("welch_t_vs_control", 0) >= 2 and sum(1 for y in ("2022", "2023", "2024", "2025") if yrs.get(y, [0, -1])[1] > 0) >= 3)
    json.dump(res, open(os.path.join(OUT, "evs_result_v1.json"), "w"), indent=1, default=float); print("EVS_END", res["counts"], res["drops"])
