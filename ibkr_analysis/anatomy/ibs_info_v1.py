# Information: research method B (IBS < 0.2 above the 200-day average) = scoreboard pair T1 + C5 (close in the bottom 20% of the day's range). UP bounce rates.
import numpy as np, rss_train2_v1 as R
data, VIX = R.load(); ix = {k: i for i, k in enumerate(R.NAMES)}
def rate(parts, lo, hi, cols):
    d = np.concatenate([p[0] for p in parts]); M = np.concatenate([p[1] for p in parts]); up = np.concatenate([p[2] for p in parts]); w = (d >= lo) & (d <= hi)
    a = M[w][:, cols].all(1); return int(a.sum()), round(float(up[w][a].mean() * 100), 1), round(float(up[w].mean() * 100), 1)
spy = R.build(data["SPY"], VIX)
for nm, cols in (("T1+C5 (IBS<0.2, above SMA200)", [ix["T1"], ix["C5"]]), ("C5 alone", [ix["C5"]]), ("T1+C5+S1 (and RSI2<10)", [ix["T1"], ix["C5"], ix["S1"]])):
    print(nm, "| SPY 2010-17 (n, up-first %, base %)", rate(spy, 20100101, 20171231, cols), "| SPY 2018-25", rate(spy, 20180101, 20251119, cols),
          "| 8 funds 2018-25", [rate(R.build(data[f][data[f]["d"] >= 20130701].reset_index(drop=True), VIX), 20180101, 20251119, cols)[:2] for f in R.FUNDS])
