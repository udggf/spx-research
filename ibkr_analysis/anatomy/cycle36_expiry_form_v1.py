"""Cycle 36 (design: CYCLE_LOG_0dte_v1.md, "Cycle 36 design"; committed BEFORE the first run). The expiry, on the same days.
Cycle 30 hinted that a call with a few days left, sold the next session, carried the overnight move with a gentler path than the next-day call.
This prices the SAME days at four expiries on the SPX quotes already owned (each file holds today and the next 5 sessions):
  E1 = expiring the next session X (cycle 29 / 33 form), E2 = one session later, E3 = two sessions later, E5 = four sessions later.
Each: SPXW call, at-the-money by put-call parity of ITS OWN expiry at the entry stamp, bought at the 16:01 New York ask on day D (first of
16:01-16:03 with a valid call and put at one strike), sold at the 15:55 bid on X (first row 15:55-15:58); missing / NaN / <= 0 bid = $0;
$2.60 a contract round trip. Groups: DIP = dip-buy v2.0 signal days; CONTROL = every other day. Half days as D or X are left out; a strike
with no row in X file is dropped and counted. Self-check: E1 must reproduce cycle 33 at-the-money line (DIP n 62, +43.66%).
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle36_expiry_form_v1.py"""
import glob, json, os
from multiprocessing import Pool
import numpy as np, pandas as pd

H = os.path.expanduser("~"); NY = "America/New_York"; COMM = 0.026; NLs = chr(10); HERE = os.path.dirname(os.path.abspath(__file__)); FORMS = dict(E1=1, E2=2, E3=3, E5=5)                                # sessions from D to the expiry
HALF = {"2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}
FILES = {}
for sub in ("friend2_spx", "friend_spx"):                                       # friend_spx wins where both exist (as cycles 29 and 32)
    for f in glob.glob(os.path.join(H, "mm", "gex", sub, "*.cbbo.parquet")): FILES[os.path.basename(f)[:10]] = f
DAYS = sorted(FILES); NEXT = {d: DAYS[i + 1] for i, d in enumerate(DAYS[:-1])}
osi = lambda d: d[2:4] + d[5:7] + d[8:10]                                       # noqa: E731


def one(d):
    Q = pd.read_parquet(FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin([955, 956, 957, 958, 961, 962, 963]) & (s.str[:6].str.strip() == "SPXW"); Q = Q[keep].copy(); s = s[keep]
    Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"])
    out = dict(date=d); n1 = NEXT.get(d)
    i = DAYS.index(d)
    for nm, kk in FORMS.items():                                                # entries: each expiry priced on its own
        if i + kk >= len(DAYS): continue
        ex = osi(DAYS[i + kk])
        for m in (961, 962, 963):
            g = Q[(Q.exp == ex) & (Q.qm == m) & (Q.ask > 0) & (Q.bid >= 0) & (Q.bid <= Q.ask)]
            c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = c.index.intersection(p.index)
            if len(ks):
                cm, pmid = (c.bid + c.ask).reindex(ks) / 2, (p.bid + p.ask).reindex(ks) / 2; K0 = (cm - pmid).abs().idxmin()
                out[nm] = [ex, float(K0), float(c.ask[K0]), float(c.bid[K0]), float(K0 + cm[K0] - pmid[K0])]; break
    x = Q[(Q.cp == "C") & (Q.qm >= 955) & (Q.qm <= 958)].sort_values("qm").drop_duplicates(["exp", "K"])               # exits, every expiry in the file: first row 15:55-15:58
    out["exit_c"] = {(e_, float(k_)): (float(b) if np.isfinite(b) and b > 0 else 0.0) for e_, k_, b in zip(x.exp, x.K, x.bid)}
    return out


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    return dict(n=int(len(a)), mean=round(float(a.mean()), 2), t=round(float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean()), 2), median=round(float(np.median(a)), 2),
                without_best_3=round(float(np.sort(a)[:-3].mean()), 2), raw=[float(a.mean()), float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a))))])


def welch(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
    return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))) if len(a) > 2 and len(b) > 2 else float("nan")


if __name__ == "__main__":
    with Pool(4) as p: R = p.map(one, DAYS, chunksize=8)
    R = {r["date"]: r for r in R}; rows = []; drop = dict(half_day=0, no_entry=0, strike_not_in_exit_file=0)
    for d in DAYS[:-1]:
        x = NEXT[d]; r = R[d]
        if d in HALF or x in HALF: drop["half_day"] += 1; continue
        if "E1" not in r: drop["no_entry"] += 1; continue
        row = dict(date=d, x=x)
        for nm in FORMS:
            if nm not in r: drop[nm + "_no_entry"] = drop.get(nm + "_no_entry", 0) + 1; continue
            ex, K, ask, bid_in, F = r[nm]; b = R[x]["exit_c"].get((ex, K))
            if b is None: drop[nm + "_strike_not_in_exit_file"] = drop.get(nm + "_strike_not_in_exit_file", 0) + 1; continue
            row.update({nm + "_ask": ask, nm + "_spread_pct_of_ask": (ask - bid_in) / ask * 100, nm: (b - ask - COMM) / ask * 100, nm + "_idx": (b - ask - COMM) / F * 100})
        rows.append(row)
    T = pd.DataFrame(rows).set_index("date")
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); dip = {v["date"] for v in P.values() if v["fund"] == "SPY"}
    T["grp"] = np.where(T.index.isin(dip), "DIP", "CONTROL"); T.to_csv(os.path.join(HERE, "cycle36_sessions_v1.csv"))
    res = dict(sessions=int(len(T)), drops=drop, days=T.grp.value_counts().to_dict()); ctl = T[T.grp == "CONTROL"]
    for grp in ("DIP", "CONTROL"):
        X = T[T.grp == grp]; res[grp] = {}
        for nm in FORMS:
            a = st(X[nm]); v = X[nm].dropna(); a["strength_mean_over_sd"] = round(float(v.mean() / v.std(ddof=1)), 3) if len(v) > 2 else None
            a["welch_t_vs_control"] = round(welch(X[nm], ctl[nm]), 2) if grp == "DIP" else None; a["pnl_pct_of_index"] = st(X[nm + "_idx"])
            a["median_premium_usd"] = round(float(X[nm + "_ask"].median() * 100)); a["median_spread_pct_of_ask"] = round(float(X[nm + "_spread_pct_of_ask"].median()), 1)
            a["by_year"] = {y: [int(q.notna().sum()), round(float(q.mean()), 1)] for y, q in X[nm].groupby(X.index.str[:4])}
            if nm != "E1":
                both = X[["E1", nm]].dropna(); a["same_days_as_E1"] = dict(n=int(len(both)), E1_strength=round(float(both.E1.mean() / both.E1.std(ddof=1)), 3), this_strength=round(float(both[nm].mean() / both[nm].std(ddof=1)), 3))
            res[grp][nm] = a
        print(NLs + "== " + grp, flush=True); [print(nm, v, flush=True) for nm, v in res[grp].items()]
    e1 = res["DIP"]["E1"]["strength_mean_over_sd"]
    for nm in ("E2", "E3", "E5"):
        a = res["DIP"][nm]; sd_ = a["same_days_as_E1"]
        res["verdict_" + nm] = ("BETTER FORM" if a.get("raw", [0, 0])[0] > 0 and a.get("raw", [0, 0])[1] >= 2 and a["welch_t_vs_control"] >= 2 and sd_["this_strength"] >= 1.25 * sd_["E1_strength"] else "not better than the next-day call")
    print({k_: v for k_, v in res.items() if k_.startswith(("verdict", "drops", "days", "sessions"))}); json.dump(res, open(os.path.join(HERE, "cycle36_results_v1.json"), "w"), indent=1)
