"""Flag 1-minute SPY wicks that are bad prints (owner 27 Nov: "make sure no inherent data issue").
A wick is flagged when its extension beyond the candle body is > 0.4% of price AND > 8x the day's median 1-minute range AND neither
neighbouring minute reaches even a quarter of the way into it (no follow-through). Flagged wicks are clamped to the body / neighbours."""
import glob, json
import numpy as np, pandas as pd
MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
t0 = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
X = pd.DataFrame(dict(date=t0.dt.strftime("%Y-%m-%d"), m=t0.dt.hour * 60 + t0.dt.minute, o=MM.open.values, h=MM.high.values, l=MM.low.values, c=MM.close.values))
X = X[(X.m >= 570) & (X.m < 960)].sort_values(["date", "m"]).reset_index(drop=True)
X["med"] = X.groupby("date").apply(lambda g: ((g.h - g.l) / g.c).median(), include_groups=False).reindex(X.date).values
top, bot = X[["o", "c"]].max(axis=1), X[["o", "c"]].min(axis=1)
ph, nh = X.groupby("date").h.shift(1), X.groupby("date").h.shift(-1); pl, nl = X.groupby("date").l.shift(1), X.groupby("date").l.shift(-1)
eu, ed = X.h - top, bot - X.l
fu = (eu / X.c > 0.004) & (eu / X.c > 8 * X.med) & (ph.fillna(0) < top + 0.25 * eu) & (nh.fillna(0) < top + 0.25 * eu)
fd = (ed / X.c > 0.004) & (ed / X.c > 8 * X.med) & (pl.fillna(1e9) > bot - 0.25 * ed) & (nl.fillna(1e9) > bot - 0.25 * ed)
F = X[fu | fd].assign(side=np.where(fu[fu | fd], "high", "low"))
print("flagged wicks:", len(F), "on", F.date.nunique(), "days"); print(F[["date", "m", "o", "h", "l", "c", "side"]].to_string(index=False))
json.dump(sorted(set(F.date)), open("wick_flag_v1_days.json", "w"))
