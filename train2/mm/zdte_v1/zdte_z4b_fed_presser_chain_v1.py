"""Z4b: the straddle bought at 14:35 on Fed-decision days and sold at 15:55, on the Fed days of the owner's SPY chain year
(PREREG_2026-11-26_zdte-search_v1.md, section Z4b). train2:
  nice -n 10 ~/mm/venv/bin/python -I zdte_z4b_fed_presser_chain_v1.py <chain dir> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds, pyarrow.compute as pc

CH, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
CO = 0.007; TOL = 2
FED = ["2025-12-10", "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28"]
LOG = open(os.path.join(OUT, "z4b.log"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def plus(hm, k):
    h, m = map(int, hm.split(":")); m += k; return f"{h + m // 60:02d}:{m % 60:02d}"


MARKS = ["14:36", "15:00", "15:30", "15:55"]
STAMPS = sorted({plus(t, k) for t in ["14:35"] + MARKS for k in range(TOL + 1)})
days = sorted(f[:10] for f in os.listdir(os.path.join(CH, "options")) if f.endswith(".parquet"))
weds = [d for d in days if pd.Timestamp(d).day_of_week == 2 and d != "2026-10-30"]


def load(day):
    q = ds.dataset(os.path.join(CH, "options", f"{day}.parquet")).to_table(columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"],
                                                                         filter=pc.starts_with(ds.field("symbol"), f"SPY   {day[2:4]}{day[5:7]}{day[8:10]}")).to_pandas()
    ts = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York"); q["hm"] = ts.dt.strftime("%H:%M"); q = q[q.hm.isin(STAMPS)]
    q["right"] = q.symbol.str[12]; q["K"] = q.symbol.str[13:21].astype(int) / 1000; q = q[q.K % 1 == 0]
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


ROWS = []
for day in weds:
    Q = load(day); S = parity(Q, "14:35")
    if S is None:
        P(day, "no price at 14:35"); continue
    K = float(round(S)); c0, p0 = quote(Q, "14:36", "C", K), quote(Q, "14:36", "P", K)        # decision at 14:35, fill one minute later (as Z4)
    if c0 is None or p0 is None:
        P(day, "no entry quote"); continue
    paid = c0[1] + p0[1]; m0 = (c0[0] + c0[1] + p0[0] + p0[1]) / 2; row = dict(day=day, fed=day in FED, S=S, K=K, paid=paid)
    for mk in MARKS[1:]:
        c1, p1 = quote(Q, mk, "C", K), quote(Q, mk, "P", K); S1 = parity(Q, mk)
        if c1 is None or p1 is None:
            continue
        got = c1[0] + p1[0]; row.update({f"r_{mk}": (got - paid - 4 * CO) / paid, f"mid_{mk}": ((c1[0] + c1[1] + p1[0] + p1[1]) / 2 - m0) / m0, f"usd_{mk}": (got - paid - 4 * CO) * 100,
                                         f"move_{mk}": abs(S1 / S - 1) if S1 else np.nan})
    ROWS.append(row)
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z4b_trades.csv"), index=False)
RES = {}
for lab, m in (("Fed days", T.fed), ("other Wednesdays", ~T.fed)):
    g = T[m]; P(f"\n=== {lab}: {len(g)} days; straddle paid ${100 * g.paid.mean():.0f} ===")
    for mk in MARKS[1:]:
        x = g[f"r_{mk}"].dropna()
        RES[f"{lab}|{mk}"] = dict(n=int(len(x)), mean=round(100 * float(x.mean()), 2), median=round(100 * float(x.median()), 1), win=round(100 * float((x > 0).mean()), 1),
                                  mid=round(100 * float(g[f"mid_{mk}"].mean()), 2), usd=round(float(g[f"usd_{mk}"].mean()), 2), move_bp=round(1e4 * float(g[f"move_{mk}"].mean()), 1))
        s = RES[f"{lab}|{mk}"]; P(f"   sold {mk}: N {s['n']} mean {s['mean']:+.2f}% (median {s['median']:+.1f}%, mid {s['mid']:+.2f}%), ${s['usd']:+.2f} a straddle, winners {s['win']}%, SPY |move| {s['move_bp']} bp")
    if lab == "Fed days":
        for _, r in g.iterrows():
            P(f"      {r.day}: paid ${100 * r.paid:.0f}; sold 15:00 {100 * r.get('r_15:00', np.nan):+.1f}%, 15:30 {100 * r.get('r_15:30', np.nan):+.1f}%, 15:55 {100 * r.get('r_15:55', np.nan):+.1f}% (SPY moved {1e4 * r.get('move_15:55', np.nan):.0f} bp)")
json.dump(RES, open(os.path.join(OUT, "z4b_result.json"), "w"), indent=1); P("done")
