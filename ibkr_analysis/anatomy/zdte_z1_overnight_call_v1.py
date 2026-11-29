"""Z1: the overnight drift with a next-day in-the-money call (PREREG_2026-11-26_zdte-search_v1.md, section Z1). SPY chain Nov 2025 - Oct 2026.
train2:  nice -n 10 ~/mm/venv/bin/python -I zdte_z1_overnight_call_v1.py <chain dir> <flags json> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds, pyarrow.compute as pc

CH, FLAGS, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
COMM = 0.007; TOL = 2; ENTRY = "15:55"; SPOT = "15:54"; EXITS = ["09:35", "09:31", "10:00"]; MULTS = {"ITM1": 0.99, "ATM": 1.00, "ITM2": 0.98}
LOG = open(os.path.join(OUT, "z1.log"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


F = json.load(open(FLAGS))
days = sorted(f[:10] for f in os.listdir(os.path.join(CH, "options")) if f.endswith(".parquet")); days = [d for d in days if d != "2026-10-30"]


def plus(hm, k):
    h, m = map(int, hm.split(":")); m += k; return f"{h + m // 60:02d}:{m % 60:02d}"


def load(day, exp, times):
    t = ds.dataset(os.path.join(CH, "options", f"{day}.parquet")).to_table(columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"],
                                                                         filter=pc.starts_with(ds.field("symbol"), f"SPY   {exp[2:4]}{exp[5:7]}{exp[8:10]}"))
    q = t.to_pandas(); ts = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York")
    q["hm"] = ts.dt.strftime("%H:%M"); q = q[q.hm.isin(times)]
    q["right"] = q.symbol.str[12]; q["K"] = q.symbol.str[13:21].astype(int) / 1000
    q = q[(q.K % 1 == 0)]
    ok = q.bid_px_00.notna() & q.ask_px_00.notna() & (q.ask_px_00 > 0) & (q.bid_px_00 >= 0) & (q.bid_px_00 <= q.ask_px_00)
    return q[ok].drop_duplicates(["hm", "right", "K"]).set_index(["hm", "right", "K"])[["bid_px_00", "ask_px_00"]].sort_index()


def quote(Q, hm0, right, K):
    for k in range(TOL + 1):
        try:
            b, a = Q.loc[(plus(hm0, k), right, K)].values
            return float(b), float(a)
        except KeyError:
            continue
    return None


def parity(Q, hm):
    try:
        c = Q.loc[(hm, "C")]; p = Q.loc[(hm, "P")]
    except KeyError:
        return None
    j = c.index.intersection(p.index)
    if not len(j):
        return None
    cm = (c.loc[j].bid_px_00 + c.loc[j].ask_px_00) / 2; pm = (p.loc[j].bid_px_00 + p.loc[j].ask_px_00) / 2
    k0 = (cm - pm).abs().idxmin(); return float(k0 + cm[k0] - pm[k0])


ROWS = []; DROP = dict(no_spot=0, no_entry=0, no_exit=0)
for a, b in zip(days[:-1], days[1:]):
    try:
        QE = load(a, b, [SPOT] + [plus(ENTRY, k) for k in range(TOL + 1)])
        QX = load(b, b, sorted({plus(e, k) for e in EXITS for k in range(TOL + 1)}))
    except Exception as e:
        P(a, "load error", repr(e)[:100]); continue
    S = parity(QE, SPOT); S0 = parity(QE, ENTRY)
    if S is None or S0 is None:
        DROP["no_spot"] += 1; continue
    f = F.get(a, {}); ks = np.array(sorted(QE.loc[(ENTRY, "C")].index)) if (ENTRY, "C") in QE.index.droplevel(2).unique() else np.array([])
    if not len(ks):
        DROP["no_entry"] += 1; continue
    base = dict(day=a, exp=b, up=bool(f.get("up")), ibs=f.get("ibs"), weak=bool(f.get("up") and f.get("ibs") is not None and f["ibs"] < 0.20), ibs_known=f.get("ibs") is not None,
                fri=pd.Timestamp(a).dayofweek == 4, S0=S0)
    for cell, m in MULTS.items():
        K = float(ks[np.argmin(np.abs(ks - m * S))]); e = quote(QE, ENTRY, "C", K)
        if e is None or e[1] < 0.05:
            DROP["no_entry"] += (cell == "ITM1"); continue
        for ex in EXITS:
            x = quote(QX, ex, "C", K); S1 = parity(QX, ex) or parity(QX, plus(ex, 1))
            if x is None or S1 is None:
                DROP["no_exit"] += (cell == "ITM1" and ex == "09:35"); continue
            m0, m1 = (e[0] + e[1]) / 2, (x[0] + x[1]) / 2
            ROWS.append(dict(base, cell=cell, exit=ex, K=K, ask0=e[1], bid0=e[0], bid1=x[0], ask1=x[1], S1=S1, spy_move=S1 / S0 - 1, pnl=(x[0] - e[1] - 2 * COMM) * 100,
                             ret=(x[0] - e[1] - 2 * COMM) / e[1], pnl_mid=(m1 - m0) * 100, tv0=m0 - max(S0 - K, 0), tv1=m1 - max(S1 - K, 0), spread0=e[1] - e[0], spread1=x[1] - x[0]))
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z1_trades.csv"), index=False)
rng = np.random.default_rng(26)


def stats(g):
    x = g.pnl.values.astype(float)
    if len(x) < 8:
        return None
    bm = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); cum = np.cumsum(x)
    h1, h2 = g[g.day <= "2026-04-30"].pnl.values, g[g.day >= "2026-05-01"].pnl.values
    wo2 = lambda v: float(np.sort(v)[:-2].mean()) if len(v) > 3 else float("nan")
    mon = g.groupby(g.day.str[:7]).pnl.mean()
    return dict(n=int(len(x)), mean=round(float(x.mean()), 2), median=round(float(np.median(x)), 2), win=round(100 * float((x > 0).mean()), 1), lb95=round(float(np.percentile(bm, 5)), 2),
                lb975=round(float(np.percentile(bm, 2.5)), 2), h1=round(float(h1.mean()), 2) if len(h1) else None, h2=round(float(h2.mean()), 2) if len(h2) else None,
                wo2_h1=round(wo2(h1), 2), wo2_h2=round(wo2(h2), 2), months_pos=int((mon > 0).sum()), months=int(len(mon)), worst=round(float(x.min()), 0), best=round(float(x.max()), 0),
                maxdd=round(float((np.maximum.accumulate(np.maximum(cum, 0)) - cum).max()), 0), total=round(float(x.sum()), 0), mid=round(float(g.pnl_mid.mean()), 2),
                ret_pct=round(100 * float(g.ret.mean()), 2), cost_ct=round(100 * float(g.ask0.mean()), 0), spy_move_bp=round(1e4 * float(g.spy_move.mean()), 2),
                spy_usd=round(100 * float((g.S1 - g.S0).mean()), 2), tv0=round(float(g.tv0.mean()), 3), tv1=round(float(g.tv1.mean()), 3), spr0=round(float(g.spread0.mean()), 3), spr1=round(float(g.spread1.mean()), 3))


RES = dict(drops=DROP, pairs=len(days) - 1)
P(f"night pairs {len(days) - 1}; drops {DROP}")
SETS = {"G uptrend, all nights": T.up, "W weak close in an uptrend (to 9 Jul 2026)": T.weak, "uptrend, not a weak close (to 9 Jul 2026)": T.up & T.ibs_known & ~T.weak, "every night (reference)": T.up | ~T.up}
for sn, sm in SETS.items():
    P(f"\n=== {sn} ===")
    for cell in MULTS:
        for ex in EXITS:
            g = T[sm & (T.cell == cell) & (T.exit == ex)]; s = stats(g); RES[f"{sn}|{cell}|{ex}"] = s
            if s:
                P(f"   {cell:5s} exit {ex}: N {s['n']:3d} win {s['win']:5.1f}% | ${s['mean']:+7.2f} a contract (median {s['median']:+7.2f}, mid ${s['mid']:+7.2f}), {s['ret_pct']:+5.2f}% of ${s['cost_ct']:,.0f} | bound95 {s['lb95']:+7.2f} | halves {s['h1']} / {s['h2']} | "
                  f"wo2 {s['wo2_h1']} / {s['wo2_h2']} | months+ {s['months_pos']}/{s['months']} | worst {s['worst']:+.0f} best {s['best']:+.0f} maxDD {s['maxdd']:,.0f} | SPY {s['spy_move_bp']:+.2f} bp = ${s['spy_usd']:+.2f} per 100 sh | "
                  f"time value {s['tv0']} -> {s['tv1']} | spread {s['spr0']} / {s['spr1']}")
pr = RES["G uptrend, all nights|ITM1|09:35"]; w = RES["W weak close in an uptrend (to 9 Jul 2026)|ITM1|09:35"]
lead = bool(pr and pr["h1"] > 0 and pr["h2"] > 0 and pr["lb95"] > 0 and pr["wo2_h1"] > 0 and pr["wo2_h2"] > 0 and pr["months_pos"] >= 8)
leadw = bool(w and w["h1"] is not None and w["h2"] is not None and w["h1"] > 0 and w["h2"] > 0 and w["lb975"] > 0 and w["wo2_h1"] > 0 and w["wo2_h2"] > 0)
RES["PRIMARY_LEAD"] = lead; RES["W_LEAD"] = leadw
P(f"\nPRIMARY (G, 1% ITM, 09:35) LEAD: {lead}; W (weak close) LEAD: {leadw}")
json.dump(RES, open(os.path.join(OUT, "z1_result.json"), "w"), indent=1, default=str); P("done")
