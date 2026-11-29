"""Plan for a Databento pull of INTRADAY (1-minute) quotes of the exact SPY calls used by the Dip-buy calls v2.0 trades, entries 2016-2025,
from the entry day to the last allowed day (10 trading days or expiry). Owner 25 Nov 2026: exits must be checkable at any time of day.
Same plan format as databento_opra_spx_dipbuy_v1.py (its downloader is reused with --plan). Laptop, no key, nothing requested.
py -3.14 -I -X utf8 spy_plan_intraday_v2trades_v1.py <anatomy dir> <spy option parquet> <out plan json>"""
import io, contextlib, json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A, OPT, OUT = sys.argv[1:4]
src = open(os.path.join(A, "optB_partBE_exit_model_v1.py"), encoding="utf-8").read().split("TRAIN = build_est")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; NS = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "be", "exec"), NS)
sys.argv = argv0
d, c, entries, TR, HMAX = NS["d"], NS["c"], NS["entries"], NS["TR"], NS["HMAX"]; n = len(d)
E = entries("2016-01-04", "2025-12-23")
need = sorted({d[i] for i, _ in E})
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(need)).to_pandas().drop_duplicates()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index()
perday, rows = {}, []
for q, (i, tg) in enumerate(E):
    T = TR[tg]; day = Q.loc[d[i]]
    exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= T["md"])
    if not exps:
        continue
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    if not len(ch):
        continue
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - T["m"] * c[i]))])
    if abs(K - T["m"] * c[i]) > max(2.0, 0.006 * c[i]):
        continue
    nxt = E[q + 1][0] if q + 1 < len(E) else n - 1
    L = min(HMAX, nxt - i, n - 1 - i); days = [d[i + t] for t in range(0, L + 1) if d[i + t] <= ex]
    sym = f"{'SPY':<6s}{ex[2:4]}{ex[5:7]}{ex[8:10]}C{int(round(K * 1000)):08d}"
    rows.append(dict(entry=d[i], trigger=tg, strike=K, expiry=ex, symbol=sym, paid_ask_close=float(np.atleast_1d(ch.loc[K, "ask"])[0]), last_day=days[-1]))
    for x in days:
        perday.setdefault(x, set()).add(sym)
plan = []
for dt in sorted(perday):
    s = pd.Timestamp(f"{dt} 09:30", tz="America/New_York").tz_convert("UTC"); e = pd.Timestamp(f"{dt} 16:00", tz="America/New_York").tz_convert("UTC")
    plan.append(dict(date=dt, symbols=sorted(perday[dt]), start=s.isoformat(), end=e.isoformat()))
json.dump(dict(trades=rows, plan=plan), open(OUT, "w"))
pd.DataFrame(rows).to_csv(OUT.replace(".json", "_trades.csv"), index=False)
print(f"plan: {len(rows)} trades (A {sum(r['trigger'] == 'A' for r in rows)}, B {sum(r['trigger'] == 'B' for r in rows)}, C {sum(r['trigger'] == 'C' for r in rows)}), "
      f"{len(plan)} days, {sum(len(p['symbols']) for p in plan)} contract-days -> {OUT}; nothing requested")
