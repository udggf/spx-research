"""Check Gemini's batch 3: earnings dates against ones I know, dividend spacing, SPY 2016-17 files, and the key fee quotes."""
import re
import pandas as pd
import pyarrow.parquet as pq

R = r"D:\0dte\market_data\hf_gemini\batch3"
e = pd.read_csv(R + r"\earnings_megacap.csv")
print("earnings rows", len(e), "| timing:", e.timing.value_counts().to_dict(), "| range", e.date.min(), e.date.max())
K = {"AAPL": ["2024-02-01", "2024-05-02", "2024-08-01", "2024-10-31"], "MSFT": ["2024-01-30", "2024-04-25", "2024-07-30", "2024-10-30"], "NVDA": ["2024-02-21", "2024-05-22", "2024-08-28", "2024-11-20"],
     "AMZN": ["2024-02-01", "2024-04-30", "2024-08-01", "2024-10-31"], "GOOGL": ["2024-01-30", "2024-04-25", "2024-07-23", "2024-10-29"], "META": ["2024-02-01", "2024-04-24", "2024-07-31", "2024-10-30"],
     "TSLA": ["2024-01-24", "2024-04-23", "2024-07-23", "2024-10-23"]}
for s, ds in K.items():
    have = set(e[(e.symbol == s) & e.date.str.startswith("2024")].date)
    print(f"  {s} 2024: missing {sorted(set(ds) - have)}, extra {sorted(have - set(ds))}")
# independent check for all years: the stock's move from that day's close to the next open should be unusually large
big = 0; tot = 0
for s in K:
    x = pq.read_table(rf"D:\0dte\market_data\hf_gemini\{s.lower()}_stock_1m_pre20251103.parquet", columns=["ts", "open", "close"]).to_pandas()
    x["et"] = x.ts.dt.tz_convert("America/New_York"); x["hm"] = x.et.dt.strftime("%H:%M"); x = x[(x.hm >= "09:30") & (x.hm <= "15:59")]; x["d"] = x.et.dt.strftime("%Y-%m-%d")
    g = x.groupby("d").agg(o=("open", "first"), c=("close", "last")); gap = (g.o.shift(-1) / g.c - 1).abs()
    med = gap.median(); ed = [d for d in e[e.symbol == s].date if d in gap.index and d < "2025-10-31"]
    r = gap.loc[ed] / med; tot += len(ed); big += int((r > 3).sum())
    print(f"  {s}: {len(ed)} earnings days; overnight move after them is a median {r.median():.1f}x a normal night; share above 3x: {float((r > 3).mean()) * 100:.0f}%; smallest: {r.idxmin()} ({r.min():.1f}x)")
print(f"  overall {big}/{tot} earnings nights show a move above 3x normal")
dv = pd.read_csv(R + r"\spy_dividends.csv"); d = pd.to_datetime(dv.ex_date)
print("dividends:", len(dv), "| months:", sorted(d.dt.month.unique().tolist()), "| weekdays:", d.dt.day_name().value_counts().to_dict(), "| amount range", dv.amount.min(), dv.amount.max())
for y in (2016, 2017):
    z = pq.read_table(R + rf"\spy_0dte_{y}.parquet", columns=["d"]).to_pandas(); print(y, "rows", len(z), "days", z.d.nunique(), z.d.min(), z.d.max())
t = open(R + r"\broker_fees.md", encoding="utf-8").read()
for pat in (r"Order minimums will be applied to the individual legs[^\n\"]*", r"Minimum Per Order[^\n|]*", r"[^\n]*2,000[^\n]*", r"[^\n]*Margin Account[^\n]*", r"[^\n]*liquidat[^\n]*"):
    m = re.findall(pat, t)
    print("\nFEE DOC >>", pat[:28], "| matches", len(m))
    for x in m[:3]:
        print("   ", x.strip()[:330])
