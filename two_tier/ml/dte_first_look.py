"""First look at 1-5 day options (owner, 18 Nov 2026): what does a blind buyer earn, and how big are costs relative to the premium?
End-of-day chains with REAL bid/ask from the Kaggle file, 2018-2023 only (2024 locked). Buy at the ask at today's close, sell at the
bid at the next trading day's close; $1.00 commission per leg each way (broker minimum for one contract)."""
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

P = r"D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet"
s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet", columns=["ts", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[(s.et >= "2018-01-01") & (s.et < "2024-01-01")]
close = s.groupby(s.et.dt.strftime("%Y-%m-%d")).close.last()
rows = []
for y in range(2018, 2024):
    t = pq.read_table(P, columns=["date", "expiry", "strike", "right", "bid", "ask", "volume"], filters=[("date", ">=", f"{y}-01-01"), ("date", "<", f"{y + 1}-01-08")]).to_pandas()
    t["date"] = t.date.astype(str).str[:10]; t["expiry"] = t.expiry.astype(str).str[:10]; t = t[t.date < "2024-01-01"]
    t["cal"] = (pd.to_datetime(t.expiry) - pd.to_datetime(t.date)).dt.days; t = t[(t.cal >= 0) & (t.cal <= 9)]
    t["rt"] = np.where(t.right.astype(str).str[0].str.lower() == "c", "C", "P")
    days = sorted(t.date.unique()); nxt = dict(zip(days[:-1], days[1:]))
    px = t.set_index(["date", "expiry", "strike", "rt"])[["bid", "ask"]]; px = px[~px.index.duplicated()]
    for d in days[:-1]:
        if not d.startswith(str(y)) or d not in close.index:
            continue
        K = float(round(close[d])); d2 = nxt[d]
        for e in sorted(t[(t.date == d) & (t.cal >= 1)].expiry.unique()):
            bdte = int(np.busday_count(d, e))
            if not 1 <= bdte <= 5 or e < d2:
                continue
            rec = dict(date=d, bdte=bdte)
            for rt in ("C", "P"):
                try:
                    a = px.loc[(d, e, K, rt)]; b = px.loc[(d2, e, K, rt)]
                except KeyError:
                    rec = None; break
                if not (a.ask > 0 and a.ask >= a.bid):
                    rec = None; break
                rec[rt + "_ask"] = float(a.ask); rec[rt + "_sp"] = float(a.ask - a.bid); rec[rt + "_out"] = float(b.bid)
            if rec:
                rows.append(rec)
d = pd.DataFrame(rows)
for rt in ("C", "P"):
    d[rt + "_pnl"] = (d[rt + "_out"] - d[rt + "_ask"]) * 100 - 2.0; d[rt + "_ror"] = d[rt + "_pnl"] / (d[rt + "_ask"] * 100 + 1.0) * 100
d["S_pnl"] = d.C_pnl + d.P_pnl; d["S_ror"] = d.S_pnl / ((d.C_ask + d.P_ask) * 100 + 2.0) * 100
d["cost_pct"] = ((d.C_sp + d.P_sp) * 100 + 4.0) / ((d.C_ask + d.P_ask) * 100) * 100          # full spread on both legs + commissions, % of the straddle premium
print("rows", len(d), "days", d.date.nunique())
g = d.groupby("bdte").agg(n=("date", "size"), call_price=("C_ask", "mean"), spread_cents=("C_sp", lambda x: x.mean() * 100), cost_pct_of_premium=("cost_pct", "mean"),
                          call_ret=("C_ror", "mean"), put_ret=("P_ror", "mean"), straddle_ret=("S_ror", "mean"), straddle_usd=("S_pnl", "mean"),
                          straddle_t=("S_ror", lambda x: x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))), straddle_win=("S_pnl", lambda x: (x > 0).mean() * 100)).round(2)
print("\nONE-DAY HOLD (close to next close), at-the-money, by trading days to expiry at entry:\n", g.to_string())
d["yr"] = d.date.str[:4]
print("\nstraddle buyer's mean return % by year and days to expiry:\n", d.pivot_table(index="yr", columns="bdte", values="S_ror", aggfunc="mean").round(2).to_string())
print("\nfor comparison, same-day options held 45 minutes: costs are about 3% of premium a side-trip and the blind buyer loses about 3-6%")
d.to_parquet(r"D:\0dte\two_tier\ml\dte_first_look.parquet", index=False)
