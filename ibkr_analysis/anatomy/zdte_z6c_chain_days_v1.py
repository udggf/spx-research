"""Z6c: the morning-after-fear same-day call on the fear next-days inside the owner's SPY chain year
(PREREG_2026-11-26_zdte-search_v1.md, section Z6c). train2:
  nice -n 10 ~/mm/venv/bin/python -I zdte_z6c_chain_days_v1.py <chain dir> <out dir> 2026-03-30 2026-03-31"""
import json, os, sys
import pandas as pd, pyarrow.dataset as ds, pyarrow.compute as pc

CH, OUT = sys.argv[1:3]; DAYS = sys.argv[3:]; os.makedirs(OUT, exist_ok=True); CO = 0.007; TOL = 2
LOG = open(os.path.join(OUT, "z6c.log"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def plus(hm, k):
    h, m = map(int, hm.split(":")); m += k; return f"{h + m // 60:02d}:{m % 60:02d}"


STAMPS = sorted({plus(t, k) for t in ("09:35", "09:36", "12:00", "15:55") for k in range(TOL + 1)})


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
    c = Q.loc[(hm, "C")]; p = Q.loc[(hm, "P")]; j = c.index.intersection(p.index)
    cm = (c.loc[j].bid_px_00 + c.loc[j].ask_px_00) / 2; pm = (p.loc[j].bid_px_00 + p.loc[j].ask_px_00) / 2
    k0 = (cm - pm).abs().idxmin(); return float(k0 + cm[k0] - pm[k0])


RES = []
for day in DAYS:
    Q = load(day); S = parity(Q, "09:35"); K = float(round(S)); e = quote(Q, "09:36", "C", K); S1 = parity(Q, "15:55")
    row = dict(day=day, S_0935=round(S, 2), K=K, paid=e[1], spread_pct=round(100 * (e[1] - e[0]) / ((e[0] + e[1]) / 2), 1), spy_bp=round(1e4 * (S1 / S - 1), 0))
    for nm, t in (("1200", "12:00"), ("1555", "15:55")):
        x = quote(Q, t, "C", K); row[f"bid_{nm}"] = x[0]; row[f"r_{nm}"] = round(100 * (x[0] - e[1] - 2 * CO) / e[1], 1)
    RES.append(row); P(row)
json.dump(RES, open(os.path.join(OUT, "z6c_result.json"), "w"), indent=1); P("done")
