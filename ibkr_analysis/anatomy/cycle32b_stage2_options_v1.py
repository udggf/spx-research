"""Cycle 32 stage 2 (design: CYCLE_LOG_0dte_v1.md, "Cycle 32 design" reading rule + "Cycle 32 stage 2 addendum"; committed BEFORE the first run).
Stage 1 found that end-of-day leads persist in set U (each event alone). This prices set U's lead days as next-day SPX options on real quotes.
Lead days: ~/mm/conf_v1/cycle32_lead_days_cellU.csv (date D, net = number of leads up minus down, dir = its sign), written by stage 1 with the
leads chosen on the 60 months before each month only. Quotes: SPXW cbbo-1m, 2 May 2022 - 25 Nov 2026 (the files cycle 29 used).
Trade on day D with next session X: the SPXW option expiring X, at-the-money by put-call parity, bought at the 16:01 New York ask (first of
16:01-16:03 with a valid call and put at one strike; the signal needs the 16:00 close), sold at the 15:55 bid on X (first row 15:55-15:58).
A call if the leads point up, a put if down. Missing / NaN / <= 0 exit bid = $0. $2.60 a contract round trip. Half days (13:00 closes) as D or X
are left out and counted; a strike with no row in X's file (outside its range after a big move) is dropped and counted, as in cycle 29.
Lines:  PRIMARY  every lead day (call or put by its direction)          control = the call on every day with no lead
        SECONDARY (written before pricing, after stage 1 was seen): stack days (net >= 3), split into days that are dip-buy v2.0 signal days
                  (already priced in cycle 29: not new evidence) and days that are not (new evidence)
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle32b_stage2_options_v1.py"""
import glob, json, os
from multiprocessing import Pool
import numpy as np, pandas as pd

H = os.path.expanduser("~"); NY = "America/New_York"; COMM = 0.026; HERE = os.path.dirname(os.path.abspath(__file__))
HALF = {"2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}        # review: 2 July 2026 was a full session
FILES = {}
for sub in ("friend2_spx", "friend_spx"):                                       # friend_spx wins where both exist (as cycle 29)
    for f in glob.glob(os.path.join(H, "mm", "gex", sub, "*.cbbo.parquet")): FILES[os.path.basename(f)[:10]] = f
DAYS = sorted(FILES); NEXT = {d: DAYS[i + 1] for i, d in enumerate(DAYS[:-1])}
osi = lambda d: d[2:4] + d[5:7] + d[8:10]                                       # noqa: E731


def one(d):
    Q = pd.read_parquet(FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin([955, 956, 957, 958, 961, 962, 963]) & (s.str[:6].str.strip() == "SPXW"); Q = Q[keep].copy(); s = s[keep]
    Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"])
    out = dict(date=d); n1 = NEXT.get(d)
    if n1:                                                                      # entry for the option expiring on the next session
        for m in (961, 962, 963):
            g = Q[(Q.exp == osi(n1)) & (Q.qm == m) & (Q.ask > 0) & (Q.bid >= 0) & (Q.bid <= Q.ask)]
            c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = c.index.intersection(p.index)
            if len(ks):
                K = ((c.bid + c.ask).reindex(ks) / 2 - (p.bid + p.ask).reindex(ks) / 2).abs().idxmin()
                out.update(K=float(K), call_ask=float(c.ask[K]), put_ask=float(p.ask[K]), entry_min=m); break
    x = Q[(Q.exp == osi(d)) & (Q.qm >= 955) & (Q.qm <= 958)].sort_values("qm").drop_duplicates(["cp", "K"])     # exits of options expiring today: first row 15:55-15:58
    bid = np.where(np.isfinite(x.bid) & (x.bid > 0), x.bid, 0.0)
    out["exit_c"] = {float(k_): float(b) for k_, b, cp in zip(x.K, bid, x.cp) if cp == "C"}; out["exit_p"] = {float(k_): float(b) for k_, b, cp in zip(x.K, bid, x.cp) if cp == "P"}
    return out


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    return dict(n=int(len(a)), mean_pct=round(float(a.mean()), 1), t=round(float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean()), 2),
                median_pct=round(float(np.median(a)), 1), without_best_3=round(float(np.sort(a)[:-3].mean()), 1), raw=[float(a.mean()), float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a))))])


def welch(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
    return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))) if len(a) > 2 and len(b) > 2 else float("nan")


if __name__ == "__main__":
    with Pool(4) as p: R = p.map(one, DAYS, chunksize=8)
    R = {r["date"]: r for r in R}; rows = []; drop = dict(half_day=0, no_entry=0, strike_not_in_exit_file=0)
    for d in DAYS[:-1]:
        x = NEXT[d]; r = R[d]
        if d in HALF or x in HALF: drop["half_day"] += 1; continue
        if "K" not in r: drop["no_entry"] += 1; continue
        bc, bp = R[x]["exit_c"].get(r["K"]), R[x]["exit_p"].get(r["K"])
        if bc is None or bp is None: drop["strike_not_in_exit_file"] += 1; continue
        rows.append(dict(date=d, x=x, K=r["K"], call_ask=r["call_ask"], put_ask=r["put_ask"], call=(bc - r["call_ask"] - COMM) / r["call_ask"] * 100, put=(bp - r["put_ask"] - COMM) / r["put_ask"] * 100))
    T = pd.DataFrame(rows).set_index("date")
    G = pd.read_csv(os.path.join(H, "mm", "conf_v1", "cycle32_lead_days_cellU.csv")).set_index("date"); T["net"] = G.net.reindex(T.index).fillna(0).astype(int); T["dir"] = np.sign(T.net)
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); T["dip"] = T.index.isin({v["date"] for v in P.values() if v["fund"] == "SPY"})
    T["lead_trade"] = np.where(T.dir > 0, T.call, np.where(T.dir < 0, T.put, np.nan)); T.to_csv(os.path.join(HERE, "cycle32b_sessions_v1.csv"))
    ctl = T[T.dir == 0].call; res = dict(sessions=int(len(T)), drops=drop, median_call_premium_usd=round(float(T.call_ask.median() * 100)), control_call_on_days_with_no_lead=st(ctl))
    L = T[T.dir != 0]; res["PRIMARY every lead day"] = dict(**st(L.lead_trade), welch_t_vs_control=round(welch(L.lead_trade, ctl), 2), calls=st(L[L.dir > 0].call), puts=st(L[L.dir < 0].put),
                                                           by_year={y: [int(len(q)), round(float(q.mean()), 1)] for y, q in L.lead_trade.groupby(L.index.str[:4])})
    S3 = T[T.net >= 3]; other = T[T.net < 3].call
    res["SECONDARY stack days (net >= 3), call"] = dict(**st(S3.call), welch_t_vs_all_other_days=round(welch(S3.call, other), 2),
                                                         dip_buy_signal_days_already_priced=st(S3[S3.dip].call), new_days_not_dip_buy_signals=st(S3[~S3.dip].call),
                                                         new_days_welch_t_vs_all_other_days=round(welch(S3[~S3.dip].call, other), 2),
                                                         by_year={y: [int(len(q)), round(float(q.mean()), 1)] for y, q in S3.call.groupby(S3.index.str[:4])})
    res["all days, call / put (information)"] = dict(call=st(T.call), put=st(T.put))
    pm = res["PRIMARY every lead day"]
    res["verdict_primary"] = "FORWARD PAPER" if pm["raw"][0] > 0 and pm["raw"][1] >= 2 and welch(L.lead_trade, ctl) >= 2 else "closed in this form"
    for k_, v in res.items(): print(k_, v, flush=True)
    json.dump(res, open(os.path.join(HERE, "cycle32b_results_v1.json"), "w"), indent=1)
