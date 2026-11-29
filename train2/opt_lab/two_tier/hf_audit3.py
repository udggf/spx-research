"""HF audit step 3: 2022 and 2023 files (0DTE subset, coverage, price adjustment), frictionless blind returns 2022-2024,
and the spread calibration from the 50 discovery nights of databento.db (<= 2026-01-14 only). Read-only on inputs."""
import math
import sqlite3
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet")
s["et"] = s.ts.dt.tz_convert("America/New_York"); s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["hm"] = s.et.dt.strftime("%H:%M")
st = s.set_index(["d", "hm"])["close"]

for y in (2022, 2023, 2024):
    out = rf"D:\0dte\two_tier\hf_0dte_{y}.parquet"
    if y != 2024:
        pf = pq.ParquetFile(rf"D:\0dte\market_data\hf_spy_options_{y}.parquet"); parts = []; tot = 0; tmin = tmax = None
        for i in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(i); tot += t.num_rows
            mm = pc.min_max(t["ts"]).as_py(); tmin = mm["min"] if tmin is None else min(tmin, mm["min"]); tmax = mm["max"] if tmax is None else max(tmax, mm["max"])
            parts.append(t.filter(pc.equal(pc.cast(t["ts"], pa.date32()), t["expiry"])))
        z = pa.concat_tables(parts).to_pandas(); del parts
        z["et"] = z.ts.dt.tz_convert("America/New_York"); z["d"] = z.et.dt.strftime("%Y-%m-%d"); z["hm"] = z.et.dt.strftime("%H:%M")
        z["exp"] = z.d
        z.drop(columns=["et"]).to_parquet(out, index=False)
        print(f"\n===== {y}: file rows {tot:,}, ts {tmin} .. {tmax}; 0DTE rows {len(z):,}")
    else:
        z = pd.read_parquet(out); print(f"\n===== {y}: 0DTE rows {len(z):,}")
    days = sorted(z.d.unique()); sd = sorted(d for d in s.d.unique() if d.startswith(str(y)))
    print("0DTE days", len(days), "of", len(sd), "stock trading days; by weekday:", pd.to_datetime(pd.Series(days)).dt.day_name().value_counts().to_dict())
    miss = [d for d in sd if d not in set(days)]
    print("trading days with no 0DTE expiry:", len(miss), "| first 0DTE day by weekday:", {w: g.min() for w, g in pd.Series(days).groupby(pd.to_datetime(pd.Series(days)).dt.day_name().values)})
    # adjustment / alignment: stock close vs option-implied spot
    c = z[z.right == "C"].set_index(["d", "hm", "strike"])["close"]; p = z[z.right == "P"].set_index(["d", "hm", "strike"])["close"]
    par = pd.concat([c.rename("c"), p.rename("p")], axis=1, join="inner").reset_index()
    par = par[(par.hm >= "10:00") & (par.hm <= "15:00")]; par["absd"] = (par.c - par.p).abs()
    atm = par.sort_values("absd").groupby(["d", "hm"]).first().reset_index(); atm["synth"] = atm.strike + atm.c - atm.p
    atm["stock"] = pd.MultiIndex.from_frame(atm[["d", "hm"]]).map(st); atm = atm.dropna(subset=["stock"]); atm["diff"] = atm.stock - atm.synth
    q = atm.groupby(atm.d.str[:7])["diff"].median()
    print(f"stock minus option-implied spot: median {atm['diff'].median():+.3f}, 1%..99% {atm['diff'].quantile(.01):+.3f}..{atm['diff'].quantile(.99):+.3f}; monthly medians min {q.min():+.3f} max {q.max():+.3f}")
    # coverage and frictionless blind returns on 0DTE days
    g = s[s.d.isin(days) & (s.hm >= "10:15") & (s.hm <= "14:45")][["d", "hm", "close", "et"]].copy(); g["K"] = g.close.round()
    px = z.set_index(["d", "hm", "strike", "right"])["close"]; px = px[~px.index.duplicated()]
    g["hm45"] = (g.et + pd.Timedelta(minutes=45)).dt.strftime("%H:%M")
    for rt in ("C", "P"):
        g[rt] = pd.MultiIndex.from_arrays([g.d, g.hm, g.K, [rt] * len(g)]).map(px)
        g[rt + "x"] = pd.MultiIndex.from_arrays([g.d, g.hm45, g.K, [rt] * len(g)]).map(px)
    print(f"ATM bar present 10:15-14:45: calls {g.C.notna().mean() * 100:.2f}% puts {g.P.notna().mean() * 100:.2f}%; exit bar present 45 min later: calls {g.Cx.notna().mean() * 100:.2f}% puts {g.Px.notna().mean() * 100:.2f}%")
    byd = g.groupby("d")[["C", "P"]].agg(lambda v: v.notna().mean()).min(axis=1)
    print("days with ATM coverage below 95%:", byd[byd < 0.95].round(2).to_dict())
    # exit bar missing is NOT random: is it missing more when the option has lost value?
    mv = (pd.MultiIndex.from_arrays([g.d, g.hm45]).map(st) - g.close)
    print(f"exit bar missing: calls when SPY fell >$1: {g.Cx.isna()[mv < -1].mean() * 100:.2f}% vs rose >$1: {g.Cx.isna()[mv > 1].mean() * 100:.2f}%; puts when SPY rose >$1: {g.Px.isna()[mv > 1].mean() * 100:.2f}% vs fell >$1: {g.Px.isna()[mv < -1].mean() * 100:.2f}%")
    for rt in ("C", "P"):
        ok = g[g[rt].notna() & g[rt + "x"].notna() & (g[rt] >= 0.25)]
        r = (ok[rt + "x"] - ok[rt]) / ok[rt] * 100
        nightly = r.groupby(ok.d).mean()
        print(f"blind {rt} trade-close to trade-close 45m, no costs: mean {r.mean():+.2f}% (night-mean {nightly.mean():+.2f}%, t {nightly.mean() / (nightly.std() / math.sqrt(len(nightly))):+.2f}), median premium ${ok[rt].median():.2f}")

# ---- spread calibration on the 50 discovery nights of databento.db (hard cap 2026-01-14) ----
print("\n===== OPRA spread calibration, discovery nights only =====")
fac = pd.read_csv(r"D:\0dte\factors.csv", usecols=["night", "time_et", "set", "spy"])
fac = fac[(fac["set"] == "discovery") & (fac.night <= "2026-01-14") & (fac.time_et >= "10:15") & (fac.time_et <= "14:45")]
assert fac.night.max() <= "2026-01-14"
conn = sqlite3.connect("file:D:/0dte/databento/databento.db?mode=ro", uri=True)
print("distinct data_type on a sample contract-day:", conn.execute("select data_type, count(*) from quotes where received_us between ? and ? group by 1", (int(pd.Timestamp('2025-11-04 15:00', tz='UTC').timestamp() * 1e6), int(pd.Timestamp('2025-11-04 15:02', tz='UTC').timestamp() * 1e6))).fetchall())
rows = []
for night, g in fac.groupby("night"):
    cids = {(float(k), r): c for c, k, r in conn.execute("select con_id,strike,option_right from contracts where symbol='SPY' and expiry=?", (night.replace("-", ""),))}
    for _, r in g.iloc[::5].iterrows():
        us = int(pd.Timestamp(f"{night} {r.time_et}", tz="America/New_York").timestamp() * 1e6); K = float(round(r.spy))
        for off in (0, 1, 2):
            for rt in ("C", "P"):
                k = K + off if rt == "C" else K - off
                cid = cids.get((k, rt))
                q = conn.execute("select bid,ask from quotes where con_id=? and received_us<=? and received_us>=? and data_type=1 and bid is not null and ask is not null order by received_us desc limit 1", (cid, us, us - 120_000_000)).fetchone() if cid else None
                if q and q[1] > 0 and q[1] >= q[0]:
                    rows.append((night, r.time_et, rt, off, q[0], q[1]))
q = pd.DataFrame(rows, columns=["night", "t", "right", "otm", "bid", "ask"]); q["sp"] = q.ask - q.bid; q["mid"] = (q.ask + q.bid) / 2; q["half_pct"] = q.sp / 2 / q.mid * 100
print("nights", q.night.nunique(), "quotes", len(q))
a = q[q.otm == 0]
print(f"ATM spread $: median {a.sp.median():.3f}, mean {a.sp.mean():.4f}, p90 {a.sp.quantile(.9):.3f}, p99 {a.sp.quantile(.99):.3f}, max {a.sp.max():.2f}; share wider than 1 cent {(a.sp > 0.0101).mean() * 100:.1f}%, wider than 2 cents {(a.sp > 0.0201).mean() * 100:.1f}%")
a = a.assign(hr=a.t.str[:2])
print("ATM half-spread as % of mid by hour:", a.groupby("hr").half_pct.agg(["median", "mean"]).round(2).to_dict("index"))
print("ATM half-spread % by premium bucket:", a.groupby(pd.cut(a.mid, [0, .5, 1, 2, 4, 50])).half_pct.agg(["median", "mean", "count"]).round(2).to_dict("index"))
print("by strikes out of the money (0,1,2): mean spread $", q.groupby("otm").sp.mean().round(4).to_dict(), "mean half-spread %", q.groupby("otm").half_pct.mean().round(2).to_dict())
