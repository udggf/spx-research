"""Cycle 38 (design: CYCLE_LOG_0dte_v1.md, "Cycle 38 design"; committed BEFORE the first run). The exit time, on the same days.
The overnight call after a dip-buy signal has so far been sold at 15:55 the next session. This prices the SAME days sold earlier in that session,
on the SPX quotes already owned.
On day D with next session X: SPXW call, at-the-money by put-call parity of its own expiry, bought at the 16:01 New York ask (first of
16:01-16:03 with a valid call and put at one strike); sold on X at the bid at 09:36, 10:30, 12:00 or 15:55 (first row within 3 minutes after
the stamp); missing / NaN / <= 0 bid = $0; $2.60 a contract round trip. Two expiries: E1 = expiring X, E2 = one session later.
Groups: DIP = dip-buy v2.0 signal days; CONTROL = every other day. Half days as D or X are left out; a strike with no row at the exit stamp is
dropped and counted per form. Self-check: the 15:55 lines must reproduce cycle 36 (E1 62 days +43.66%, E2 61 days +33.07%).
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle38_exit_time_v1.py"""
import glob, json, os
from multiprocessing import Pool
import numpy as np, pandas as pd

H = os.path.expanduser("~"); NY = "America/New_York"; COMM = 0.026; HERE = os.path.dirname(os.path.abspath(__file__)); NLs = chr(10)
EXP = dict(E1=1, E2=2); EXITS = dict(X0936=576, X1030=630, X1200=720, X1555=955); FORMS = [f"{e}_{x}" for e in EXP for x in EXITS]
HALF = {"2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}
FILES = {}
for sub in ("friend2_spx", "friend_spx"):                                       # friend_spx wins where both exist (as cycles 29-36)
    for f in glob.glob(os.path.join(H, "mm", "gex", sub, "*.cbbo.parquet")): FILES[os.path.basename(f)[:10]] = f
DAYS = sorted(FILES); NEXT = {d: DAYS[i + 1] for i, d in enumerate(DAYS[:-1])}
osi = lambda d: d[2:4] + d[5:7] + d[8:10]                                       # noqa: E731
STAMPS = [961, 962, 963] + [m + j for m in EXITS.values() for j in range(4)]


def one(d):
    Q = pd.read_parquet(FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin(STAMPS) & (s.str[:6].str.strip() == "SPXW"); Q = Q[keep].copy(); s = s[keep]
    Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"])
    out = dict(date=d); i = DAYS.index(d)
    for nm, kk in EXP.items():                                                  # entries at 16:01, each expiry priced on its own
        if i + kk >= len(DAYS): continue
        ex = osi(DAYS[i + kk])
        for m in (961, 962, 963):
            g = Q[(Q.exp == ex) & (Q.qm == m) & (Q.ask > 0) & (Q.bid >= 0) & (Q.bid <= Q.ask)]
            c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = c.index.intersection(p.index)
            if len(ks):
                cm, pmid = (c.bid + c.ask).reindex(ks) / 2, (p.bid + p.ask).reindex(ks) / 2; K0 = (cm - pmid).abs().idxmin()
                out[nm] = [ex, float(K0), float(c.ask[K0]), float(K0 + cm[K0] - pmid[K0])]; break
    out["exit"] = {}
    for xn, m in EXITS.items():                                                 # exits of every call in the file: first row within 3 minutes after each stamp
        x = Q[(Q.cp == "C") & (Q.qm >= m) & (Q.qm <= m + 3)].sort_values("qm").drop_duplicates(["exp", "K"])
        out["exit"][xn] = {(e_, float(k_)): (float(b) if np.isfinite(b) and b > 0 else 0.0) for e_, k_, b in zip(x.exp, x.K, x.bid)}
    return out


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    sd = a.std(ddof=1); return dict(n=int(len(a)), mean=round(float(a.mean()), 2), t=round(float(a.mean() / (sd / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean()), 2), median=round(float(np.median(a)), 2),
                                    without_best_3=round(float(np.sort(a)[:-3].mean()), 2), strength=round(float(a.mean() / sd), 3), raw=[float(a.mean()), float(a.mean() / (sd / np.sqrt(len(a))))])


def welch(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
    return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))) if len(a) > 2 and len(b) > 2 else float("nan")


if __name__ == "__main__":
    with Pool(4) as p: R = p.map(one, DAYS, chunksize=8)
    R = {r["date"]: r for r in R}; rows = []; drop = dict(half_day=0, no_entry=0)
    for d in DAYS[:-1]:
        x = NEXT[d]; r = R[d]
        if d in HALF or x in HALF: drop["half_day"] += 1; continue
        if "E1" not in r: drop["no_entry"] += 1; continue
        row = dict(date=d, x=x)
        for e in EXP:
            if e not in r: drop[e + "_no_entry"] = drop.get(e + "_no_entry", 0) + 1; continue
            ex, K, ask, F = r[e]
            for xn in EXITS:
                b = R[x]["exit"][xn].get((ex, K))
                if b is None: drop[f"{e}_{xn}_no_exit_row"] = drop.get(f"{e}_{xn}_no_exit_row", 0) + 1; continue
                row[f"{e}_{xn}"] = (b - ask - COMM) / ask * 100; row[f"{e}_{xn}_idx"] = (b - ask - COMM) / F * 100
            row[e + "_ask"] = ask
        rows.append(row)
    T = pd.DataFrame(rows).set_index("date")
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); dip = {v["date"] for v in P.values() if v["fund"] == "SPY"}
    T["grp"] = np.where(T.index.isin(dip), "DIP", "CONTROL"); T.to_csv(os.path.join(HERE, "cycle38_sessions_v1.csv"))
    res = dict(sessions=int(len(T)), drops=drop, days=T.grp.value_counts().to_dict()); ctl = T[T.grp == "CONTROL"]
    for grp in ("DIP", "CONTROL"):
        X = T[T.grp == grp]; res[grp] = {}
        for nm in FORMS:
            a = st(X[nm]); a["welch_t_vs_control"] = round(welch(X[nm], ctl[nm]), 2) if grp == "DIP" else None; a["pnl_pct_of_index"] = st(X[nm + "_idx"]).get("mean")
            base = nm[:3] + "X1555"
            if nm != base:
                both = X[[base, nm]].dropna(); a["same_days_as_1555_exit"] = dict(n=int(len(both)), strength_1555=round(float(both[base].mean() / both[base].std(ddof=1)), 3), strength_this=round(float(both[nm].mean() / both[nm].std(ddof=1)), 3))
            res[grp][nm] = a
        print(NLs + "== " + grp, flush=True); [print(nm, {k_: v for k_, v in a.items() if k_ != "raw"}, flush=True) for nm, a in res[grp].items()]
    for nm in FORMS:
        if nm.endswith("X1555"): continue
        a = res["DIP"][nm]; sd_ = a["same_days_as_1555_exit"]
        res["verdict_" + nm] = ("BETTER EXIT" if a.get("raw", [0, 0])[0] > 0 and a.get("raw", [0, 0])[1] >= 2 and welch(T[T.grp == "DIP"][nm], ctl[nm]) >= 2 and sd_["strength_this"] >= 1.25 * sd_["strength_1555"]
                                else "not better than the 15:55 exit")
    print({k_: v for k_, v in res.items() if k_.startswith(("verdict", "drops", "days", "sessions"))}); json.dump(res, open(os.path.join(HERE, "cycle38_results_v1.json"), "w"), indent=1)
