#!/usr/bin/env python3
"""PREREG_2026-12-06_release-day-follow-option_v1.md: on CPI / NFP release days buy the same-day SPXW ATM option in the direction of the move from the prior 15:59
level to 09:36 (parity of the options expiring that day), at the 09:37-09:39 ask; sell at the bid after 10:06 (info 10:36, 15:55). Control = every other session.
Quote handling follows cycle 38 (cycle 33's reviewed code). Writes rdf/rdf_result_v1.json."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
H = os.path.expanduser("~"); NY = "America/New_York"; COMM = 0.026; OUT = os.path.join(HERE, "rdf"); os.makedirs(OUT, exist_ok=True)
EXITS = dict(X1006=606, X1036=636, X1555=955)
HALF = {"2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28"}
FILES = {}
for sub in ("friend2_spx", "friend_spx"):                                       # friend_spx wins where both exist (as cycles 29-41)
    for f in glob.glob(os.path.join(H, "mm", "gex", sub, "*.cbbo.parquet")): FILES[os.path.basename(f)[:10]] = f
LASTDAY = "2025-11-19"; DAYS = sorted(d for d in FILES if "2022-05-02" <= d <= LASTDAY)                    # review 1, 6: keep() margin starts 20 Nov 2025; nothing later is opened
di = lambda d: int(d.replace("-", ""))                                                                     # noqa: E731
assert HO.keep(np.array([di(d) for d in DAYS])).all(); HO.refuse(np.array([di(d) for d in DAYS]), "rdf files")
PREV = {DAYS[i + 1]: d for i, d in enumerate(DAYS[:-1])}; NEXT = {d: x for x, d in PREV.items()}
osi = lambda d: d[2:4] + d[5:7] + d[8:10]                                       # noqa: E731
STAMPS = [959, 576, 577, 578, 579] + [m + j for m in EXITS.values() for j in range(4)]
NYSE_HOL = ["2022-05-30", "2022-06-20", "2022-07-04", "2022-09-05", "2022-11-24", "2022-12-26", "2023-01-02", "2023-01-16", "2023-02-20", "2023-04-07", "2023-05-29",
            "2023-06-19", "2023-07-04", "2023-09-04", "2023-11-23", "2023-12-25", "2024-01-01", "2024-01-15", "2024-02-19", "2024-03-29", "2024-05-27", "2024-06-19",
            "2024-07-04", "2024-09-02", "2024-11-28", "2024-12-25", "2025-01-01", "2025-01-09", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26", "2025-06-19",
            "2025-07-04", "2025-09-01"]                                         # NYSE full closures in the window (a wrong entry only shows up as a counted gap)
MAC = json.load(open(os.path.join(H, "mm", "gex", "cal", "macro_2021_2026.json"))); EVT = {k: {e["date"] for e in MAC if e["kind"] == k} for k in ("CPI", "NFP")}


def valid(g): return g[(g.ask > 0) & (g.bid >= 0) & (g.bid <= g.ask)]


def level(Q, ex, m):
    g = valid(Q[(Q.exp == ex) & (Q.qm == m)]); c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = c.index.intersection(p.index)
    if len(ks) < 3: return None                                                  # review 4: at least 3 strikes for a level
    cm, pm = (c.bid + c.ask).reindex(ks) / 2, (p.bid + p.ask).reindex(ks) / 2; k5 = (cm - pm).abs().sort_values(kind="stable").index[:5]
    return float(np.median(np.array(k5) + cm[k5].to_numpy() - pm[k5].to_numpy()))


def one(d):
    Q = pd.read_parquet(FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin(STAMPS) & (s.str[:6].str.strip() == "SPXW"); Q = Q[keep].copy(); s = s[keep]
    Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"])
    out = dict(date=d, close=level(Q, osi(NEXT[d]), 959) if d in NEXT else None, morning=level(Q, osi(d), 576))      # close: options expiring on the next session
    if out["morning"] is None or d not in PREV: return out
    out["trade"] = {}
    for cp in ("C", "P"):                                                       # both sides prepared; the side is chosen later from the two levels
        g = valid(Q[(Q.exp == osi(d)) & (Q.qm == 576) & (Q.cp == cp)])
        if not len(g): continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - out["morning"])))])
        e = valid(Q[(Q.exp == osi(d)) & (Q.cp == cp) & (Q.K == K) & Q.qm.isin([577, 578, 579])]).sort_values("qm", kind="stable")
        if not len(e): continue
        r = dict(K=K, ask=float(e.ask.iloc[0]), entry_qm=int(e.qm.iloc[0]))
        for xn, m in EXITS.items():
            x = Q[(Q.exp == osi(d)) & (Q.cp == cp) & (Q.K == K) & (Q.qm >= m) & (Q.qm <= m + 3)].sort_values("qm", kind="stable")
            r[xn] = None if not len(x) else (float(x.bid.iloc[0]) if np.isfinite(x.bid.iloc[0]) and x.bid.iloc[0] > 0 else 0.0)
        out["trade"][cp] = r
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
    for k in EVT: drop[f"no_file_{k}"] = sum(1 for x in EVT[k] if DAYS[1] <= x <= LASTDAY and x not in PREV)          # review 2
    cnt = lambda k: drop.__setitem__(k, drop.get(k, 0) + 1)                     # noqa: E731
    for x in DAYS[1:]:
        d = PREV[x]; ev = "CPI" if x in EVT["CPI"] else ("NFP" if x in EVT["NFP"] else "CONTROL")
        if x in HALF or d in HALF: cnt(f"half_day_{ev}"); continue                          # review 3: half day as D or X
        if np.busday_count(d, x, holidays=NYSE_HOL) > 1: cnt(f"gap_{ev}"); continue                     # review 2: a missing session file
        c0, m0 = R[d].get("close"), R[x].get("morning")
        if c0 is None or m0 is None: cnt(f"no_level_{ev}"); continue
        if m0 == c0: cnt(f"no_move_{ev}"); continue
        cp = "C" if m0 > c0 else "P"; tr = R[x].get("trade", {}).get(cp)
        if tr is None: cnt(f"no_entry_{ev}"); continue
        row = dict(date=x, ev=ev, both=bool(x in EVT["CPI"] and x in EVT["NFP"]), side=cp, move_pct=(m0 / c0 - 1) * 100, ask=tr["ask"], entry_qm=tr["entry_qm"])
        for xn in EXITS:
            b = tr[xn]; row[xn + "_at0"] = ((b or 0.0) - tr["ask"] - COMM) / tr["ask"] * 100
            if b is None: cnt(f"{xn}_no_exit_row_{ev}"); continue
            row[xn] = (b - tr["ask"] - COMM) / tr["ask"] * 100
        rows.append(row)
    T = pd.DataFrame(rows).set_index("date"); assert HO.keep(np.array([di(v) for v in T.index])).all(); T.to_csv(os.path.join(OUT, "rdf_sessions_v1.csv"))
    rel = T[T.ev != "CONTROL"]; ctl = T[T.ev == "CONTROL"]; res = dict(drops=drop, counts=T.ev.value_counts().to_dict(), both_cpi_nfp=int(T.both.sum()))
    for g, X in (("RELEASE", rel), ("CPI", T[T.ev == "CPI"]), ("NFP", T[T.ev == "NFP"]), ("RELEASE_calls", rel[rel.side == "C"]), ("RELEASE_puts", rel[rel.side == "P"]), ("CONTROL", ctl)):
        res[g] = {"median_premium_usd": float(X.ask.median() * 100) if len(X) else None, "median_abs_move_pct": float(X.move_pct.abs().median()) if len(X) else None}
        for c in list(EXITS) + [xn + "_at0" for xn in EXITS]:
            a = st(X[c]) if c in X else dict(n=0); a["welch_t_vs_control"] = welch(X[c], ctl[c]) if g != "CONTROL" and c in X else None
            if g != "CONTROL" and c in X: a["by_year"] = {y: [int(q.notna().sum()), float(q.mean())] for y, q in X[c].groupby(X.index.str[:4])}
            res[g][c] = a
    p = res["RELEASE"]["X1006"]; yrs = p.get("by_year", {})
    res["PASS"] = bool(p.get("mean", -1) > 0 and p.get("without_best_3", -1) > 0 and p.get("t", 0) >= 2 and (p.get("welch_t_vs_control") or 0) >= 2 and sum(1 for y in ("2022", "2023", "2024", "2025") if yrs.get(y, [0, -1])[1] > 0) >= 3)
    json.dump(res, open(os.path.join(OUT, "rdf_result_v1.json"), "w"), indent=1, default=float); print("RDF_END", res["counts"], res["drops"])
