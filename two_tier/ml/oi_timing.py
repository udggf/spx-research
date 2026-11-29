"""Open-interest file from Kaggle (via Gemini): when is the figure for date D known? Test on 2019 and 2022 (training years only).
If open_interest on date D already contains D's trading, a contract's FIRST day in the file shows OI > 0 when it traded that day,
and the day-to-day OI change lines up with the SAME day's volume. If it is the morning figure, first-day OI is 0 and the change
lines up with the PREVIOUS day's volume."""
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

P = r"D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet"
md = pq.read_metadata(P); print("rows", md.num_rows, "| schema:", pq.read_schema(P).names)
for y in (2019, 2022):
    d = pq.read_table(P, columns=["date", "expiry", "strike", "right", "open_interest", "volume", "bid", "ask", "gamma", "implied_volatility", "delta"],
                      filters=[("date", ">=", f"{y}-01-01"), ("date", "<", f"{y}-07-01")]).to_pandas()
    d["date"] = d.date.astype(str).str[:10]; d["expiry"] = d.expiry.astype(str).str[:10]
    print(f"\n===== {y} H1: rows {len(d):,}, days {d.date.nunique()}, sample:"); print(d.head(3).to_string())
    d = d.sort_values(["expiry", "strike", "right", "date"]); k = ["expiry", "strike", "right"]
    d["prev_oi"] = d.groupby(k).open_interest.shift(1); d["prev_vol"] = d.groupby(k).volume.shift(1); d["next_oi"] = d.groupby(k).open_interest.shift(-1)
    days = sorted(d.date.unique()); first = d.groupby(k).date.transform("min")
    new = d[(d.date == first) & (d.date > days[5])]                                   # contracts that first appear after the file's start
    tr = new[new.volume > 0]
    print(f"new contracts: {len(new)}; of those that traded on their first day ({len(tr)}): share with open interest still 0 on that day = {float((tr.open_interest == 0).mean()) * 100:.1f}%")
    x = d.dropna(subset=["prev_oi", "prev_vol"]); x = x[(x.volume > 0) | (x.prev_vol > 0)]
    dOI = (x.open_interest - x.prev_oi).abs()
    print(f"|change in OI from D-1 to D| correlates with volume on D: {np.corrcoef(dOI, x.volume)[0, 1]:.3f}; with volume on D-1: {np.corrcoef(dOI, x.prev_vol)[0, 1]:.3f}")
    e = d[d.date == d.expiry]
    print(f"contracts on their expiry day: {len(e)}; share with OI > 0: {float((e.open_interest > 0).mean()) * 100:.0f}%; gamma non-null {float(e.gamma.notna().mean()) * 100:.0f}%; bid/ask present {float((e.ask > 0).mean()) * 100:.0f}%")
    one = d[d.date == days[40]]; print("one day", days[40], "expiries", one.expiry.nunique(), "strikes", one.strike.nunique(), "| total call OI", int(one[one.right.astype(str).str[0].str.upper() == 'C'].open_interest.sum()), "put OI", int(one[one.right.astype(str).str[0].str.upper() == 'P'].open_interest.sum()), "| right values", one.right.unique()[:4])
    print("gamma summary:", one.gamma.describe().round(5).to_dict())
