"""HF audit step 2: filter the SPY stock file to before 2025-11-03 (raw deleted), then alignment / adjustment / coverage checks on 2024."""
import os
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

RAW = r"D:\0dte\market_data\hf_raw\SPY_stock_1m_raw.parquet"
OUT = r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet"
if os.path.exists(RAW):
    pf = pq.ParquetFile(RAW)
    print("stock schema:", pf.schema_arrow, "rows", pf.metadata.num_rows)
    tcol = [f.name for f in pf.schema_arrow if pa.types.is_timestamp(f.type)][0]
    cut = pa.scalar(pd.Timestamp("2025-11-03", tz="UTC").to_pydatetime(), type=pf.schema_arrow.field(tcol).type)
    t = pq.read_table(RAW, filters=[(tcol, "<", cut)])   # rows on or after the cut are never loaded
    pq.write_table(t, OUT); os.remove(RAW)
    print("kept rows", t.num_rows, "; raw file deleted")
s = pd.read_parquet(OUT)
print(s.head(3).to_string()); print(s.dtypes.to_dict())
tcol = [c for c in s.columns if str(s[c].dtype).startswith("datetime")][0]
s["et"] = s[tcol].dt.tz_convert("America/New_York")
print("stock ts range", s.et.min(), s.et.max(), "rows", len(s))
s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["hm"] = s.et.dt.strftime("%H:%M")
rth = s[(s.hm >= "09:30") & (s.hm < "16:00")]
per = rth.groupby("d").size()
print("years:", s.et.dt.year.value_counts().sort_index().to_dict())
for y in (2022, 2023, 2024):
    p = per[per.index.str.startswith(str(y))]
    print(y, "days", len(p), "RTH bars/day median", p.median(), "min", p.min(), "days with <380 bars", int((p < 380).sum()), "| first/last hm", s[s.d.str.startswith(str(y))].hm.min(), s[s.d.str.startswith(str(y))].hm.max())

# ---- adjustment: compare the stock close with the option-implied forward (put-call parity on 0DTE) ----
z = pd.read_parquet(r"D:\0dte\two_tier\hf_0dte_2024.parquet")
z["et"] = z.ts.dt.tz_convert("America/New_York")
c = z[z.right == "C"].set_index(["d", "hm", "strike"])["close"]; p = z[z.right == "P"].set_index(["d", "hm", "strike"])["close"]
par = pd.concat([c.rename("c"), p.rename("p")], axis=1, join="inner").reset_index()
par["synth"] = par.strike + par.c - par.p
par = par[(par.hm >= "10:00") & (par.hm <= "15:00")]
par["absd"] = (par.c - par.p).abs()
atm = par.sort_values("absd").groupby(["d", "hm"]).first().reset_index()      # strike where call ~ put: best parity estimate
st = rth.set_index(["d", "hm"])["close"]
atm["stock"] = pd.MultiIndex.from_frame(atm[["d", "hm"]]).map(st)
atm = atm.dropna(subset=["stock"])
atm["diff"] = atm.stock - atm.synth
print("\nstock close minus option-implied spot (same minute label), 2024, n =", len(atm))
print(atm["diff"].describe(percentiles=[.01, .05, .5, .95, .99]).round(3).to_string())
m = atm.groupby(atm.d.str[:7])["diff"].median().round(3)
print("median by month:", m.to_dict())

# ---- bar stamp: does the option bar labelled t line up with the stock bar labelled t (same convention)? ----
for lag in (-1, 0, 1):
    a = atm.copy(); a["t"] = pd.to_datetime(a.d + " " + a.hm)
    st2 = rth.copy(); st2["t"] = pd.to_datetime(st2.d + " " + st2.hm) + pd.Timedelta(minutes=lag)
    mm = a.merge(st2[["t", "close"]].rename(columns={"close": "s_lag"}), on="t")
    mm = mm.sort_values("t"); mm["dsyn"] = mm.groupby("d").synth.diff(); mm["dst"] = mm.groupby("d").s_lag.diff()
    print(f"corr(1-min change of option-implied spot, 1-min change of stock close shifted {lag:+d} min) = {mm[['dsyn', 'dst']].corr().iloc[0, 1]:.3f}; median |level diff| {np.median(np.abs(mm.s_lag - mm.synth)):.3f}")

# ---- coverage of the ATM 0DTE contract 10:15-14:45 ----
grid = rth[(rth.d.str.startswith("2024")) & (rth.hm >= "10:15") & (rth.hm <= "14:45")][["d", "hm", "close"]].copy()
grid["K"] = grid.close.round()
have = set(zip(z.d, z.hm, z.strike, z.right))
for rt in ("C", "P"):
    grid[rt] = [(d, h, k, rt) in have for d, h, k in zip(grid.d, grid.hm, grid.K)]
print("\nATM (round(stock close)) 0DTE has a trade bar in that minute, 10:15-14:45, 2024: calls", f"{grid.C.mean() * 100:.2f}%", "puts", f"{grid.P.mean() * 100:.2f}%", "both", f"{(grid.C & grid.P).mean() * 100:.2f}%", "rows", len(grid))
byd = grid.groupby("d")[["C", "P"]].mean().min(axis=1)
print("days with ATM coverage below 95%:", int((byd < 0.95).sum()), "below 80%:", int((byd < 0.80).sum()), "worst:", byd.nsmallest(5).round(2).to_dict())
grid["exists"] = [((d, k) in s2) for d, k in zip(grid.d, grid.K)] if (s2 := set(zip(z.d, z.strike))) else False
print("ATM strike exists that day at all:", f"{grid.exists.mean() * 100:.2f}%")
# trade-bar noise: range of the ATM option bar relative to its close, and volume
zz = z.merge(grid[["d", "hm", "K"]], left_on=["d", "hm", "strike"], right_on=["d", "hm", "K"])
print("ATM bar: median (high-low)/close", f"{((zz.high - zz.low) / zz.close).median() * 100:.1f}%", "p90", f"{((zz.high - zz.low) / zz.close).quantile(.9) * 100:.1f}%", "| median volume", zz.volume.median(), "p5 volume", zz.volume.quantile(.05), "| median close", zz.close.median())
print("0DTE days per weekday 2024:", pd.to_datetime(pd.Series(sorted(z.d.unique()))).dt.day_name().value_counts().to_dict())
