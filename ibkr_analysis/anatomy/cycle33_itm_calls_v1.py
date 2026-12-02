"""Cycle 33 (design: CYCLE_LOG_0dte_v1.md, "Cycle 33 design"; committed BEFORE the first run). The form, not the signal.
Cycle 32 showed the overnight drift after weak closes is real but small (about +0.1% of price; larger after a dip-buy signal), and that an
at-the-money next-day call wastes it on time value. This prices the SAME days as in-the-money next-day SPX calls, on the quotes already owned.
On day D with next session X (SPXW expiring X, bought at the 16:01 New York ask - first of 16:01-16:03 with a valid call and put at one strike -
sold at the 15:55 bid on X, first row 15:55-15:58; missing / NaN / <= 0 exit bid = $0; $2.60 a contract round trip):
  ATM   the strike where call mid and put mid are closest (as cycle 32 stage 2)
  ITM1  the listed call strike nearest to 1% below the forward (forward = ATM strike + call mid - put mid), valid ask at the same stamp
  ITM2  the same at 2% below
Groups of days: DIP = dip-buy v2.0 signal days (SPY rows of ~/dipq/plan.json); STACK-NEW = cycle 32 set U days with at least 3 leads up that are
not dip-buy days; CONTROL = every other day. Half days as D or X are left out; a strike with no row in X's file is dropped and counted.
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle33_itm_calls_v1.py"""
import glob, json, os
from multiprocessing import Pool
import numpy as np, pandas as pd

H = os.path.expanduser("~"); NY = "America/New_York"; COMM = 0.026; HERE = os.path.dirname(os.path.abspath(__file__)); FORMS = dict(ATM=0.0, ITM1=0.01, ITM2=0.02)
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
    if n1:                                                                      # entries for the options expiring on the next session
        for m in (961, 962, 963):
            g = Q[(Q.exp == osi(n1)) & (Q.qm == m) & (Q.ask > 0) & (Q.bid >= 0) & (Q.bid <= Q.ask)]
            c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = c.index.intersection(p.index)
            if len(ks):
                cm, pmid = (c.bid + c.ask).reindex(ks) / 2, (p.bid + p.ask).reindex(ks) / 2; K0 = (cm - pmid).abs().idxmin(); F = float(K0 + cm[K0] - pmid[K0])
                out.update(F=F, entry_min=m)
                for nm, off in FORMS.items():
                    K = float(K0) if off == 0 else float(c.index[np.argmin(np.abs(c.index.to_numpy() - F * (1 - off)))])
                    if off and abs(K - F * (1 - off)) > 0.003 * F: continue        # review fix 1: no listed strike within 0.3% of the target (big down days): the form is skipped and counted
                    out[nm] = [K, float(c.ask[K]), float(c.bid[K])]
                break
    x = Q[(Q.exp == osi(d)) & (Q.cp == "C") & (Q.qm >= 955) & (Q.qm <= 958)].sort_values("qm").drop_duplicates("K")     # exits of calls expiring today: first row 15:55-15:58
    out["exit_c"] = {float(k_): (float(b) if np.isfinite(b) and b > 0 else 0.0) for k_, b in zip(x.K, x.bid)}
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
        if "F" not in r: drop["no_entry"] += 1; continue
        row = dict(date=d, x=x, F=r["F"])
        for nm in FORMS:
            if nm not in r: drop[nm + "_no_strike_near_target"] = drop.get(nm + "_no_strike_near_target", 0) + 1; continue
            K, ask, bid_in = r[nm]; b = R[x]["exit_c"].get(K)
            if b is None: drop[nm + "_strike_not_in_exit_file"] = drop.get(nm + "_strike_not_in_exit_file", 0) + 1; continue      # review fix 2: counted per form (after a big rally the deep strike leaves the next file: winners lost, biases ITM2 down)
            row.update({nm + "_K": K, nm + "_ask": ask, nm + "_spread_pct_of_ask": (ask - bid_in) / ask * 100, nm + "_money_pct": (1 - K / r["F"]) * 100,
                        nm: (b - ask - COMM) / ask * 100, nm + "_idx": (b - ask - COMM) / r["F"] * 100})                 # return on premium (%), and the same P&L in % of the index
        rows.append(row)
    T = pd.DataFrame(rows).set_index("date")
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); dip = {v["date"] for v in P.values() if v["fund"] == "SPY"}
    G = pd.read_csv(os.path.join(H, "mm", "conf_v1", "cycle32_lead_days_cellU.csv")).set_index("date"); net = G.net.reindex(T.index).fillna(0)
    T["grp"] = np.where(T.index.isin(dip), "DIP", np.where(net >= 3, "STACK-NEW", "CONTROL")); T.to_csv(os.path.join(HERE, "cycle33_sessions_v1.csv"))
    res = dict(sessions=int(len(T)), drops=drop, days=T.grp.value_counts().to_dict()); ctl = T[T.grp == "CONTROL"]
    for grp in ("DIP", "STACK-NEW", "CONTROL"):
        X = T[T.grp == grp]; res[grp] = {}
        for nm in FORMS:
            a = st(X[nm]); a["welch_t_vs_control"] = round(welch(X[nm], ctl[nm]), 2) if grp != "CONTROL" else None; a["raw_welch"] = welch(X[nm], ctl[nm]) if grp != "CONTROL" else None
            a["pnl_pct_of_index"] = st(X[nm + "_idx"]); a["median_premium_usd"] = round(float(X[nm + "_ask"].median() * 100)); a["median_spread_pct_of_ask"] = round(float(X[nm + "_spread_pct_of_ask"].median()), 1)
            a["median_pct_in_the_money"] = round(float(X[nm + "_money_pct"].median()), 2)
            a["by_year"] = {y: [int(q.notna().sum()), round(float(q.mean()), 1)] for y, q in X[nm].groupby(X.index.str[:4])}
            if nm != "ATM": a["paired_minus_ATM_pct_of_index"] = st(X[nm + "_idx"] - X["ATM_idx"])
            res[grp][nm] = a
        print("\n== " + grp, flush=True); [print(nm, v, flush=True) for nm, v in res[grp].items()]
    for grp in ("DIP", "STACK-NEW"):
        a = res[grp]["ITM1"]; res["verdict_" + grp + "_ITM1"] = "FORWARD PAPER" if a.get("raw", [0, 0])[0] > 0 and a.get("raw", [0, 0])[1] >= 2 and a["raw_welch"] >= 2 else "closed in this form"
    print({k_: v for k_, v in res.items() if k_.startswith(("verdict", "drops", "days", "sessions"))}); json.dump(res, open(os.path.join(HERE, "cycle33_results_v1.json"), "w"), indent=1)
