"""Previous-days context inputs (owner, 18 Nov 2026: 'combine previous day prices, technical, volume interaction').
Daily values use COMPLETED days only (through yesterday); intraday values use bars labelled before T. 2018-2023 only; 2024 locked."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet")
s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[(s.et >= "2017-06-01") & (s.et < "2024-01-01")]
s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute; s = s[(s.m >= 570) & (s.m < 960)]
dly = s.groupby("d").agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum"))
r = dly.c.pct_change()
dn = (r < 0).astype(int); up = (r > 0).astype(int)
P = pd.DataFrame(index=dly.index)
P["pd_down_streak"] = dn.groupby((dn == 0).cumsum()).cumsum(); P["pd_up_streak"] = up.groupby((up == 0).cumsum()).cumsum()
for n in (1, 2, 3, 5, 10):
    P[f"pd_ret{n}"] = dly.c.pct_change(n) * 100
for n in (5, 10, 20):
    P[f"pd_from_hi{n}"] = (dly.c / dly.h.rolling(n).max() - 1) * 100; P[f"pd_from_lo{n}"] = (dly.c / dly.l.rolling(n).min() - 1) * 100
P["pd_range"] = (dly.h - dly.l) / dly.c * 100; P["pd_range_vs20"] = P.pd_range / P.pd_range.rolling(20).mean()
P["pd_body"] = (dly.c - dly.o) / (dly.h - dly.l).replace(0, np.nan); P["pd_close_loc"] = (dly.c - dly.l) / (dly.h - dly.l).replace(0, np.nan)
P["pd_lower_shadow"] = (np.minimum(dly.o, dly.c) - dly.l) / (dly.h - dly.l).replace(0, np.nan)
P["pd_gap"] = (dly.o / dly.c.shift(1) - 1) * 100; P["pd_inside_day"] = ((dly.h < dly.h.shift(1)) & (dly.l > dly.l.shift(1))).astype(float)
d_ = dly.c.diff(); P["pd_rsi14"] = 100 - 100 / (1 + d_.clip(lower=0).rolling(14).mean() / (-d_.clip(upper=0)).rolling(14).mean())
P["pd_vs_ma20"] = (dly.c / dly.c.rolling(20).mean() - 1) * 100; P["pd_vs_ma50"] = (dly.c / dly.c.rolling(50).mean() - 1) * 100
sd20 = dly.c.rolling(20).std(); P["pd_boll"] = (dly.c - dly.c.rolling(20).mean()) / (2 * sd20)
P["pd_vol_vs20"] = dly.v / dly.v.rolling(20).mean(); P["pd_vol_trend3"] = dly.v.rolling(3).mean() / dly.v.shift(3).rolling(3).mean()
P["pd_downvol_share5"] = (dly.v * dn).rolling(5).sum() / dly.v.rolling(5).sum()                    # share of the last 5 days' volume traded on falling days
P["pd_rv10"] = r.rolling(10).std() * np.sqrt(252) * 100
# interactions the owner asked about: size of the fall x how heavy the volume was
P["pd_fall3_x_vol"] = np.minimum(P.pd_ret3, 0) * P.pd_vol_vs20; P["pd_streak_x_vol"] = P.pd_down_streak * P.pd_vol_vs20; P["pd_fall3_x_range"] = np.minimum(P.pd_ret3, 0) * P.pd_range_vs20
P = P.shift(1)                                                                                      # known this morning: everything is through YESTERDAY's close
P.index.name = "night"
# today so far, at each decision minute T (bars labelled before T)
rows = []
vol_by_min = s.pivot_table(index="d", columns="m", values="volume", aggfunc="sum").sort_index()
cumv = vol_by_min.cumsum(axis=1); base = cumv.shift(1).rolling(20).mean()                           # average cumulative volume at this minute over the previous 20 days
yhi, ylo, ycl = dly.h.shift(1), dly.l.shift(1), dly.c.shift(1)
for d, g in s[s.d >= "2018-01-01"].groupby("d"):
    g = g.set_index("m"); c = g.close; hi = g.high.cummax(); lo = g.low.cummin()
    for T in range(600, 901, 5):
        if (T - 1) not in c.index:
            continue
        sp = float(c[T - 1])
        rows.append(dict(night=d, T=T, td_vol_rel=float(cumv.loc[d].get(T - 1, np.nan) / base.loc[d].get(T - 1, np.nan)) if d in base.index else np.nan,
                         td_vs_yhigh=(sp / yhi[d] - 1) * 100, td_vs_ylow=(sp / ylo[d] - 1) * 100, td_vs_yclose=(sp / ycl[d] - 1) * 100,
                         td_broke_ylow=float(lo[T - 1] < ylo[d]), td_broke_yhigh=float(hi[T - 1] > yhi[d]), td_reclaimed_ylow=float(lo[T - 1] < ylo[d] and sp > ylo[d])))
TD = pd.DataFrame(rows).merge(P.reset_index(), on="night", how="left")
TD["ix_fall_x_volrel"] = np.minimum(TD.td_vs_yclose, 0) * TD.td_vol_rel
C = [c for c in TD.columns if c not in ("night", "T")]; TD[C] = TD[C].replace([np.inf, -np.inf], np.nan).astype("float32")
assert TD.night.max() <= "2023-12-31"
TD.to_parquet(HERE / "context_2018_2023.parquet", index=False)
print("saved", TD.shape, "| inputs", len(C), "| coverage", round(float(TD.pd_ret3.notna().mean()), 3), "| example row:", TD.iloc[5000][["night", "T", "pd_down_streak", "pd_ret3", "pd_vol_vs20", "td_vol_rel", "td_vs_yclose"]].to_dict())
