"""Look at Gemini's extra files before using any of them (read-only; metadata first, then small samples before 2024)."""
import pandas as pd
import pyarrow.parquet as pq

R = r"D:\0dte\market_data\hf_gemini"
CUT = pd.Timestamp("2025-11-03", tz="UTC")
for f in ("options_flow_5m_universe_pre20251103.parquet", "options_flow_daily_pre20251103.parquet", "vixy_stock_1m_pre20251103.parquet", "vxx_stock_1m_pre20251103.parquet",
          "tlt_stock_1m_pre20251103.parquet", "hyg_stock_1m_pre20251103.parquet", "es_futures_1m_pre20251103.parquet"):
    md = pq.read_metadata(R + "\\" + f); sch = pq.read_schema(R + "\\" + f)
    i = sch.names.index("ts") if "ts" in sch.names else None
    mx = max(md.row_group(g).column(i).statistics.max for g in range(md.num_row_groups)) if i is not None else None
    print(f"\n{f}: rows {md.num_rows:,}; max ts {mx}; cutoff ok {pd.Timestamp(mx) < CUT if mx is not None else 'n/a'}\n  columns: {sch.names}")
fl = pq.read_table(R + r"\options_flow_5m_universe_pre20251103.parquet").to_pandas()
tcol = "ts"
spy = fl[(fl[[c for c in fl.columns if fl[c].dtype == object or str(fl[c].dtype).startswith(('str', 'large'))][0]] == "SPY")] if True else fl
print("\nflow: symbols column guess ->", [c for c in fl.columns if fl[c].nunique() <= 30][:5])
s = fl[fl.eq("SPY").any(axis=1)]
s = s[(s[tcol] >= "2023-03-01") & (s[tcol] < "2023-03-02")]
print("SPY flow rows on 2023-03-01:", len(s)); print(s.head(6).to_string()); print(s.tail(3).to_string())
print("flow: rows per year for SPY:", fl[fl.eq("SPY").any(axis=1)][tcol].dt.year.value_counts().sort_index().to_dict())
for f in ("cboe_vix1d_daily_pre20251103.csv", "cboe_vix9d_daily_pre20251103.csv", "cboe_vvix_daily_pre20251103.csv", "cboe_skew_daily_pre20251103.csv", "cboe_vix3m_daily_pre20251103.csv"):
    c = pd.read_csv(R + "\\" + f); print(f"\n{f}: {len(c)} rows, cols {list(c.columns)}, last {c.iloc[-1].to_dict()}")
for f in ("vixy_stock_1m_pre20251103.parquet", "tlt_stock_1m_pre20251103.parquet", "hyg_stock_1m_pre20251103.parquet"):
    x = pq.read_table(R + "\\" + f, columns=["ts", "close", "volume"]).to_pandas(); x["et"] = x.ts.dt.tz_convert("America/New_York")
    x = x[(x.et >= "2018-01-01") & (x.et < "2024-01-01")]; x["hm"] = x.et.dt.strftime("%H:%M"); r = x[(x.hm >= "09:30") & (x.hm <= "15:59")]
    per = r.groupby(r.et.dt.strftime("%Y-%m-%d")).size()
    print(f"{f[:5]}: 2018-2023 days {len(per)}, regular-hours bars per day median {per.median():.0f}, 5th pct {per.quantile(.05):.0f}, min {per.min()}")
