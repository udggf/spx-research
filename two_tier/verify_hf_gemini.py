"""Independent check of D:/0dte/market_data/hf_gemini (read-only). Metadata first; rows are only loaded from files whose
metadata shows every ts is before 2025-11-03."""
import glob
import os
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = r"D:\0dte\market_data\hf_gemini"
CUT = pd.Timestamp("2025-11-03", tz="UTC")
files = sorted(glob.glob(ROOT + r"\*.parquet"))
print("parquet files", len(files), "| total MB", round(sum(os.path.getsize(f) for f in files) / 1e6, 1), "| raw folder entries", len(os.listdir(ROOT + r"\raw")) if os.path.isdir(ROOT + r"\raw") else "missing")
rows = []; bad = []
for f in files:
    md = pq.read_metadata(f); names = [md.schema.column(i).name for i in range(md.num_columns)]
    it = names.index("ts"); mx = mn = None; nulls = 0
    for g in range(md.num_row_groups):
        rg = md.row_group(g)
        st = rg.column(it).statistics
        if st is not None and st.has_min_max:
            mx = st.max if mx is None else max(mx, st.max); mn = st.min if mn is None else min(mn, st.min)
        for i in range(md.num_columns):
            s2 = rg.column(i).statistics
            nulls += s2.null_count if s2 is not None and s2.null_count else 0
    ok = md.num_rows == 0 or (mx is not None and pd.Timestamp(mx) < CUT)
    if not ok:
        bad.append(os.path.basename(f))
    rows.append(dict(file=os.path.basename(f), rows=md.num_rows, first=str(mn)[:16], last=str(mx)[:16], nulls=nulls, cut_ok=ok, cols=len(names)))
t = pd.DataFrame(rows)
pd.set_option("display.width", 200); pd.set_option("display.max_rows", 100)
print(t.to_string(index=False))
print("files failing the cutoff check:", bad or "none")

exp = {"spy_0dte_2022": (2618561, 170), "spy_0dte_2023": (2884866, 250), "spy_0dte_2024": (3004321, 252)}
for k, (n, dn) in exp.items():
    d = pq.read_table(ROOT + rf"\{k}.parquet", columns=["d", "close", "volume"]).to_pandas()
    print(k, "rows", len(d), "expected", n, "| days", d.d.nunique(), "expected", dn, "| NaN close", int(d.close.isna().sum()), "| close<=0", int((d.close <= 0).sum()), "| MATCH" if (len(d) == n and d.d.nunique() == dn) else "| MISMATCH")
mine = pd.read_parquet(r"D:\0dte\two_tier\hf_0dte_2023.parquet", columns=["ts", "strike", "right", "close"]).sort_values(["ts", "strike", "right"]).reset_index(drop=True)
his = pq.read_table(ROOT + r"\spy_0dte_2023.parquet", columns=["ts", "strike", "right", "close"]).to_pandas().sort_values(["ts", "strike", "right"]).reset_index(drop=True)
print("spy_0dte_2023 identical to my own extraction row for row:", bool(mine.equals(his)))
for sym in ("qqq", "iwm"):
    for y in (2022, 2023, 2024):
        d = pq.read_table(ROOT + rf"\{sym}_0dte_{y}.parquet", columns=["d", "hm"]).to_pandas()
        print(sym, y, "rows", len(d), "days", d.d.nunique(), "hm range", d.hm.min(), d.hm.max())

print("\n--- stock files: hours and overnight jumps ---")
for f in sorted(glob.glob(ROOT + r"\*_stock_1m_pre20251103.parquet")):
    s = pq.read_table(f, columns=["ts", "open", "close"]).to_pandas(); s["et"] = s.ts.dt.tz_convert("America/New_York")
    s = s[(s.et >= "2022-01-01") & (s.et < "2025-01-01")]; s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["hm"] = s.et.dt.strftime("%H:%M")
    r = s[(s.hm >= "09:30") & (s.hm <= "15:59")]
    g = r.groupby("d").agg(o=("open", "first"), c=("close", "last")); ratio = (g.o / g.c.shift()).dropna()
    print(os.path.basename(f)[:5], "| 2022-24 days", len(g), "| ET hours", s.hm.min(), "-", s.hm.max(), "| overnight open/prev close min", round(ratio.min(), 4), "max", round(ratio.max(), 4))

print("\n--- split check: option-implied price / stock close, the day before and the day of each split ---")


def implied(sym, y, day):
    o = pq.read_table(ROOT + rf"\{sym}_dte0to7_{y}.parquet", columns=["d", "hm", "strike", "right", "close", "dte"], filters=[("d", "=", day)]).to_pandas()
    o = o[(o.hm >= "10:00") & (o.hm <= "15:00")]
    if o.empty:
        return np.nan, np.nan, np.nan
    o = o[o.dte == o.dte.min()]
    c = o[o.right == "C"].set_index(["hm", "strike"]).close; p = o[o.right == "P"].set_index(["hm", "strike"]).close
    j = pd.concat([c.rename("c"), p.rename("p")], axis=1, join="inner").reset_index(); j["a"] = (j.c - j.p).abs()
    b = j.sort_values("a").groupby("hm").first(); return float((b.strike + b.c - b.p).median()), float(o.strike.min()), float(o.strike.max())


for sym, y, d0, d1, mult in (("amzn", 2022, "2022-06-03", "2022-06-06", 20), ("googl", 2022, "2022-07-15", "2022-07-18", 20), ("tsla", 2022, "2022-08-24", "2022-08-25", 3), ("nvda", 2024, "2024-06-07", "2024-06-10", 10), ("aapl", 2023, "2023-06-01", "2023-06-02", 1)):
    s = pq.read_table(ROOT + rf"\{sym}_stock_1m_pre20251103.parquet", columns=["ts", "close"]).to_pandas(); s["et"] = s.ts.dt.tz_convert("America/New_York")
    s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["hm"] = s.et.dt.strftime("%H:%M"); s = s[(s.hm >= "10:00") & (s.hm <= "15:00")]
    for d in (d0, d1):
        imp, kmin, kmax = implied(sym, y, d); st = float(s[s.d == d].close.median())
        print(f"{sym} {d}: stock median {st:.2f} | option-implied {imp:.2f} | ratio {imp / st:.3f} (claimed pre-split multiple {mult}) | strikes {kmin:g}..{kmax:g}")

cal = pd.read_csv(ROOT + r"\calendar_2022_2024.csv")
print("\ncalendar rows", len(cal), "| by year", cal.date.str[:4].value_counts().sort_index().to_dict(), "| half days", cal.groupby(cal.date.str[:4]).half_day.sum().to_dict(), "| has_spy_0dte", cal.groupby(cal.date.str[:4]).has_spy_0dte.sum().to_dict())
m = pq.read_table(ROOT + r"\meta_dte0to7_2022.parquet", columns=["d"]).to_pandas()
print("meta 2022: days", m.d.nunique(), "first", m.d.min(), "last", m.d.max(), "| days by month", m.drop_duplicates().d.str[:7].value_counts().sort_index().to_dict())
